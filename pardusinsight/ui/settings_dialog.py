"""Örnekleme ve kural eşikleri ayar penceresi (yalnızca uygulama içi ayarlar)."""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Dict, Optional, Tuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QFrame,
                               QGroupBox, QLabel, QMessageBox, QScrollArea, QSpinBox,
                               QVBoxLayout, QWidget)

from ..config import AnalysisSettings, AppSettings

# alan adı -> (etiket, min, max, adım, ondalık, sonek)
ANALYSIS_FIELDS: Dict[str, Tuple[str, float, float, float, int, str]] = {
    # Aralıklar AnalysisSettings.validate() ile aynı genişlikte tutulur: komut satırı veya
    # ayar dosyasıyla verilen bir değer, iletişim kutusu açılıp onaylandığında kırpılmamalı.
    "window_s": ("Analiz penceresi", 0.4, 7200, 5, 1, " sn"),
    "consecutive_windows": ("Ardışık pencere sayısı", 1, 10, 1, 0, ""),
    "mem_available_warn_pct": ("Kullanılabilir bellek uyarı eşiği", 0.1, 99.9, 0.5, 1, " %"),
    "mem_available_crit_pct": ("Kullanılabilir bellek kritik eşiği", 0.1, 99.9, 0.5, 1, " %"),
    "swap_activity_pages_s": ("Swap etkinliği eşiği", 0.1, 1000000, 10, 1, " sayfa/sn"),
    "major_faults_s": ("Major page-fault eşiği", 0.1, 1000000, 10, 1, " /sn"),
    "psi_memory_some_pct": ("PSI bellek eşiği", 0.1, 100, 0.5, 1, " %"),
    "cpu_high_pct": ("Yüksek CPU eşiği", 0.1, 100, 1, 1, " %"),
    "cpu_min_fraction": ("Eşik üstü örnek oranı", 0.01, 1.0, 0.05, 2, ""),
    "cpu_process_share": ("Süreç kaynaklı sayılma payı", 0.01, 1.0, 0.05, 2, ""),
    "disk_ratio": ("Disk artış katsayısı", 1.01, 1000, 0.5, 2, " ×"),
    "disk_min_throughput_mib_s": ("Disk mutlak alt sınır", 0.1, 100000, 0.5, 1, " MiB/sn"),
    "disk_busy_pct": ("Disk meşguliyet eşiği", 0.1, 100, 1, 1, " %"),
}


class SettingsDialog(QDialog):
    def __init__(self, settings: AppSettings, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Ayarlar")
        self._settings = settings
        self._spins: Dict[str, QDoubleSpinBox] = {}
        #: kutu adı -> (ilk gösterilen değer, gerçek değer); bkz. _value()
        self._base: Dict[str, Tuple[float, float]] = {}

        sampling = QGroupBox("Örnekleme")
        form1 = QFormLayout(sampling)
        self.interval = QDoubleSpinBox()
        self.interval.setRange(0.2, 60.0)  # AppSettings.validate() ile aynı
        self.interval.setSingleStep(0.5)
        self.interval.setDecimals(2)
        self.interval.setSuffix(" sn")
        self._set(self.interval, "interval", settings.sample_interval_s)
        form1.addRow("Örnekleme aralığı", self.interval)
        self.process_every = QSpinBox()
        self.process_every.setRange(1, 60)
        self.process_every.setValue(settings.process_every)
        self.process_every.setToolTip("Yük azaltmak için süreç listesini her N örnekte bir topla")
        form1.addRow("Süreç listesi sıklığı (her N örnekte)", self.process_every)

        rules = QGroupBox("Kural eşikleri")
        form2 = QFormLayout(rules)
        for name, (label, lo, hi, step, decimals, suffix) in ANALYSIS_FIELDS.items():
            spin = QDoubleSpinBox()
            spin.setRange(lo, hi)
            spin.setSingleStep(step)
            spin.setDecimals(decimals)
            spin.setSuffix(suffix)
            self._set(spin, name, float(getattr(settings.analysis, name)))
            form2.addRow(label, spin)
            self._spins[name] = spin

        note = QLabel("Ayarlar yalnızca bu oturum için uygulanır; hiçbir sistem ayarı "
                      "değiştirilmez. Eşikler hedef Pardus ortamında kalibre edilmelidir.")
        note.setWordWrap(True)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok
                                   | QDialogButtonBox.StandardButton.Cancel
                                   | QDialogButtonBox.StandardButton.RestoreDefaults)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(
            self._defaults)
        for which, text in ((QDialogButtonBox.StandardButton.Ok, "Tamam"),
                            (QDialogButtonBox.StandardButton.Cancel, "İptal"),
                            (QDialogButtonBox.StandardButton.RestoreDefaults, "Varsayılanlar")):
            buttons.button(which).setText(text)  # Qt çevirisi kurulu olmasa da Türkçe
        # Düşük çözünürlükte (ör. 1024×600) düğmeler ekran dışında kalmasın: alanlar kayar
        fields = QWidget()
        column = QVBoxLayout(fields)
        column.setContentsMargins(0, 0, 0, 0)
        column.addWidget(sampling)
        column.addWidget(rules)
        column.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(fields)
        scroll.setMinimumWidth(fields.sizeHint().width()
                               + scroll.verticalScrollBar().sizeHint().width())
        layout = QVBoxLayout(self)
        layout.addWidget(scroll, 1)
        layout.addWidget(note)
        layout.addWidget(buttons)
        available = self.screen().availableGeometry().height()
        wanted = fields.sizeHint().height() + note.sizeHint().height() + 110
        self.resize(self.sizeHint().width(), min(wanted, int(available * 0.9)))
        self.result_settings: Optional[AppSettings] = None

    def _set(self, spin: QDoubleSpinBox, name: str, value: float) -> None:
        spin.setValue(value)
        self._base[name] = (spin.value(), value)

    def _value(self, spin: QDoubleSpinBox, name: str) -> float:
        """Kullanıcı kutuya dokunmadıysa yuvarlanmamış gerçek değeri döndürür.

        Kutu 7,25'i "7,3" gösterir; yalnızca Tamam'a basmak eşiği değiştirmemelidir.
        """
        shown, actual = self._base[name]
        return actual if spin.value() == shown else spin.value()

    def _defaults(self) -> None:
        defaults = AnalysisSettings()
        self._set(self.interval, "interval", 2.0)
        self.process_every.setValue(1)
        for name, spin in self._spins.items():
            self._set(spin, name, float(getattr(defaults, name)))

    def build_settings(self) -> AppSettings:
        values: Dict[str, Any] = {name: self._value(spin, name)
                                  for name, spin in self._spins.items()}
        values["consecutive_windows"] = int(values["consecutive_windows"])
        analysis = replace(self._settings.analysis, **values)
        settings = replace(self._settings, process_every=self.process_every.value(),
                           analysis=analysis)
        return settings.with_interval(self._value(self.interval, "interval")).validate()

    def _accept(self) -> None:
        try:
            self.result_settings = self.build_settings()
        except ValueError as exc:
            QMessageBox.warning(self, "Geçersiz ayar", str(exc))
            return
        self.accept()
