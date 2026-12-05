# Sözlü Sunum ve Sınav Hazırlığı

Aşama 2 yönergesine göre her üye kendi katkısını ve projenin teknik ayrıntılarını
açıklayabilmelidir. Aşağıdaki sorular **üç üyenin de** cevaplayabilmesi gereken konulardır.
Yanıtlar kısa tutuldu; her yanıtın sonunda ilgili kod dosyası verildi. Koda bakarak
kendi cümlelerinizle anlatabilecek düzeye gelin.

## 1. İşletim sistemleri soruları

**S1. CPU kullanım yüzdesini nasıl hesaplıyorsunuz? Neden tek bir okuma yetmiyor?**
`/proc/stat`'taki `cpu` satırı açılıştan beri birikmiş süreleri USER_HZ (genelde 1/100 sn)
biriminde verir. Tek okuma yalnızca birikmiş toplamı gösterir. İki okuma arasındaki farkı
alırız: `(Δtoplam − Δidle − Δiowait) / Δtoplam`. İlk örnekte fark olmadığı için CPU % "—"
gösterilir. → `core/normalize.py`, `collectors/procfs.py::parse_stat`

**S2. iowait neden "meşgul" sayılmıyor?**
iowait, CPU'nun boşta beklediği ve bekleyen bir G/Ç isteği olduğu süredir. CPU iş yapmıyordur;
başka bir iş gelse çalıştırabilir. psutil ile aynı tanımı kullanıyoruz ve iowait'i ayrı
gösteriyoruz (disk kuralında bağlam olarak).

**S3. `guest` alanını neden toplama eklemiyorsunuz?**
Çekirdek sanal makine konuklarına ayrılan süreyi `user` (ve `nice`) içinde de sayar. Eklersek
aynı süre iki kez sayılır. → `parse_stat` belge dizgisi

**S4. MemFree ile MemAvailable farkı nedir?**
MemFree hiç kullanılmayan sayfalardır. MemAvailable ise çekirdeğin "yeni bir uygulamaya swap
yapmadan verilebilecek" bellek tahminidir: boş sayfalar + geri kazanılabilir sayfa önbelleği
ve slab. Linux boş belleği önbellek olarak kullandığı için MemFree düşük görünür ama bu sorun
değildir. Biz MemAvailable kullanıyoruz. Çok eski çekirdeklerde bu alan yoksa tahmini değer
kullanılıp işaretleniyor.

**S5. Major ve minor page fault farkı nedir?**
Sayfa hatası, sürecin erişmek istediği sanal sayfanın o an fiziksel bir çerçeveye eşlenmemiş
olmasıdır. **Minor** hatada sayfa zaten bellektedir (ör. paylaşılan kütüphane, sayfa önbelleği)
ve yalnızca sayfa tablosu güncellenir. **Major** hatada sayfa diskten (dosya veya swap)
okunmalıdır ve süreç G/Ç bekler. Bellek baskısında major hatalar artar.
`/proc/vmstat`: `pgmajfault`, minor = `pgfault − pgmajfault`.

**S6. Swap-in ve swap-out ne anlatır? Swap'in dolu olması sorun mudur?**
`pswpout`: anonim sayfaların belleğe sığmadığı için swap'e yazılması. `pswpin`: bu sayfalara
yeniden erişildiği için geri okunması. Swap'in dolu olması tek başına sorun değildir (eski,
kullanılmayan sayfalar orada durabilir). Sorun **etkinliktir**: sürekli giriş/çıkış
"thrashing" belirtisidir. Bu yüzden kuralımız dolulukla değil hızla (sayfa/sn) çalışır.

**S7. PSI (Pressure Stall Information) nedir?**
Çekirdeğin (4.20+) kaynak yetersizliği yüzünden görevlerin ne kadar süre beklediğini ölçen
arayüzüdür. `/proc/pressure/memory` içindeki `some avg10`, son 10 saniyede en az bir görevin
bellek için beklediği zaman yüzdesidir. Bazı dağıtımlarda kapalıdır. Bu yüzden özellik
algılama yapıyoruz: PSI yoksa "ölçülemedi" yazar, kural diğer göstergelerle çalışır.

**S8. Disk meşguliyetini nasıl ölçüyorsunuz, sınırlaması nedir?**
`/proc/diskstats` 13. sütunu `io_ticks`: aygıtın en az bir isteği işlerken geçirdiği toplam
milisaniyedir. Δio_ticks / Δsüre = %util. NVMe/SSD aynı anda çok sayıda isteği paralel
işleyebildiği için %100 görünse de hâlâ kapasite olabilir. Bu yüzden disk kuralı yalnızca
"Gözlem" üretir.

**S9. Neden loop, dm-*, md*, zram aygıtlarını sayıyorsunuz/saymıyorsunuz?**
Saymıyoruz. LVM (dm) ve RAID (md) gerçek disklerin üzerinde çalışır. Hem onları hem alttaki
diskleri toplarsak aynı G/Ç iki kez sayılır. zram bellekteki sıkıştırılmış swap'tir, loop ise
dosyaya bağlı sanal aygıttır. Bölümler (sda1) de dışlanır. Liste `/sys/block` okunarak
belirlenir. → `procfs.py::is_physical_disk`

**S10. /proc gerçek bir dosya sistemi mi?**
Hayır. procfs, çekirdeğin bellekte tuttuğu veri yapılarını okuma anında metne çeviren sanal bir
dosya sistemidir. Diskte yer kaplamaz. Her okuma çekirdeğin o anki değerlerini verir. Bazı
dosyalar yazılabilir (ör. `/proc/sys/vm/*`). Biz hiçbir dosyayı yazma kipinde açmıyoruz ve bunu
testle denetliyoruz.

**S11. Bir süreç tarama sırasında sonlanırsa ne olur?**
`/proc/<pid>` dizini kaybolur ve psutil `NoSuchProcess` fırlatır. Bunu yakalayıp süreci atlıyor
ve sayıyoruz ("tarama sırasında sonlandı"). PID'ler yeniden kullanılabildiği için G/Ç hızını
`(pid, create_time)` anahtarıyla hesaplıyoruz. Aynı PID'yi alan yeni bir sürece eski sürecin
sayacı uygulanmaz. → `collectors/processes.py`

**S12. Neden root'suz bazı alanlar okunamıyor?**
`/proc/<pid>/io` gibi dosyalar yalnızca sürecin sahibine (veya `CAP_SYS_PTRACE`/root yetkisine)
açıktır. Bu bir güvenlik önlemidir: başka kullanıcının sürecinin G/Ç desenini görmek bilgi
sızdırabilir. Biz yetki istemiyoruz, alanı "—" gösteriyoruz.

**S13. Zamanlayıcı (scheduler) CPU ölçümünü nasıl etkiler? Yük ortalaması nedir?**
Yük ortalaması, çalışmaya hazır ve kesintisiz uykudaki (D durumu, genelde G/Ç bekleyen)
görevlerin üstel ortalamasıdır. Mantıksal CPU sayısından büyükse görevler CPU için sıraya
giriyor demektir. `procs_blocked` (D durumu sayısı) disk darboğazı için ek bağlamdır.

**S14. Sanal makinede "steal" nedir?**
Hipervizörün CPU'yu başka bir konuğa verdiği ve bizim konuğumuzun çalışmak isteyip
çalışamadığı süredir. Steal yüksekse yavaşlığın nedeni ana makinededir. CPU kuralı bunu
belirsizlik notu olarak ekler.

**S15. Sayaç taşması veya sıfırlanması olursa?**
Fark negatif çıkar. Negatif hız üretmek yerine o örnekte alanı boş bırakıyoruz (`_rate`
fonksiyonu). CPU'da herhangi bir alan azalırsa (ör. CPU hotplug) yüzde hesaplanmaz.

**S16. Saat değişirse (NTP, elle ayar) zaman pencereleri bozulur mu? Bilgisayar uykuya geçerse?**
Bozulmaz. Farkları `CLOCK_BOOTTIME` ile hesaplıyoruz (yoksa `time.monotonic()`). Örnek zaman
damgası "ilk duvar saati + BOOTTIME farkı" olarak üretiliyor, bu yüzden saat geri alınsa da
sıralama korunur (testi var). `CLOCK_BOOTTIME`, `monotonic`'ten farklı olarak askıya alma süresini
de sayar: dizüstü bilgisayar uykudan uyanınca örnekler gerçek zamana göre yerleşir.
→ `collectors/system.py::boot_clock`

## 2. Mimari soruları

**S17. Arayüz neden donmuyor?** Ölçüm ve analiz `SamplerWorker` içinde, ayrı bir `QThread`'de
çalışan `QTimer` ile yapılır. GUI iş parçacığı yalnızca sonucu (değişmez `TickResult`) alıp
çizer. Uzun süren bir tur sonraki turla çakışmaz, yalnızca gecikir. Ölçümü yapay olarak
300 ms'ye uzatan testte bile GUI 250 ms'den uzun bloklanmıyor. → `ui/worker.py`,
`tests/test_gui.py`

**S18. Bellek neden sınırsız büyümüyor?** `HistoryBuffer` iki sınır uygular: en yeni örnekten
30 dakikadan eski örnekler silinir; ayrıca `deque(maxlen=...)` sabit bir kapasite koyar
(1 sn aralıkta 1801 örnek). Uyarı günlüğü 200 kayıtla sınırlıdır.

**S19. Bir kural nasıl çalışır?** Son 60 saniye iki adet 30 sn'lik pencereye bölünür. Ana koşul
her pencerede ayrı ayrı sağlanmalıdır. Bellek kuralında ayrıca en az bir destekleyici gösterge
(swap, major fault, PSI) gerekir. Pencerede veri azsa sonuç üretilmez. Uyarı kanıt listesi,
zaman aralığı, güven ve belirsizlik metniyle oluşturulur. → `analysis/rules.py`

**S20. Neden ortalama değil medyan / oran?** Ortalama tek bir aşırı değerden etkilenir. CPU'da
"örneklerin %80'i eşik üstünde" ölçütü, disk ve bellekte pencere medyanı kullanılır. Böylece
kısa sıçramalar (`cpu_spikes` senaryosu) uyarı üretmez.

**S21. Neden QtCharts yerine kendi grafiğiniz?** Ek paket gerektirmez (Debian'da QtCharts ayrı
pakettir). Piksel başına min/maks seyreltmesi sayesinde 900 noktayı çizmek ucuzdur. Eşik çizgisi
ve uyarı aralığı gölgesi gibi bize özel öğeler kolayca eklenebilir. → `ui/charts.py`

**S22. Sentetik veri neden var, stres testi neden yok?** Stres testi gerçek sistemi zorlar ve
öneride yasaklandı. Sentetik kaynak, gerçek kolektörle aynı kümülatif sayaç yapısını üretir.
Böylece normalizasyon → tampon → kural hattının tamamı deterministik test edilir. Arayüz ve
raporlar sentetik veriyi açıkça etiketler.

**S23. Güvenlik sınırlarını nasıl kanıtlıyorsunuz?** `tests/test_cli_safety.py`, kodun soyut
sözdizimi ağacını (AST) tarar. `subprocess`, `socket`, `signal` gibi modüllerin ve `kill`,
`terminate`, `nice` gibi çağrıların bulunmadığını, `open()` çağrılarının yalnızca `"r"` kipinde
olduğunu doğrular. Ayrıca açık istek yokken hiçbir dosya yazılmadığını test eder.

**S24. Pardus'ta nasıl test ettiniz? Konteyner testi neyi kanıtlar, neyi kanıtlamaz?**
GitHub Actions her push'ta resmî Pardus 25.1 ve 25.2 Docker imajında (`pardus/yirmibes`)
bağımlılıkları **Pardus deposundan** kurar. Testleri root olmayan bir kullanıcıyla çalıştırır,
`.deb` paketini apt ile kurup dener, kabul betiğini (`scripts/pardus_kabul.py`) koşturur. Bu,
paket adlarını, Python/PySide6/psutil sürümlerini (3.13.5 / 6.8.2.1 / 7.0.0) ve standart
kullanıcıyla çalışmayı kanıtlar. **Kanıtlamaz:** Çekirdek GitHub sunucusunundur ve XFCE masaüstü yoktur. Bunlar temiz Pardus 25.1
XFCE VM'de ayrıca denendi (23 GEÇTİ, 0 KALDI) ve konteynerin göremediği kusurlar orada bulundu. → `.github/workflows/ci.yml`, `docs/PARDUS_DOGRULAMA.md`

**S25. Veri yetersizken uyarı neden kapanmıyor?** Örnekleme durakladığında veya veri boşluğu
olduğunda koşulun bittiği bilinemez. Uyarıyı "çözüldü" saymak sahte çözülmeye ve aynı yük için
birden çok uyarıya yol açardı. Bu yüzden kural "yetersiz veri" döndürünce aktif uyarı açık kalır.
Ancak veri bir değerlendirme dönemi + bekleme süresi boyunca yetersiz kalırsa kapatılır.
→ `analysis/engine.py`

**S26. Kayıt 2 sn aralıkla alındı ama 1 sn ayarıyla açıldı; ne olur?** Kurallar pencere başına
beklenen örnek sayısını örnekleme aralığından hesaplar. Ayardaki aralık kullanılsaydı her pencere
"yetersiz" sayılır ve hiç uyarı çıkmazdı. Motor, örneklerin **gözlenen** aralığını (medyan)
kullanır; ama yalnızca örnekler ayardan seyrekse. Daha sık örnek hiçbir zaman kapsam eksikliğine
yol açmaz; tersine uyarlama, canlı izlemede aralık büyütülünce açık uyarıyı yanlışlıkla "yetersiz
veri"ye düşürüyordu (son entegrasyonda düzeltildi). → `RuleEngine.effective_settings`

**S27. Eşikleri nasıl kalibre edersiniz?** `scripts/kalibrasyon.py`, olağan kullanım
kayıtlarında yanlış pozitif varsa eşiği yükseltir, bilinen yoğun kayıtta uyarı kaçarsa düşürür.
Yanlış pozitifte bir adım güvenlik payı eklenir, ama yalnızca beklenen yoğun kayıtlar o değerde
hâlâ yakalanıyorsa; yakalanmıyorsa öneri bunu açıkça yazar. VM'de 30 dk'lık (betikle canlandırılan)
kayıtta varsayılan eşikler değişiklik gerektirmedi. → `analysis/calibration.py`,
`docs/KALIBRASYON_SENTETIK.md`

**S28. Testlerinizin gerçekten kural mantığını sınadığını nereden biliyorsunuz?** Mutasyon
denemesi yapıldı: kural, motor ve pencere kodunda 23 bilinçli hata oluşturuldu ve her biri en
az bir testi düşürdü. Örneğin "her pencerede → herhangi bir pencerede" veya "medyan → ortalama"
değişiklikleri yakalanıyor. → `docs/TEST_RAPORU.md` §1.3

## 3. Kod değişikliği senaryoları (sınavda "şunu değiştirin" denebilir)

| Senaryo | Nereye dokunulur | Dikkat |
|---|---|---|
| Varsayılan örnekleme aralığını 5 sn yapın | `config.py` → `AppSettings.sample_interval_s` ve `AnalysisSettings.sample_interval_s` (ya da `--interval 5`) | Pencere en az 2 aralık olmalı (`validate`) |
| CPU eşiğini %90 yapın | `AnalysisSettings.cpu_high_pct` veya Ayarlar penceresi | `test_cpu_threshold_is_configurable` örnek alınabilir |
| Yeni kural: "yüksek iowait" | `analysis/rules.py`'de `Rule` alt sınıfı + `default_rules()`'a ekleme; `methodology.py`'ye eşik metni; testler | `split_windows` ve `Evidence` yapısını kullanın; pozitif, negatif ve sınır testi yazın |
| Ağ trafiği metriği ekleyin | `procfs.py`'de `/proc/net/dev` ayrıştırıcı, `RawSnapshot`/`SystemSample` alanı, `normalize.py`'de fark | Bu yalnızca okuma yapar, ağ bağlantısı kurmaz. Güvenlik testi etkilenmez |
| Geçmişi 60 dk yapın | `--history-minutes 60` veya `AppSettings.history_minutes` | Kapasite otomatik hesaplanır |
| Süreç sonlandırma düğmesi isteniyor | **Eklenmemeli**: proje salt-okunur tasarlandı ve güvenlik testi `kill/terminate` çağrısını yakalar | Gerekçeyi anlatın |
| PSI olmayan çekirdek | Değişiklik gerekmez | `read_pressure()` `None` döner; kanıt "ölçülemedi" olur |
| Grafik aralığına "Son 10 dk" ekleyin | `ui/main_window.py` → `RANGES` | — |

**S29. Arayüz neden bozuk bir dosyayla çökebiliyordu, nasıl önlendi?** Qt, Python'daki
`paintEvent` istisnasından sonra yarım kalmış çizimle devam edemez; `int(inf)` istisnası süreci
segfault ile kapatıyordu. İki savunma var: okurken `math.isfinite` denetimi ve çizimde `finite()`.
→ `export/json_export.py`, `ui/charts.py`

**S30. CSV injection nedir?** Hesap tablosu `=` ile başlayan hücreyi formül sayabilir. Süreç adını
herhangi bir kullanıcı seçebildiği için uyarı bağlamı saldırgan denetimindedir. Hücre başına `'`
eklenir. → `export/csv_export.py::safe_text`

**S31. Ekransız testler geçerken Pardus'ta neden kusur çıktı?** Offscreen eklentisinde panel, tema,
pencere odağı ve pencere yöneticisi yoktur. Durum çubuğunun panel altında kalması, koyu temada
kaybolan ızgara ve odaksız pencerede silikleşen yazılar ancak gerçek XFCE'de görülür.

**S32. Adı UTF-8 olmayan bir süreç dışa aktarmayı neden bozuyordu?** Linux'ta dosya ve süreç adları
bayt dizisidir; Windows-1254 ile adlandırılmış bir betiğin adı geçerli UTF-8 değildir. psutil
çözülemeyen baytları tek başına "vekil karakterler" (`\udcff`) olarak döndürür; bunlar UTF-8 dosyaya
yazılamaz ve `UnicodeEncodeError` (bir `ValueError`) dışa aktarmayı sessizce durduruyordu. Ad
kolektörde yazdırılabilir yapılıyor, dosya yazıcısı kodlanamayan karakteri `?` yazıyor ve beklenmeyen
hata kullanıcıya gösteriliyor. → `collectors/processes.py::clean_text`, `export/atomic.py`

**S33. Bir kayıt dosyası uygulamayı nasıl çökertebiliyordu?** `1.7e308` sonlu bir sayıdır, ama
`× 1,1` sonsuz olur ve eksen hesabı `OverflowError` verir. `paintEvent` içinde istisna olunca
`QPainter` kapatılmıyor, pencere kapanırken segmentation fault oluşuyordu. Artık |x| > 10¹⁸ değerler,
256 MiB'tan büyük dosyalar ve 100.000'den fazla örnek okurken reddediliyor; çizim `try/finally` ile
boyayıcıyı her durumda kapatıyor. → `export/json_export.py`, `ui/charts.py`

**S34. Uyarı metninde "%10,0 (eşik < %10,0)" neden yanlıştı?** Değer 9,97 idi ve tek ondalığa
yuvarlanınca eşiğin üstüne çıktı; kullanıcı koşulun neden sağlandığını anlayamıyordu. Değer artık
eşikten ayırt edilene kadar ek basamakla yazılıyor ("%9,97 (eşik < %10,0)"); ondalıklı eşikler de
ondalığıyla gösteriliyor (%82,5). → `core/formatting.py::fmt_value_near`, `fmt_compact`

**S35. Bir arayüz testi neden yalnızca Windows CI'da düştü?** Yazı tipi ölçüleri platforma bağlıdır.
Qt'nin ekransız (offscreen) eklentisi Windows'ta yazı tipi dosyası bulamayınca her karakteri yazı boyutu
genişliğinde çizen yedek motoru kullanır: "109,1 MiB/sn" normal boyutta bile 144 piksel tuttu, alan 103
pikseldi. Kutucuk yazıyı yalnızca normal boyuta kadar küçültüyordu. Artık normal boyutta da sığmayan değer
"…" ile kısaltılıyor ve tamamı ipucunda kalıyor; genişlik sabit piksel yerine yerleşimin gerçek kenar
boşluklarından hesaplanıyor. Windows'ta doğrudan denenemediği için hata Linux'ta aynı yedek motoru kullanan
`QT_QPA_PLATFORM=minimal` ile yeniden üretildi; bu bir benzetimdir. Asıl kanıt Windows CI sonucudur:
düzeltmeden sonra Windows'ta 450 test geçti, 9 Linux'a özgü test atlandı.
→ `ui/main_window.py::SummaryTile`

**S36. Mutasyon denemesi nedir, son kodda ne buldu?** Bir düzeltmeyi bilerek geri alıp ("mutant")
testlerin bunu yakalayıp yakalamadığına bakılır; yakalamıyorsa o davranış aslında test edilmiyordur.
Arayüz/dışa aktarmadaki 36 mutant son koda uygulanınca 34'ü yakalandı. Kaçan ikisi: (1) grafikte
`finite()` kaldırılınca sonsuz bir değer ekseni 10³⁰⁰'e taşıyordu, test yalnızca çökmemeye bakıyordu;
(2) kayıt okuyucuda NaN denetimi kaldırılınca NaN metrik geçiyordu, çünkü `abs(nan) > 1e18` False
döner. Testler güçlendirildi (459 → 460), yeniden koşuda 36/36. → `tests/test_ui_export_regressions.py`

**S37. CPU < %5 hedefi sağlandı mı?** Normal izlemede evet: son kodla Pardus VM'de %2,43 (tek çekirdek =
%100). Pencereyi kesintisiz sürükleyip sekme değiştirirken aynı otomatik betikle üç ölçüm %4,04, %4,37
ve %6,33 verdi; yani o senaryoda hedef her zaman sağlanmıyor. Bu süre boyunca olay döngüsünde 100 ms'yi
aşan bir aralık olmadı, arayüz donmadı. Raporda kısıt olarak yazılı (Bölüm 14.1, 16).

## 4. Üye bazında odak (öneri PDF'indeki sorumluluklara göre)

Her üye kendi alanını kodu açıp anlatabilmelidir. Kodun büyük kısmı Claude Code ile üretildiği için
(README §16) "kim yazdı" değil "nasıl çalışıyor ve neden böyle" sorusuna hazırlanın.

- **Eren (toplama, normalizasyon, tampon; ilk sürüm ve son entegrasyon):** S1–S11, S15–S18,
  S32–S35. `procfs.py`, `normalize.py`, `history.py`, `service.py`, `collectors/system.py`
  (`boot_clock`). `/proc` doğrulama tablosu ve performans ölçümü. Son entegrasyon: üç dalın
  birleştirilmesi, kod incelemesindeki bulgular ve regresyon testlerinin "eski kodda başarısız"
  doğrulaması (TEST_REPORT §1.1), teslim ZIP'inin temiz kurulum denemesi.
  *Hazırlık:* `python3 -m pardusinsight --headless --duration 10` çıktısındaki her sayıyı `/proc`
  dosyasıyla ilişkilendirin.
- **Yusuf (arayüz, grafikler, raporlama; Pardus VM):** S17, S21, S29–S31, S33, S36, S37. `ui/` paketi
  (`main_window.py`, `charts.py`, `worker.py`, `process_model.py`), `export/` (CSV formül koruması,
  atomik yazım, üzerine yazma onayı), Türkçe arayüz ve koyu tema düzeltmeleri. Pardus 25.1 XFCE
  VM'deki kabul koşusu, elle denenen maddeler (menü, htop, LibreOffice, koyu tema) ve gerçek yük
  denemesi (xz ile CPU uyarısı, kopyalama ile disk gözlemi); 5 Aralık'ta son kodun aynı VM'de README
  izlenerek yeniden doğrulanması.
  *Hazırlık:* `docs/PARDUS_SONUCLARI.md` ve `tests/test_ui_export_regressions.py`'den birer örnek
  anlatın.
- **Oğuz (analiz motoru, test, paketleme):** S19, S20, S22–S28. `rules.py`, `engine.py`,
  `calibration.py`, sentetik senaryolar, test stratejisi ve mutasyon denemesi, CI ve Pardus
  kapsayıcısı, `.deb` paketi, `pardus_kabul.py`.
  *Hazırlık:* `.github/workflows/ci.yml`'deki Pardus işini adım adım ve bir kural testini
  (pozitif/negatif/sınır) açıklayın.

Sunumda herkes **gerçekte yaptığı** işi anlatmalıdır. Git kayıtlarıyla karşılaştırılmış katkılar
teknik raporun 15. bölümündedir.

## 5. En sık sorulabilecek 10 soru (hızlı tekrar)

1. CPU % nasıl hesaplanıyor? → İki `/proc/stat` okuması arasındaki fark.
2. MemAvailable neden MemFree değil? → Önbellek geri kazanılabilir; çekirdeğin tahmini.
3. Major/minor fault farkı? → Diskten okuma gerekip gerekmemesi.
4. Swap doluluğu mu, etkinliği mi önemli? → Etkinlik (sayfa/sn).
5. Uyarı neden "kesin tanı" değil? → Eş zamanlılık nedensellik değildir; eşikler yalnızca tek bir
   VM'de, betikle canlandırılan kullanımla kalibre edildi.
6. Tek sıçrama neden uyarı üretmez? → İki ardışık pencere + oran/medyan.
7. GUI neden donmaz? → QThread worker + değişmez sonuç nesneleri.
8. Bellek neden büyümez? → 30 dk yaş sınırı + sabit kapasite.
9. Root olmadan ne okunamaz? → Başka kullanıcıların `/proc/<pid>/io` dosyaları.
10. Pardus ile ilişkisi? → Hedef Pardus 25.1 XFCE; Pardus deposundaki paketlerle ve `.deb` ile
    kurulum; CI'da resmî Pardus 25.1/25.2 kapsayıcısında standart kullanıcıyla test; temiz XFCE
    VM'de kabul testi.
