"""QPainter ile çizilen hafif zaman serisi grafiği (ek bağımlılık gerektirmez).

Tasarım kuralları: tek y ekseni, en fazla iki seri, her zaman lejant, ince
(2 px) çizgiler, silik ızgara. Uyarı zaman aralıkları durum rengiyle ve
etiketle gölgelenir (renk tek başına anlam taşımaz). Fare ile üzerine
gelindiğinde dikey imleç ve değerleri gösteren ipucu çıkar.
"""
from __future__ import annotations

import bisect
import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence, Tuple

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QSizePolicy, QToolTip, QWidget

from ..core.formatting import fmt_time, tr_num
from ..core.models import SystemSample

Getter = Callable[[SystemSample], Optional[float]]

# Doğrulanmış kategorik palet (açık / koyu tema için ayrı seçilmiş adımlar)
SERIES_COLORS = {
    "light": ("#2a78d6", "#eb6834"),
    "dark": ("#3987e5", "#d95926"),
}
# Izgara ve eksen, tema metin renginin saydam hâlidir: sabit koyu tonlar Pardus'un koyu
# temasında (#333333) zeminden ayırt edilemiyordu.
GRID_ALPHA, AXIS_ALPHA = 32, 80
ROW_HEIGHT = 20.0
STATUS = {"warning": "#fab219", "critical": "#d03b3b", "info": "#8a8a85"}


@dataclass(frozen=True)
class SeriesSpec:
    label: str
    getter: Getter


@dataclass(frozen=True)
class Span:
    start: float
    end: float
    severity: str
    label: str


def finite(value: Optional[float]) -> Optional[float]:
    """Sonlu değilse None: paintEvent içindeki bir istisna bütün uygulamayı çökertir."""
    return value if value is not None and math.isfinite(value) else None


def with_alpha(color: QColor, alpha: int) -> QColor:
    result = QColor(color)
    result.setAlpha(alpha)
    return result


def nice_ceiling(value: float) -> float:
    """Eksen üst sınırı için 1-2-5 dizisinden yuvarlak değer."""
    if value <= 0:
        return 1.0
    exponent = math.floor(math.log10(value))
    base = 10 ** exponent
    for step in (1, 2, 2.5, 5, 10):
        if value <= step * base:
            return step * base
    return 10 * base  # pragma: no cover


def _decimals(value: float, limit: int) -> int:
    """Değeri kayıpsız göstermek için gereken ondalık basamak sayısı (en çok ``limit``)."""
    for digits in range(limit):
        if math.isclose(value, round(value, digits), rel_tol=1e-6, abs_tol=1e-9):
            return digits
    return limit


def axis_labels(y_max: float, divisions: int = 4) -> List[str]:
    """Dikey eksen etiketleri; hepsi aynı basamak sayısıyla yazılır (0,30 / 0,2 karışmaz)."""
    ticks = [y_max * i / divisions for i in range(divisions + 1)]
    digits = max(_decimals(t, 3) for t in ticks)
    return [tr_num(t, digits) for t in ticks]


def minutes_label(minutes: float) -> str:
    """Zaman ekseni etiketi; 2,5 dk "-2 dk" olarak yuvarlanmaz."""
    return f"-{tr_num(minutes, _decimals(minutes, 1))} dk"


class TimeSeriesChart(QWidget):
    def __init__(self, title: str, unit: str, series: Sequence[SeriesSpec],
                 fixed_max: Optional[float] = None, value_digits: int = 1,
                 min_max: float = 0.0, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.title = title
        self.unit = unit
        self.series = list(series)[:2]
        self.fixed_max = fixed_max
        #: Otomatik ölçekte eksenin en küçük üst sınırı: neredeyse boş bir diskte (ör. 256 B/sn)
        #: MiB/sn ekseninin bütün etiketleri "0,000" görünüyordu
        self.min_max = min_max
        self.value_digits = value_digits
        self.threshold: Optional[Tuple[float, str]] = None
        self._samples: List[SystemSample] = []
        self._times: List[float] = []
        self._span_s = 300.0
        self._now = 0.0
        self._spans: List[Span] = []
        self._hover_x: Optional[float] = None
        self.setMouseTracking(True)
        # 1024×600 ekranda iki satır grafik + kutucuklar sığsın (180 piksel en küçük yükseklik
        # pencereyi 625 piksele zorlayıp grafikleri üst üste bindiriyordu)
        self.setMinimumSize(320, 140)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName(title)

    # -- veri ---------------------------------------------------------------
    def set_threshold(self, value: Optional[float], label: str = "eşik") -> None:
        self.threshold = None if value is None else (value, label)
        self.update()

    def set_data(self, samples: Sequence[SystemSample], span_s: float,
                 now: Optional[float] = None) -> None:
        self._span_s = max(span_s, 10.0)
        self._now = now if now is not None else (samples[-1].timestamp if samples else 0.0)
        start = self._now - self._span_s
        self._samples = [s for s in samples if s.timestamp >= start]
        self._times = [s.timestamp for s in self._samples]
        self.setAccessibleDescription("; ".join(self._legend_labels()))
        self.update()

    def set_spans(self, spans: Sequence[Span]) -> None:
        self._spans = list(spans)
        self.update()

    def point_count(self) -> int:
        return len(self._samples)

    # -- yardımcılar ----------------------------------------------------------
    def _mode(self) -> str:
        return "dark" if self.palette().window().color().lightness() < 128 else "light"

    def _y_max(self) -> float:
        if self.fixed_max is not None:
            return self.fixed_max
        peak = 0.0
        for spec in self.series:
            for s in self._samples:
                v = finite(spec.getter(s))
                if v is not None and v > peak:
                    peak = v
        if self.threshold is not None:
            peak = max(peak, self.threshold[0])
        # Kayıttan gelen aşırı büyük bir değer (ör. 1,7e308) peak * 1,1'i sonsuza taşırıp
        # nice_ceiling() içinde OverflowError'a yol açıyordu
        peak = min(peak, 1e300)
        # Dört eşit ve yuvarlak ızgara aralığı (ör. 0-1-2-3-4, 0-250-...-1000)
        y_max = nice_ceiling((peak * 1.1 if peak > 0 else 1.0) / 4.0) * 4.0
        return max(y_max, self.min_max)

    def _plot_rect(self) -> QRectF:
        top = 30.0 + (ROW_HEIGHT if self.legend_below_title() else 0.0)
        return QRectF(52.0, top, max(self.width() - 64.0, 10.0),
                      max(self.height() - top - 24.0, 10.0))

    def _title_font(self) -> QFont:
        font = QFont(self.font())
        font.setBold(True)
        return font

    def _legend_labels(self) -> List[str]:
        latest = self._samples[-1] if self._samples else None
        return [f"{spec.label}: {self._fmt(spec.getter(latest) if latest else None)}"
                for spec in self.series]

    def legend_below_title(self) -> bool:
        """Başlık ile lejant yan yana sığmıyorsa lejant ikinci satıra alınır.

        Karar, değerlerin o anki uzunluğuna değil olası en geniş değere göre verilir; aksi
        hâlde grafik alanı her örnekte bir satır aşağı yukarı oynardı.
        """
        metrics = QFontMetrics(self.font())
        widest = metrics.horizontalAdvance(f" %100,0 {self.unit}")
        legend = sum(metrics.horizontalAdvance(f"{spec.label}:") + widest + 30
                     for spec in self.series)
        title = QFontMetrics(self._title_font()).horizontalAdvance(self.title)
        return 8 + title + 16 + legend + 8 > self.width()

    def _fmt(self, value: Optional[float]) -> str:
        value = finite(value)
        if value is None:
            return "—"
        digits = self.value_digits if abs(value) < 100 else 0
        if self.unit == "%":
            return f"%{tr_num(value, digits)}"
        return f"{tr_num(value, digits)} {self.unit}".strip()

    def _x_of(self, t: float, rect: QRectF) -> float:
        return rect.left() + (t - (self._now - self._span_s)) / self._span_s * rect.width()

    # -- çizim ----------------------------------------------------------------
    def paintEvent(self, event) -> None:  # noqa: N802 (Qt API adı)
        p = QPainter(self)
        try:
            self._paint(p)
        finally:
            # Çizimde bir istisna olsa da boyayıcı kapatılmalı; açık kalan boyayıcı pencere
            # kapanırken uygulamayı segmentation fault ile düşürüyordu
            if p.isActive():
                p.end()

    def _paint(self, p: QPainter) -> None:
        mode = self._mode()
        pal = self.palette()
        # Pencere odakta değilken de okunaklı: GTK temaları Inactive rengini silikleştiriyor
        text = pal.color(QPalette.ColorGroup.Active, QPalette.ColorRole.WindowText)
        muted = with_alpha(text, 150)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), pal.base())
        rect = self._plot_rect()
        y_max = self._y_max()

        # Başlık ve lejant (metin rengi; seri rengi yalnızca işaretçide)
        below = self.legend_below_title()
        p.setFont(self._title_font())
        p.setPen(text)
        title = p.fontMetrics().elidedText(self.title, Qt.TextElideMode.ElideRight,
                                           int(self.width() - 16))
        p.drawText(QRectF(8, 4, self.width() - 16, 22),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        p.setFont(self.font())
        legend_y = 4 + (ROW_HEIGHT if below else 0)
        labels = self._legend_labels()
        share = int((self.width() - 16) / max(len(labels), 1)) - 30
        x = self.width() - 8.0
        for idx in range(len(self.series) - 1, -1, -1):
            label = labels[idx]
            if below:  # çok dar pencerede iki lejant birbirine binmesin
                label = p.fontMetrics().elidedText(label, Qt.TextElideMode.ElideRight, share)
            w = p.fontMetrics().horizontalAdvance(label)
            x -= w
            p.setPen(text)
            p.drawText(QRectF(x, legend_y, w + 2, 22), Qt.AlignmentFlag.AlignVCenter, label)
            x -= 16
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(SERIES_COLORS[mode][idx]))
            p.drawRoundedRect(QRectF(x, legend_y + 7, 10, 10), 2, 2)
            x -= 14

        # Izgara ve eksen etiketleri
        grid_pen, axis_pen = (QPen(with_alpha(text, a), 1) for a in (GRID_ALPHA, AXIS_ALPHA))
        for i, tick_label in enumerate(axis_labels(y_max)):
            frac = i / 4
            y = rect.bottom() - frac * rect.height()
            p.setPen(grid_pen if i else axis_pen)
            p.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            p.setPen(muted)
            p.drawText(QRectF(0, y - 9, rect.left() - 6, 18),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       tick_label)
        minutes = self._span_s / 60.0
        for frac, label in ((0.0, minutes_label(minutes)), (0.5, minutes_label(minutes / 2)),
                            (1.0, "şimdi")):
            xx = rect.left() + frac * rect.width()
            align = (Qt.AlignmentFlag.AlignLeft if frac == 0 else
                     Qt.AlignmentFlag.AlignRight if frac == 1 else Qt.AlignmentFlag.AlignHCenter)
            box = QRectF(xx - (0 if frac == 0 else 80 if frac == 1 else 40), rect.bottom() + 4,
                         80, 18)
            p.drawText(box, align | Qt.AlignmentFlag.AlignTop, label)

        p.save()
        p.setClipRect(rect.adjusted(-1, -1, 1, 1))
        # Uyarı aralıkları: durum rengi + etiket
        span_labels: List[Tuple[float, float, str]] = []
        for span in self._spans:
            x0 = max(self._x_of(span.start, rect), rect.left())
            x1 = min(self._x_of(span.end, rect), rect.right())
            if x1 <= rect.left() or x0 >= rect.right() or x1 <= x0:
                continue
            color = QColor(STATUS.get(span.severity, STATUS["info"]))
            color.setAlpha(45)
            p.fillRect(QRectF(x0, rect.top(), x1 - x0, rect.height()), color)
            span_labels.append((x0, x1, span.label))

        # Eşik çizgisi
        if self.threshold is not None and 0 <= self.threshold[0] <= y_max:
            y = rect.bottom() - self.threshold[0] / y_max * rect.height()
            pen = QPen(muted, 1, Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            # Eşik grafiğin üst kenarına yakınsa etiket çizginin altına yazılır; üstte
            # kırpılıp okunmaz oluyordu (ör. CPU eşiği %97-100)
            label_y = y - 16 if y - 16 >= rect.top() else y + 2
            p.drawText(QRectF(rect.left() + 4, label_y, 200, 14), Qt.AlignmentFlag.AlignLeft,
                       f"{self.threshold[1]} {self._fmt(self.threshold[0])}")

        # Seriler
        if not self._samples:
            p.setPen(muted)
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, "Veri bekleniyor…")
        for idx, spec in enumerate(self.series):
            path = self._build_path(spec.getter, rect, y_max)
            pen = QPen(QColor(SERIES_COLORS[mode][idx]), 2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)

        # Uyarı etiketleri serilerin üstüne, zemin renkli kutuda ve altta çizilir: üstte eşik
        # yazısı ve eşiği aşan çizgiyle çakışıyordu
        for x0, x1, label in span_labels:
            box = QRectF(x0 + 3, rect.bottom() - 20,
                         p.fontMetrics().horizontalAdvance(label) + 8, 17)
            if x1 - x0 >= box.width() + 4:
                p.fillRect(box, with_alpha(pal.base().color(), 210))
                p.setPen(text)
                p.drawText(box, Qt.AlignmentFlag.AlignCenter, label)

        # Fare imleci
        if self._hover_x is not None and self._samples:
            p.setPen(QPen(muted, 1))
            p.drawLine(QPointF(self._hover_x, rect.top()), QPointF(self._hover_x, rect.bottom()))
        p.restore()

    def _build_path(self, getter: Getter, rect: QRectF, y_max: float) -> QPainterPath:
        """Veri boşluklarında çizgiyi keser; piksel başına min/maks tutarak seyreltir."""
        path = QPainterPath()
        pen_down = False
        last_bucket = None
        bucket: List[Tuple[float, float]] = []

        def flush() -> None:
            nonlocal pen_down
            if not bucket:
                return
            pts = bucket if len(bucket) <= 2 else [
                bucket[0], min(bucket, key=lambda q: q[1]), max(bucket, key=lambda q: q[1]),
                bucket[-1]]
            for px, py in pts:
                if pen_down:
                    path.lineTo(px, py)
                else:
                    path.moveTo(px, py)
                    pen_down = True
            bucket.clear()

        for s in self._samples:
            v = finite(getter(s))
            if v is None:
                flush()
                pen_down = False
                last_bucket = None
                continue
            px = self._x_of(s.timestamp, rect)
            py = rect.bottom() - min(max(v, 0.0), y_max) / y_max * rect.height()
            b = int(px)
            if b != last_bucket:
                flush()
                last_bucket = b
            bucket.append((px, py))
        flush()
        return path

    # -- etkileşim -------------------------------------------------------------
    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        rect = self._plot_rect()
        pos = event.position() if hasattr(event, "position") else event.pos()
        if not self._samples or not rect.contains(pos):
            self._hover_x = None
            QToolTip.hideText()
            self.update()
            return
        t = (self._now - self._span_s) + (pos.x() - rect.left()) / rect.width() * self._span_s
        i = bisect.bisect_left(self._times, t)
        candidates = [j for j in (i - 1, i) if 0 <= j < len(self._samples)]
        j = min(candidates, key=lambda k: abs(self._times[k] - t))
        sample = self._samples[j]
        self._hover_x = self._x_of(sample.timestamp, rect)
        lines = [fmt_time(sample.timestamp)]
        lines += [f"{spec.label}: {self._fmt(spec.getter(sample))}" for spec in self.series]
        QToolTip.showText(event.globalPosition().toPoint() if hasattr(event, "globalPosition")
                          else event.globalPos(), "\n".join(lines), self)
        self.update()

    def leaveEvent(self, event) -> None:  # noqa: N802
        self._hover_x = None
        self.update()
        super().leaveEvent(event)
