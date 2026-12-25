# SC4 Advanced Roads V0.1 test raporu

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
| Şehir içi kabul | Yol yerleştirme, grafik kontrolü, araç ve yaya geçişleri, güzergâh sorguları, kaydet/yeniden yükle, FPS ve ekran görüntüsü bekliyor. |

## QA senaryosu

1. İzole **Advanced Roads QA** bölgesinde yeni bir şehir açın. Bir düz yol, yol ucu, 90° dönüş, T ve dört kollu kavşak inşa edin. Karşı yönlerde döndürülmüş örnekleri ve beş yakınlaştırma seviyesini karşılaştırın.
2. Bağlantıların iki yanında ev ve iş alanları oluşturun, temel hizmetleri sağlayın ve gelişmeyi bekleyin. Güzergâh sorgusunda geçerli çalışan/yaya rotalarını ve kavşak geçişlerini inceleyin. Araç animasyonunu bağımsız gözlem olarak kaydedin.
3. Kaydedin, bölgeye dönün ve şehri yeniden açın. Doku, yol bağlantısı ve sorgu sonuçlarını kontrol edin. Ekran görüntüsünü kaydedin.
4. Aynı şehir, kamera ve simülasyon hızıyla prototip açık/kapalı ölçün. Başlatma, şehir açma süresi ve kare hızı örneklerini kaydedin. NAM ile birlikte testte NAM sürümü, trafik simülatörü seçimi ve sağdan trafik profilini kaydedin.

Önizleme PNG'si derlenen özgün dokuların temas sayfasıdır. Şehir içi test sonucu olarak kullanılmaz.
