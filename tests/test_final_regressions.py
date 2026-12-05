"""Son sürüm kod incelemesinde (final-integration) bulunan hataların regresyon testleri.

Her test, düzeltmeden önceki kodda başarısız olan bir davranışı sınar.
"""
import json
import os
from dataclasses import replace

import pytest

from pardusinsight import cli
from pardusinsight.collectors.processes import clean_text
from pardusinsight.config import AppSettings
from pardusinsight.core.formatting import tr_sort_key
from pardusinsight.core.models import ProcessBrief, ProcessInfo
from pardusinsight.core.service import build_synthetic_service
from pardusinsight.export import (ReportError, build_report, load_json_report,
                                  write_json_report, write_samples_csv)
from pardusinsight.export import json_export

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIO = os.path.join(ROOT, "scenarios", "cpu.json")


def _samples(n=5):
    service = build_synthetic_service("normal", AppSettings(), start_time=1.767e9)
    return [service.tick().sample for _ in range(n)]


# --------------------------------------------------------------------- kodlanamayan adlar
def test_undecodable_process_names_are_made_printable():
    # psutil, cp1254 ile adlandırılmış bir betiğin adını tek başına vekil karakterlerle verir
    assert clean_text("\udcff\udcfeevil") == "��evil"
    assert clean_text("\ud800x") == "?x"  # kaçış aralığı dışındaki vekil
    assert clean_text("çalışma-İşçi") == "çalışma-İşçi"


def test_export_survives_unencodable_text_from_a_recording(tmp_path):
    """Kayıttan gelen '\\udcff' gibi bir karakter dışa aktarmayı yarıda bırakıyordu."""
    samples = _samples()
    samples[-1] = replace(samples[-1], top_cpu=(ProcessBrief(pid=7, name="x\udcffy",
                                                             cpu_percent=50.0),))
    path = tmp_path / "r.json"
    write_json_report(str(path), build_report(samples, [], source="linux"))
    assert load_json_report(str(path)).samples[-1].top_cpu[0].name == "x?y"
    csv_path = tmp_path / "r.csv"
    assert write_samples_csv(str(csv_path), samples, data_source="kaynak\udcff") == 5
    assert "kaynak?" in csv_path.read_text(encoding="utf-8")


def test_cli_reports_unexpected_export_errors_instead_of_crashing(tmp_path, capsys,
                                                                  monkeypatch):
    def overflow(*_args, **_kwargs):
        raise OverflowError("math range error")

    monkeypatch.setattr(cli, "build_report", overflow)
    code = cli.main(["--headless", "--synthetic", "normal", "--speed", "0", "--ticks", "3",
                     "--quiet", "--export-json", str(tmp_path / "r.json")])
    assert code == 1 and "JSON rapor yazılamadı" in capsys.readouterr().err


# --------------------------------------------------------------------- kayıt sınırları
def _report_with(tmp_path, **changes):
    with open(SCENARIO, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    data["samples"] = [dict(s, **changes) for s in data["samples"][:20]]
    path = tmp_path / "kayit.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


@pytest.mark.parametrize("value", [1.7e308, -1e300, 2e18])
def test_absurd_finite_values_are_rejected(tmp_path, value):
    """1,7e308 kabul ediliyor, grafikte OverflowError ve kapanışta segfault oluşuyordu."""
    with pytest.raises(ReportError, match="gerçekçi olmayan"):
        load_json_report(_report_with(tmp_path, major_faults_per_s=value))


def test_oversized_recordings_are_rejected(tmp_path, monkeypatch):
    path = _report_with(tmp_path)
    assert len(load_json_report(path).samples) == 20
    monkeypatch.setattr(json_export, "MAX_REPORT_SAMPLES", 10)
    with pytest.raises(ReportError, match="çok fazla örnek"):
        load_json_report(path)
    monkeypatch.setattr(json_export, "MAX_REPORT_BYTES", 100)
    with pytest.raises(ReportError, match="çok büyük"):
        load_json_report(path)


# --------------------------------------------------------------------- Türkçe sıralama
def test_turkish_alphabetical_order():
    names = ["zeynep", "ömer", "ozan", "çağrı", "can", "ilker", "ırmak", "Işık", "İpek", "1abc"]
    assert sorted(names, key=tr_sort_key) == ["1abc", "can", "çağrı", "ırmak", "Işık", "ilker",
                                              "İpek", "ozan", "ömer", "zeynep"]


# --------------------------------------------------------------------- arayüz
pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QFontMetrics  # noqa: E402
from PySide6.QtWidgets import (QApplication, QGridLayout, QMessageBox,  # noqa: E402
                               QSizePolicy, QWidget)

from pardusinsight.ui.charts import SeriesSpec, TimeSeriesChart, axis_labels  # noqa: E402
from pardusinsight.ui.main_window import MainWindow, SummaryTile  # noqa: E402
from pardusinsight.ui.process_model import ProcessTableModel  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def make_window(qapp):
    windows = []

    def make(scenario="normal", ticks=3, can_sample=True):
        win = MainWindow(build_synthetic_service(scenario, AppSettings(), start_time=1.767e9),
                         "test", start_worker=False, can_sample=can_sample)
        for _ in range(ticks):
            win.apply_tick(win.service.tick())
        windows.append(win)
        return win

    yield make
    for win in windows:
        win.worker.stop()
        win.close()


@pytest.mark.gui
def test_chart_axis_stays_finite_for_huge_values(qapp):
    chart = TimeSeriesChart("t", "/sn", [SeriesSpec("a", lambda s: s.major_faults_per_s)])
    samples = [replace(s, major_faults_per_s=1.7e308) for s in _samples(3)]
    chart.set_data(samples, 300.0, samples[-1].timestamp)
    assert chart._y_max() < float("inf")
    chart.resize(400, 200)
    assert not chart.grab().isNull()


@pytest.mark.gui
def test_idle_disk_axis_labels_are_distinct(make_window):
    win = make_window()
    chart = win.charts["disk"]
    idle = [replace(s, disk_read_bytes_per_s=256.0, disk_write_bytes_per_s=0.0)
            for s in win.service.history.snapshot()]
    chart.set_data(idle, 300.0, idle[-1].timestamp)
    labels = axis_labels(chart._y_max())
    assert len(set(labels)) == len(labels)  # eskiden beşi de "0,000"


@pytest.mark.gui
def test_recording_overview_shows_recording_source(make_window):
    win = make_window()
    assert "Kaynak: synthetic:normal" in win.source_info.text()
    assert win.open_recording(SCENARIO)  # worker aynı iş parçacığında: doğrudan yüklenir
    # Eskiden canlı kaynağın adı (ör. "linux") gösteriliyordu
    assert "Kaynak: replay:synthetic:cpu" in win.source_info.text()


@pytest.mark.gui
def test_failed_startup_replay_falls_back_to_live_sampling(make_window, monkeypatch, tmp_path):
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: warnings.append(a[2]))
    broken = tmp_path / "bozuk.json"
    broken.write_text('{"schema": "pardusinsight.report", "schema_version": 1, "samples": 3}',
                      encoding="utf-8")
    win = make_window(ticks=0, can_sample=False)  # run_gui(--replay) böyle kurar
    win.can_sample = True
    started = []
    win.request_start.connect(lambda: started.append(True))
    win.open_initial_recording(str(broken))
    assert warnings and started and win.pause_action.isEnabled()
    assert len(win.service.history) >= 1  # worker aynı iş parçacığında örnek aldı


@pytest.mark.gui
def test_status_column_sorts_by_displayed_text(qapp):
    model = ProcessTableModel()
    model.set_processes([ProcessInfo(pid=i, name=f"p{i}", status=st) for i, st in enumerate(
        ["disk-sleep", "idle", "running", "sleeping", "stopped", "zombie"])])
    model.sort(3, Qt.SortOrder.AscendingOrder)
    shown = [model.index(r, 3).data() for r in range(model.rowCount())]
    assert shown == ["boşta (I)", "çalışıyor (R)", "durduruldu (T)", "G/Ç bekliyor (D)",
                     "uyuyor (S)", "zombi (Z)"]


@pytest.mark.gui
def test_cleared_process_selection_stays_cleared(make_window, qapp):
    win = make_window()
    result = win.service.tick()
    procs = tuple(ProcessInfo(pid=i, name=f"p{i}", cpu_percent=float(100 - i))
                  for i in range(1, 20))

    def feed():
        win.apply_tick(replace(result, processes=replace(result.processes, processes=procs)))
        win.tabs.setCurrentIndex(1)
        qapp.processEvents()

    feed()
    win.process_view.selectRow(2)
    feed()
    assert win.process_view.selectionModel().selectedRows()  # yenilemede seçim korunur
    win.process_view.clearSelection()
    feed()
    assert not win.process_view.selectionModel().selectedRows()


@pytest.mark.gui
def test_gui_export_errors_are_shown_to_the_user(make_window, monkeypatch, tmp_path):
    from pardusinsight.ui import main_window as mw

    shown = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: shown.append(a[2]))

    def broken(*_args, **_kwargs):
        raise ValueError("beklenmeyen veri")

    monkeypatch.setattr(mw, "write_json_report", broken)
    win = make_window()
    assert win.export_json(str(tmp_path / "r.json")) is False
    assert shown and "beklenmeyen veri" in shown[0]


@pytest.mark.gui
def test_overview_rows_do_not_overlap_on_small_screens(make_window, qapp):
    win = make_window("demo", ticks=30)
    win.resize(1004, 512)  # initial_size() sonucu: 1024×600 ekran, XFCE paneli
    win.show()
    for _ in range(3):
        qapp.processEvents()
    cpu, paging = win.charts["cpu"].geometry(), win.charts["paging"].geometry()
    assert cpu.bottom() < paging.top()
    assert win.height() <= 545  # en küçük pencere boyu 600 piksellik ekrana sığar


@pytest.mark.gui
def test_tile_value_shrinks_to_fit(qapp):
    tile = SummaryTile("Disk G/Ç")
    tile.show()  # gizli pencereye yeniden boyutlandırma olayı gelmez
    tile.resize(125, 100)
    qapp.processEvents()
    tile.set("109,1 MiB/sn", "okuma")
    width = QFontMetrics(tile.value.font()).horizontalAdvance(tile.value.text())
    assert width <= tile.contentsRect().width() - 20
    tile.resize(400, 100)
    qapp.processEvents()
    assert tile.value.font().pointSizeF() == pytest.approx(
        SummaryTile("x").value.font().pointSizeF(), abs=0.01)
    tile.close()


def _value_fits_label(tile):
    """Görünen değer, etiketin yerleşimdeki gerçek genişliğine sığıyor mu?"""
    label = tile.value
    width = QFontMetrics(label.font()).horizontalAdvance(label.text())
    return width <= label.contentsRect().width()


def _tile_in_grid(max_width):
    """Kutucuğu Genel Bakış'taki gibi yerleştirir: ızgarada, yatayda genişleyemez (Ignored).

    Üst düzey pencere olarak bırakılsaydı Qt pencereyi yerleşimin en küçük boyutuna büyütür ve
    taşmayı gizlerdi (en büyük genişlik verilse bile).
    """
    host = QWidget()
    grid = QGridLayout(host)
    grid.setContentsMargins(0, 0, 0, 0)
    tile = SummaryTile("Disk G/Ç")
    tile.setMinimumWidth(0)
    tile.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    grid.addWidget(tile, 0, 0)
    host.setMaximumWidth(max_width)
    return host, tile


@pytest.mark.gui
def test_tile_value_is_elided_when_even_normal_size_does_not_fit(qapp):
    """Küçültme normal yazı boyutunda durur; o da sığmazsa değer taşmak yerine "…" ile kısalır.

    Windows CI'da yazı tipi dosyası olmadığından her karakter yazı boyutu genişliğinde çizildi ve
    normal boyutta bile 144 piksellik değer 103 piksellik alanı taştı.
    """
    host, tile = _tile_in_grid(60)  # her platformda normal boyuttaki değerden dar
    host.show()
    host.resize(60, 100)
    qapp.processEvents()
    tile.set("109,1 MiB/sn", "okuma")
    qapp.processEvents()
    label = tile.value
    assert tile.width() <= 60 and _value_fits_label(tile)
    assert label.text().endswith("…") and label.text() != "109,1 MiB/sn"
    assert tile.full_value == label.toolTip() == label.accessibleDescription() == "109,1 MiB/sn"
    if qapp.font().pointSizeF() > 0:  # küçültme normal boyutun altına inmez
        assert label.font().pointSizeF() == pytest.approx(
            qapp.font().pointSizeF() * SummaryTile.MIN_SCALE, abs=0.01)
    host.setMaximumWidth(16777215)  # QWIDGETSIZE_MAX
    host.resize(400, 100)  # yer açılınca değerin tamamı ve büyük yazı geri gelir
    qapp.processEvents()
    assert label.text() == "109,1 MiB/sn" and label.toolTip() == ""
    assert _value_fits_label(tile)
    host.close()


@pytest.mark.gui
@pytest.mark.parametrize("order", ["set-resize-show", "resize-set-show", "show-set-resize",
                                   "set-show-resize"])
def test_tile_fit_does_not_depend_on_call_order(qapp, order):
    host, tile = _tile_in_grid(125)
    steps = {"set": lambda: tile.set("109,1 MiB/sn", "okuma"),
             "resize": lambda: host.resize(125, 100), "show": host.show}
    for step in order.split("-"):
        steps[step]()
    qapp.processEvents()
    assert tile.width() <= 125
    assert _value_fits_label(tile), (tile.value.text(), tile.value.contentsRect().width())
    assert tile.full_value == "109,1 MiB/sn"
    host.close()
