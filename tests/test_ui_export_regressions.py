"""Arayüz ve dışa aktarma kod incelemesinde bulunan hataların regresyon testleri.

Hata düzeltmelerinin yanında ui/app.py, duraklat/sürdür ve ayar değişikliği gibi daha önce
hiç sınanmayan akışları da kapsar.
"""
import json
import math
import os
import time
from dataclasses import replace

import pytest

from pardusinsight.analysis.explain import MARK_COLORS, alert_to_html
from pardusinsight.config import AppSettings
from pardusinsight.core.formatting import fold_tr
from pardusinsight.core.models import ProcessInfo, SystemSample
from pardusinsight.core.service import build_synthetic_service
from pardusinsight.export import (ReportError, load_json_report, read_alerts_csv,
                                  read_samples_csv, write_alerts_csv, write_samples_csv)
from pardusinsight.export.csv_export import original_text, safe_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIO = os.path.join(ROOT, "scenarios", "cpu.json")


@pytest.fixture(scope="module")
def scenario():
    with open(SCENARIO, "r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def cpu_alert():
    service = build_synthetic_service("cpu", AppSettings(), start_time=1.767e9)
    for _ in range(150):
        result = service.tick()
    return result.alert_log[0]


# --------------------------------------------------------------------- bozuk rapor dosyaları
def _with_sample(scenario, **changes):
    return dict(scenario, samples=[dict(s, **changes) for s in scenario["samples"][:30]])


BROKEN = {
    "utf8_degil": lambda s: b'{"schema": "pardusinsight.report", "x": "\xfe\xff"}',
    "cok_derin": lambda s: b"[" * 200_000,
    "ornekler_metin": lambda s: dict(s, samples="abc"),
    "ornekler_null": lambda s: dict(s, samples=None),
    "ornek_sayi": lambda s: dict(s, samples=[1, 2]),
    "uyari_sayi": lambda s: dict(s, alerts=[3]),
    "zaman_nan": lambda s: _with_sample(s, timestamp=math.nan),
    "zaman_cok_buyuk": lambda s: _with_sample(s, timestamp=1e30),
    "zaman_negatif": lambda s: _with_sample(s, timestamp=-5.0),
    "cpu_sonsuz": lambda s: _with_sample(s, cpu_percent=math.inf),
    # NaN, |x| > üst sınır denetimini geçer (karşılaştırma False döner); ayrıca reddedilmeli
    "cpu_nan": lambda s: _with_sample(s, cpu_percent=math.nan),
    "tam_sayi_sonsuz": lambda s: _with_sample(s, mem_total_bytes=math.inf),
    "surec_nan": lambda s: _with_sample(s, top_cpu=[{"pid": 1, "cpu_percent": math.nan}]),
    "uyari_zamani_nan": lambda s: dict(s, alerts=[dict(s["alerts"][0], last_seen=math.nan)]),
}


@pytest.mark.parametrize("kind", sorted(BROKEN))
def test_broken_report_is_rejected_with_report_error(kind, scenario, tmp_path):
    if kind == "uyari_zamani_nan" and not scenario["alerts"]:
        scenario = dict(scenario, alerts=[{
            "alert_id": "a", "rule_id": "r", "title": "t", "severity": "info",
            "window_start": 1.0, "window_end": 2.0, "first_seen": 1.0, "last_seen": 2.0}])
    content = BROKEN[kind](scenario)
    path = tmp_path / "bozuk.json"
    path.write_bytes(content if isinstance(content, bytes) else json.dumps(content).encode())
    with pytest.raises(ReportError) as caught:
        load_json_report(str(path))
    if kind == "utf8_degil":  # kullanıcı codec ayrıntısı değil, anlaşılır neden görmeli
        assert "UTF-8 metin değil" in str(caught.value)


def test_non_dict_settings_do_not_prevent_loading(scenario, tmp_path):
    path = tmp_path / "ayar.json"
    path.write_text(json.dumps(dict(scenario, settings=[1])), encoding="utf-8")
    data = load_json_report(str(path))
    assert data.settings == {} and len(data.samples) == len(scenario["samples"])


def test_all_recorded_scenarios_still_load():
    folder = os.path.join(ROOT, "scenarios")
    for name in sorted(os.listdir(folder)):
        assert load_json_report(os.path.join(folder, name)).samples, name


# --------------------------------------------------------------------- CSV formül enjeksiyonu
@pytest.mark.parametrize("text", ["=1+1", "+1", "-1", "@SUM(A1)", "\t=1", "\r=1"])
def test_formula_like_text_is_neutralised_and_round_trips(text):
    assert safe_text(text) == "'" + text
    assert original_text(safe_text(text)) == text


@pytest.mark.parametrize("text", ["", "firefox", "'tırnaklı'", "'=zaten", "''=iki", "a=b", "✓ x"])
def test_other_text_round_trips(text):
    assert original_text(safe_text(text)) == text
    assert not safe_text(text).startswith(("=", "+", "-", "@"))


def test_process_name_cannot_inject_formula_into_alert_csv(cpu_alert, tmp_path):
    evil = '=HYPERLINK("http://ornek";"tikla") (PID 7): ortalama %90 CPU'
    path = str(tmp_path / "u.csv")
    write_alerts_csv(path, [replace(cpu_alert, context=(evil,))])
    import csv

    with open(path, "r", encoding="utf-8", newline="") as handle:
        raw = next(csv.DictReader(handle))
    assert raw["context"].startswith("'=")
    assert read_alerts_csv(path)[0]["context"] == evil


def test_sample_csv_text_columns_are_neutralised(tmp_path):
    path = str(tmp_path / "o.csv")
    sample = SystemSample(timestamp=1.767e9, cpu_percent=-0.0, errors=("=hata", "diğer"))
    write_samples_csv(path, [sample], data_source="=1+1")
    with open(path, "r", encoding="utf-8") as handle:
        assert handle.read().splitlines()[1].endswith("'=hata | diğer,'=1+1")
    assert read_samples_csv(path) == [sample]


# --------------------------------------------------------------------- Türkçe arama, renkler
def test_turkish_case_folding():
    assert fold_tr("İzleyici") == fold_tr("izleyici") == fold_tr("IZLEYICI") == "izleyici"
    assert fold_tr("ŞĞÜÖÇ") == "şğüöç"


def _luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


@pytest.mark.parametrize("mode, background", [("light", "#ffffff"), ("dark", "#2d2d2d")])
def test_evidence_marks_are_readable_in_both_themes(mode, background):
    for color in MARK_COLORS[mode].values():
        high, low = sorted((_luminance(color), _luminance(background)), reverse=True)
        assert (high + 0.05) / (low + 0.05) >= 4.5, (mode, color)


def test_alert_html_uses_theme_colors(cpu_alert):
    assert MARK_COLORS["light"]["ok"] in alert_to_html(cpu_alert)
    dark = alert_to_html(cpu_alert, dark=True)
    assert MARK_COLORS["dark"]["ok"] in dark and MARK_COLORS["light"]["ok"] not in dark


# --------------------------------------------------------------------- arayüz
pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QFont, QFontMetrics, QMouseEvent, QPalette  # noqa: E402
from PySide6.QtWidgets import (QApplication, QDialogButtonBox, QFileDialog,  # noqa: E402
                               QMessageBox, QScrollArea, QWidget)

from pardusinsight.ui import app as app_module  # noqa: E402
from pardusinsight.ui import main_window as mw  # noqa: E402
from pardusinsight.ui.charts import (SeriesSpec, TimeSeriesChart, axis_labels,  # noqa: E402
                                     minutes_label)
from pardusinsight.ui.main_window import MainWindow, SummaryTile  # noqa: E402
from pardusinsight.ui.process_model import ProcessTableModel  # noqa: E402
from pardusinsight.ui.settings_dialog import SettingsDialog  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def make_window(qapp):
    windows = []

    def make(scenario="demo", ticks=5):
        win = MainWindow(build_synthetic_service(scenario, AppSettings(), start_time=1.767e9),
                         "test", start_worker=False)
        for _ in range(ticks):
            win.apply_tick(win.service.tick())
        windows.append(win)
        return win

    yield make
    for win in windows:
        win.worker.stop()
        win.close()


@pytest.mark.gui
def test_recording_view_does_not_show_live_processes(make_window):
    win = make_window()
    assert win.open_recording(SCENARIO)
    win.tabs.setCurrentIndex(1)
    assert win.process_model.rowCount() == 0
    assert "Kayıt analizinde süreç listesi yoktur" in win.process_info.text()


@pytest.fixture
def process_window(make_window, qapp):
    win = make_window("normal", ticks=1)
    win.resize(1000, 500)
    win.show()
    win.tabs.setCurrentIndex(1)
    result = win.service.tick()

    def feed(processes):
        snap = replace(result.processes, processes=tuple(processes))
        win.apply_tick(replace(result, processes=snap))
        qapp.processEvents()

    win.feed = feed
    win.many = [ProcessInfo(pid=i, name=f"p{i}", cpu_percent=float(500 - i))
                for i in range(1, 400)]
    feed(win.many)
    return win


def _selected_pid(win):
    proc = win.process_model.process_at(win.process_view.currentIndex().row())
    return None if proc is None else proc.pid


@pytest.mark.gui
def test_refresh_keeps_scroll_position_and_selection(process_window, qapp):
    win = process_window
    win.process_view.selectRow(2)
    bar = win.process_view.verticalScrollBar()
    bar.setValue(300)
    win.feed(win.many)
    assert bar.value() == 300
    assert _selected_pid(win) == 3


@pytest.mark.gui
def test_selection_survives_sorting_and_filtering(process_window):
    win = process_window
    win.process_view.selectRow(2)
    win.process_model.sort(0, Qt.SortOrder.DescendingOrder)
    assert _selected_pid(win) == 3
    win.process_filter.setText("p399")
    win.process_filter.setText("")
    assert _selected_pid(win) == 3


@pytest.mark.gui
def test_selection_does_not_jump_to_a_process_reusing_the_pid(process_window):
    win = process_window
    win.process_view.selectRow(2)
    win.feed([replace(p, name="baska") if p.pid == 3 else p for p in win.many])
    assert _selected_pid(win) is None


@pytest.mark.gui
def test_process_filter_is_turkish_aware(qapp):
    model = ProcessTableModel()
    model.set_processes([ProcessInfo(pid=1, name="İzleyici"), ProcessInfo(pid=2, name="IRQ")])
    for text, expected in (("izle", 1), ("İZLE", 1), ("ırq", 1), ("irq", 1), ("yok", 0)):
        model.set_filter(text)
        assert model.rowCount() == expected, text


@pytest.mark.gui
@pytest.mark.parametrize("sampling", [True, False])
def test_failed_recording_restores_previous_sampling_state(make_window, sampling):
    win = make_window("normal")
    win.worker.start()
    if not sampling:
        win.worker.stop()  # kullanıcı duraklatmıştı: kendiliğinden başlamamalı

    def fail(*_args):
        raise RuntimeError("bozuk")

    win.service.load_recording = fail
    win.request_recording.emit([], "a", "b")
    assert win.worker._timer.isActive() is sampling
    assert win.replay_label is None
    assert "Kayıt analiz edilemedi" in win.log_view.toPlainText()


@pytest.fixture
def dialogs(monkeypatch):
    """Dosya kutusu ve soru kutusunu taklit eder; sorulan soruları kaydeder."""
    state = {"path": "", "answer": QMessageBox.StandardButton.No, "asked": [], "warned": []}

    def ask(*args):
        state["asked"].append(args[2])
        return state["answer"]

    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a: (state["path"], ""))
    monkeypatch.setattr(QMessageBox, "question", ask)
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: state["warned"].append(a[2]))
    return state


@pytest.mark.gui
def test_csv_export_asks_before_overwriting_alert_file(make_window, dialogs, tmp_path):
    win = make_window()
    old = tmp_path / "r_uyarilar.csv"
    old.write_text("ÖNEMLİ", encoding="utf-8")
    dialogs["path"] = str(tmp_path / "r.csv")
    assert not win.export_csv()
    assert old.read_text(encoding="utf-8") == "ÖNEMLİ"
    assert not (tmp_path / "r.csv").exists() and str(old) in dialogs["asked"][0]
    dialogs["answer"] = QMessageBox.StandardButton.Yes
    assert win.export_csv()
    assert old.read_text(encoding="utf-8").startswith("alert_id")


@pytest.mark.gui
@pytest.mark.parametrize("suffix, export", [(".csv", "export_csv"), (".json", "export_json")])
def test_missing_extension_is_added_and_checked(make_window, dialogs, tmp_path, suffix, export):
    win = make_window()
    dialogs["path"] = str(tmp_path / "rapor.v2")
    assert getattr(win, export)()
    assert (tmp_path / f"rapor.v2{suffix}").exists() and not dialogs["asked"]
    assert not (tmp_path / "rapor.v2").exists()
    assert not getattr(win, export)()  # ikinci kez: uzantılı dosya artık var, sorulmalı
    assert len(dialogs["asked"]) == 1


@pytest.mark.gui
def test_cancelled_export_writes_nothing(make_window, dialogs, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    win = make_window()
    assert not win.export_csv() and not win.export_json()
    assert not list(tmp_path.iterdir())


@pytest.mark.gui
def test_failed_alert_file_tells_samples_were_saved(make_window, dialogs, tmp_path):
    win = make_window()
    (tmp_path / "r_uyarilar.csv").mkdir()  # hedef bir klasör: yazılamaz
    assert not win.export_csv(str(tmp_path / "r.csv"))
    assert "Örnekler kaydedildi" in dialogs["warned"][0]
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".tmp")]


@pytest.mark.gui
def test_export_to_missing_folder_warns(make_window, dialogs, tmp_path):
    win = make_window()
    assert not win.export_json(str(tmp_path / "yok" / "r.json"))
    assert not win.export_csv(str(tmp_path / "yok" / "r.csv"))
    assert len(dialogs["warned"]) == 2 and "Örnekler kaydedildi" not in dialogs["warned"][1]


@pytest.mark.gui
def test_broken_recording_shows_warning_and_keeps_live_mode(make_window, dialogs, tmp_path):
    win = make_window()
    path = tmp_path / "b.json"
    path.write_bytes(b"\xff\xfe\x00")
    assert not win.open_recording(str(path))
    assert dialogs["warned"] and win.replay_label is None


@pytest.mark.gui
def test_settings_dialog_does_not_round_untouched_values(qapp):
    start = AppSettings()
    start = replace(start, analysis=replace(start.analysis, mem_available_warn_pct=7.25,
                                            cpu_min_fraction=0.875)).with_interval(0.333)
    dialog = SettingsDialog(start.validate())
    assert dialog.build_settings() == start
    dialog._spins["cpu_high_pct"].setValue(91)
    changed = dialog.build_settings()
    assert changed.analysis.cpu_high_pct == 91
    assert changed.analysis.mem_available_warn_pct == 7.25
    dialog._defaults()
    assert dialog.build_settings().analysis == AppSettings().analysis
    # 10,04 kutuda "10,0" görünür; varsayılana dönünce eski gerçek değer geri gelmemeli
    close = replace(AppSettings(), analysis=replace(AppSettings().analysis,
                                                    mem_available_warn_pct=10.04))
    dialog = SettingsDialog(close)
    dialog._defaults()
    assert dialog.build_settings().analysis.mem_available_warn_pct == 10.0


@pytest.mark.gui
def test_settings_dialog_buttons_turkish_and_fields_scroll(qapp):
    dialog = SettingsDialog(AppSettings())
    box = dialog.findChild(QDialogButtonBox)
    assert sorted(b.text() for b in box.buttons()) == sorted(["Tamam", "İptal", "Varsayılanlar"])
    assert dialog.findChild(QScrollArea) is not None
    assert dialog.minimumSizeHint().height() < 400  # küçük ekranda düğmeler görünür kalır
    available = dialog.screen().availableGeometry().height()
    assert dialog.height() <= available


@pytest.mark.gui
def test_settings_dialog_rejects_invalid_and_accepts_valid(qapp, dialogs):
    dialog = SettingsDialog(AppSettings())
    dialog._spins["mem_available_crit_pct"].setValue(40)
    dialog._accept()
    assert dialog.result_settings is None and dialogs["warned"]
    dialog._spins["mem_available_crit_pct"].setValue(4)
    dialog._accept()
    assert dialog.result_settings.analysis.mem_available_crit_pct == 4


@pytest.mark.gui
def test_summary_tile_scales_pixel_sized_fonts(qapp):
    before = qapp.font()
    font = QFont(before)
    font.setPixelSize(13)
    qapp.setFont(font)
    try:
        assert SummaryTile("CPU").value.font().pixelSize() == round(13 * 1.7)
    finally:
        qapp.setFont(before)
    assert SummaryTile("CPU").value.font().pointSizeF() == pytest.approx(
        before.pointSizeF() * 1.7, abs=0.1)


def _paging_chart():
    samples = [SystemSample(timestamp=1.767e9 + 2 * i, swap_in_pages_per_s=10.0,
                            swap_out_pages_per_s=5.0, major_faults_per_s=3.0) for i in range(60)]
    chart = TimeSeriesChart("Swap etkinliği ve major page-fault", "/sn", [
        SeriesSpec("Swap giriş+çıkış (sayfa)", lambda s: s.swap_activity_pages_per_s),
        SeriesSpec("Major fault", lambda s: s.major_faults_per_s)], value_digits=0)
    chart.set_data(samples, 120.0)
    return chart


@pytest.mark.gui
@pytest.mark.parametrize("width", [320, 400, 490, 570, 700, 1200])
def test_chart_title_and_legend_never_overlap(qapp, width):
    chart = _paging_chart()
    chart.resize(width, 220)
    if not chart.legend_below_title():
        fm = QFontMetrics(chart.font())
        legend = sum(fm.horizontalAdvance(t) + 30 for t in chart._legend_labels())
        title = QFontMetrics(chart._title_font()).horizontalAdvance(chart.title)
        assert 8 + title + legend + 8 <= width
    assert not chart.grab().isNull()


@pytest.mark.gui
def test_chart_legend_moves_only_when_needed(qapp):
    chart = _paging_chart()
    chart.resize(1600, 220)
    wide_top = chart._plot_rect().top()
    assert not chart.legend_below_title()
    chart.resize(420, 220)
    assert chart.legend_below_title() and chart._plot_rect().top() > wide_top


@pytest.mark.parametrize("minutes, text", [(30, "-30 dk"), (2.5, "-2,5 dk"), (1, "-1 dk"),
                                           (0.5, "-0,5 dk"), (7.5, "-7,5 dk"), (15, "-15 dk")])
def test_time_axis_labels_are_not_rounded_away(minutes, text):
    assert minutes_label(minutes) == text


@pytest.mark.parametrize("y_max, labels", [
    (0.4, ["0,0", "0,1", "0,2", "0,3", "0,4"]), (100, ["0", "25", "50", "75", "100"]),
    (4, ["0", "1", "2", "3", "4"]), (1.0, ["0,00", "0,25", "0,50", "0,75", "1,00"])])
def test_value_axis_labels_use_one_precision(y_max, labels):
    assert axis_labels(y_max) == labels


@pytest.mark.parametrize("w, h, expected", [(1280, 768, (1180, 708)), (1024, 734, (1004, 674)),
                                            (1920, 1046, (1180, 780))])
def test_window_fits_small_screens(w, h, expected):
    assert mw.initial_size(w, h) == expected


@pytest.mark.gui
@pytest.mark.parametrize("base, text", [("#ffffff", "#000000"), ("#333333", "#ffffff")])
def test_grid_lines_are_visible_in_both_themes(qapp, base, text):
    chart = _paging_chart()
    chart.resize(700, 220)
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, base)
    palette.setColor(QPalette.ColorRole.Base, base)
    palette.setColor(QPalette.ColorRole.WindowText, text)
    chart.setPalette(palette)
    rect = chart._plot_rect()
    image = chart.grab().toImage()
    y = round(rect.bottom() - rect.height() / 4)
    background = image.pixelColor(int(rect.left()) + 20, y + 12).lightness()
    grid = max((image.pixelColor(int(rect.left()) + 20, y + d).lightness() for d in (-1, 0, 1)),
               key=lambda value: abs(value - background))
    assert abs(grid - background) >= 12


@pytest.mark.gui
def test_chart_text_stays_readable_in_unfocused_window(qapp):
    chart = _paging_chart()
    chart.resize(700, 220)
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Base, "#ffffff")
    palette.setColor(QPalette.ColorRole.WindowText, "#000000")
    palette.setColor(QPalette.ColorGroup.Inactive, QPalette.ColorRole.WindowText, "#ffffff")
    chart.setPalette(palette)
    other = QWidget()
    chart.show()
    other.show()
    other.activateWindow()
    qapp.processEvents()
    assert chart.palette().currentColorGroup() == QPalette.ColorGroup.Inactive
    image = chart.grab().toImage()
    other.close()
    chart.close()
    darkest = min(image.pixelColor(x, y).lightness() for x in range(8, 200) for y in range(4, 26))
    assert darkest < 100


@pytest.mark.gui
def test_chart_survives_non_finite_values(qapp):
    samples = [SystemSample(timestamp=1.767e9 + i, cpu_percent=v)
               for i, v in enumerate([10.0, 12.0, math.inf, math.nan, -math.inf,
                                        18.0, 20.0])]
    chart = TimeSeriesChart("CPU", "%", [SeriesSpec("T", lambda s: s.cpu_percent)])
    chart.resize(400, 200)
    chart.set_data(samples, 60.0)
    assert math.isfinite(chart._y_max()) and not chart.grab().isNull()
    # Eksen sonlu değerlere göre ölçeklenir; sonsuz değer ekseni 1e300'e taşıyıp gerçek
    # değerleri sıfırda düz bir çizgiye çevirmemeli
    assert 20.0 <= chart._y_max() <= 40.0
    path = chart._build_path(chart.series[0].getter, chart._plot_rect(), 100.0)
    points = [path.elementAt(i) for i in range(path.elementCount())]
    assert len(points) == 4  # sonlu olmayan üç değer çizilmez, çizgi orada kesilir
    assert [p.isMoveTo() for p in points] == [True, False, True, False]
    assert all(math.isfinite(p.x) and math.isfinite(p.y) for p in points)


@pytest.mark.gui
def test_chart_hover_shows_and_clears_cursor(qapp):
    chart = _paging_chart()
    chart.resize(700, 220)

    def move(x, y):
        point = QPointF(x, y)
        chart.mouseMoveEvent(QMouseEvent(
            QMouseEvent.Type.MouseMove, point, QPointF(chart.mapToGlobal(QPoint(int(x), int(y)))),
            Qt.MouseButton.NoButton, Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier))

    center = chart._plot_rect().center()
    move(center.x(), center.y())
    assert chart._hover_x is not None and not chart.grab().isNull()
    move(1, 1)
    assert chart._hover_x is None
    assert "Major fault: 3 /sn" in chart.accessibleDescription()


@pytest.mark.gui
def test_alert_detail_keeps_text_selection_and_can_be_copied(make_window, qapp):
    win = make_window(ticks=0)
    panel = win.alerts_panel
    assert not panel.copy_button.isEnabled() and not panel.copy_selected()
    while not (panel.list.count() and win.last_result.update.active):
        win.apply_tick(win.service.tick())
    panel.detail.selectAll()
    win.apply_tick(win.service.tick())
    assert panel.detail.textCursor().hasSelection()
    panel.copy_button.click()
    text = qapp.clipboard().text()
    assert "Belirsizlik:" in text and "kesin arıza tanısı değildir" in text


@pytest.mark.gui
def test_alert_detail_follows_theme_change(make_window):
    win = make_window(ticks=150)
    panel = win.alerts_panel
    assert not panel._is_dark()
    palette = QPalette(panel.palette())
    for role in (QPalette.ColorRole.Base, QPalette.ColorRole.Window):
        palette.setColor(role, "#2d2d2d")
    panel.setPalette(palette)
    assert panel._is_dark()
    assert MARK_COLORS["dark"]["ok"] in panel.detail.toHtml()


@pytest.mark.gui
def test_alert_items_have_room_for_both_lines(make_window):
    panel = make_window(ticks=150).alerts_panel
    for row in range(panel.list.count()):
        item = panel.list.item(row)
        assert item.text().count("\n") == 1
        assert item.sizeHint().height() >= 2 * panel.list.fontMetrics().lineSpacing()
    assert panel.list.textElideMode() == Qt.TextElideMode.ElideNone


@pytest.mark.gui
@pytest.mark.parametrize("background, text", [("#ffffff", "#000000"), ("#333333", "#ffffff")])
def test_filter_placeholder_follows_theme(make_window, background, text):
    win = make_window("normal", ticks=1)
    palette = QPalette(win.palette())
    palette.setColor(QPalette.ColorRole.Base, background)
    palette.setColor(QPalette.ColorRole.Text, text)
    palette.setColor(QPalette.ColorRole.PlaceholderText, background)
    win.setPalette(palette)
    used = win.process_filter.palette().color(QPalette.ColorRole.PlaceholderText)
    assert used.name() == text and used.alpha() == 150


@pytest.mark.gui
def test_pause_resume_and_return_to_live(make_window):
    win = make_window("normal")
    win.worker.start()
    win.toggle_pause()
    assert win.paused and not win.worker._timer.isActive()
    assert win.pause_action.text() == "Sürdür"
    win.toggle_pause()
    assert not win.paused and win.worker._timer.isActive()
    win.open_recording(SCENARIO)
    win.toggle_pause()  # kayıt modunda etkisiz
    assert not win.paused
    win.resume_live()
    assert win.replay_label is None and win.worker._timer.isActive()
    assert not win.service.replay_mode


@pytest.mark.gui
def test_settings_change_updates_thresholds_and_methodology(make_window, monkeypatch):
    win = make_window("normal")
    new = replace(AppSettings(), analysis=replace(AppSettings().analysis, cpu_high_pct=91.0))

    class Dialog:
        result_settings = new

        def __init__(self, *_args):
            pass

        def exec(self):
            return 1

    monkeypatch.setattr(mw, "SettingsDialog", Dialog)
    win.show_settings()
    assert win.service.settings.analysis.cpu_high_pct == 91.0
    assert win.charts["cpu"].threshold[0] == 91.0
    assert "%91" in win.methodology_view.toPlainText()


# --------------------------------------------------------------------- başlatıcı (ui/app.py)
@pytest.fixture
def run_gui(qapp, monkeypatch):
    """run_gui()'yi gerçek pencereyle, olay döngüsünü kısa tutarak çalıştırır."""
    from PySide6.QtCore import QLocale

    seen = {}
    before = QLocale()

    def fake_exec(*_args):
        deadline = time.monotonic() + 0.6
        while time.monotonic() < deadline:
            qapp.processEvents()
            time.sleep(0.01)
        win = next(w for w in qapp.topLevelWidgets()
                   if isinstance(w, MainWindow) and w.isVisible())
        seen.update(title=win.windowTitle(), win=win, banner=win.data_banner.text(),
                    samples=len(win.service.history), replay=win.replay_label)
        return 0

    monkeypatch.setattr(QApplication, "exec", fake_exec)
    yield lambda **kw: (app_module.run_gui(AppSettings(), **kw), seen)[1]
    QLocale.setDefault(before)
    if seen:
        seen["win"].close()


@pytest.mark.gui
def test_run_gui_synthetic(run_gui):
    seen = run_gui(synthetic="demo", speed=10.0)
    assert "Sentetik veri: demo (×10 hız)" in seen["title"]
    assert "SENTETİK" in seen["banner"] and seen["samples"] >= 2
    assert not seen["win"].sampler_thread.isRunning()


@pytest.mark.gui
def test_run_gui_replay_opens_recording(run_gui):
    seen = run_gui(replay=SCENARIO)
    assert seen["replay"] == "cpu.json" and seen["samples"] > 100


@pytest.mark.gui
def test_run_gui_on_unsupported_platform_explains(run_gui, monkeypatch):
    shown = []
    monkeypatch.setattr(app_module.sys, "platform", "win32")
    monkeypatch.setattr(QMessageBox, "information", lambda *a: shown.append(a[2]))
    seen = run_gui()
    assert "bu platformda yok" in shown[0] and seen["samples"] == 0


@pytest.mark.gui
def test_turkish_number_format_in_spin_boxes(run_gui, qapp):
    run_gui(synthetic="normal")
    dialog = SettingsDialog(AppSettings())
    assert "85,0" in dialog._spins["cpu_high_pct"].text()
