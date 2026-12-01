"""Uyarı listesi, ayrıntı paneli ve kural durumu tablosu."""
from __future__ import annotations

from typing import Dict, Optional, Sequence

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (QHBoxLayout, QHeaderView, QLabel, QListWidget, QListWidgetItem,
                               QPushButton, QSplitter, QTableWidget, QTableWidgetItem, QTextBrowser,
                               QVBoxLayout, QWidget)

from ..analysis.explain import alert_to_html, alert_to_text
from ..core.formatting import fmt_time
from ..core.models import SEVERITY_ORDER, Alert, RuleStatus
from .charts import STATUS

SEVERITY_ICON = {"critical": "⛔", "warning": "⚠", "info": "ℹ"}
EMPTY_HTML = ("<h3>Uyarı seçilmedi</h3><p>Kurallar her örnekten sonra son pencereler "
              "üzerinde yeniden değerlendirilir. Koşullar sağlandığında uyarı burada "
              "tetikleyici metrikler, zaman aralığı ve belirsizlik açıklamasıyla listelenir.</p>"
              "<p>Aşağıdaki <b>Kural durumu</b> tablosu, her kuralın neden "
              "tetiklenmediğini de gösterir.</p>")


class AlertsPanel(QWidget):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.summary = QLabel("Aktif uyarı yok.")
        self.summary.setWordWrap(True)
        self.list = QListWidget()
        self.list.setMinimumWidth(310)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # İki satırlık öğeler: bunlar olmadan Qt 6.8 (Pardus) ikinci satırı "…" ile kırpıyor
        self.list.setWordWrap(True)
        self.list.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.list.setAccessibleName("Uyarı listesi")
        self.detail = QTextBrowser()
        self.detail.setOpenExternalLinks(False)
        self.detail.setHtml(EMPTY_HTML)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.list)
        splitter.addWidget(self.detail)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)

        self.status_table = QTableWidget(0, 3)
        self.status_table.setHorizontalHeaderLabels(["Kural", "Durum", "Son değerlendirme"])
        self.status_table.verticalHeader().setVisible(False)
        self.status_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.status_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        header = self.status_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.status_table.setMaximumHeight(130)
        self.status_table.setWordWrap(True)

        self.copy_button = QPushButton("Açıklamayı kopyala")
        self.copy_button.setToolTip("Seçili uyarının kanıt ve belirsizlik metnini panoya kopyalar")
        self.copy_button.setEnabled(False)
        self.copy_button.clicked.connect(self.copy_selected)
        top = QHBoxLayout()
        top.addWidget(self.summary, 1)
        top.addWidget(self.copy_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(splitter, 1)
        layout.addWidget(QLabel("<b>Kural durumu</b>"))
        layout.addWidget(self.status_table)

        self._alerts: Dict[str, Alert] = {}
        self._signature: tuple = ()
        self._shown_id: Optional[str] = None  # ayrıntı panelindeki uyarı
        self._user_choice: Optional[str] = None  # kullanıcının kendisinin seçtiği uyarı
        self._programmatic = False
        self.list.currentItemChanged.connect(self._on_current_changed)

    def selected_alert_id(self) -> Optional[str]:
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item is not None else None

    def _on_current_changed(self, current: Optional[QListWidgetItem], previous=None) -> None:
        if not self._programmatic and current is not None:
            self._user_choice = current.data(Qt.ItemDataRole.UserRole)
        self._show_current(current, previous)

    def set_alerts(self, alerts: Sequence[Alert]) -> None:
        signature = tuple((a.alert_id, a.last_seen, a.resolved_at) for a in alerts)
        if signature == self._signature:
            return
        self._signature = signature
        selected = self._user_choice
        self._alerts = {a.alert_id: a for a in alerts}
        ordered = sorted(alerts, key=lambda a: (not a.active,
                                                -SEVERITY_ORDER.get(a.severity, 0),
                                                -a.last_seen))
        list_scroll = self.list.verticalScrollBar().value()
        self.list.blockSignals(True)
        self.list.clear()
        for a in ordered:
            state = "AKTİF" if a.active else f"çözüldü {fmt_time(a.resolved_at)}"
            item = QListWidgetItem(
                f"{SEVERITY_ICON.get(a.severity, '•')} {a.title}\n"
                f"   {a.severity_label} · {fmt_time(a.first_seen)}–{fmt_time(a.last_seen)}"
                f" · {state}")
            item.setData(Qt.ItemDataRole.UserRole, a.alert_id)
            item.setToolTip(a.summary)
            metrics = self.list.fontMetrics()
            lines = item.text().split("\n")
            item.setSizeHint(QSize(max(metrics.horizontalAdvance(line) for line in lines) + 12,
                                   metrics.lineSpacing() * len(lines) + 8))
            if a.active:
                color = QColor(STATUS.get(a.severity, STATUS["info"]))
                color.setAlpha(60)
                item.setBackground(color)
            self.list.addItem(item)
        self.list.blockSignals(False)
        active = [a for a in alerts if a.active]
        if active:
            self.summary.setText(f"<b>{len(active)} aktif uyarı</b> · toplam {len(alerts)} kayıt. "
                                 "Ayrıntı için listeden seçin.")
        else:
            self.summary.setText(f"Aktif uyarı yok · toplam {len(alerts)} kayıt.")
        target = selected if selected in self._alerts else (
            ordered[0].alert_id if ordered else None)
        self._select(target)
        self.list.verticalScrollBar().setValue(list_scroll)

    def _select(self, alert_id: Optional[str]) -> None:
        for row in range(self.list.count()):
            item = self.list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == alert_id:
                self._programmatic = True
                try:
                    self.list.setCurrentItem(item)
                finally:
                    self._programmatic = False
                self._show_current(item, None)
                return
        self._show_empty()

    def _show_current(self, current: Optional[QListWidgetItem], _previous=None) -> None:
        if current is None:
            self._show_empty()
            return
        alert = self._alerts.get(current.data(Qt.ItemDataRole.UserRole))
        if alert is None:
            return
        same = alert.alert_id == self._shown_id
        if same and self.detail.textCursor().hasSelection():
            return  # kullanıcı metin seçiyor: her örnekte yenilemek seçimi silerdi
        scroll = self.detail.verticalScrollBar().value() if same else 0
        self._shown_id = alert.alert_id
        self.copy_button.setEnabled(True)
        self.detail.setHtml(alert_to_html(alert, dark=self._is_dark()))
        self.detail.verticalScrollBar().setValue(scroll)

    def _show_empty(self) -> None:
        self._shown_id = None
        self.copy_button.setEnabled(False)
        self.detail.setHtml(EMPTY_HTML)

    def _is_dark(self) -> bool:
        return self.palette().base().color().lightness() < 128

    def copy_selected(self) -> bool:
        alert = self._alerts.get(self._shown_id or "")
        if alert is None:
            return False
        QGuiApplication.clipboard().setText(alert_to_text(alert))
        return True

    def changeEvent(self, event: QEvent) -> None:  # noqa: N802
        super().changeEvent(event)
        # Uygulama açıkken koyu/açık temaya geçildiğinde işaret renkleri yenilenir
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "_shown_id"):
            self._show_current(self.list.currentItem())

    def set_statuses(self, statuses: Sequence[RuleStatus]) -> None:
        self.status_table.setRowCount(len(statuses))
        for row, st in enumerate(statuses):
            state = "Tetiklendi" if st.triggered else "Sakin"
            for col, text in enumerate((st.title, state, st.reason)):
                item = QTableWidgetItem(text)
                item.setToolTip(st.reason)
                self.status_table.setItem(row, col, item)
        self.status_table.resizeRowsToContents()
