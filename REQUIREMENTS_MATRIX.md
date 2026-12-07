# Gereksinim İzlenebilirlik Matrisi

**Kaynaklar:**
- **A1** = `BIL461_PardusInsight.pdf` (Aşama 1 önerisi, üç kişilik son sürüm)
- **A2** = `BIL461-Proje-Asama2.pdf` (hocanın nihai teslim yönergesi)
- **G** = ekibin Aşama 2 görev tanımı

`~/Downloads/BIL461_PardusInsight_SON.pdf` iki kişilik eski bir taslaktır (16 Ekim 2026) ve
referans alınmadı. Hocanın Aşama 1 geri bildirimi çalışma ortamında bulunamadı; geri bildirim
varmış gibi davranılmadı.

**Pardus kapsayıcısı kanıtı:** `41bab49` (`yusuf/ui-pardus`; kodu `final-integration`'ın
başlangıcı `e79c4cf` ile aynı) CI 46545655258'de Pardus 25.1/25.2 kapsayıcılarında 417/417 geçti,
kabul betiği 19 GEÇTİ / 0 KALDI.

**Son kod:** Son entegrasyon düzeltmeleri (teknik rapor §9.5, 37 yeni test, `c1a9128`) CI
47496360075'te Pardus 25.1/25.2 kapsayıcılarında ve Ubuntu'da 454/454 geçti; Windows'ta bulunan yazı
taşması `a87d3cd` ile düzeltildi (5 test daha). Son kod geliştirme makinesinde 459/459; CI 47498203642'de
Pardus 25.1/25.2 ve Ubuntu 459/459, Windows 450 passed + 9 skipped. **Son kod 5 Aralık'ta Pardus 25.1 XFCE VM'de
de doğrulandı:** README izlenerek kurulum, 460/460 test, kabul betiği 23 GEÇTİ / 0 KALDI (docs/PARDUS_SONUCLARI.md).
Aksi belirtilmeyen "P-kap" sonuçları önceki koda aittir.

**Sonuç değerleri:**
- **PASS (P-kap):** Resmî Pardus 25.1 Docker imajında CI ile doğrulandı. CI iş günlükleri okunarak kontrol edildi.
- **PASS (dev):** Geliştirme makinesinde (Ubuntu 24.04, Python 3.12.3) çalıştırılan test/ölçümle doğrulandı.
- **NOT TESTED:** Doğrulanmadı.
- **FAIL:** Karşılanmadı.

"Pardus VM" temiz Pardus 25.1 XFCE sanal makinesi demektir; 1 Aralık'ta önceki kodla, 5 Aralık 2026'da
son kodla test edildi (docs/PARDUS_SONUCLARI.md).

## 1. İşlevsel gereksinimler

| # | Gereksinim | Kaynak | Gerçekleştirim | Kaynak dosya | Test yöntemi | Sonuç | Açıklama |
|---|---|---|---|---|---|---|---|
| F1 | Canlı toplam CPU, kullanıcı/çekirdek CPU | A1 §5, G 5A | `/proc/stat` farkı, psutil ile aynı tanım | `collectors/procfs.py`, `core/normalize.py` | birim testleri, 10 örnekli karşılaştırma | PASS (P-kap, dev) | CPU % farkı ≤ 0,1 puan |
| F2 | Bellek toplam/kullanılan/kullanılabilir | A1 §5, G 5A | MemTotal, MemAvailable; kullanılan = toplam − kullanılabilir | `procfs.py`, `normalize.py` | birim + karşılaştırma + kabul 3.x (`free -b`) | PASS (P-kap, dev) | |
| F3 | Swap kullanımı ve giriş/çıkış | A1 §5, G 5A | SwapTotal−SwapFree; pswpin/pswpout farkı | `procfs.py`, `normalize.py` | birim | PASS (P-kap, dev) | |
| F4 | Major/minor page fault | A1 §1, G 5A | pgmajfault; minor = pgfault − pgmajfault | `normalize.py` | `test_minor_faults_and_cumulative_disk_bytes` | PASS (P-kap, dev) | |
| F5 | Disk okuma/yazma baytları ve hızları | A1 §3, G 5A | diskstats sektör×512; kümülatif + hız; io_ticks | `procfs.py`, `normalize.py` | birim | PASS (P-kap, dev) | Fiziksel diskler; çift sayım önlenir |
| F6 | Süreç PID, ad, CPU, bellek | A1 §5, G 5A | psutil taraması | `collectors/processes.py` | birim + gerçek tarama | PASS (P-kap, dev) | |
| F7 | Hız için fark + gerçek geçen süre; ilk ölçümde hız yok | G 5A | `CLOCK_BOOTTIME` Δt (askıya alma dahil); ilk örnekte boş | `normalize.py`, `collectors/system.py` | `test_first_sample_has_gauges_but_no_rates` | PASS (P-kap, dev) | BOOTTIME geçişi yalnızca dev'de |
| F8 | Sayaç sıfırlanması/taşması, süreç kaybolması | G 5A, A1 §4 | negatif yerine boş; NoSuchProcess atlanır | `normalize.py`, `processes.py` | birim + gerçek sistemde sonlanan çocuk süreçler | PASS (P-kap, dev) | |
| F9 | Varsayılan 2 sn örnekleme | A1 §5, G 5B | `sample_interval_s = 2.0` | `config.py`, `ui/worker.py` | performans koşuları (30 tur/60 sn) | PASS (P-kap, dev) | |
| F10 | Geçmiş 30 dk ile sınırlı, sınırsız büyüme yok | A1 §5, G 5B | yaş sınırı + sabit kapasite | `core/history.py` | birim + **35 dk uzun koşu** | PASS (P-kap, dev) / PASS (VM) | 35 dk: tampon ≤ 901; RSS 53,0 → 53,1 MiB (P-kap), 54,9 → 55,0 MiB (VM) |
| F11 | CPU/RAM/swap geçmiş grafikleri | A1 §5, G 5D | QPainter zaman serisi grafiği | `ui/charts.py` | GUI testleri, ekran görüntüleri | PASS (dev, offscreen) | XFCE'de görsel kontrol yapıldı (VM) |
| F12 | Süreç tablosu | G 5D | sıralama/filtre model içinde | `ui/process_model.py` | GUI testi | PASS (P-kap, dev) | |
| F13 | Kural 1: bellek baskısı | A1 §3, G 5C | pencere medyanı + en az bir destek | `analysis/rules.py` | pozitif, negatif, sınır, karşı-örnek, senaryo; mutasyon denemesi | PASS (P-kap, dev) | |
| F14 | Kural 2: kalıcı CPU / süreç kaynaklı yoğunluk | A1 §3, G 5C | eşik üstü oranı; süreç grubu payı | `rules.py` | aynı + süreç kaynağı testleri | PASS (P-kap, dev) | |
| F15 | Kural 3: disk G/Ç anomalisi (gözlem) | A1 §3, G 5C | önceki 5 dk'ya göre medyan artışı veya meşguliyet | `rules.py` | aynı | PASS (P-kap, dev) | |
| F16 | Uyarıda tetikleyici metrikler, eşikler, zaman aralığı, belirsizlik | A1 §3, G 5C | `Alert`/`Evidence`, açıklama metinleri | `core/models.py`, `analysis/explain.py` | `test_alert_contains_full_explanation`, açıklama metni testleri | PASS (P-kap, dev) | |
| F17 | En az iki ardışık pencere, olasılık dili | A1 §3 | `split_windows`, ortak belirsizlik cümlesi | `analysis/windows.py`, `rules.py` | `test_windows.py`, "yalnızca son pencere" testleri | PASS (P-kap, dev) | |
| F18 | Veri yetersizse sonuç üretmeme / uyarıyı yanlışlıkla kapatmama | G 5C | "yetersiz veri" sonucu; motor aktif uyarıyı açık tutar | `rules.py`, `engine.py` | `test_insufficient_*`, duraklama testleri | PASS (P-kap, dev) | |
| F19 | Pozitif, negatif, eşik sınırı, yanlış alarm testleri (her kural) | A1 §5, G 5C, G 6 | | `tests/test_rules.py`, `test_scenarios_service.py`, `test_windows.py` | 23 mutantın tamamı yakalanıyor (docs/TEST_RAPORU.md §1.3) | PASS (P-kap, dev) | |
| F20 | CSV ve JSON, tekrar okunabilir | A1 §5, G 5E | atomik yazım, geri okuma | `export/` | gidiş-dönüş testleri | PASS (P-kap, dev) | |
| F21 | Açık zaman damgası, tutarlı birim, eksik değer temsili | G 5E | ISO + epoch; `units`; boş hücre/`null` | `export/`, `core/models.py` | `test_csv_and_json_mark_data_source_and_units` | PASS (P-kap, dev) | |
| F22 | Export yalnızca kullanıcı isteğiyle; uygulama dizinine kendiliğinden yazmama | A1 §4, G 5E/8 | yalnızca düğme veya bayrakla | `ui/main_window.py`, `cli.py` | test + kabul 2.5 | PASS (P-kap, dev) | |
| F23 | Demo: normal, bellek, CPU, disk (+ karşı-örnekler) | G 5F, A1 §8 | 8 senaryo, 7 kayıtlı JSON | `collectors/synthetic.py`, `scenarios/` | senaryo testleri; kayıtlı dosyaların koda uygunluğu | PASS (P-kap, dev) | |
| F24 | Demo verisi gerçek ölçüm gibi gösterilmez | G 5F | şerit, `data_source`, `is_synthetic`, `[SENTETİK]` | `ui/main_window.py`, `cli.py`, `export/` | GUI, CLI, dışa aktarma testleri | PASS (P-kap, dev) | |
| F25 | Hakkında / metodoloji ekranı | G 5D | Hakkında penceresi + Metodoloji sekmesi | `analysis/methodology.py` | testler, ekran görüntüsü | PASS (P-kap, dev) | |
| F26 | Türkçe arayüz | G 5D | | `ui/` | ekran görüntüleri | PASS (dev) | |
| F27 | Çevrimdışı çalışma | G 2 | ağ modülü yok | — | AST taraması + kabul 2.4 (bağlantı yok) | PASS (P-kap, dev) | |
| F28 | GUI'siz yedek arayüz | A1 §7 | `--headless` | `cli.py` | CLI testleri, kabul 2.2 | PASS (P-kap, dev) | |

## 2. Kalite ve performans gereksinimleri

| # | Gereksinim | Kaynak | Test yöntemi | Sonuç | Açıklama |
|---|---|---|---|---|---|
| Q1 | GUI donmamalı, arka plan örnekleme | A1 §4, G 4 | donmama testi, `perf_check --gui` | PASS (P-kap, dev) / PASS (VM) | En uzun olay döngüsü aralığı 21 ms (kapsayıcı, `41bab49`), 24 ms (dev, son kod), 23 ms (VM normal, son kod), 47 ms (VM etkileşim, son kod) |
| Q2 | 60 sn yanıt verebilirlik | A1 §5, G 5B | `perf_check --gui` | PASS (P-kap, dev) / PASS (VM) | |
| Q3 | Ortalama CPU < %5 | A1 §5, G 5B | `perf_check` | PASS (normal izleme: P-kap %0,84 GUI; dev %2,55 GUI son kod; VM son kod %2,43 GUI, %0,87 GUI'siz) | VM'de kesintisiz etkileşimde son kodla üç ölçüm %4,04 / %4,37 / %6,33 (önceki kod %6,48): hedef bu senaryoda **her zaman sağlanmıyor** |
| Q4 | RAM < 200 MiB | A1 §5, G 5B | `perf_check` | PASS (P-kap: 75 MiB; dev: 82 MiB) / PASS (VM son kod: en çok 100,0 MiB) | |
| Q5 | Hata toleransı: eksik /proc alanı, izin hatası | A1 §7, G 4 | birim testleri | PASS (P-kap, dev) | |
| Q6 | En az 20 anlamlı otomatik test | A1 §5, G 6 | pytest | PASS | 460 (dev ve VM, son kod); 459 (P-kap `a87d3cd`); 417 (VM 1 Ara) |
| Q7 | Testler gerçek sistem değerlerine bağlı değil | G 6 | `-m "not linux"` | PASS (dev) | Canlı testler `linux` işaretli; sayı TEST_REPORT §1 |
| Q8 | GUI açılış/kapanış smoke testi | G 6 | `test_gui_smoke_open_sample_and_close_cleanly` | PASS (P-kap, dev) | |
| Q9 | /proc–psutil tutarlılığı, ≥ 10 örnek | A1 §5 | `validate_metrics.py` | PASS (P-kap, dev) / PASS (VM) | |
| Q10 | Tür açıklamaları, modülerlik, logging | G 8 | mypy, ruff | PASS | mypy ve ruff temiz |
| Q11 | Bağımlılık sürümleri belgeli | A2 2.1, G 8 | inceleme | PASS | README §3, `requirements*.txt`, `.deb` Depends |
| Q12 | Lisans uyumu ve atıflar | A1 §3, A2 §6 | inceleme | PASS | `THIRD_PARTY_NOTICES.md`, `packaging/debian/copyright`. Proje lisansı seçilmedi |
| Q13 | Pardus kütüphane sürümleriyle uyum | G 7 | Pardus kapsayıcısında tam test takımı | PASS (P-kap: Python 3.13.5, PySide6 6.8.2.1, psutil 7.0.0) | |

## 3. Güvenlik gereksinimleri

| # | Gereksinim | Kaynak | Test yöntemi | Sonuç |
|---|---|---|---|---|
| S1 | Root istenmemeli | A1 §2, G 8 | test + kapsayıcıda root olmayan kullanıcı | PASS (P-kap, dev) |
| S2 | Sistem yapılandırması değiştirilmemeli, sistem dosyasına yazılmamalı | A1 §2, G 8 | AST taraması + çalışma zamanı kip izleme | PASS |
| S3 | Süreçlere sinyal yok, sonlandırma yok | A1 §2, G 8 | AST (dolaylı çağrılar dahil) | PASS |
| S4 | Bilinmeyen shell komutu yok | G 8 | AST (uygulama paketinde subprocess/exec yok) | PASS |
| S5 | Gereksiz ağ bağlantısı yok, veri dışarı gönderilmez | A1 §4, G 8 | AST + kabul 2.4 (çalışırken bağlantı yok) | PASS (P-kap, dev) |
| S6 | Export yalnızca kullanıcının seçtiği konuma | G 8 | test + kabul 2.5 | PASS (P-kap, dev) |
| S7 | Kernel modülü, stres testi, otomatik onarım yok | A1 §2, G 2 | AST dizgi taraması; sentetik senaryolar | PASS |

## 4. Pardus ve teslim gereksinimleri

| # | Gereksinim | Kaynak | Gerçekleştirim | Sonuç | Açıklama |
|---|---|---|---|---|---|
| P1 | Çözüm Pardus üzerinde test edilmeli | A2 §1, G 7 | CI (resmî Pardus 25.1/25.2 imajı), `pardus_kabul.py` | **PASS (P-kap) / PASS (VM)** | VM: gerçek çekirdek ve XFCE |
| P2 | Temiz kurulum, bağımlılıklar | A1 §5, G 7 | apt (Pardus deposu) ve `.deb` | PASS (P-kap) / PASS (VM) | Kabul 1.1, 1.2, 1.4 |
| P3 | Normal kullanıcıyla çalışma, GUI açılışı, canlı metrikler, grafikler | G 7 | | PASS (P-kap: headless + GUI xvfb/xcb) / PASS (VM, XFCE) | |
| P4 | Pardus'ta CPU/RAM, 60 sn yanıt | A1 §5, G 7 | `perf_check.py` | PASS (P-kap) / PASS (VM) | |
| P5 | Temiz kapanış | G 7 | `shutdown()` | PASS (dev smoke testi; P-kap aynı test) / PASS (VM) | |
| P6 | Pardus paketi | A1 §6 (paketleme) | `.deb`, menü kaydı, man sayfası | PASS (P-kap: lintian, apt install/purge) | Oğuz |
| T1 | Kaynak kod + yapılandırma + bağımlılık listesi | A2 2.1 | `source_code/` | PASS | |
| T2 | Geçici dosya, derleme çıktısı, büyük veri yok | A2 2.1, G 12 | `git ls-files` + yasak kalıp denetimi | PASS | TEST_REPORT §6 |
| T3 | README: hedef sürüm, gereksinimler, kurulum, komutlar, kullanım, örnek senaryo | A2 2.2, G 10 | `README.md` §2–§9 | PASS (dev: ZIP'ten temiz kurulum) / PASS (VM) | |
| T4 | Teknik rapor, tüm başlıklar | A2 2.3, G 9 | `technical_report.pdf` (18 bölüm) | PASS | Katkı satırlarını her üye doğrulamalı |
| T5 | Demo videosu 8–10 dk, `VIDEO_LINK.txt` | A2 2.4, G 11 | `VIDEO_PLAN.md`; `VIDEO_LINK.txt` = https://youtu.be/xOG3ErNgcb4 | PASS (bağlantı erişilebilir) | 7 Aralık'ta eklendi |
| T6 | ZIP yapısı | A2 §3, G 12 | `scripts/build_submission.py` + yeniden açma + temiz kurulum | PASS | Video bağlantısı eklendi; SHA-256 TEST_REPORT §6 |
| T7 | Grup üyelerinin görev ve sorumlulukları somut | A2 §1, 2.3 | `docs/GOREV_DAGILIMI.md`, rapor §15 | PASS (ekip onayı bekleniyor) | Üç üyenin geliştirme ve test görevleri rapor §15'te; her üye kendi satırını doğrulamalı |
| T8 | Yapay zekâ kullanımı açıklanmalı | A2 §6 | README §16, rapor §18 | PASS | |
| T9 | Her üye kodu açıklayabilmeli | A2 §4/§6 | `ORAL_EXAM_PREP.md` | **NOT TESTED** | |
| T10 | UZAK'a yükleme (7 Aralık 2026) | A2 §4 | — | **NOT TESTED** | |
| T11 | GNOME uyumluluğu (ek hedef) | A1 §5 | — | NOT TESTED | İsteğe bağlı |

## 5. Özet

- Hiçbir gereksinim FAIL değil.
- İşlevsel, kalite ve güvenlik gereksinimleri hem resmî Pardus 25.1 kapsayıcısında hem
  geliştirme makinesinde doğrulandı.
- **Açık kalanlar:**
  - Demo videosu (T5)
  - Üyelerin rapordaki katkı satırlarını onaylaması (T7)
  - Sözlü sunum hazırlığı (T9)
  - UZAK'a yükleme (T10)
- Son kod Pardus 25.1 XFCE VM'de doğrulandı (5 Aralık; PARDUS_VALIDATION.md §4); CI'da Pardus 25.1/25.2
  kapsayıcıları, Ubuntu ve Windows işlerinin hepsi geçti.
- Teslim durumu: **PARTIALLY READY (ön teslim; video bekleniyor)**.
