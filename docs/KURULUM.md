# Kurulum ve Çalıştırma (Pardus 25.1 XFCE)

> **Durum:** `.deb`, seçenek A ve seçenek B temiz bir Pardus 25.1 XFCE VM'de denendi (1 Aralık
> 2026, [PARDUS_SONUCLARI.md](PARDUS_SONUCLARI.md)). `.deb` ve seçenek A ayrıca her push'ta resmî
> Pardus imajlarında CI ile doğrulanır.

PardusInsight'ın **çalışması** root gerektirmez. `sudo` yalnızca paket kurulumunda (`.deb` ve
seçenek A) gerekir; seçenek B tamamen kullanıcı yetkisiyle kurulur.

## Önerilen: `.deb` paketiyle kurulum

Paket, bağımlılıkları (python3-psutil, python3-pyside6.*) Pardus deposundan kendisi çeker. Menü
kaydı (Sistem → PardusInsight), simge, `man pardusinsight` kılavuzu ve hazır senaryolar
(`/usr/share/pardusinsight/scenarios/`) ile gelir. Ayrıntılar: [PAKETLEME.md](PAKETLEME.md)

```bash
cd PardusInsight
python3 scripts/build_deb.py                        # dist/pardusinsight_0.1.0_all.deb
sudo apt install ./dist/pardusinsight_0.1.0_all.deb
pardusinsight                                        # veya menüden
sudo apt remove pardusinsight                        # kaldırma
```

Paket, GitHub Actions'taki her derlemede yapıt (artifact) olarak da üretilir.

## Gereksinimler

- Pardus 25.1 XFCE (x86-64) veya başka bir güncel Linux dağıtımı
- Python ≥ 3.9 (Pardus 25.1 / Debian 13 ile Python 3.13 gelmesi beklenir)
- psutil ≥ 5.9, PySide6 ≥ 6.5 (QtCore, QtGui, QtWidgets)

## Seçenek A – Dağıtım paketleriyle

```bash
sudo apt update
sudo apt install python3 python3-psutil \
     python3-pyside6.qtcore python3-pyside6.qtgui python3-pyside6.qtwidgets qt6-qpa-plugins
# testler için (isteğe bağlı)
sudo apt install python3-pytest

cd PardusInsight
python3 -m pardusinsight
```

## Seçenek B – Sanal ortam (root gerekmez)

```bash
sudo apt install python3-venv      # yalnızca python3-venv yüklü değilse
cd PardusInsight
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pardusinsight
```

PyPI'deki PySide6 tekerlekleri X11'de `libxcb-cursor0` ister. Uygulama
`Could not load the Qt platform plugin "xcb"` hatasıyla açılmazsa:

```bash
sudo apt install libxcb-cursor0
```

## Menüye kısayol ekleme (kullanıcı düzeyinde, A/B seçenekleri için)

`.deb` paketi menü kaydını kendisi kurar. Depodan çalıştırırken (seçenek A veya B):

```bash
scripts/install_user.sh            # ~/.local/share/applications/pardusinsight.desktop + simge
```

Betik yalnızca kullanıcının kendi dizinine bir `.desktop` dosyası ve simge yazar, root istemez.
Kaldırmak için `scripts/install_user.sh --remove` kullanın.

## Çalıştırma modları

`.deb` paketiyle kurulduysa `python3 -m pardusinsight` yerine kısaca `pardusinsight` yazılır.

| Komut | Açıklama |
|---|---|
| `python3 -m pardusinsight` | Canlı izleme (GUI), 2 sn aralık, 30 dk geçmiş |
| `python3 -m pardusinsight --interval 5` | Farklı örnekleme aralığı |
| `python3 -m pardusinsight --synthetic demo --speed 4` | Sentetik veri (Linux gerekmez), 4× hız |
| `python3 -m pardusinsight --replay scenarios/demo.json` | Kaydedilmiş senaryo/raporu analiz et |
| `python3 -m pardusinsight --headless --duration 60` | GUI'siz izleme (PySide6 gerekmez) |
| `python3 -m pardusinsight --headless --duration 600 --export-json r.json --export-csv o.csv` | GUI'siz izleme + rapor |
| `python3 -m pardusinsight --config ayarlar.json` | Eşikleri JSON dosyasından oku |
| `python3 -m pardusinsight --list-scenarios` | Sentetik senaryoları listele |

`ayarlar.json` örneği (yalnızca değiştirmek istediğiniz alanlar):

```json
{"sample_interval_s": 2.0, "analysis": {"cpu_high_pct": 90, "window_s": 45}}
```

## Linux dışı geliştirme ortamları

Windows/macOS'ta canlı izleme yoktur, ama arayüz sentetik veriyle geliştirilip test edilebilir:

```bash
pip install PySide6-Essentials pytest     # psutil isteğe bağlı
python -m pardusinsight --synthetic demo
python -m pytest -q                       # Linux'a özgü testler otomatik atlanır
```

## Sorun giderme

| Belirti | Olası neden / çözüm |
|---|---|
| `PySide6 yüklenemedi` | PySide6 kurulu değil: seçenek A veya B. GUI'siz kullanım için `--headless`. |
| `xcb` eklentisi yüklenemiyor | `sudo apt install libxcb-cursor0` (pip ile kurulan PySide6) |
| GUI açılırken `GLib-GIO-ERROR … Settings schema 'org.gnome.settings-daemon.plugins.xsettings' does not contain a key named 'antialiasing'` ve çekirdek dökümü | PardusInsight'tan bağımsız bir Qt/GNOME uyumsuzluğu: Ubuntu 24.04 GNOME masaüstünde PyPI'den kurulan PySide6 6.12 ile tek satırlık bir `QApplication` bile aynı hatayla kapanıyor (3 Aralık 2026). Pardus 25.1 XFCE'de görülmedi (hem dağıtım paketleri hem sanal ortam). Böyle bir ortamda `--headless` kullanılabilir |
| Süreçlerin G/Ç sütunları "—" | Normal durum: diğer kullanıcıların süreçlerinin `/proc/<pid>/io` dosyası root olmadan okunamaz |
| "PSI: yok" | Çekirdekte PSI kapalı (`psi=0`). Bellek kuralı swap ve page-fault göstergeleriyle çalışmaya devam eder |
| Günlükte "/proc okunamadı; psutil yedeği kullanıldı" | Kapsayıcı veya kısıtlı ortam. Değerler psutil'den gelir, kural sonuçları etkilenebilir |
