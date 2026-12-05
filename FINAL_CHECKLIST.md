# Nihai Teslim Kontrol Listesi (7 Aralık 2026, UZAK)

**Genel durum (5 Aralık 2026): PARTIALLY READY.** Yazılım, testler, teknik rapor ve ZIP hazır ve
`final-integration`'da commit'lendi; son kodun CI'ı bütün işlerde (Windows dahil) yeşil. Eksikler: video; `main`'e birleştirme.
Son kod Pardus VM'de yeniden çalıştırılmadı. Video eklenmeden nihai teslim tamamlanmış sayılmaz.

## A. Yazılım

- [x] Temel işlevler çalışıyor: canlı metrikler, 2 sn örnekleme, 30 dk tampon, grafikler,
      süreç tablosu, 3 kural, açıklamalı uyarılar, CSV/JSON, demo modu, metodoloji
- [x] Son kod (`a87d3cd`) geliştirme makinesinde **459/459**; ruff ve mypy temiz; kapsam %95
- [x] Son entegrasyon kod incelemesi: 14 hata grubu düzeltildi, 37 regresyon testi (TEST_REPORT §1.1, rapor §9.5)
- [x] Windows CI'da bulunan kutucuk taşması düzeltildi, 5 regresyon testi (TEST_REPORT §1.2)
- [x] Resmî Pardus 25.1/25.2 kapsayıcısında CI: `c1a9128` 454/454, kabul 19 GEÇTİ / 0 KALDI (önceki: `41bab49` 417/417)
- [x] Temiz Pardus 25.1 XFCE VM (1 Aralık): 23 GEÇTİ, 0 KALDI; elle maddeler tamam; 35 dk uzun koşu; kalibrasyon
- [x] Güvenlik sınırları otomatik denetleniyor (AST + kabul betiği)
- [x] **Windows düzeltmesi CI'da doğrulandı** (CI 47498203642, `a87d3cd`): Windows 450 passed, 9 skipped;
      Pardus 25.1/25.2 ve Ubuntu 459 passed; kabul 19 GEÇTİ / 0 KALDI
- [ ] (İsteğe bağlı) Son kodla Pardus 25.1 XFCE VM'de testler + kabul betiği (PARDUS_VALIDATION.md §4)

## B. Git (kullanıcı onayıyla)

- [x] `final-integration`'daki değişiklikler tek commit olarak kaydedildi (`tests/test_final_regressions.py`
      dahil; kurs PDF'leri hariç)
- [x] `final-integration` gönderildi (`a87d3cd`) ve `main`'e PR #3 açıldı
- [x] Windows düzeltmesi ve belge güncellemesi ayrı commit'ler olarak kaydedildi
- [ ] Belge commit'lerini gönderin ve PR #3'ü birleştirin (son kodun CI'ı bütün işlerde yeşil)
- [ ] PR #1 (`asama2-teslim` → `main`) ve PR #2 (`yusuf/ui-pardus` → `asama2-teslim`): içerikleri
      `final-integration`'da zaten var. Yeni PR birleşince ikisini "birleştirildi/yerine geçti" notuyla kapatın

## C. Teslim dosyaları (A2 §2–§3)

- [x] `source_code/`: kaynak kod, yapılandırma, bağımlılık listesi, testler, senaryolar, paketleme, CI
- [x] `README.md`: hedef sürüm, gereksinimler, kurulum, komutlar, kullanım, örnek senaryo (ZIP'ten temiz kurulumla denendi)
- [x] `technical_report.pdf`: istenen 18 başlık, gerçek ekran görüntüleri, sayılar kayıtlarla eşleşiyor
- [ ] Teknik rapor §15: **her üye kendi katkı satırını doğrulamalı** (GROUP_CONTRIBUTIONS_REVIEW.md)
- [ ] (İsteğe bağlı) projenin kendi lisansı: `LICENSE`
- [x] `VIDEO_LINK.txt` var (şu an `VIDEO_LINK_PENDING`)

## D. Video (A2 §2.4)

- [ ] VIDEO_PLAN.md'ye göre 8–10 dk video; Pardus 25.1 XFCE üzerinde, gerçek kullanım senaryosuyla, üç üye
- [ ] YouTube'a "Liste dışı" veya "Herkese açık" yükleme; gizli pencerede erişimi kontrol
- [ ] `VIDEO_LINK.txt` ilk satırına gerçek bağlantıyı yazma

## E. Paketleme ve yükleme

- [ ] Commit ve video bağlantısından sonra `python3 scripts/build_submission.py`: "Denetim: … uygun"
      ve "DURUM: video bağlantısı mevcut" yazmalı
- [ ] Yeni ZIP'i başka bir klasöre açıp README §4 adımlarını ve `python3 -m pytest -q`'yu bir kez daha deneyin
- [ ] SHA-256'yı not edin (`sha256sum dist/PardusInsight.zip`). ZIP yeniden üretilebilirdir: aynı commit'ten
      her derleme aynı değeri verir
- [ ] Dosya adı: `PardusInsight.zip`. UZAK'a tek dosya olarak yükleme (grup adına bir kişi)

## F. Sözlü sunum

- [ ] Üç üye ORAL_EXAM_PREP.md'deki soruları çalıştı (§4: üye bazında odak)
- [ ] Her üye kendi gerçek katkısını ve sorumlu olduğu modülü açıklayabiliyor
- [ ] Canlı demo için Pardus VM hazır; yedek olarak `--replay scenarios/demo.json`
