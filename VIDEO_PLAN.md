# Demo Videosu Planı (8–10 dakika)

> Bu belge yalnızca çekime hazırlık içindir. **Video henüz çekilmedi**; bağlantı
> `VIDEO_LINK.txt` içinde `VIDEO_LINK_PENDING` olarak bekliyor.
> Aşağıdaki konuşmacı dağılımı süreleri dengelemek için bir **öneridir**. Gerçek görev
> dağılımının yerine geçmez. Her üye videoda kendi gerçek katkısını anlatmalıdır.

Aşama 2 yönergesinin video için şartları:
- Video 8–10 dakika sürmeli.
- Video yalnızca slaytlardan oluşmamalı, yazılımın çalıştığı görülmeli.
- Anlatım gerçek bir kullanım senaryosu üzerinden yapılmalı.
- Projenin temel işlevleri ve katkısı gösterilmeli.

## 1. Çekim öncesi hazırlık

- [ ] Pardus 25.1 XFCE VM, **standart kullanıcı** oturumu (sudo grubunda olmayan hesap).
- [ ] **Son kod** VM'de: `main`'in son hâli (`git pull`) veya teslim ZIP'i. Kurulum tamam:
      `.deb` paketi (`python3 scripts/build_deb.py && sudo apt install ./dist/pardusinsight_0.1.0_all.deb`)
      veya [docs/KURULUM.md](docs/KURULUM.md) seçenek A. `python3 -m pytest -q` → **460 passed**.
      (Son kod 5 Aralık'ta Pardus 25.1 XFCE VM'de doğrulandı: PARDUS_VALIDATION.md §4.)
- [ ] Koyu temayı gösterecekseniz uygulamayı **menüden** açın; tema değişikliğinden sonra açık olan
      pencereyi kapatıp yeniden açın.
- [ ] Ekran çözünürlüğü en az 1280×800; yazı tipi ölçeği okunaklı. Bildirimler kapalı.
- [ ] Terminal yazı tipi büyütülmüş, komut geçmişi temizlenmiş.
- [ ] Ekran kaydı aracı (ör. SimpleScreenRecorder veya OBS) ve mikrofon testi yapılmış.
- [ ] Firefox'ta birkaç sekme açılmaya hazır. LibreOffice ile bir belge, kopyalanacak büyük
      bir dosya (ör. 2–4 GiB ISO) hazır. **Stres testi aracı kullanılmayacak.**
- [ ] Gerçek CPU uyarısı için olağan bir sıkıştırma işi hazır (VM'de 1 Aralık'ta denendi: xz işi
      başladıktan 56 sn sonra "Kalıcı CPU yoğunluğu", "yükün ~%98'i xz kaynaklı"):
      `tar -cf - /usr/lib | xz -T0 -6 > /tmp/deneme.tar.xz` (çekimden sonra `rm /tmp/deneme.tar.xz`).
- [ ] `scenarios/demo.json` ve `scenarios/cpu_spikes.json` dosyaları yerinde.
- [ ] Uygulama en az 2–3 dakika önceden açılmış, grafiklerde geçmiş birikmiş olsun.

## 2. Akış ve konuşmacı önerisi (toplam ~9:30)

| Süre | Konuşmacı (öneri) | Ekran | Anlatılacak |
|---|---|---|---|
| 0:00–0:40 | Eren | Başlık ekranı (tek slayt), ardından Pardus masaüstü | Problem: yavaşlamanın nedenini tek tek araçlarla yorumlamak zor. Amaç: salt-okunur, açıklanabilir analiz. Ekip tanıtımı |
| 0:40–1:40 | Yusuf | Terminal: `id`; menüden **Sistem → PardusInsight** (veya `pardusinsight`). Genel Bakış sekmesi | Standart kullanıcıyla açılış (root yok). Kartlar: CPU/RAM/swap/disk. 2 sn örnekleme, 30 dk tampon. Durum satırında uygulamanın kendi CPU/RAM kullanımı |
| 1:40–2:50 | Yusuf | **Gerçek kullanım senaryosu:** Firefox'ta sekmeler açılır, LibreOffice açılır, büyük dosya kopyalanır; ardından terminalde xz sıkıştırması başlatılır. Grafikler canlı izlenir | Grafiklerin tepkisi, disk G/Ç grafiği. ~1 dk sonra **gerçek** "Kalıcı CPU yoğunluğu" uyarısı ve "xz kaynaklı" açıklaması (uyarı sekmesinde kanıt tablosu). Kopyalama 1 dakikadan uzun sürerse disk "Gözlem" uyarısı çıkabilir; çıkmazsa Kural durumu tablosunda nedenini göster. Bunun sentetik değil gerçek ölçüm olduğunu (şerit yok) belirtin |
| 2:50–3:50 | Eren | Metodoloji sekmesi + `pardusinsight/collectors/procfs.py` | İşletim sistemleri bağlantısı: `/proc/stat` farklarıyla CPU %, `/proc/meminfo` MemAvailable, `/proc/vmstat` pswpin/pgmajfault, `/proc/diskstats`. Fark/süre hesabı, ilk örnekte hızın bilinmemesi |
| 3:50–4:30 | Eren | Mimari şema (teknik rapordan tek görsel) | 5 katman, arka plan QThread, ardışık pencereler, kural motoru |
| 4:30–6:00 | Oğuz | Kayıt/senaryo aç → `scenarios/demo.json`. **Sarı "DEMO / SENTETİK VERİ" şeridini göster** | Bellek baskısı uyarısı: ana koşul ve destekleyici göstergeler, eşikler, zaman aralığı, güven, belirsizlik. CPU uyarısı: "cc1plus (3 süreç) kaynaklı". Disk: yalnızca "Gözlem" |
| 6:00–6:40 | Oğuz | `scenarios/cpu_spikes.json` → Kural durumu | Yanlış alarm karşı-örneği: kısa sıçramalar uyarı üretmez ve nedeni tabloda yazar |
| 6:40–7:20 | Oğuz | Terminal: `python3 -m pytest -q` (460 test); tarayıcıda GitHub Actions (Pardus 25.1/25.2 kapsayıcısı işleri) | Test sayısı. Pozitif, negatif, eşik sınırı ve mutasyon denemesi. AST ile güvenlik denetimi. Kapsayıcı testinin neyi kanıtladığı ve neyi kanıtlamadığı (XFCE ve gerçek çekirdek VM'de) |
| 7:20–8:20 | Yusuf | Süreçler sekmesi (sırala/filtrele), Ayarlar (CPU eşiği değişince Metodoloji güncellenir), CSV ve JSON dışa aktarma, dosyanın metin editöründe açılması | Dışa aktarma yalnızca kullanıcı isteğiyle yapılır. `data_source` sütunu, birimler, eksik değerlerin gösterimi |
| 8:20–9:00 | Eren | Hakkında penceresi, `scripts/perf_check.py --gui` çıktısı | Güvenlik yaklaşımı (sinyal yok, ağ yok, sistem ayarı yok). Pardus üzerinde ölçülen CPU/RAM değerleri ve yanıt verebilirlik: son kodla normal izlemede %2,43, kesintisiz etkileşimde üç ölçümde %4,04 / %4,37 / %6,33 (hedefin her zaman sağlanmadığı senaryo; ikisini karıştırmayın). Son entegrasyonda bulunan bir hatanın örneği (ör. eşiğe yakın değerin yuvarlanması) |
| 9:00–9:30 | Üçü birlikte | Kapanış slaytı | Özgün katkı (açıklanabilir, pencereli kurallar). Bilinen kısıtlar. Her üyenin bir cümleyle kendi gerçek katkısı |

Önerilen süre dengesi (Aşama 1 sorumluluklarına göre):
- **Eren ~3:00:** giriş; `/proc` ve metodoloji; mimari; güvenlik ve performans.
- **Yusuf ~3:10:** açılış ve arayüz; gerçek kullanım senaryosu; süreç tablosu, ayarlar, dışa aktarma.
- **Oğuz ~2:50:** demo analizi, karşı-örnek, testler ve CI.
- Kapanış (0:30) ortak.

## 3. Çekim sırasında dikkat

- Sentetik veri gösterilirken şeridin görünür olduğundan emin olun. Sentetik veri gerçek ölçüm gibi anlatılmamalıdır.
- Uyarıların "kesin tanı değil, olasılık" olduğunu en az bir kez söyleyin.
- Root veya `sudo` ile uygulama çalıştırmayın (kurulum adımı hariç; o kısım videoda gösterilmek zorunda değil).
- Ekranda kişisel bilgi (e-posta, tarayıcı geçmişi, başka dosyalar) görünmesin.

## 4. Çekim sonrası

1. Videoyu 8–10 dakika aralığında kalacak şekilde kırpın.
2. YouTube'a "Liste dışı" (unlisted) veya "Herkese açık" olarak yükleyin. Gizli (private) video değerlendiriciler tarafından açılamaz.
3. Bağlantıyı gizli pencerede (oturum açmadan) açarak erişimi doğrulayın.
4. `VIDEO_LINK.txt` içindeki `VIDEO_LINK_PENDING` satırını gerçek bağlantıyla değiştirin.
5. Teslim ZIP'ini yeniden oluşturun: `python3 scripts/build_submission.py`.
6. [FINAL_CHECKLIST.md](FINAL_CHECKLIST.md) içindeki video maddelerini işaretleyin.
