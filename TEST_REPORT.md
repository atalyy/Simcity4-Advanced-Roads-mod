# SC4 Advanced Roads test raporu

## V0.2 Grade Separation · statik kabul

**Oyun içi kabul: Pending In-Game Testing.** Bu güncellemenin çalışması sırasında SimCity 4 başlatılmadı. Aşağıdaki sonuçlar yerel DBPF/FSH, S3D ve SC4PATH kaynakları ile kurulum kontrollerine aittir.

| Denetim | Sonuç |
|---|---|
| Orijinal paket | Ayrı DBPF 1.0 / indeks 7.0 içinde yalnızca 28 özgün FSH/DXT3. Yirmi tabliye kaynağı beş çözünürlük ve sekiz adet 256 px portal atlası. RHW-4 azami çözünürlük kaynağında dört gömülü mipmap. |
| NAM bağımlılıkları | NAM 50 arşivi SHA-256 ile doğrulandı. QA profiline 223 resmi NAM DAT ve tek NAM.dll kuruldu. Bir RHD controller, iki birincil RUL anahtarı ve Low trafik simülatörü. |
| Düz viyadük ve FLEX | L1/L2 Road, OWR ve Avenue modellerinin tabliye malzemesi ve 7,5/15 m araç rotaları doğrulandı. 12 FLEX üst geçit önizleme modelinde beklenen malzeme bulundu. |
| Araç portalları | Road girişinde karşılıklı iki araç yolu, OWR girişinde aynı yönde iki araç yolu bulundu. Her iki SC4PATH örneği NAM yeraltı düzlemi olan −10 m'ye iniyor. Sekiz atlas NAM portal modellerinin UV alanına oturacak şekilde üretildi. |
| Bağımsız geçişler | Yerel NAM SC4PATH kayıtları L0/L1 ve L0/L2 viyadüklerini, RHW-4 L2/L3 ve L3/L4 geçişlerini, ayrıca FLUP −10/0 m ve −10/7,5/15 m örneklerini bağımsız araç yollarıyla tanımlıyor. Bu örneklerde yollar kat değiştirmiyor. |
| Çakışma ve kaldırma | İzinli NAM sağlayıcıları ve yükleme sırası denetlendi. Yabancı FSH örtüşmesi, eksik NAM ve yinelenen birincil controller izole girdilerde reddedildi. QA profilinde kaldırma hedefi `-WhatIf` ile doğrulandı. |
| Ayrı test profili | **Grade Separation QA** bölgesi bir büyük şehir için hazırlandı. Hazırlık komutu `-PrepareOnly` ile Steam'e başlatma isteği göndermedi. |
| Etkin Plugins kurulumu | Grade Separation DAT etkin Belgeler/SimCity 4/Plugins dizinine ve izole QA profiline kuruldu. SHA-256 `761f43500e4009d1e5963c71e435324cf51013468e7a62b6e8d70aae4ed309d0`. Önceki V0.1 DAT ve Steam EXE hash'leri değişmedi. 429 canlı bölge dosyasının boyutu ve yazma zamanı aynı kaldı. |

| Oyun içi test | Durum |
|---|---|
| Road/OWR FLUP, RHW/MIS portalı, kavşak/otoyol/demiryolu altından geçiş, araç ve otobüs güzergâhı | **Pending In-Game Testing** |
| Road/OWR/Avenue L1/L2, düz ve desteklenen virajlı viyadükler, trafik yönü ve çapraz ağlar | **Pending In-Game Testing** |
| L3/L4 RHW, üç/dört seviyeli yerleşim, rampalar ve dönel kavşak çevresindeki bağımsız bağlantılar | **Pending In-Game Testing** |
| Kaydetme ve yeniden yükleme, grafik/aydınlatma, FPS ve oyun içi ekran görüntüsü | **Pending In-Game Testing** |

Özgün PNG, derlenen atlas ve tabliye malzemelerinin önizlemesidir. Test adımları [TEST_GUIDE.md](TEST_GUIDE.md) dosyasındadır.

Bağımsız L-2 ağı, özel Page Up/Page Down denetimi, yeni ulaşım menüleri, modeller halinde ses bariyeri ve işlevsel yaya alt/üst geçitleri bu paketin kapsamı dışındadır.

## V0.1 · önceki oturum

26 Aralık 2026 · Windows · Steam AppID 24780, build 4644414 · SimCity 4 1.1.641.0.

| Denetim | Gözlem |
|---|---|
| Steam ve Belgeler | Steam sistem kütüphanesinde bulundu. Belgeler OneDrive'a yönlendirilmiş. |
| Yedek | Regions ve Plugins kopyalandı. 429 dosya, 141.733.050 bayt. SHA-256 ile yedeklenen dosyalar canlı kopyalarla eşleşti. |
| EXE | İşlem öncesi ve kurulum sonrası SHA-256 eşleşti. |
| Eklenti derleme ve kurulum | DBPF 1.0 / indeks 7.0. 100 adet DXT3 FSH. 8–128 px arası her boyutta 20 kaynak. Yüklü kopyaların SHA-256 değeri derlemeyle eşleşti. |
| Çakışma denetimi | Temiz canlı Plugins içine kurulum geçti. İzole taramada aynı FSH kaynaklarını taşıyan ikinci dosya ve birincil controller anahtarının iki sağlayıcısı reddedildi. |
| Mevcut rota kaynakları | Yerel oyunda beş parçanın SC4PATH kayıtları bulundu. Uç 2, dönüş 4, düz 4, T 12 ve dört kollu 24 yol kaydı. Bu bir kaynak incelemesidir. |
| Steam başlatma | Canlı kurulumun EXE’si izole `-UserDir` ile açıldı. `SimCity 4` penceresi yanıt veriyordu. Test profilinde oyun yapılandırması ve başlangıç bölgeleri oluştu. |
| NAM 50 kaynak doğrulama | Resmi GitHub ZIP arşivinin SHA-256 değeri GitHub sürüm metadatasıyla eşleşti. NAM QA profiline 164 resmi DAT ve NAM DLL 1.3.1 kuruldu. RHD, Avrupa dokuları ve Low simülatörü seçildi. |
| NAM ile kaynak çakışmaları | Tek controller, iki birincil RUL anahtarı. Geliştirme paketleri yalnızca beklenen Road (100 FSH) ve AVE-2 (65 FSH) doku anahtarlarına çakıştı. |
| NAM AVE-2 mevcut rota kaynakları | NAM DBPF içindeki `51010000` (10 yol kaydı), `51010100` (8) ve `51010800` (6) SC4PATH kaynakları bulundu. |
| NAM ile Steam başlatma | `qa-nam` profilinde oyun penceresi yanıt verdi. `Plugins/NAM.log` 1.3.1 DLL, RUL2 motoru ve FLEX RUL0 kurulumunu kaydetti. EXE 4 GB yaması uygulanmadan açıldı. Pencere yanıt verirken anlık çalışma kümesi yaklaşık 147 MiB idi. |
| Şehir içi kabul | Yol yerleştirme, grafik kontrolü, araç ve yaya geçişleri, güzergâh sorguları, kaydet/yeniden yükle, FPS ve ekran görüntüsü bekliyor. |

## QA senaryosu

1. İzole **Advanced Roads QA** bölgesinde yeni bir şehir açın. Bir düz yol, yol ucu, 90° dönüş, T ve dört kollu kavşak inşa edin. Karşı yönlerde döndürülmüş örnekleri ve beş yakınlaştırma seviyesini karşılaştırın.
2. Bağlantıların iki yanında ev ve iş alanları oluşturun, temel hizmetleri sağlayın ve gelişmeyi bekleyin. Güzergâh sorgusunda geçerli çalışan/yaya rotalarını ve kavşak geçişlerini inceleyin. Araç animasyonunu bağımsız gözlem olarak kaydedin.
3. Kaydedin, bölgeye dönün ve şehri yeniden açın. Doku, yol bağlantısı ve sorgu sonuçlarını kontrol edin. Ekran görüntüsünü kaydedin.
4. Aynı şehir, kamera ve simülasyon hızıyla prototip açık/kapalı ölçün. Başlatma, şehir açma süresi ve kare hızı örneklerini kaydedin. NAM ile birlikte testte NAM sürümü, trafik simülatörü seçimi ve sağdan trafik profilini kaydedin.

Önizleme PNG'si derlenen özgün dokuların temas sayfasıdır. Şehir içi test sonucu olarak kullanılmaz.
