# Grup Katkıları İncelemesi

**Amaç:** Teknik raporun "Grup çalışması" bölümündeki katkı iddialarını Git geçmişi, dallar,
PR'lar ve ekip belgeleriyle karşılaştırmak. Teslim ZIP'ine girmez.

**Tarih:** 3 Aralık 2026 (5 Aralık'ta commit sayıları güncellendi) · **Dal:** `final-integration` (`e79c4cf` ve üzerindeki 5 Aralık commit'leri)

**Kaynaklar:**
- `git log` (yazar başına), PR #1 ve #2,
- `docs/GOREV_DAGILIMI.md`, `docs/TEST_RAPORU.md`, `docs/PARDUS_SONUCLARI.md`,
- `report/technical_report.html` §15 ve §18 (3 Aralık'ta bu incelemeye göre güncellendi).

**Sınır:** Git yalnızca commit'leri gösterir. Kod incelemesi, toplantı, sunum hazırlığı gibi
commit dışı katkılar ve VM'de elle yapılan işler buradan doğrulanamaz. Commit yazarı, kodun tek
başına yazarı anlamına da gelmez: üç üye de geliştirmede Claude Code kullandığını beyan ediyor
(README §16, rapor §18).

## 1. Git'teki kanıt

| Üye (Git kimliği) | Commit (merge hariç) | Tarih aralığı | Satır (+/−) | En çok dokunulan alanlar |
|---|---|---|---|---|
| Eren Can Dönertaş (`Eren Can Donertas`) | 29 (+ 2 merge) | 23–27 Kas; son entegrasyon commit'leri 5 Ara (merge'ler 3 Ara'ya kadar) | +10.303 / −963 (5 Aralık commit'leri hariç) | tests, docs, ui, scenarios, core, scripts, collectors, analysis |
| Oğuz Giray Bori (`oguzgiraybori`) | 23 | 25 Kas – 2 Ara | +7.493 / −556 | tests, scripts, docs, .github/workflows, scenarios, packaging, analysis |
| Yusuf Yankı Ütgün (`Yusuf Yanki Utgun`) | 6 | 1 Ara | +1.979 / −360 | report/img, docs, ui, tests, export |

Satır sayıları, yeniden üretilen `scenarios/*.json` dosyaları nedeniyle Eren ve Oğuz için
şişkin görünür. Bunlar katkı büyüklüğü ölçüsü olarak kullanılmamalıdır.

**Dallar ve PR'lar:**
- `asama2-teslim` (PR #1 → `main`): Eren.
- `yusuf/ui-pardus` (PR #2 → `asama2-teslim`): Yusuf.
- `main`: Oğuz.
- `final-integration`: üçünü birleştiren yerel dal (merge `e79c4cf`, Eren kimliğiyle). Uzak
  depoda yok.

## 2. Rapordaki iddialar ve doğrulama durumu

| Üye | Rapor §15'teki iddia | Kanıt | Durum |
|---|---|---|---|
| **Eren** | Deponun ve ilk sürümün oluşturulması; minor page fault ve kümülatif disk ölçümü; demo etiketi; metodoloji ekranı; GUI performans iyileştirmesi; rapor ve teslim paketi betikleri. Testler: ayrıştırıcı, normalizasyon, kolektör; /proc–psutil doğrulaması; performans ölçümü | `bc0322d` ve öncesi (ilk sürüm), `4146e6f`, `ee47097`, `200773b`, `96485dd`, `c3ea6a8`, `7be2918` vb. | **Git ile doğrulandı.** Bu commit'lerin içeriği Claude Code ile üretildi (README §16) |
| **Yusuf** | `yusuf/ui-pardus`: bozuk kayda dayanıklılık, CSV formül koruması, üzerine yazma onayı, süreç seçimi, ayar yuvarlama, Türkçe arayüz/arama, koyu tema ve düşük çözünürlük, uyarı kopyalama | `2749f21`, `dc6feb3`, `9c16c2f`, `e49de14` | **Git ile doğrulandı** |
| | 88 regresyon testi | `tests/test_ui_export_regressions.py`: 88 test (bu oturumda sayıldı, hepsi geçiyor) | **Doğrulandı** |
| | 36 mutantlık deneme | `docs/TEST_RAPORU.md` kaydı; mutant listesi depoda yok | **Ekip kaydı; yeniden üretilmedi** |
| | 5 Aralık son doğrulama: son kodun VM'de README'den kurulup kabul koşusundan geçirilmesi (460/460, 23 GEÇTİ / 0 KALDI), 36 mutantın son kodda tekrarı (34/36 → iki test güçlendirmesi → 36/36), teslim betiğinin bağlantı denetimi | `yusuf/son-dogrulama` dalı; `docs/PARDUS_SONUCLARI.md`, `docs/TEST_RAPORU.md` §9 | **Git ile doğrulanabilir** (dal commit'i) |
| | Pardus 25.1 XFCE VM kurulumu, kabul koşusu (23 GEÇTİ / 0 KALDI), kalibrasyon kaydı, gerçek yük denemesi | `365b7fa`: `docs/PARDUS_SONUCLARI.md` (betik çıktısı), `report/img/pardus_*.png` | **Belgelenmiş (1 Aralık).** Bu oturumda VM erişimi yok, yeniden çalıştırılmadı. Kayda göre VM Claude Code tarafından sürüldü; kabul betiği son UI düzeltmesinden önceki kodla çalıştı |
| **Oğuz** | `.deb` paketi, menü kaydı, man sayfası; kural/motor düzeltmeleri; kalibrasyon aracı; `pardus_kabul.py`; CI (Ubuntu, Windows, Pardus 25.1/25.2), 35 dk uzun koşu; pencere, kural, ayar testleri; başka modüllerde üç hatanın bildirilmesi | 23 commit (`52240a7`, `19d0ca2`, `9b8f0ba`, `7135c6d`, `a0ab9ee` …); CI koşuları GitHub Actions'ta | **Git ve CI ile doğrulandı** |
| | 23 mutantlık deneme | `docs/TEST_RAPORU.md` §1.3 kaydı | **Ekip kaydı; yeniden üretilmedi** |
| **Eren** (son entegrasyon) | Üç dalın birleştirilmesi, son kod incelemesi, rapor §9.5'teki düzeltmeler, Windows CI düzeltmesi, 42 regresyon testi (37 + 5), teslim paketi | Birleştirme `e79c4cf`; üzerinde `c1a9128`, `a87d3cd` ve iki belge commit'i (5 Aralık, Eren kimliğiyle) | **Git ile doğrulandı** (459/459). Claude Code ile yapıldı |

## 3. Aşama 1 planıyla karşılaştırma

| Üye | Aşama 1 planı | Gerçekleşen (Git) | Not |
|---|---|---|---|
| Eren | Metrik toplama, normalizasyon, tampon | İlk sürümün tamamı (bütün katmanlar) + Aşama 2 eklemeleri | Plandan geniş; ilk sürüm yapay zekâ ile tek oturumda üretildi |
| Yusuf | Arayüz, grafikler, raporlama | `ui/` ve `export/` düzeltmeleri, VM doğrulaması, teknik rapor güncellemesi | Planla uyumlu; ayrıca Pardus VM doğrulaması yapıldı |
| Oğuz | Analiz motoru, test otomasyonu, paketleme | Kural/motor düzeltmeleri, testler, CI, `.deb`, kabul betiği, kalibrasyon | Planla uyumlu |

## 4. Teslim öncesi yapılması gerekenler

- Rapor §15 artık her satır için bir "Git kanıtı" sütunu içerir ve mutasyon sayılarını "ekip kaydı"
  olarak işaretler.
- Her üye rapor §15'teki kendi satırını okuyup **doğrulamalı**. Commit dışı katkılarını
  (inceleme, sunum, video) ekleyebilir. Ancak Git'te veya belgelerde kanıtı olmayan bir işi
  kesin olarak yazmamalıdır.
- Sözlü sınavda her üye kendi alanını açıklayabilmelidir (`ORAL_EXAM_PREP.md` §4). Kod büyük
  ölçüde yapay zekâ ile üretildiği için bu, özellikle önemlidir.
