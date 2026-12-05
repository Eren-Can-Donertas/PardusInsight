# Son Sürüm Raporu (Final Release)

**Tarih:** 3 Aralık 2026 · **Dal:** `final-integration` · **Teslim:** 7 Aralık 2026 (UZAK)
Geliştirici belgesidir; teslim ZIP'ine girmez. Ayrıntılar için bağlantı verilen belgelere bakın,
burada tekrarlanmaz.

## 1. Genel durum: PARTIALLY READY

Yazılım, testler, teknik rapor (PDF) ve teslim ZIP'i hazır ve doğrulandı. Eksikler:
1. **Demo videosu yok** (`VIDEO_LINK.txt` = `VIDEO_LINK_PENDING`). Video olmadan nihai teslim tamamlanmış sayılmaz.
2. Son entegrasyon değişiklikleri `final-integration` üzerinde **tek commit** olarak kaydedildi (5 Aralık);
   uzak depoya **gönderilmedi** (push, PR ve merge kullanıcı onayı bekliyor).
3. Son kod **Pardus'ta yeniden çalıştırılmadı** (ne VM ne CI kapsayıcısı). Önceki kodun Pardus sonuçları geçerli.

## 2. Git

| | |
|---|---|
| Çalışılan dal | `final-integration` (başka dala geçilmedi, yeni dal açılmadı) |
| Başlangıç commit'i | `e79c4cf`: `origin/asama2-teslim` (PR #1), `origin/yusuf/ui-pardus` (PR #2) ve `origin/main` (`062081a`) birleşmiş |
| Kapsam | Üç uzak dal da `e79c4cf`'nin atasıdır (`git merge-base --is-ancestor`); 3 Aralık'ta uzak depoda yeni commit yoktu |
| Çakışma | Yok (birleştirme tamamlanmış; çözülmemiş çakışma yok) |
| Son durum | `e79c4cf` üzerine tek commit: 38 değiştirilmiş dosya (`technical_report.pdf` dahil) ve 3 yeni dosya (`tests/test_final_regressions.py`, `GROUP_CONTRIBUTIONS_REVIEW.md`, `FINAL_RELEASE_REPORT.md`). Push yok |
| Dokunulmayanlar | `BIL461-Proje-Asama1 (1).pdf`, `BIL461_PardusInsight.pdf` (izlenmiyor, değiştirilmedi) |

## 3. Bu sürümde yapılanlar

- **Kod incelemesi:** kolektör/çekirdek, analiz, arayüz/dışa aktarma ve veri/güvenlik. 14 hata grubu
  yeniden üretilip düzeltildi, 37 regresyon testi eklendi; her test eski kodda başarısız oldu.
  Liste: teknik rapor §9.5. Bilinçli bırakılan: ilk taramada süreç CPU'sunun 0 görünmesi (rapor §16).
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
| pytest, son kod (Ubuntu 24.04, Py 3.12.3, PySide6 6.12.0) | **454 passed**, 0 failed, 0 skipped |
| Deterministik alt küme | 448 passed, 6 deselected |
| ruff / mypy | temiz / 34 dosyada sorun yok |
| Satır kapsamı | %95 |
| GUI (offscreen) smoke, donmama, küçük ekran | test takımında, geçti |
| Performans, son kod, 60 sn | GUI'siz %1,85 CPU / 19,7 MiB; GUI %2,55 / 82,1 MiB, en uzun 24 ms |
| 35 dk uzun koşu, son kod (dev) | PASS: tampon ≤ 901, RSS 55,1 → 55,3 MiB (31. → 35. dk) |
| Kabul betiği, son kod (dev; Pardus'a özgü maddeler bu makinede anlamlı değil) | 19 GEÇTİ, 2 KALDI (ortamdan: 1.1 Ubuntu deposunda PySide6 paketi yok; 5.9 bu GNOME masaüstünde PyPI Qt'si uygulamadan bağımsız çöküyor), 1 ATLANDI, 8 MANUEL, 1 BİLGİ |
| `.deb` (ZIP'ten) | 50 dosya, 195,9 KiB |
| ZIP'ten temiz kurulum (son ZIP, yeni sanal ortam) | 454 passed; `unzip -t` hatasız |
| Pardus 25.1/25.2 kapsayıcısı (CI, önceki kod `41bab49`) | 417 passed; kabul 19 GEÇTİ / 0 KALDI |
| Pardus 25.1 XFCE VM (1 Aralık, önceki kod) | 23 GEÇTİ / 0 KALDI; 417 test |

Performans senaryoları ayrıdır: VM'de normal GUI izleme %2,68, kesintisiz etkileşim **%6,48**
(< %5 hedefi bu senaryoda aşılıyor); geliştirme makinesinde 27 Kasım ölçümü %3,15, son kod %2,55.

## 5. Dosyalar

| Dosya | Bilgi |
|---|---|
| `technical_report.pdf` | 14 sayfa, A4, Türkçe; kaynak `report/technical_report.html` |
| `dist/PardusInsight.zip` | 101 dosya; commit'ten üretilir (SHA-256 teslim notunda) |
| `dist/pardusinsight_0.1.0_all.deb` | 50 dosya, 195,9 KiB; SHA-256 `ebab367eadc09f45d0bfcba993c7d936e441a7db1f24ae23ea94c9041c3d607f` (ZIP'ten derlenenle aynı: yeniden üretilebilir) |

`scripts/build_submission.py` yeniden üretilebilir arşiv üretir: üyelerin zaman damgası HEAD
commit'inin zamanıdır, izinler Git'in çalıştırma bitinden gelir (0755/0644). Aynı commit'ten her
derleme bayt bayt aynı ZIP'i verir; SHA-256 bu yüzden `git checkout <commit> && python3
scripts/build_submission.py && sha256sum dist/PardusInsight.zip` ile doğrulanabilir. Bir commit kendi
SHA'sını ve kendisinden üretilen ZIP'in SHA-256'sını içeremeyeceği için iki değer bu belgede değil,
teslim notunda verilir.
**Video bağlantısı `VIDEO_LINK.txt`'e yazılıp commit'lendikten sonra ZIP yeniden üretilmeli; içerik ve
SHA-256 değişir.**

## 6. Kalan işler (sıralı)

1. ~~Değişiklikleri commit'leyin~~ (yapıldı, 5 Aralık).
2. `final-integration`'ı gönderip `main`'e PR açın; CI'ın Pardus 25.1/25.2 işlerinde **454 passed** görün, sonra birleştirin.
3. PR #1 ve PR #2'yi, içerikleri `final-integration` üzerinden `main`'e girdiği için "yerine geçti" notuyla kapatın (ayrıca birleştirmeyin).
4. Mümkünse Pardus 25.1 XFCE VM'de son kodla `pytest` ve `pardus_kabul.py --gui` (PARDUS_VALIDATION.md §4).
5. Videoyu VIDEO_PLAN.md'ye göre çekin, yükleyin, `VIDEO_LINK.txt`'e yazın.
6. `python3 scripts/build_submission.py` → yeni ZIP; temiz klasörde bir kez daha deneyin; SHA-256'yı not edin.
7. Her üye rapor §15'teki satırını onaylasın; ORAL_EXAM_PREP.md §4'e göre hazırlansın.
8. UZAK'a `PardusInsight.zip` yükleme (grup adına bir kişi).
