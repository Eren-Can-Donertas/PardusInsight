# Pardus Kabul ve Doğrulama Sonuçları

Bu rapor, [PARDUS_DOGRULAMA.md](PARDUS_DOGRULAMA.md) listesindeki otomatikleştirilebilen maddeleri çalıştıran `scripts/pardus_kabul.py` ile otomatik üretildi. **✅ GEÇTİ**: beklenen sağlandı · **❌ KALDI**: sağlanmadı · **⏭ ATLANDI**: bu ortamda veya seçilen seçeneklerle çalıştırılmadı (neden Ayrıntı sütununda) · **✋ MANUEL**: insan gözü gerektirir (XFCE menüsü, koyu tema, LibreOffice…); sonuçları "Elle denenen maddeler" bölümündedir · **ℹ BİLGİ**: yalnızca bilgi. Kullanıcı adı, makine adı ve ev dizini `<kullanıcı>`, `<makine>` ve `~` ile gizlendi.

Komut: `python3 scripts/pardus_kabul.py --gui --uzun --kalibrasyon-suresi 1800 --kayit-klasoru docs/kayitlar --cikti docs/PARDUS_SONUCLARI.md` · süre: 1 sa 9 dk

## Ortam

| Özellik | Değer |
|---|---|
| Pardus / işletim sistemi | Pardus GNU/Linux 25 (yirmibes) (VERSION_ID=25.1) |
| Çekirdek | 6.12.74+deb13+1-amd64 |
| Mimari | x86_64 |
| Python | 3.13.5 (sistem) |
| psutil | 7.0.0 |
| PySide6 | 6.8.2.1 |
| Mantıksal CPU | 2 |
| RAM / swap | 3,8 GiB / swap 1,3 GiB |
| Masaüstü | XFCE |
| Oturum türü | x11 |
| Grafik ekran | DISPLAY |
| Sanallaştırma | QEMU Ubuntu 24.04 PC v2 (i440FX + PIIX, arch_caps fix, 1996) |
| Kapsayıcı | hayır |
| PSI | var |
| Çalıştırma tarihi | 2026-12-01 01:52 |

## 1. Kurulum

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 1.1 | Paketler depoda: `apt-cache policy python3-pyside6.qtwidgets python3-psutil` | ✅ GEÇTİ | `python3-pyside6.qtwidgets`: aday 6.8.2.1-4; `python3-psutil`: aday 7.0.0-2 |
| 1.2 | Kurulum: psutil ve PySide6.QtWidgets yükleniyor | ✅ GEÇTİ | yorumlayıcı: sistem Python'u (seçenek A), Python 3.13.5; psutil 7.0.0; PySide6 6.8.2.1 (QtWidgets yüklendi; grafik oturumda açılış: bkz. 5.9) |
| 1.3 | Seçenek B (sanal ortam) ile kurulum | ✋ MANUEL | Seçenek B'yi deneyin (gerekirse önce `sudo apt install python3-venv`): `python3 -m venv .venv` → `.venv/bin/pip install -r requirements-dev.txt` → `.venv/bin/python -m pardusinsight`. Ardından bu betiği `.venv/bin/python scripts/pardus_kabul.py --hizli` ile yeniden çalıştırın; 1.3 otomatik denetlenir. GUI `Could not load the Qt platform plugin "xcb"` hatasıyla açılmazsa `sudo apt install libxcb-cursor0` notunun sorunu çözdüğünü doğrulayın. |
| 1.4 | `.deb` paketi / menü kaydı (`pardusinsight.desktop`) kurulu ve geçerli | ✅ GEÇTİ | bulundu: /usr/share/applications/pardusinsight.desktop; desktop-file-validate ile doğrulandı; `pardusinsight` .deb paketi kurulu (sürüm 0.1.0) |
| 1.5 | XFCE menüsünde (Sistem) PardusInsight görünüyor ve açılıyor | ✋ MANUEL | Uygulamalar menüsü → Sistem → PardusInsight (veya menü aramasına "PardusInsight" yazın): simge görünmeli; tıklayınca pencere parola/yetki istemeden açılmalı ve canlı ölçümler akmalı. |

## 2. Standart kullanıcı ve güvenlik

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 2.1 | Standart kullanıcıyla çalışma (root değil) | ✅ GEÇTİ | betik standart kullanıcıyla çalışıyor (euid ≠ 0). Bilgi: kullanıcı sudo/wheel/admin grubunda değil (yetkisiz standart kullanıcı). |
| 2.2 | Canlı izlemede /proc okuma hatası yok | ✅ GEÇTİ | `python3 -m pardusinsight --headless --ticks 5 --interval 1`: çıkış kodu 0, 5 ölçüm satırı; çıktıda "okunamadı" / "alınamadı" / Traceback yok |
| 2.3 | Root süreçlerinin G/Ç alanları boş ("—"), tarama çökmüyor | ✅ GEÇTİ | iki tarama (~1 sn arayla) istisnasız tamamlandı: görülen 167, kısmi erişim 105, erişim reddi 0, tarama sırasında sonlanan 0 süreç; 93 root sürecinin 93 tanesinde G/Ç alanları boş (arayüzde "—"); betiğin kendi süreci için G/Ç okuma hızı sayısal (0 B/sn) |
| 2.4 | PardusInsight ağ bağlantısı açmıyor | ✅ GEÇTİ | canlı izleme yapan headless süreç (ve alt süreçleri) ilk ölçüm satırından bitene dek ~1 sn arayla 5 kez denetlendi: en çok 0 ağ bağlantısı (psutil, kind=inet: TCP/UDP, IPv4/IPv6); süreç çıkış kodu 0 |
| 2.5 | Ev dizininde yeni dosya oluşmuyor (dışa aktarma yokken) | ✅ GEÇTİ | `--headless --ticks 5` ev dizininde (cwd=~) dışa aktarmasız çalıştı; ~, ~/.config, ~/.local/share ve ~/.cache çalıştırma öncesi/sonrası karşılaştırıldı; PardusInsight'ın adını (pardusinsight, pardus-insight…) taşıyan yeni giriş yok |
| 2.6 | Güvenlik testleri: `pytest tests/test_cli_safety.py` | ✅ GEÇTİ | 42 passed |

## 3. Ölçüm doğruluğu

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 3.1 | /proc – psutil doğrulama tablosu (10 örnek) | ✅ GEÇTİ | 10 satır; MemTotal/SwapTotal her satırda eşit; en büyük CPU % farkı 0,5 puan; en büyük MemAvailable farkı 0,00 MiB (tablo ekte; TEST_RAPORU.md'ye ekleyin) |
| 3.2 | Canlı çapraz doğrulama testleri: `pytest tests/test_crosscheck_linux.py` | ✅ GEÇTİ | 5 passed |
| 3.3 | Bellek değerleri `free -b` ile tutarlı | ✅ GEÇTİ | MemTotal 3,8 GiB: free ile eşit (4112343040 / 4112343040 B); MemAvailable farkı 0 B (%0,00; sınır %5) |
| 3.3b | htop / xfce4-taskmanager ile CPU-RAM aynı mertebede | ✋ MANUEL | `python3 -m pardusinsight` ile `htop`'u (veya xfce4-taskmanager'ı) yan yana açın: 1 dk boyunca toplam CPU % ve kullanılan RAM aynı büyüklük mertebesinde olmalı. Önbellek/buffers tanım farkları nedeniyle küçük farklar normaldir. |
| 3.4 | PSI (Pressure Stall Information) desteği | ℹ BİLGİ | çekirdek 6.12.74+deb13+1-amd64; PSI var: /proc/pressure/memory okunabiliyor; durum çubuğunda "PSI: mevcut" görünmeli ve bellek kuralı PSI göstergesini de kullanır |

## 4. Performans

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 4.1 | Performans, GUI'siz 60 sn: CPU < %5, RAM < 200 MiB | ✅ GEÇTİ | ortalama CPU %0,80 (tek çekirdek = %100); en yüksek RSS 22,8 MiB; hedef CPU < %5: SAĞLANDI; hedef RAM < 200 MiB: SAĞLANDI |
| 4.1b | Performans, GUI ile 60 sn: CPU < %5, RAM < 200 MiB, "YANIT VERİYOR" | ✅ GEÇTİ | ortalama CPU %2,09 (tek çekirdek = %100); en yüksek RSS 99,0 MiB; hedef CPU < %5: SAĞLANDI; hedef RAM < 200 MiB: SAĞLANDI; olay döngüsü: YANIT VERİYOR |
| 4.2 | 35 dk çalışma: geçmiş tamponu sınırlı, RAM sabit | ✅ GEÇTİ | 35 dk; tampon en çok 901 örnek (kapasite 1801); son 5 dk tampon uzunlukları 900, 901, 900, 900, 900; RSS 31. dk 54,9 MiB → 35. dk 55,0 MiB (artış 64,0 KiB; sınır 10 MiB); tampondaki süre 29 dk 58 sn (30 dk sınırı) |
| 4.3 | Pencere taşıma, sekme değiştirme, sıralama sırasında takılma yok | ✋ MANUEL | `python3 -m pardusinsight` açıkken 60 sn boyunca pencereyi sürükleyin, sekmeler arasında geçin ve Süreçler tablosunu farklı sütunlara göre sıralayın: takılma veya donma olmamalı. Nesnel ölçüm için aynı işlemleri `python3 scripts/perf_check.py --gui --duration 60` çalışırken yapın ve "YANIT VERİYOR" satırına bakın. |

## 5. İşlevler

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 5.1 | `scenarios/demo.json`: 3 uyarı (CPU, bellek, disk), kanıtlar dolu | ✅ GEÇTİ | 251 örnek yeniden analiz edildi; 3 uyarı: Kalıcı CPU yoğunluğu (7 kanıt satırı), Bellek baskısı olasılığı (6 kanıt satırı), Disk G/Ç etkinliği anomalisi (9 kanıt satırı) |
| 5.2 | Karşı-örnek senaryolarda uyarı yok, kural durumu nedeni açıklıyor | ✅ GEÇTİ | cpu_spikes.json: uyarı yok — Kalıcı CPU yoğunluğu: Koşul sağlanmadı: yüksek CPU her pencerede kalıcı değil (eşik üstü oranlar: %27, %27); memory_low_quiet.json: uyarı yok — Bellek baskısı olasılığı: Kullanılabilir bellek düşük, ancak swap / page-fault / PSI göstergelerinden hiçbiri baskıyı desteklemiyor; uyarı üretilmedi; disk_steady.json: uyarı yok — Disk G/Ç etkinliği anomalisi: Koşul sağlanmadı: ilk pencere okuma+yazma medyanı 21,3 MiB/sn, eşik 60,9 MiB/sn; ilk pencere meşguliyet medyanı %34,5 (eşik %80) |
| 5.3 | CSV dışa aktarma ve geri okuma (Türkçe karakterler) | ✅ GEÇTİ | sentetik demo kaydı CSV'ye yazılıp geri okundu: 251/251 örnek, 34 sütun (UTF-8, virgül ayırıcı); 3 uyarı satırı, başlıklar korundu: Kalıcı CPU yoğunluğu, Bellek baskısı olasılığı, Disk G/Ç etkinliği anomalisi |
| 5.3b | CSV'yi LibreOffice Calc'ta açın: sütunlar ve Türkçe karakterler doğru | ✋ MANUEL | Uygulamada Dışa aktar → CSV ile (veya `python3 -m pardusinsight --headless --synthetic demo --speed 0 --ticks 251 --quiet --export-csv /tmp/pardusinsight_demo.csv`) dosya oluşturun. LibreOffice Calc'ta açarken Karakter kümesi: Unicode (UTF-8), Ayırıcı: Virgül seçin. Sütunlar ayrı ayrı görünmeli; uyarı dosyasında (`*_uyarilar.csv`) "Kalıcı CPU yoğunluğu", "Bellek baskısı olasılığı" gibi başlıklar bozulmamalı. Deneme dosyalarını sonra silin. |
| 5.4 | JSON rapor dışa aktarma ve geri yükleme | ✅ GEÇTİ | JSON rapor yazılıp "Kayıt/senaryo aç" ile aynı yoldan geri yüklendi: 251/251 örnek, 3/3 uyarı; yeniden analizde uyarı veren kurallar: disk_io_anomaly, memory_pressure, sustained_cpu |
| 5.5 | Eşik ayarı çalışıyor (CPU eşiği %0,1 ile canlı uyarı) | ✅ GEÇTİ | `--config` ile CPU eşiği %0,1, oran 0,1, pencere 20 sn; 70 sn canlı izleme (`--headless --interval 2 --quiet`): "Kalıcı CPU yoğunluğu" uyarısı üretildi; eşik ayarı çalışıyor |
| 5.6 | Olağan kullanımda yanlış pozitif yok | ✅ GEÇTİ | 901 örneklik (30 dk) olağan kullanım kaydında varsayılan kurallar hiç uyarı üretmedi: olağan kullanımda yanlış pozitif yok |
| 5.7 | XFCE koyu temada grafikler ve metinler okunaklı | ✋ MANUEL | Ayarlar Yöneticisi → Görünüm → Stil sekmesinden koyu bir tema seçin ve `python3 -m pardusinsight`'ı yeniden açın: grafik çizgileri, eksen yazıları, uyarı listesi, kanıt tablosu ve süreç tablosu okunaklı olmalı. İsterseniz ekran görüntüsünü docs/ altına ekleyin. |
| 5.8 | `--headless --duration 60`: satır satır özet, Ctrl+C ile temiz çıkış | ✅ GEÇTİ | (a) `--headless --duration 60`: çıkış kodu 0, 31 ölçüm satırı (en az 25) → tamam; (b) ilk ölçüm satırından sonra SIGINT (Ctrl+C): çıkış kodu 0, "Durduruldu" iletisi var → tamam |
| 5.9 | GUI gerçek grafik oturumda (X11 `xcb` eklentisi) açılıyor, çökmüyor | ✅ GEÇTİ | Qt platform eklentisi "xcb"; arayüz canlı izlemeyle 6 sn açık kaldı ve çökmeden kendiliğinden kapandı |

## 6. Eşik kalibrasyonu

| # | Kontrol | Sonuç | Ayrıntı |
|---|---|---|---|
| 6 | Eşik kalibrasyonu (olağan kullanım kaydı) | ℹ BİLGİ | 8 eşik incelendi; mevcut eşikler korunabilir (değişiklik önerisi yok) |

## Özet

| Sonuç | Sayı |
|---|---|
| ✅ GEÇTİ | 23 |
| ❌ KALDI | 0 |
| ⏭ ATLANDI | 0 |
| ✋ MANUEL | 6 |
| ℹ BİLGİ | 2 |
| **Toplam** | **31** |

**Genel sonuç:** KALDI olan madde yok (çıkış kodu 0); MANUEL maddelerin sonucu aşağıdadır.

## Elle denenen maddeler (1 Aralık 2026)

Kabul betiğinin "MANUEL" bıraktığı altı madde aynı VM'de denendi. VM'nin ekranı, klavyesi ve
faresi Claude Code tarafından sürüldü; sonuçlar ekran görüntüleriyle kontrol edildi.

| # | Madde | Sonuç | Ayrıntı |
|---|---|---|---|
| 1.3 | Sanal ortamla kurulum | ✅ | Python 3.13.5, PySide6 6.12.0, psutil 7.2.2: 416/416 test. Arayüz 12 sn açık kaldı. Qt 6.12 stderr'e zararsız bir `portal` uyarısı yazıyor; Pardus'un 6.8.2 paketinde yok |
| 1.5 | XFCE menüsü → Sistem → PardusInsight | ✅ | Simge göründü, parola istemeden açıldı, canlı ölçüm aktı |
| 3.3b | htop ile karşılaştırma | ✅ | CPU %1,8 ↔ %1,3; RAM 0,93 GiB ↔ 729 MiB (tanım farkı: MemTotal − MemAvailable) |
| 4.3 | Sürükleme, sekme değiştirme, sıralama (~52 sn) | ✅ takılma yok | En uzun aralık 45 ms, 0/2991 > 100 ms. **CPU %6,48: bu koşulda < %5 hedefi aşılıyor** |
| 5.3b | LibreOffice Calc, Türkçe yerel | ✅ | Türkçe karakterler doğru; örnek CSV'sinde 7164 sayısal hücrenin tamamı sayı |
| 5.7 | Koyu tema (`pardus-xfce-dark`) | ✅ | İlk denemede ızgara, filtre ipucu ve uyarı satırı okunmuyordu; düzeltildi ve yeniden denendi |

**Temiz oturumda performans** (yeniden başlatma sonrası): GUI'siz %1,05 CPU / 22,5 MiB; GUI
%2,68 CPU / 99,6 MiB, en uzun aralık 35 ms. Yukarıdaki 4.1 ve 4.1b ölçümleri alınırken önceki
denemeden kalan, örnekleme yapmayan bir PardusInsight penceresi açıktı.

**Olağan kullanım kaydı (5.6, 6)** bir betikle canlandırıldı: Firefox'ta 25 sayfa, LibreOffice
Writer ve Calc, dosya yöneticisi, iki klasör kopyalama. Gerçek bir kullanıcının kaydı değildir.
Kayıt dosyası depoya konmadı (1,6 MB, yeniden üretilebilir).

**Gerçek yük denemesi:** `tar | xz -T2` sırasında "Kalıcı CPU yoğunluğu" 56 sn sonra üretildi
(yükün ~%98'i xz kaynaklı). Büyük klasör kopyalamada disk "Gözlem"i üretildi (740 MiB/sn).
İkisi de iş bitince çözüldü. Arşivin okunması (12 MiB/sn) da disk gözlemi üretti.

**Kod sürümü:** Kabul betiği, `yusuf/ui-pardus` dalının odaksız pencere düzeltmesinden ve son test
sıkılaştırmalarından önceki hâliyle çalıştı. Son kodla test takımının tamamı VM'de yeniden geçti.

## Ekler

### 1.1 – Paketler depoda: `apt-cache policy python3-pyside6.qtwidgets python3-psutil`

```text
python3-pyside6.qtwidgets:
  Installed: 6.8.2.1-4
  Candidate: 6.8.2.1-4
  Version table:
 *** 6.8.2.1-4 500
        500 http://depo.pardus.org.tr/pardus yirmibes-deb/main amd64 Packages
        100 /var/lib/dpkg/status
python3-psutil:
  Installed: 7.0.0-2
  Candidate: 7.0.0-2
  Version table:
 *** 7.0.0-2 500
        500 http://depo.pardus.org.tr/pardus yirmibes-deb/main amd64 Packages
        100 /var/lib/dpkg/status
```

### 1.4 – `.deb` paketi / menü kaydı (`pardusinsight.desktop`) kurulu ve geçerli

```text
$ desktop-file-validate /usr/share/applications/pardusinsight.desktop
(çıktı yok: dosya geçerli)
```

### 2.2 – Canlı izlemede /proc okuma hatası yok

```text
PardusInsight 0.1.0 — kaynak: linux, aralık 1.0 sn. Durdurmak için Ctrl+C.
01:52:12  CPU       — | RAM  %26,9 (kullanılabilir 2,8 GiB) | Swap %0,0 | Disk O — Y — | aktif uyarı: 0
01:52:13  CPU    %0,5 | RAM  %26,9 (kullanılabilir 2,8 GiB) | Swap %0,0 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
01:52:14  CPU    %1,0 | RAM  %26,9 (kullanılabilir 2,8 GiB) | Swap %0,0 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
01:52:15  CPU    %1,0 | RAM  %26,9 (kullanılabilir 2,8 GiB) | Swap %0,0 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
01:52:16  CPU    %1,0 | RAM  %26,9 (kullanılabilir 2,8 GiB) | Swap %0,0 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0

Özet: 5 tur, tamponda 5 örnek, 0 uyarı (0 aktif).
```

### 2.6 – Güvenlik testleri: `pytest tests/test_cli_safety.py`

```text
..........................................                               [100%]
42 passed in 1.20s
```

### 3.1 – /proc – psutil doğrulama tablosu (10 örnek)

```text
Ortam: Pardus GNU/Linux 25 (yirmibes) · çekirdek 6.12.74+deb13+1-amd64 · Python 3.13.5 · psutil 7.0.0 · 2 mantıksal CPU

| # | MemTotal eşit | MemAvailable farkı (MiB) | SwapTotal eşit | Swap kullanılan farkı (MiB) | CPU user farkı (sn) | CPU % (/proc) | CPU % (psutil) | Disk okuma farkı (MiB) |
|---|---|---|---|---|---|---|---|---|
| 1 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 2 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 3 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.5 | 0.00 |
| 4 | evet | 0.00 | evet | 0.00 | 0.00 | 1.0 | 0.5 | 0.00 |
| 5 | evet | 0.00 | evet | 0.00 | 0.00 | 1.0 | 1.0 | 0.00 |
| 6 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 7 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 8 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 9 | evet | 0.00 | evet | 0.00 | 0.00 | 0.0 | 0.0 | 0.00 |
| 10 | evet | 0.00 | evet | 0.00 | 0.01 | 0.5 | 0.5 | 0.00 |

En büyük farklar: MemAvailable 0.00 MiB, swap 0.00 MiB, CPU user 0.01 sn, CPU % 0.5 puan, disk okuma 0.00 MiB.
Not: iki kaynak aynı anda okunamadığından anlık değişen değerlerde küçük farklar beklenir; CPU % farkı ölçüm anlarının kaymasından kaynaklanır.
Platform: Linux-6.12.74+deb13+1-amd64-x86_64-with-glibc2.41
```

### 3.2 – Canlı çapraz doğrulama testleri: `pytest tests/test_crosscheck_linux.py`

```text
.....                                                                    [100%]
5 passed in 3.58s
```

### 3.3 – Bellek değerleri `free -b` ile tutarlı

```text
               total        used        free      shared  buff/cache   available
Mem:      4112343040  1122734080  1854554112    61091840  1435373568  2989608960
Swap:     1371533312           0  1371533312
PardusInsight (/proc/meminfo): MemTotal 4112343040 B, MemAvailable 2989608960 B
```

### 4.1 – Performans, GUI'siz 60 sn: CPU < %5, RAM < 200 MiB

```text
== GUI'siz izleme ==
Süre: 60.0 sn · tur sayısı: 30
Ortalama CPU: %0.80 (tek çekirdek = %100) · %0.40 (toplam 2 çekirdek kapasitesine göre)
RSS: başlangıç 22.8 MiB · en yüksek 22.8 MiB · son 22.8 MiB
Tur süresi: medyan 16.1 ms · en yüksek 24.1 ms
Tampondaki örnek: 30
Hedef CPU < %5 (tek çekirdek): SAĞLANDI · Hedef RAM < 200 MiB: SAĞLANDI
```

### 4.1b – Performans, GUI ile 60 sn: CPU < %5, RAM < 200 MiB, "YANIT VERİYOR"

```text
== GUI + arka plan örnekleme ==
Süre: 59.9 sn · tur sayısı: 31
Ortalama CPU: %2.09 (tek çekirdek = %100) · %1.04 (toplam 2 çekirdek kapasitesine göre)
RSS: başlangıç 98.6 MiB · en yüksek 99.0 MiB · son 99.0 MiB
Tur süresi: medyan 14.3 ms · en yüksek 30.5 ms
Olay döngüsü kalp atışı (20 ms): en uzun aralık 23 ms, 100 ms'yi aşan 0/2993 aralık → YANIT VERİYOR
Hedef CPU < %5 (tek çekirdek): SAĞLANDI · Hedef RAM < 200 MiB: SAĞLANDI
```

### 4.2 – 35 dk çalışma: geçmiş tamponu sınırlı, RAM sabit

```text
Tampon kapasitesi: 1801 örnek

| Dakika | Tampondaki örnek | RSS (MiB) |
|---|---|---|
| 1 | 31 | 51,5 |
| 2 | 61 | 51,6 |
| 3 | 91 | 51,8 |
| 4 | 121 | 51,9 |
| 5 | 151 | 52,0 |
| 6 | 181 | 52,1 |
| 7 | 211 | 52,2 |
| 8 | 241 | 52,4 |
| 9 | 271 | 52,5 |
| 10 | 301 | 52,6 |
| 11 | 331 | 52,7 |
| 12 | 361 | 52,8 |
| 13 | 391 | 52,9 |
| 14 | 421 | 53,1 |
| 15 | 451 | 53,2 |
| 16 | 481 | 53,3 |
| 17 | 511 | 53,4 |
| 18 | 541 | 53,5 |
| 19 | 571 | 53,7 |
| 20 | 601 | 53,8 |
| 21 | 631 | 53,9 |
| 22 | 661 | 54,0 |
| 23 | 691 | 54,1 |
| 24 | 721 | 54,2 |
| 25 | 751 | 54,3 |
| 26 | 781 | 54,4 |
| 27 | 811 | 54,5 |
| 28 | 841 | 54,7 |
| 29 | 871 | 54,8 |
| 30 | 900 | 54,9 |
| 31 | 900 | 54,9 |
| 32 | 901 | 54,9 |
| 33 | 900 | 54,9 |
| 34 | 900 | 55,0 |
| 35 | 900 | 55,0 |
```

### 5.2 – Karşı-örnek senaryolarda uyarı yok, kural durumu nedeni açıklıyor

```text
cpu_spikes.json (331 örnek, 0 uyarı); son kural durumları:
  Bellek baskısı olasılığı: Koşul sağlanmadı: kullanılabilir bellek her pencerede %10,0 altında değil (ilk pencere medyanı %54,5).
  Kalıcı CPU yoğunluğu: Koşul sağlanmadı: yüksek CPU her pencerede kalıcı değil (eşik üstü oranlar: %27, %27).
  Disk G/Ç etkinliği anomalisi: Koşul sağlanmadı: ilk pencere okuma+yazma medyanı 1,2 MiB/sn, eşik 5,0 MiB/sn; ilk pencere meşguliyet medyanı %3,1 (eşik %80).
memory_low_quiet.json (181 örnek, 0 uyarı); son kural durumları:
  Bellek baskısı olasılığı: Kullanılabilir bellek düşük, ancak swap / page-fault / PSI göstergelerinden hiçbiri baskıyı desteklemiyor; uyarı üretilmedi.
  Kalıcı CPU yoğunluğu: Koşul sağlanmadı: yüksek CPU her pencerede kalıcı değil (eşik üstü oranlar: %0, %0).
  Disk G/Ç etkinliği anomalisi: Koşul sağlanmadı: ilk pencere okuma+yazma medyanı 1,2 MiB/sn, eşik 5,0 MiB/sn; ilk pencere meşguliyet medyanı %2,9 (eşik %80).
disk_steady.json (451 örnek, 0 uyarı); son kural durumları:
  Bellek baskısı olasılığı: Koşul sağlanmadı: kullanılabilir bellek her pencerede %10,0 altında değil (ilk pencere medyanı %55,6).
  Kalıcı CPU yoğunluğu: Koşul sağlanmadı: yüksek CPU her pencerede kalıcı değil (eşik üstü oranlar: %0, %0).
  Disk G/Ç etkinliği anomalisi: Koşul sağlanmadı: ilk pencere okuma+yazma medyanı 21,3 MiB/sn, eşik 60,9 MiB/sn; ilk pencere meşguliyet medyanı %34,5 (eşik %80).
```

### 5.5 – Eşik ayarı çalışıyor (CPU eşiği %0,1 ile canlı uyarı)

```text
PardusInsight 0.1.0 — kaynak: linux, aralık 2.0 sn. Durdurmak için Ctrl+C.

[Uyarı] Kalıcı CPU yoğunluğu (AKTİF, güven: orta)
  Zaman aralığı: 02:29:36–02:30:16 (40 sn)
  Son 40 sn boyunca her pencerede CPU kullanımı, örneklerin en az %10 kadarında %0 eşiğinin üzerindeydi (ortalama %0,6). Yükün yaklaşık %72 kadarı python3 (2 süreç) kaynaklı; yoğunluk büyük olasılıkla bu süreç(ler)den geliyor.
  Tetikleyici ve destekleyici metrikler:
    ✓ CPU ≥ %0 olan örneklerin oranı: %100,0 (eşik ≥ %10,0) [02:29:36–02:29:56] — Pencere ortalaması %0,4, 6 örnek
    ✓ CPU ≥ %0 olan örneklerin oranı: %100,0 (eşik ≥ %10,0) [02:29:56–02:30:16] — Pencere ortalaması %0,7, 10 örnek
    • Kullanıcı alanı CPU payı (ortalama): %0,4 [02:29:36–02:30:16]
    • Çekirdek alanı CPU payı (ortalama): %0,2 [02:29:36–02:30:16]
    • Steal (sanal makine) payı (ortalama): %0,0 [02:29:36–02:30:16]
    • 1 dk yük ortalaması (2 mantıksal CPU): 0,0 [02:29:36–02:30:16]
    • En yoğun süreç grubunun payı: python3 (2 süreç): %72,1 (eşik ≥ %50,0) [02:29:36–02:30:16] — Grubun dönem ortalaması / toplam CPU ortalaması
  Bağlam (en yoğun süreçler):
    - python3 (PID 7186): ortalama %0,4 CPU (en yoğunlar listesinde 16/17 örnekte)
    - python3 (PID 4393): ortalama %0,2 CPU (en yoğunlar listesinde 1/17 örnekte)
    - kworker/1:1-events_power_efficient (PID 7139): ortalama %0,2 CPU (en yoğunlar listesinde 1/17 örnekte)
    - systemd (PID 1): ortalama %0,2 CPU (en yoğunlar listesinde 1/17 örnekte)
    - systemd-journald (PID 416): ortalama %0,2 CPU (en yoğunlar listesinde 1/17 örnekte)
  Belirsizlik: Bu bir olasılık değerlendirmesidir, kesin arıza tanısı değildir. Bir metriğin yavaşlamayla aynı anda görülmesi tek başına nedensellik kanıtı sayılmaz. Yüksek CPU kullanımı tek başına sorun değildir; derleme, video işleme gibi beklenen işler de bu uyarıyı tetikleyebilir. Süreç CPU değerleri örnekleme anlarındaki ölçümlerdir; örnekler arasında başlayıp biten kısa ömürlü süreçler listede görünmeyebilir. Değerlendirme döneminde beklenen ~20 örnekten 16 tanesi geçerli.


Özet: 36 tur, tamponda 36 örnek, 1 uyarı (1 aktif).
```

### 5.8 – `--headless --duration 60`: satır satır özet, Ctrl+C ile temiz çıkış

```text
(a) son satırlar:
03:01:45  CPU    %0,5 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 290,0 KiB/sn | aktif uyarı: 0
03:01:47  CPU    %0,5 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
03:01:49  CPU    %0,5 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 24,0 KiB/sn | aktif uyarı: 0
03:01:51  CPU    %0,8 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
03:01:53  CPU    %0,2 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0
03:01:55  CPU    %0,5 | RAM  %31,3 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O 0 B/sn Y 0 B/sn | aktif uyarı: 0

Özet: 31 tur, tamponda 31 örnek, 0 uyarı (0 aktif).

(b) Ctrl+C denemesi:
PardusInsight 0.1.0 — kaynak: linux, aralık 2.0 sn. Durdurmak için Ctrl+C.
03:01:55  CPU       — | RAM  %31,7 (kullanılabilir 2,6 GiB) | Swap %10,4 | Disk O — Y — | aktif uyarı: 0

Durduruldu.

Özet: 1 tur, tamponda 1 örnek, 0 uyarı (0 aktif).
```

### 6 – Eşik kalibrasyonu (olağan kullanım kaydı)

Kuralların eşikleri tek tek değiştirilerek kayıtlar gerçek kural koduyla yeniden analiz edildi (kural başına uyarı sayısı). *Normal* kayıtlarda her uyarı yanlış pozitiftir; *yoğun* kayıtlar bilinen ağır işlerdir.

| Kayıt | Tür | Süre | Örnek | Aralık |
|---|---|---|---|---|
| olağan kullanım (30 dk) | normal | 30 dk | 901 | 2,0 sn |

#### Ölçüm profili

| Metrik | Kayıt | Medyan | p95 | p99 | En yüksek |
|---|---|---|---|---|---|
| CPU kullanımı | olağan kullanım (30 dk) | %35,9 | %40,8 | %51,12 | %67,93 |
| Kullanılabilir bellek | olağan kullanım (30 dk) | %32,02 | %55,45 | %59,54 | %72,28 |
| Swap etkinliği | olağan kullanım (30 dk) | 0 sayfa/sn | 0 sayfa/sn | 292,5 sayfa/sn | 6012,23 sayfa/sn |
| Major page-fault | olağan kullanım (30 dk) | 0 /sn | 0,5 /sn | 10,5 /sn | 567,02 /sn |
| PSI bellek some | olağan kullanım (30 dk) | %0 | %0,05 | %0,14 | %0,18 |
| Disk okuma+yazma | olağan kullanım (30 dk) | 0 B/sn | 898,0 KiB/sn | 16,9 MiB/sn | 155,3 MiB/sn |
| Disk meşguliyeti | olağan kullanım (30 dk) | %0 | %0,4 | %2,2 | %78 |

#### Varsayılan eşiklerle üretilen uyarılar

| Kayıt | Tür | Uyarılar |
|---|---|---|
| olağan kullanım (30 dk) | normal | yok |

#### Duyarlılık taraması

Satırlar en az duyarlı değerden en duyarlıya sıralıdır. Hücre: o değerde üretilen uyarı sayısı (ilk uyarının kayıt başından gecikmesi).

**Kullanılabilir bellek uyarı eşiği** (`mem_available_warn_pct`, kural: Bellek baskısı olasılığı)

| Değer | olağan kullanım (30 dk) |
|---|---|
| %5 | 0 |
| %7,5 | 0 |
| %10 **(varsayılan)** | 0 |
| %12,5 | 2 (ilk: 25 dk 52 sn) |
| %15 | 4 (ilk: 25 dk 4 sn) |
| %20 | 4 (ilk: 25 dk 4 sn) |

**Swap etkinliği eşiği** (`swap_activity_pages_s`, kural: Bellek baskısı olasılığı)

| Değer | olağan kullanım (30 dk) |
|---|---|
| 400 sayfa/sn | 0 |
| 200 sayfa/sn | 0 |
| 100 sayfa/sn **(varsayılan)** | 0 |
| 50 sayfa/sn | 0 |
| 25 sayfa/sn | 0 |

**Major page-fault eşiği** (`major_faults_s`, kural: Bellek baskısı olasılığı)

| Değer | olağan kullanım (30 dk) |
|---|---|
| 400 /sn | 0 |
| 200 /sn | 0 |
| 100 /sn **(varsayılan)** | 0 |
| 50 /sn | 0 |
| 25 /sn | 0 |

**Yüksek CPU eşiği** (`cpu_high_pct`, kural: Kalıcı CPU yoğunluğu)

| Değer | olağan kullanım (30 dk) |
|---|---|
| %95 | 0 |
| %90 | 0 |
| %85 **(varsayılan)** | 0 |
| %80 | 0 |
| %75 | 0 |
| %70 | 0 |
| %60 | 0 |

**Eşik üstü örnek oranı** (`cpu_min_fraction`, kural: Kalıcı CPU yoğunluğu)

| Değer | olağan kullanım (30 dk) |
|---|---|
| 1 | 0 |
| 0,9 | 0 |
| 0,8 **(varsayılan)** | 0 |
| 0,7 | 0 |
| 0,6 | 0 |
| 0,5 | 0 |

**Disk artış katsayısı** (`disk_ratio`, kural: Disk G/Ç etkinliği anomalisi)

| Değer | olağan kullanım (30 dk) |
|---|---|
| 6 × | 0 |
| 4 × | 0 |
| 3 × **(varsayılan)** | 0 |
| 2 × | 0 |
| 1,5 × | 0 |

**Disk mutlak alt sınır** (`disk_min_throughput_mib_s`, kural: Disk G/Ç etkinliği anomalisi)

| Değer | olağan kullanım (30 dk) |
|---|---|
| 50 MiB/sn | 0 |
| 20 MiB/sn | 0 |
| 10 MiB/sn | 0 |
| 5 MiB/sn **(varsayılan)** | 0 |
| 2 MiB/sn | 0 |
| 1 MiB/sn | 0 |

**Disk meşguliyet eşiği** (`disk_busy_pct`, kural: Disk G/Ç etkinliği anomalisi)

| Değer | olağan kullanım (30 dk) |
|---|---|
| %95 | 0 |
| %90 | 0 |
| %80 **(varsayılan)** | 0 |
| %70 | 0 |
| %60 | 0 |
| %50 | 0 |

#### Öneriler

| Parametre | Kural | Mevcut | Önerilen | Gerekçe |
|---|---|---|---|---|
| `mem_available_warn_pct` | Bellek baskısı olasılığı | %10 | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; ancak bir adım daha duyarlı değer uyarı üretiyor (sınırda). |
| `swap_activity_pages_s` | Bellek baskısı olasılığı | 100 sayfa/sn | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 2 adım daha duyarlı değerde de sessiz. |
| `major_faults_s` | Bellek baskısı olasılığı | 100 /sn | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 2 adım daha duyarlı değerde de sessiz. |
| `cpu_high_pct` | Kalıcı CPU yoğunluğu | %85 | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 4 adım daha duyarlı değerde de sessiz. |
| `cpu_min_fraction` | Kalıcı CPU yoğunluğu | 0,8 | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 3 adım daha duyarlı değerde de sessiz. |
| `disk_ratio` | Disk G/Ç etkinliği anomalisi | 3 × | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 2 adım daha duyarlı değerde de sessiz. |
| `disk_min_throughput_mib_s` | Disk G/Ç etkinliği anomalisi | 5 MiB/sn | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 2 adım daha duyarlı değerde de sessiz. |
| `disk_busy_pct` | Disk G/Ç etkinliği anomalisi | %80 | değişmez | Varsayılan değer olağan kullanımda yanlış pozitif üretmiyor; 3 adım daha duyarlı değerde de sessiz. |

Bu kayıtlara göre varsayılan eşiklerde değişiklik önerilmiyor.
