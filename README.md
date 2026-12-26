# SC4 Advanced Roads

**Kara Production** · **V0.2 Grade Separation** · SimCity 4 Deluxe Edition (Steam, Windows)

## Grade Separation

V0.2, NAM 50 Avrupa ve sağdan trafik profilinde Road/OWR FLUP girişlerine, Road/OWR/Avenue L1–L2 viyadüklerine ve RHW-4 L1–L4 düz tabliyelerine özgün malzemeler ekler. NAM portal, model, FLEX, transit güzergâhı, inşaat, bakım ve menü kaynaklarını sağlar. Paketin 28 FSH kaynağı ayrı bir DAT olarak kurulur. [Yükseklik ve ağ matrisi](docs/GRADE_SEPARATION.md) · [Türkçe manuel test rehberi](TEST_GUIDE.md).

Kurulu NAM bileşenlerini kullanarak oyun açmadan derleme ve kurulum:

```powershell
py -3.12 -m pip install -r requirements.txt
.\build.ps1 -GradeSeparation
.\install.ps1 -GradeSeparation -ScanOnly
.\install.ps1 -GradeSeparation
```

İzole test kurulumu için resmi NAM 50 GitHub ZIP paketini `py -3.12 tools/prepare_nam_qa.py <arsiv> --grade-separation` komutuna verin. `.\build.ps1 -GradeSeparation -NamPlugins <QA-Plugins>` seçeneği yerel QA kaynaklarıyla derler. `.\uninstall.ps1 -GradeSeparation -WhatIf` kaldırılacak dosyayı gösterir. NAM ve diğer Advanced Roads paketleri ayrı yönetilir.

![Original Grade Separation materials](artwork/grade-separation-preview.png)

**English.** Grade Separation adds original portal and deck art to selected NAM 50 underpasses, overpasses, and elevated road networks. It reuses NAM’s simulation and construction tools. Static verification is recorded in [TEST_REPORT.md](TEST_REPORT.md). Gameplay acceptance is **Pending In-Game Testing**.

## Türkçe

Anadolu Kent Yolu, standart iki şeritli **Road** ağı için özgün bir görünüm sunar. Düz yol, yol ucu, kare tabanlı 90° dönüş, T ve dört kollu kavşak kapsanır. Asfalt, beyaz şeritler, kaldırım ve zebra çizgileri beş yakınlaştırma seviyesinde üretilir. Road aracı, mevcut yol geometrisi, sağdan trafik, rota kaynakları ve yol maliyetleri oyundan gelir. V0.1 bir doku paketidir. Görünüm kapsamı dışındaki diyagonaller, özel geçişler ve diğer ağ parçaları o an yüklü kaynağın dokusunu kullanır.

Steam sürümü 1.1.641.0 hedeflenir. PowerShell ve Python 3.12 gerekir.

```powershell
py -3.12 -m pip install -r requirements.txt
.\build.ps1
.\install.ps1 -ScanOnly
.\install.ps1
```

Derleme yerel Steam kurulumunu bulur, ağ dosyasının kaynak anahtarlarını doğrular ve `dist/SC4-Advanced-Roads-v0.1.dat` üretir. Yükleyici Windows'un Belgeler konumunu kullanır, OneDrive yönlendirmesini izler ve dosyayı `Plugins/zzz_SC4-Advanced-Roads` altına koyar. Özel oyun profili için `-UserDir <dizin>` kullanılır. Oyunu kapattıktan sonra kurulum veya kaldırma yapılır.

NAM 50 bağımsız bir eklentidir. Kullandığınız NAM doku seçeneği ortak FSH anahtarlarına sahipse tarama bunları listeler. Sadece NAM doku çakışmalarını inceleyip bizim görünümümüzün öncelikli olmasını istediğinizde `-AllowNamTextureOverrides` verin. Diğer eklentilerle çakışmalar kurulum hatasıdır. Tek sağdan trafik controller profili kullanın. [Teknik notlar](docs/TECHNICAL.md) ve [resmi NAM kurulumu](https://www.sc4nam.com/docs/getting-started/installation/).

### NAM AVE-2 doku eki

Ek paket, NAM 50’nin bölünmüş iki şeritli AVE-2 ağının düz, uç ve 90° dönüş parçalarına özgün refüj, asfalt ve kenar çizgileri ekler. Kullanmak için NAM menüsünden **AVE-2 Starter** seçin ve Road aracıyla uzatın. Starter, rota, maliyet ve diğer parçalar NAM’den gelir.

```powershell
$qa = Join-Path $env:LOCALAPPDATA 'SC4-Advanced-Roads/qa-nam'
# Yeni bir NAM QA profili için resmi GitHub sürüm ZIP dosyasını verin.
py -3.12 tools/prepare_nam_qa.py 'C:\Downloads\NetworkAddonMod_Setup_Version50.zip'
$textures = Get-ChildItem -LiteralPath "$qa/Plugins" -Recurse -File -Filter 'EU_Common_NWM AVE-2.dat'
.\build.ps1 -NamAve2Textures $textures.FullName
.\tools\launch_qa.ps1 -UserDir $qa -NamAve2 -AllowNamTextureOverrides
```

NAM 50’nin kurulu olduğu diğer profillerde aynı ek `.\install.ps1 -NamAve2 -AllowNamTextureOverrides` ile yüklenir. Kaldırmak için `.\uninstall.ps1 -NamAve2` kullanılır. Varsayılan araçlar Windows Belgeler profilini hedefler, QA dizinini yönetirken `-UserDir` verin.

```powershell
.\tools\launch_qa.ps1
.\uninstall.ps1 -WhatIf
.\uninstall.ps1
```

QA komutu Steam'i ayrı bir kullanıcı diziniyle açar. Bölge menüsünden **Advanced Roads QA** seçilir. Kaldırma, eşleşen prototip dosyasını siler ve görsellerin alttaki oyun/NAM kaynağına dönmesini sağlar. NAM’i ayrıca kaldırmak kayıtlı şehirlerde NAM ağ parçalarını ve bağlantılarını etkileyebilir.

## English

**Anatolian Urban Road** is a right-hand-traffic visual prototype for the existing two-lane Road tool. It adds original asphalt, white markings, curbs, pavements, and zebra markings for straight tiles, ends, 90° turns, T junctions, and four-way junctions. Place it with the standard Road tool. Construction and upkeep use the base network's rates. Coverage, local checks, and outstanding play tests are in [TEST_REPORT.md](TEST_REPORT.md).

![Original network texture preview](artwork/road-texture-preview.png)

The optional **AVE-2 add-on** adds original divided-road textures for NAM 50's AVE-2 straight, end, and 90° turn tiles. Use NAM’s AVE-2 starter and extend it with the Road tool.

![Original AVE-2 texture preview](artwork/ave2-preview.png)
