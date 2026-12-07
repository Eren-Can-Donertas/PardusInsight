# Test Raporu (son sürüm)

Bu belge nihai teslim için test ve ölçüm sonuçlarını özetler. Ayrıntılı ekip kaydı (test envanteri,
mutasyon denemeleri, önceki kod incelemeleri, Pardus kapsayıcısı tabloları):
[docs/TEST_RAPORU.md](docs/TEST_RAPORU.md). Pardus doğrulama durumu:
[PARDUS_VALIDATION.md](PARDUS_VALIDATION.md). Son entegrasyonun bulgu listesi: teknik rapor §9.5.

**Tarih:** 3 Aralık 2026, son güncelleme 5 Aralık · **Kod:** `main` (`191965f`: son entegrasyon `c1a9128`,
Windows düzeltmesi `a87d3cd`) + `yusuf/son-dogrulama` (iki test güçlendirmesi, teslim betiği; uygulama kodu aynı).

**Sonuç etiketleri:**
- **PASS:** gerçekten çalıştırıldı ve geçti.
- **NOT RE-RUN:** daha önceki kodla geçti; son kodla yeniden çalıştırılmadı.
- **NOT TESTED:** hiç çalıştırılmadı.

Ortamlar ayrı tutulur:
- **dev** = geliştirme makinesi: Ubuntu 24.04.4, çekirdek 7.0.0-44, Intel i7-13620H (16 mantıksal
  CPU), ~450 süreç.
- **P-kap** = resmî Pardus Docker imajında CI.
- **VM** = temiz Pardus 25.1 XFCE sanal makinesi (1 Aralık'ta önceki kodla, 5 Aralık'ta son kodla).

## 1. Otomatik testler

| # | Ortam ve kod | Python / PySide6 / psutil | Sonuç |
|---|---|---|---|
| 1 | dev, **son kod** (`a87d3cd`) | 3.12.3 / 6.12.0 / 7.2.2 | **PASS: 459 passed**, 0 failed, 0 skipped (41 sn) |
| 1b | dev, son kod, **Windows yazı tipi benzetimi** (`QT_QPA_PLATFORM=minimal`): `test_final_regressions.py`, `test_ui_export_regressions.py`, `test_gui.py` | aynı | PASS: 120 passed. **Benzetimdir, Windows sonucu değildir** (§1.2) |
| 2 | dev, son kod, deterministik alt küme (`-m "not linux"`) | aynı | PASS: 453 passed, 6 deselected |
| 2b | dev, son kod, **psutil ve PySide6 yok** (yalnızca pytest, ayrı sanal ortam) | 3.12.3 / — / — | PASS: 331 passed, 11 skipped (GUI ve psutil gerektiren modüller kendini atlar) |
| 3 | dev, son kod, satır kapsamı (`coverage run`) | aynı | **%95** (3766 satırın 190'ı çalışmadı); `ui/main_window.py` %96, `ui/charts.py` %93, `cli.py` %90 |
| 4 | dev, başlangıç commit'i `e79c4cf` (düzeltmelerden önce) | aynı | PASS: 417 passed |
| 5 | **Teslim ZIP'inden temiz kurulum** (Git yok, yeni sanal ortam) | 3.12.3 / **6.12.1** / 7.2.2 | **PASS: 459 passed** (§6) |
| 6 | **P-kap Pardus 25.1 ve 25.2**, CI 47496360075 (`c1a9128`, 5 Ara) | 3.13.5 / 6.8.2.1 / 7.0.0 | **PASS: 454 passed**; kabul betiği 19 GEÇTİ, 0 KALDI, 3 ATLANDI, 8 MANUEL, 1 BİLGİ; `.deb` apt ile kuruldu ve kaldırıldı |
| 7 | Ubuntu py3.9/py3.13, aynı CI koşusu | — | PASS: 454 passed (ikisi de) |
| 7b | **Windows** (Python 3.13, PySide6 6.12.1), aynı CI koşusu | — | **FAIL**: 1 failed (`test_tile_value_shrinks_to_fit`), 444 passed, 9 skipped → `a87d3cd` ile düzeltildi |
| 7c | **Bütün işler, CI 47498203642** (`a87d3cd`, 5 Ara) | Pardus: 3.13.5 / 6.8.2.1 / 7.0.0 | **PASS**: Pardus 25.1 ve 25.2 459 passed, kabul 19 GEÇTİ / 0 KALDI, `.deb` apt ile kuruldu/kaldırıldı; Ubuntu py3.9/3.13 459 passed; **Windows (PySide6 6.12.1) 450 passed, 9 skipped** |
| 8 | P-kap ve Ubuntu/Windows, CI 46545655258 (`41bab49`, 1 Ara; önceki kod) | 3.13.5 / 6.8.2.1 / 7.0.0 | PASS: 417 passed; Windows 408 passed + 9 skipped |
| 9 | VM, sistem paketleri (1 Ara, önceki kod) | 3.13.5 / 6.8.2.1 / 7.0.0 | PASS: 417 (ekip kaydı) |
| 10 | **VM, son kod** (5 Ara; teslim ZIP'inden, paketler kaldırılıp README 4.1 ile yeniden kuruldu) | 3.13.5 / 6.8.2.1 / 7.0.0 | **PASS: 460 passed** (güçlendirmeden önce 459); kabul betiği **23 GEÇTİ, 0 KALDI**, 6 elle denenen madde başarılı (docs/TEST_RAPORU.md §9) |
| 10b | VM, son kod, sanal ortam (README 4.2) | 3.13.5 / 6.12.1 / 7.2.2 | PASS: 459 passed (güçlendirmeden önce) |
| 11 | dev, son kod + test güçlendirmesi (5 Ara) | 3.12.3 / 6.12.0 / 7.2.2 | **PASS: 460 passed**; kapsam %95; ruff 0.17.6 ve mypy 2.4.1 temiz |

Test sayısının gelişimi: ilk sürüm 116 → `main` 316 → birleşmiş Aşama 2 dalı 329 → `yusuf/ui-pardus`
ile 417 → son entegrasyon **454** (+37) → Windows düzeltmesi **459** (+5) → mutasyon denemesinde bulunan
test boşluğu **460** (+1; ayrıca bir test güçlendirildi).

### 1.1 Son entegrasyonda eklenen testler (37 + 5)

| Dosya | Yeni test | Sınanan düzeltme |
|---|---|---|
| `test_final_regressions.py` (yeni) | 17 | Kodlanamayan süreç adları; dışa aktarmada beklenmeyen hatalar; aşırı değerli kayıt; kayıt boyutu/örnek sınırı; Türkçe sıralama; grafik ekseni; boş disk ekseni; kayıt kaynağı etiketi; başarısız `--replay`; "Durum" sıralaması; seçim kaldırma; küçük ekran yerleşimi; kutucuk değeri |
| `test_cli_safety.py` | 7 | Pozitif olmayan/NaN `--ticks`/`--duration` (5); uyarı CSV hedefinin ön denetimi; `--speed` ile planlanan süre |
| `test_config.py` | 8 | Sonlu olmayan/aşırı büyük sayılar (6); kısmi taban uyarısı; `analysis.sample_interval_s` uyarısı |
| `test_rules.py` | 2 | Eşiğe yakın değerlerin gösterimi; ondalıklı eşikler |
| `test_calibration.py` | 2 | Güvenlik adımının beklenen yoğun kaydı kaçırmaması; çıktı yolunun ön denetimi |
| `test_engine.py` | 1 | Canlı aralık büyütülünce yanlış "yetersiz veri" olmaması |
| `test_final_regressions.py` (Windows düzeltmesi, `a87d3cd`) | 5 | Normal yazı boyutunda da sığmayan kutucuk değerinin "…" ile kısaltılması ve yer açılınca geri gelmesi; dört çağrı sırası (`set`/`resize`/`show`). Kutucuk, uygulamadaki gibi ızgarada (Ignored) yerleştirilir |

**Regresyon disiplini:** Her yeni test, ilgili düzeltmesi geri alınmış kodun bir kopyasında
çalıştırıldı ve başarısız oldu. `c1a9128`'in 37 testi: `test_final_regressions.py` 17/17; `test_config.py`,
`test_cli_safety.py` ve `test_calibration.py` 17/17 (`--duration nan` testi eski kodda hiç
bitmedi, ayrıca durduruldu); `test_rules.py` 2/2; `test_engine.py` 1/1. `a87d3cd`'nin 5 testi:
Windows yazı tipi benzetiminde eski kodda kutucuk testlerinin 6'sı (mevcut test dahil) düştü (§1.2). Ayrıca UI incelemesindeki 10 bulgunun tamamı, inceleme betikleriyle son kodda yeniden
denendi ve artık oluşmuyor.

Bilinçli olarak düzeltilmeyen bulgu: Süreç CPU yüzdesi, süreç ilk kez görüldüğü taramada 0
gösterilir (psutil ilk çağrıda referans alır). Bilinen sınırlama olarak raporlandı (rapor §16).

### 1.2 Windows CI hatası ve platform benzetimi

CI 47496360075'te (`c1a9128`) yalnızca Windows işi düştü: `test_tile_value_shrinks_to_fit`,
`assert 144 <= (123 - 20)`. Qt'nin offscreen eklentisi Windows'ta yazı tipi dosyası bulamayınca her
karakteri yazı boyutu genişliğinde çizen yedek motoru kullanır: "109,1 MiB/sn" = 12 karakter × 12 px.
Küçültme döngüsü doğru çalışıyordu ama normal yazı boyutunda durduğu için değer yine taşıyordu. Düzeltme
(`a87d3cd`, `SummaryTile`): normal boyutta da sığmayan değer "…" ile kısaltılır, tamamı ipucunda ve
erişilebilirlik açıklamasında kalır; genişlik yerleşimin gerçek kenar boşluklarından hesaplanır.

Windows'ta doğrudan test yapılamadı. Aynı yedek yazı tipi motorunu kullanan `QT_QPA_PLATFORM=minimal`
ile Linux'ta benzetildi: hata eski kodda aynı biçimde oluştu (`192 <= 128`), eski kodda kutucuk
testlerinin 6'sı düştü, yeni kodda üç GUI test dosyasının 120 testi geçti. **Bu benzetim gerçek Windows
sonucunun yerine geçmez;** asıl kanıt düzeltmenin CI koşusudur (47498203642): Windows'ta 450 passed,
9 skipped (Linux'a özgü testler), 0 failed.

## 2. Statik denetim (dev, son kod)

| Araç | Sonuç |
|---|---|
| ruff 0.15.17 (`ruff check .`, E/F/W/B, satır 100) | **All checks passed** |
| mypy 2.4.1 (`pardusinsight/` ve `scripts/build_submission.py`) | **No issues found in 35 source files** |

## 3. Senaryo ve uçtan uca testler

8 sentetik senaryonun tamamı beklenen sonucu verdi (`test_scenarios_service.py`, 33 test): demo,
cpu, memory, disk uyarı üretir; cpu_spikes, memory_low_quiet, disk_steady, normal uyarı üretmez.
Senaryolar sentetiktir; gerçek yükle deneme VM'de yapıldı (rapor §13.4).

### 3.1 Kabul betiği, geliştirme makinesinde (son kod)

`python3 scripts/pardus_kabul.py --uzun` (Pardus için yazılmıştır; burada son kodun betik maddelerini
çalıştırmak için kullanıldı, **Pardus doğrulaması değildir**): 19 GEÇTİ, 2 KALDI, 1 ATLANDI, 8 MANUEL,
1 BİLGİ. KALDI olan iki madde ortamdan kaynaklanır:
- **1.1:** Ubuntu 24.04 deposunda `python3-pyside6.qtwidgets` paketi yoktur (Pardus/Debian 13'te vardır).
- **5.9:** Bu GNOME masaüstünde PyPI'den kurulan PySide6 6.12, tek satırlık bir `QApplication`'da
  bile (`xcb` ve `wayland`, PardusInsight kodu olmadan) `GLib-GIO-ERROR … 'antialiasing'` hatasıyla
  çekirdek döküyor. Bu yüzden geliştirme makinesindeki GUI ölçümleri offscreen'dir. Madde 5.9,
  1 Aralık'ta Pardus 25.1 XFCE VM'de geçmişti. Belirti `docs/KURULUM.md` sorun giderme tablosuna eklendi.

## 4. Performans (Aşama 1 hedefleri: CPU < %5, RAM < 200 MiB, 60 sn yanıt veren GUI)

`scripts/perf_check.py`, 2 sn aralık, 60 sn. CPU tek çekirdek = %100. **Normal izleme** (pencere
açık, etkileşim yok) ile **kesintisiz etkileşim** ayrı senaryolardır.

| Ortam | Senaryo | Ort. CPU | RSS en yüksek | GUI olay döngüsü | Hedef |
|---|---|---|---|---|---|
| dev, son entegrasyon kodu (3 Ara) | GUI'siz | %1,85 | 19,7 MiB | — (tur medyanı 36,8 ms, en uzun 47 ms) | PASS |
| | GUI (offscreen), normal izleme | %2,55 | 82,1 MiB | en uzun 24 ms; 0/3005 > 100 ms | PASS |
| | 35 dk canlı izleme (kabul betiği 4.2) | — | 55,1 → 55,3 MiB (31. → 35. dk; artış 168 KiB); tampon ≤ 901 örnek (kapasite 1801) | — | PASS |
| dev, birleşmiş kod (27 Kas) | GUI'siz | %1,75 | 19,7 MiB | — | PASS |
| | GUI (offscreen), normal izleme | %3,15 | 82,2 MiB | en uzun 27 ms | PASS |
| P-kap 25.1 (`c1a9128`, 4 CPU, 5 Ara) | GUI'siz | %0,10 | 18,7 MiB | — | PASS |
| | GUI (offscreen), normal izleme | %0,77 | 75,6 MiB | en uzun 22 ms; 0/2976 > 100 ms | PASS |
| P-kap 25.1 (`41bab49`, 4 CPU, 1 Ara) | GUI'siz | %0,08 | 18,4 MiB | — | PASS |
| | GUI (offscreen), normal izleme | %0,84 | 75,2 MiB | en uzun 21 ms; 0/2980 > 100 ms | PASS |
| **VM, son kod** (2 vCPU, 5 Ara, temiz oturum) | GUI'siz | %0,87 | 19,3 MiB | — (tur medyanı 16,4 ms) | PASS |
| | GUI, normal izleme | %2,43 | 98,3 MiB | en uzun 23 ms; 0/3023 > 100 ms | PASS |
| | GUI, **kesintisiz etkileşim** (~52 sn, 3 ölçüm) | **%4,04 / %4,37 / %6,33** | 99,3 / 99,2 / 100,0 MiB | en uzun 43 / 47 / 44 ms; 100 ms'yi aşan yok | CPU hedefi **1 ölçümde aşıldı** |
| | 35 dk canlı izleme (kabul 4.2) | — | 54,5 → 54,6 MiB (31. → 35. dk; artış 84 KiB) | tampon ≤ 901 örnek | PASS |
| VM, önceki kod (2 vCPU, 1 Ara, ekip kaydı) | GUI'siz | %1,05 | 22,5 MiB | — | PASS |
| | GUI, normal izleme | %2,68 | 99,6 MiB | en uzun 35 ms; 0/3016 > 100 ms | PASS |
| | GUI, **kesintisiz etkileşim** (~52 sn) | **%6,48** | 100,3 MiB | en uzun 45 ms; 0/2991 > 100 ms | CPU hedefi **aşıldı** |
| | 35 dk canlı izleme | — | 54,9 → 55,0 MiB (31. → 35. dk) | tampon ≤ 901 örnek | PASS |

`a87d3cd` yalnızca özet kutucuğunun metin sığdırmasını değiştirir; ölçüm döngüsünü etkilemediği için
performans yeniden ölçülmedi. Değerler ortamlar arasında karşılaştırılmamalıdır: maliyetin çoğu süreç taramasıdır (P-kap'ta çok
az süreç vardır) ve offscreen ekran gerçek pencere yöneticisinden ucuzdur.

## 5. Güvenlik

`tests/test_cli_safety.py` paketin tüm kaynağını AST ile tarar (süreç denetimi, ağ, kabuk, dosya
yazma kipleri, kalıcı ayar, yetki yükseltme dizgileri; dolaylı çağrı biçimleri dahil). Denetleyici
ihlal ve izinli örneklerle sınanır. Ek olarak: açık istek olmadan dosya yazılmaması, raporda
kullanıcı/makine adı bulunmaması, CSV formül koruması, bozuk/kötü niyetli kayıt dosyalarının
yalnızca `ReportError` üretmesi (NaN/sonsuz, |x| > 1e18, 256 MiB ve 100.000 örnek sınırları),
UTF-8 olmayan süreç adlarının dışa aktarmayı bozmaması. Teslim ZIP'i ayrıca gizli anahtar, belirteç
ve kişisel yol için tarandı: bulgu yok.

## 6. Teslim paketi (ZIP)

`scripts/build_submission.py` yalnızca `git ls-files` ile izlenen dosyaları alır. Aşağıdaki tablo
5 Aralık'taki son denemedir: ZIP, belge commit'inin içeriğiyle (commit öncesi, aynı içerik) üretilip
yeni klasörde kuruldu; commit'ten sonra yeniden üretildi ve denetimler tekrarlandı.

`scripts/build_submission.py` yeniden üretilebilir arşiv üretir: üyelerin zaman damgası HEAD
commit'inin zamanıdır, izinler Git'in çalıştırma bitinden gelir (0755/0644). Aynı commit'ten her
derleme bayt bayt aynı ZIP'i verir; SHA-256 bu yüzden `git checkout <commit> && python3
scripts/build_submission.py && sha256sum dist/PardusInsight.zip` ile doğrulanabilir. Bir commit kendi
SHA'sını ve kendisinden üretilen ZIP'in SHA-256'sını içeremeyeceği için iki değer bu belgede değil,
teslim notunda verilir.

| Kontrol | Sonuç |
|---|---|
| Betiğin kendi denetimi (yapı, yasak dosyalar, geliştirici belgeleri, **bütün Markdown belgelerinin bağlantıları**, VIDEO_LINK) | PASS. 5 Aralık'a kadar yalnızca kökteki README denetleniyordu; `source_code/README.md`'deki 7 kırık bağlantı (yalnızca Git'teki belgeler) bu yüzden kaçmıştı. Betik artık bunları ZIP'teki kopyada düz metne çevirir ve bütün belgeleri denetler |
| Kök yapı | `source_code/`, `README.md`, `technical_report.pdf`, `VIDEO_LINK.txt` |
| Dosya sayısı | 101 (98 `source_code/` + 3 kök dosya); 1499,6 KiB sıkıştırılmış, 6482,4 KiB açılmış; `unzip -t`: hata yok |
| Eksik / fazla dosya (`git ls-files` − geliştirici belgeleri − `report/` ile karşılaştırma) | PASS: eksik yok, fazla yok |
| `.git`, `.venv`, `__pycache__`, `.pytest_cache`, günlük, anahtar dosyası | PASS: yok |
| Gizli anahtar / belirteç / kişisel yol taraması (metin dosyaları) | PASS: bulgu yok |
| `unzip` → yeni klasör (Git yok) → `python3 -m venv .venv` → `pip install -r requirements-dev.txt` (README §4.2) | PASS (PyPI: PySide6 6.12.1, psutil 7.2.2, pytest 9.2.0) |
| `python -m pytest -q` (ZIP'ten) | **PASS: 459 passed** (5 Aralık sabahki ZIP). Son kodun ZIP'i Pardus VM'de README izlenerek kuruldu: 459, test güçlendirmesinden sonra **460 passed** (§1 #10) |
| `--headless --replay scenarios/demo.json` | PASS: 251 örnek, 3 uyarı, sentetik veri başlığı |
| `--headless --duration 6 --export-csv … --export-json …` (canlı) | PASS: 4 örnek; JSON `source: linux` |
| `python scripts/build_deb.py` (ZIP'ten) | PASS: 50 dosya, 196,5 KiB; repodan derlenenle aynı SHA-256; Depends python3 (≥ 3.9), python3-psutil (≥ 5.9), python3-pyside6.* (≥ 6.5) |
| `pip install .` → `pardusinsight --version` | PASS: `PardusInsight 0.1.0` |
| SHA-256 (`dist/PardusInsight.zip`) | Teslim notunda (yukarıya bakın); 3 Aralık ara derlemesinin değeri artık geçerli değildir |
| Durum | **Nihai teslim**: `VIDEO_LINK.txt` = https://youtu.be/xOG3ErNgcb4 (7 Aralık) |

## 7. Doğrulanmayanlar

| Konu | Durum |
|---|---|
| Kural/motor mutasyon denemesi (23 mutant) | Ekip kaydı; son kodla yeniden üretilmedi. Arayüz/dışa aktarma denemesi (36 mutant) son kodda tekrarlandı: 34/36 → testler güçlendirildi → **36/36** |
| Gerçek bellek baskısı altında bellek kuralı | NOT TESTED (pozitif örnekler sentetik) |
| Gerçek donanım (VM dışı), yüksek DPI, GNOME/Wayland | NOT TESTED (GNOME'da PyPI Qt'si ortam nedeniyle açılmıyor, §3.1) |
| Demo videosu | Eklendi: https://youtu.be/xOG3ErNgcb4 (erişim denetlendi; süre ve içerik ekipçe kontrol edilmeli) |
