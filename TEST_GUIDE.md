# Grade Separation · manuel test rehberi

Bu testleri SimCity 4'ü açmaya hazır olduğunuzda uygulayın. Canlı şehir yerine **Grade Separation QA** bölgesinde yeni bir şehir kurun. Test profili canlı Belgeler altındaki Regions dizininden ayrı tutulur.

## 1. Test profilini açma

Masaüstündeki proje klasöründen aşağıdaki komut yalnızca dosyaları ve bölgeyi hazırlar.

```powershell
$qa = Join-Path $env:LOCALAPPDATA 'SC4-Advanced-Roads/qa-grade'
.\tools\launch_qa.ps1 -UserDir $qa -GradeSeparation -AllowNamTextureOverrides -PrepareOnly
```

Testi yapmak istediğinizde aynı komutu `-PrepareOnly` olmadan kendiniz çalıştırın. Steam açıldıktan sonra bölge seçicisinden **Grade Separation QA** seçin. Düz bir alanda şehir kurun, düz koridorların uçlarını birbirinden ayırın ve çalışan konut/iş bölgeleri ile güç sağlayın. Ayrı kesişimleri karıştırmamak için test alanları arasında mesafe bırakın.

## 2. Alt geçitler

1. Otoyollar menüsündeki NAM Subway tabanlı **Flexible Underpasses** aracından iki Road portalı yerleştirin. Açık yol ağzı ve yeraltı uçları birbirini karşılasın. Yüzey bağlantılarını Road aracıyla kurun.
2. NAM’in URoad-2 starter parçasını kullanın. Subway görünümüne geçip Subway ile starter üzerinden portalları birbirine bağlayın. Yanlışlıkla normal yolcu metrosu olarak kalan bölümleri düzeltin. Doğrudan araç rotası oluşmasını sağlamak için yüzeyde alternatif bağlantıyı ilk testte ayırın.
3. İşleyen iki yönü ayrı ayrı sorgulayın. Aynı deneyi ayrı bir noktada OWR portalı ve uyumlu URoad-4 starter ile tek yönlü yapın. OWR yönlerini çıkışa doğru denetleyin.
4. NAM FLEX Overcrossing seçimiyle bu bağlantıyı bir zemin Road kavşağı, bir RHW bölümü ve bir RRW hattının altından ayrı ayrı geçirin. Dik açılı örneklerle başlayın. Yeraltı bağlantısı ile üst ağın seçili güzergâhlarını ayrı sorgulayın.
5. Uyumlu RHW-4 ve MIS portal örneğini ayrıca deneyin. Portal uçlarında şerit/dönüş yönü, kapalı görünüm ve kesintisiz güzergâhı denetleyin. Gündüz ve gece görünümünü karşılaştırmak için portallara güç verin. Yaya veya Subway yolcu trafiğini araç FLUP koridoruna bağlamayın.

## 3. Üst geçitler ve çok seviyeli geçişler

1. Road, OWR ve Avenue L1 FLEX Overpass parçalarını sırayla kurun. Tab / Shift+Tab ile ağ tipini ve Home / End ile açıklık ve yönü seçin. Açıklığın ortasından zemin yolunu sürükleyin. Aynı deneyi bir demiryolu ile tekrarlayın.
2. Road, OWR ve Avenue için L1 ve L2 starter ve yükseklik geçişlerini kullanarak ayrı düz ve desteklenen virajlı viyadükler kurun. Tabliye dokusunu ve rampayla birleşen kenarları bütün yakınlaştırmalarda kontrol edin. Yol güzergâhının yükseklik geçişlerinde devam ettiğini doğrulayın.
3. RHW-4 veya MIS parçalarıyla L0, L1 ve L2 koridorları oluşturun. Ayırıcı yükseklik geçişleriyle L3 ve daha sonra L4'ü ekleyin. Çapraz ağların bağımsızlığını önce rampsız test edin. Ardından belgelenmiş rampaları birer birer ekleyin ve yalnızca amaçlanan bağlantıların oluştuğunu sorguda kontrol edin.
4. Desteklenen zemin dönel kavşağının yakınında alttan geçen doğrusal FLUP veya üstten geçen viyadük bağlantısını ayrı ağ olarak deneyin. NAM kombinasyonu doğru yere oturmuyorsa zorlamayın. Dönel kavşak altındaki bağlantıyı, dönel kavşağa bağlanan bir rampa ile karıştırmayın.

## 4. Kayıt ve kanıt

- Her örnek için oyun/NAM sürümünü, ağ tipini, yüksekliği, yönü, kullanılan starter/FLEX parçasını ve güzergâh sorgusunu yazın.
- Gündüz/gece ve yakından/uzaktan görüntü alın. Üst ve alt seviyenin geçerli rotalarını ayrı ekran görüntülerinde yakalayın. Araç animasyonu gözlemini ayrıca kaydedin.
- Şehri kaydedin, bölgeye çıkın ve yeniden yükleyin. Geçiş, doku, sorgu ve kaydın tekrarlandığını doğrulayın.
- Aynı kamera, şehir ve simülasyon hızında tablo oluşturup FPS / açılış süresini karşılaştırın. Grafik çakışması, boş model, yanlış yön veya bozuk güzergâhta parçayı ve hangi döndürmede oluştuğunu not edin.
- [TEST_REPORT.md](TEST_REPORT.md) dosyasındaki ilgili **Pending In-Game Testing** satırını ancak gözlem ve tekrar sonrası güncelleyin.
