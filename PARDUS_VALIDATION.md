# Pardus Doğrulama Durumu (Aşama 2 özeti)

Bu belge Aşama 2 teslimi için Pardus doğrulamasının **durumunu** özetler. Ayrıntılı kabul
listesi ve sonuçlar ekibin kayıt belgelerindedir:
- [docs/PARDUS_DOGRULAMA.md](docs/PARDUS_DOGRULAMA.md): Madde madde kabul listesi; konteyner
  sonuçları ve VM'de yapılacaklar.
- [docs/TEST_RAPORU.md](docs/TEST_RAPORU.md): CI test kaydı.
- `scripts/pardus_kabul.py`: Listenin otomatik maddelerini tek komutla çalıştırır.

## 1. Özet

| Katman | Durum | Kanıt |
|---|---|---|
| **Resmî Pardus 25.1 Docker imajı** (`pardus/yirmibes:1`, kullanıcı alanı) | **PASS** | GitHub Actions `ci.yml`, "Pardus 25.1 kapsayıcısı" işi; aşağıdaki doğrulanmış koşular |
| **Resmî Pardus 25.2 Docker imajı** (`pardus/yirmibes:latest`) | **PASS** | Aynı iş akışı, "Pardus 25 (son) kapsayıcısı" işi |
| **35 dk uzun koşu** (Pardus 25.1 imajı) | **PASS** | `uzun-kosu.yml` |
| **Temiz Pardus 25.1 XFCE VM, son kod** (gerçek çekirdek + masaüstü) | **PASS** (23 GEÇTİ, 0 KALDI; 460/460 test; 6 elle denenen madde başarılı) | docs/PARDUS_SONUCLARI.md (5.12.2026); bkz. §4 |
| Temiz Pardus 25.1 XFCE VM, önceki kod | **PASS** (23 GEÇTİ, 0 KALDI; 417/417 test) | Git geçmişi `365b7fa` (1.12.2026) |
| **Son entegrasyon kodu** (`c1a9128`, 5.12.2026; 454 test) | **PASS** (Pardus 25.1/25.2 kapsayıcıları: 454 passed; kabul 19 GEÇTİ, 0 KALDI) | CI 47496360075; bkz. §4 |
| **Son kod** (`a87d3cd`, Windows düzeltmesi; 459 test) | **PASS** (Pardus 25.1/25.2 kapsayıcıları: 459 passed; kabul 19 GEÇTİ, 0 KALDI); VM'de **PASS** (5.12.2026) | CI 47498203642; bkz. §4 |

**Konteyner neyi kanıtlar:**
- Paket adları ve kurulumun (seçenek A ve `.deb`) Pardus deposuyla çalıştığını.
- Pardus'un Python/PySide6/psutil sürümleriyle (3.13.5 / 6.8.2.1 / 7.0.0) bütün testlerin geçtiğini.
- Uygulamanın standart kullanıcıyla çalıştığını, ağ bağlantısı kurmadığını ve dosya bırakmadığını.
- Performans hedeflerini.

**Neyi kanıtlamaz:**
- Çekirdek GitHub sunucusunundur; PSI ve disk aygıtları Pardus çekirdeğinde farklı olabilir.
- Masaüstü oturumu yoktur. XFCE menüsü, tema, gerçek pencere yöneticisi ve gerçek kullanımla
  kalibrasyon VM gerektirir.

## 2. Doğrulanmış CI koşuları

Aşağıdaki değerler GitHub Actions iş günlüklerinden okunarak doğrulandı (27.11.2026).

| Koşu | Commit | İş | Sonuç |
|---|---|---|---|
| CI 45783157502 | `a718982` (`main`) | Pardus 25.1 kapsayıcısı | Python 3.13.5, PySide6 6.8.2.1, psutil 7.0.0 · **316 passed** · `validate_metrics` 10 örnek · GUI'siz %0,08 CPU / 17,9 MiB, GUI %0,87 CPU / 75,1 MiB, en uzun olay döngüsü aralığı 23 ms (0/2995 > 100 ms) · `.deb` apt ile kuruldu ve kaldırıldı · kabul betiği **19 GEÇTİ, 0 KALDI**, 3 atlandı, 8 manuel, 1 bilgi |
| CI 45783157502 | `a718982` | Pardus 25 (son), Ubuntu py3.9/3.13, Windows | Hepsi başarılı |
| Uzun koşu 45781589969 | `6001693` (`main`) | Pardus 25.1, 35 dk canlı izleme | Tampon en çok 901 örnek (kapasite 1801), RSS 31. dk 53,0 MiB → 35. dk 53,1 MiB |
| CI 45968920157 | `4e5eb3b` (`asama2-teslim`, birleşmiş) | Pardus 25.1 ve 25 (son) kapsayıcıları, Ubuntu, Windows | Hepsi başarılı. Pardus 25.1: **326 passed**, kabul **19 GEÇTİ, 0 KALDI**. GUI'siz %0,10 CPU / 18,6 MiB; GUI %0,93 / 75,1 MiB, en uzun aralık 25 ms |
| CI 46545655258 | `41bab49` (`yusuf/ui-pardus`, 1.12.2026) | Pardus 25.1 ve 25 (son) kapsayıcıları, Ubuntu py3.9/3.13, Windows | Hepsi başarılı (3.12.2026'da iş günlüklerinden okundu). Pardus 25.1 ve 25 (son): **417 passed**; kabul **19 GEÇTİ, 0 KALDI** (3 atlandı, 8 manuel, 1 bilgi); `.deb` apt ile kuruldu ve kaldırıldı. GUI'siz %0,08 CPU / 18,4 MiB; GUI %0,84 / 75,2 MiB, en uzun aralık 21 ms (0/2980 > 100 ms). Ubuntu: 417 passed. Windows: 408 passed, 9 skipped |

| CI 47496360075 | `c1a9128` (`final-integration`, 5.12.2026) | Pardus 25.1 ve 25 (son) kapsayıcıları, Ubuntu py3.9/3.13, Windows | Pardus ve Ubuntu başarılı (5.12.2026'da iş günlüklerinden okundu). Pardus 25.1 ve 25 (son): **454 passed**; kabul **19 GEÇTİ, 0 KALDI** (3 atlandı, 8 manuel, 1 bilgi); `.deb` apt ile kuruldu ve kaldırıldı. Pardus 25.1: GUI'siz %0,10 CPU / 18,7 MiB; GUI %0,77 / 75,6 MiB, en uzun aralık 22 ms (0/2976 > 100 ms). Ubuntu: 454 passed. **Windows: 1 failed** (`test_tile_value_shrinks_to_fit`), 444 passed, 9 skipped → `a87d3cd` ile düzeltildi |
| CI 47498203642 | `a87d3cd` (5.12.2026) | Pardus 25.1 ve 25 (son) kapsayıcıları, Ubuntu py3.9/3.13, Windows | **Hepsi başarılı** (iş günlüklerinden okundu). Pardus 25.1 ve 25 (son): **459 passed**; kabul **19 GEÇTİ, 0 KALDI**; `.deb` apt ile kuruldu ve kaldırıldı. Pardus 25.1: GUI'siz %0,13 CPU / 18,7 MiB; GUI %0,86 / 75,7 MiB, en uzun aralık 21 ms (0/3008 > 100 ms). Ubuntu: 459 passed. Windows: 450 passed, 9 skipped |

`41bab49` ile `final-integration`'ın başlangıç commit'i `e79c4cf` arasında kodda fark yoktur
(`e79c4cf` yalnızca `main`'deki bir belge düzeltmesini ekler).

## 3. VM doğrulamasını yinelemek için adımlar (1.12.2026'da yapıldı)

1. Pardus 25.1 XFCE ISO'su ile VM kurun (öneri: 2 vCPU, 4 GiB RAM, swap açık). Sudo yetkisi
   olmayan bir test kullanıcısı açın.
2. Kurulum ([docs/KURULUM.md](docs/KURULUM.md) veya `.deb`):
   ```bash
   sudo apt update && sudo apt install -y git python3 python3-psutil \
        python3-pyside6.qtcore python3-pyside6.qtgui python3-pyside6.qtwidgets python3-pytest
   git clone https://github.com/Eren-Can-Donertas/PardusInsight.git && cd PardusInsight
   ```
3. XFCE oturumunda standart kullanıcıyla, otomatik maddeler ve 30 dk kalibrasyon kaydı:
   ```bash
   python3 scripts/pardus_kabul.py --gui --kalibrasyon-suresi 1800 \
       --kayit-klasoru docs/kayitlar --cikti docs/PARDUS_SONUCLARI.md
   ```
4. Raporun "MANUEL" olarak listelediği elle kontroller: venv kurulumu, XFCE menüsünden açılış,
   htop karşılaştırması, 60 sn etkileşimde takılma olmaması, LibreOffice'te CSV, 30 dk olağan
   kullanımda yanlış pozitif kaydı, koyu tema, kalibrasyon. Konteynerde atlanan grafik oturum
   maddelerini (4.1b, 5.9) de VM'de çalıştırın.
5. Sonuçları `docs/PARDUS_SONUCLARI.md` olarak commit'leyin. Teknik raporun 12. ve 13.
   bölümlerine VM sonuçlarını ekleyin; mümkünse
   `python3 scripts/capture_screenshots.py ekran/` ile XFCE ekran görüntülerini alın.

## 4. Son kodun (`final-integration`) Pardus durumu

3 Aralık 2026'daki son entegrasyon incelemesinde 14 hata grubu düzeltildi ve 37 regresyon testi
eklendi (teknik rapor §9.5; commit `c1a9128`). Windows CI'da bulunan yazı taşması `a87d3cd` ile
düzeltildi ve 5 test daha eklendi (toplam 459). Durum:

| Ortam | Durum |
|---|---|
| Geliştirme makinesi (Ubuntu 24.04, Python 3.12.3, PySide6 6.12.0, psutil 7.2.2) | **PASS**: 459/459 test (`a87d3cd`), ruff ve mypy temiz, 60 sn performans, kabul betiğinin yerel koşusu (Pardus'a özgü maddeler bu makinede anlamlı değildir) |
| Teslim ZIP'inden temiz kurulum (aynı makine, yeni sanal ortam, PySide6 6.12.1) | **PASS**: 459/459 |
| Resmî Pardus 25.1/25.2 kapsayıcıları (CI) | `c1a9128`: **PASS** (454 passed). `a87d3cd`: **PASS** (459 passed); ikisinde de kabul 19 GEÇTİ / 0 KALDI |
| Temiz Pardus 25.1 XFCE VM (5.12.2026; ZIP'ten, paketler kaldırılıp README izlenerek) | **PASS**: 459/459, test güçlendirmesinden sonra 460/460; kabul betiği (`--gui --uzun --kalibrasyon-suresi 1800`) 23 GEÇTİ / 0 KALDI; 6 elle denenen madde başarılı; gerçek yük denemesi doğru (docs/TEST_RAPORU.md §9) |

`a87d3cd` yalnızca arayüzdeki özet kutucuğunun metin sığdırmasını değiştirir; ölçüm ve analiz koduna
dokunmaz.

Değişiklikler yeni bağımlılık eklemez. `/proc` okumasına etkileri yalnızca zaman kaynağı
(`CLOCK_BOOTTIME`) ve süreç adı temizliğidir. 5 Aralık'taki VM koşusu bunu ölçümle doğruladı.

**Teslimden önce önerilen (kullanıcı onayıyla):**
1. ~~Son kod için CI'ın bütün işlerinin yeşil olduğunu kontrol edin~~ (yapıldı: CI 47498203642, Windows
   dahil). Belge commit'leri gönderildikten sonra PR #3'ü birleştirin.
2. ~~Pardus 25.1 XFCE VM'de son kodla `pytest` ve `pardus_kabul.py --gui`~~ (yapıldı, 5 Aralık:
   docs/PARDUS_SONUCLARI.md ve teknik rapor §13 güncellendi).
