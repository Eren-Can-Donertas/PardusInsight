# Son Sürüm Raporu (Final Release)

**Tarih:** 3 Aralık 2026, son güncelleme 5 Aralık · **Dal:** `final-integration` · **Teslim:** 7 Aralık 2026 (UZAK)
Geliştirici belgesidir; teslim ZIP'ine girmez. Ayrıntılar için bağlantı verilen belgelere bakın,
burada tekrarlanmaz.

## 1. Genel durum: PARTIALLY READY

Yazılım, testler, teknik rapor (PDF) ve teslim ZIP'i hazır ve doğrulandı. Eksikler:
1. **Demo videosu yok** (`VIDEO_LINK.txt` = `VIDEO_LINK_PENDING`). Video olmadan nihai teslim tamamlanmış sayılmaz.
2. **Windows CI düzeltmesi doğrulanmadı:** `c1a9128`'in CI koşusunda Windows'ta bir arayüz testi düştü;
   düzeltmesi `a87d3cd`. Düzeltmenin CI koşusu (47498203642) başladı, ancak bu belge yazılırken hiçbir iş
   sonuçlanmamıştı. Linux'taki Windows yazı tipi benzetimi (120 GUI testi geçti) gerçek Windows sonucu değildir.
3. Son kod **Pardus VM'de yeniden çalıştırılmadı.** Son entegrasyon kodu (`c1a9128`) resmî Pardus 25.1/25.2
   kapsayıcılarında CI ile geçti (454 test, kabul 19 GEÇTİ / 0 KALDI).
4. `main`'e birleştirme yapılmadı (PR #3 açık; birleştirme kullanıcı onayı bekliyor).

## 2. Git

| | |
|---|---|
| Çalışılan dal | `final-integration` (başka dala geçilmedi, yeni dal açılmadı) |
| Başlangıç commit'i | `e79c4cf`: `origin/asama2-teslim` (PR #1), `origin/yusuf/ui-pardus` (PR #2) ve `origin/main` (`062081a`) birleşmiş |
| Kapsam | Üç uzak dal da `e79c4cf`'nin atasıdır (`git merge-base --is-ancestor`); 3 Aralık'ta uzak depoda yeni commit yoktu |
| Çakışma | Yok (birleştirme tamamlanmış; çözülmemiş çakışma yok) |
| Commit'ler | `c1a9128` son entegrasyon (38 değiştirilmiş + 3 yeni dosya); `a87d3cd` Windows yazı taşması düzeltmesi (2 dosya); ardından bu belgeleri güncelleyen commit |
| Uzak depo | `origin/final-integration` 5 Aralık'ta `a87d3cd`'ye gönderildi ve PR #3 (`final-integration` → `main`) açıldı. Belge commit'i gönderilmedi; birleştirme yapılmadı |
| Dokunulmayanlar | `BIL461-Proje-Asama1 (1).pdf`, `BIL461_PardusInsight.pdf` (izlenmiyor, değiştirilmedi) |

## 3. Bu sürümde yapılanlar

- **Kod incelemesi:** kolektör/çekirdek, analiz, arayüz/dışa aktarma ve veri/güvenlik. 14 hata grubu
  yeniden üretilip düzeltildi, 37 regresyon testi eklendi; her test eski kodda başarısız oldu.
  Liste: teknik rapor §9.5. Bilinçli bırakılan: ilk taramada süreç CPU'sunun 0 görünmesi (rapor §16).
- **Windows CI düzeltmesi (`a87d3cd`):** özet kutucuğundaki değer, Windows'ta yazı tipi dosyası
  olmadığı için normal yazı boyutunda bile taşıyordu (144 px / 103 px). Değer artık normal boyutta da
  sığmazsa "…" ile kısaltılıyor (tamamı ipucunda); 5 regresyon testi eklendi (TEST_REPORT §1.2).
- **Yusuf'un ve Oğuz'un çalışmaları korunarak** düzeltildi: `tests/test_ui_export_regressions.py`
  (88) ve önceki testlerin tamamı değiştirilmeden geçiyor; hiçbir test silinmedi, atlanmadı veya gevşetilmedi.
- **Teknik rapor** istenen 18 başlıkla yeniden düzenlendi; bütün sayılar kayıtlarla karşılaştırıldı.
  Grup katkıları Git ile karşılaştırıldı (GROUP_CONTRIBUTIONS_REVIEW.md).
- Belgeler: TEST_REPORT.md, REQUIREMENTS_MATRIX.md, PARDUS_VALIDATION.md, FINAL_CHECKLIST.md,
  VIDEO_PLAN.md, ORAL_EXAM_PREP.md, README (doğrulama notu, yapay zekâ beyanı), docs/MIMARI.md,
  docs/KURALLAR.md, docs/TEST_RAPORU.md §8.

## 4. Doğrulama özeti

Ayrıntı: [TEST_REPORT.md](TEST_REPORT.md).

| Kontrol | Sonuç |
|---|---|
| pytest, son kod `a87d3cd` (Ubuntu 24.04, Py 3.12.3, PySide6 6.12.0) | **459 passed**, 0 failed, 0 skipped |
| Windows yazı tipi benzetimi (`QT_QPA_PLATFORM=minimal`), üç GUI test dosyası | 120 passed (**benzetim, Windows sonucu değil**) |
| Deterministik alt küme | 453 passed, 6 deselected |
| psutil ve PySide6 olmadan | 331 passed, 11 skipped |
| ruff / mypy | temiz / 35 dosyada sorun yok |
| Satır kapsamı | %95 |
| GUI (offscreen) smoke, donmama, küçük ekran | test takımında, geçti |
| Performans, son kod, 60 sn | GUI'siz %1,85 CPU / 19,7 MiB; GUI %2,55 / 82,1 MiB, en uzun 24 ms |
| 35 dk uzun koşu, son kod (dev) | PASS: tampon ≤ 901, RSS 55,1 → 55,3 MiB (31. → 35. dk) |
| Kabul betiği, son kod (dev; Pardus'a özgü maddeler bu makinede anlamlı değil) | 19 GEÇTİ, 2 KALDI (ortamdan: 1.1 Ubuntu deposunda PySide6 paketi yok; 5.9 bu GNOME masaüstünde PyPI Qt'si uygulamadan bağımsız çöküyor), 1 ATLANDI, 8 MANUEL, 1 BİLGİ |
| `.deb` (ZIP'ten) | 50 dosya, 196,5 KiB |
| ZIP'ten temiz kurulum (son ZIP, yeni sanal ortam) | 459 passed; `unzip -t` hatasız |
| Pardus 25.1/25.2 kapsayıcısı (CI 47496360075, `c1a9128`) | 454 passed; kabul 19 GEÇTİ / 0 KALDI; `.deb` kuruldu/kaldırıldı |
| Ubuntu py3.9/3.13 (aynı CI koşusu) | 454 passed |
| Windows (aynı CI koşusu) | 1 failed (kutucuk taşması), 444 passed, 9 skipped → `a87d3cd` |
| Bütün işler, CI 47498203642 (`a87d3cd`) | **sonuç yok** (koşu sonuçlanmadı) |
| Pardus 25.1/25.2 kapsayıcısı (CI, önceki kod `41bab49`) | 417 passed; kabul 19 GEÇTİ / 0 KALDI |
| Pardus 25.1 XFCE VM (1 Aralık, önceki kod) | 23 GEÇTİ / 0 KALDI; 417 test |

Performans senaryoları ayrıdır: VM'de normal GUI izleme %2,68, kesintisiz etkileşim **%6,48**
(< %5 hedefi bu senaryoda aşılıyor); geliştirme makinesinde 27 Kasım ölçümü %3,15, son kod %2,55.

## 5. Dosyalar

| Dosya | Bilgi |
|---|---|
| `technical_report.pdf` | 14 sayfa, A4, Türkçe; kaynak `report/technical_report.html` |
| `dist/PardusInsight.zip` | 101 dosya; commit'ten üretilir (SHA-256 teslim notunda) |
| `dist/pardusinsight_0.1.0_all.deb` | 50 dosya, 196,5 KiB; SHA-256 `085cce99edf8837980d24c2d2c3f996aa4b10034e9953c52d13b48902259a413` (ZIP'ten derlenenle aynı: yeniden üretilebilir) |

`scripts/build_submission.py` yeniden üretilebilir arşiv üretir: üyelerin zaman damgası HEAD
commit'inin zamanıdır, izinler Git'in çalıştırma bitinden gelir (0755/0644). Aynı commit'ten her
derleme bayt bayt aynı ZIP'i verir; SHA-256 bu yüzden `git checkout <commit> && python3
scripts/build_submission.py && sha256sum dist/PardusInsight.zip` ile doğrulanabilir. Bir commit kendi
SHA'sını ve kendisinden üretilen ZIP'in SHA-256'sını içeremeyeceği için iki değer bu belgede değil,
teslim notunda verilir.
**Video bağlantısı `VIDEO_LINK.txt`'e yazılıp commit'lendikten sonra ZIP yeniden üretilmeli; içerik ve
SHA-256 değişir.**

## 6. Kalan işler (sıralı)

1. ~~Değişiklikleri commit'leyin~~ ve ~~`final-integration`'ı gönderip PR açın~~ (yapıldı, 5 Aralık; PR #3).
2. Bu belge commit'ini gönderin; CI'ın bütün işlerinde (Windows dahil) **459 passed** (Windows'ta Linux'a özgü testler atlanır) görün, sonra birleştirin.
3. PR #1 ve PR #2'yi, içerikleri `final-integration` üzerinden `main`'e girdiği için "yerine geçti" notuyla kapatın (ayrıca birleştirmeyin).
4. Mümkünse Pardus 25.1 XFCE VM'de son kodla `pytest` ve `pardus_kabul.py --gui` (PARDUS_VALIDATION.md §4).
5. Videoyu VIDEO_PLAN.md'ye göre çekin, yükleyin, `VIDEO_LINK.txt`'e yazın.
6. `python3 scripts/build_submission.py` → yeni ZIP; temiz klasörde bir kez daha deneyin; SHA-256'yı not edin.
7. Her üye rapor §15'teki satırını onaylasın; ORAL_EXAM_PREP.md §4'e göre hazırlansın.
8. UZAK'a `PardusInsight.zip` yükleme (grup adına bir kişi).
