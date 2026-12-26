# Teknik notlar

Steam AppID 24780, Windows 1.1.641.0. Resmi kararlı NAM 50, 18 Ağustos 2026 sürümü. NAM Lite 4 farklı kapsamda bir pakettir. Tam NAM 50, `NAM.dll` gerektirir ve 4 GB EXE yaması isteğe bağlıdır. Sağdan trafik (RHD) seçeneği kurulu oyunun trafik yönüyle eşleşmelidir.

| Çalışma alanı | Kullanım |
|---|---|
| DBPF 1.0, indeks 7.0 | Eklenti kapsayıcısı ve kurulum öncesi kaynak anahtarı taraması |
| FSH SHPI/G264, DXT3 | Alfa kanallı yol dokuları, grup `1ABE787D`. En küçükten en büyüğe 8, 16, 32, 64 ve 128 px |
| RUL0, RUL1, RUL2, INRULs | Sırasıyla yerleştirilebilir araç/parça tanımları, ağlar arası kesişim, override ağı döşeme kuralları ve ağın kendi yerleştirme kuralları. V0.1 mevcut sistemi kullanır |
| SC4PATH | Araç ve yaya rotaları. Yolun gerçek bağlantısı çizgilerin görünümünden bağımsızdır |
| S3D ve Exemplar | 3B parçalar ve oyun özellikleri için sonraki prototiplerin araştırma alanı |
| NAM Controller Compiler / Scala Metarules | Controller ve kaynak kural üretimi için yukarı akış araçları. Derleme gerekirse sonraki sürümlerde tek bir uyumlu controller üretilir |
| NAM DLL / C++ | NAM 50 motor entegrasyonu. Kare tabanlı yerleşim korunur. Özel C++ DLL geliştirme V0.1 kapsamının dışındadır |
| iLive Reader | DBPF kaynaklarını bağımsız incelemek için harici görsel araç |

## Özgün kaynaklar

Road taban örnekleri `00004B00` (düz), `00000300` (uç), `00000F00` (90°), `00005700` (T), `00020700` (dört kollu kavşak). Her grupta görünüm alt numarası ve yakınlaştırma seviyesi, Steam DBPF indeksindeki TGI ile eşleştirilir. Geometri analitik olarak çizilir ve gren deterministik olarak üretilir.

AVE-2 eki `51010000`, `51010100` ve `51010800` NAM 50 taban ailelerine yeni görseller verir. Fiziksel şerit konumu, kaynak ağın yollarıyla eşleştirilir. Resmi NAM Avrupa doku DAT’ı yalnızca indeks doğrulamasında kullanılır. Üç FSH ailesinin geçerli görünüm varyantları ve yakınlaştırma seviyeleri oluşturulur. Ağın kalan dokuları, starter aracı ve yolları NAM’e aittir.

## NAM'den gelen işler

NAM’in ağ seviyesindeki özellikleri kendi lisansı ve dağıtımıyla gelir. RUL2 motoru, NWM ağları, RHW rampaları, FLEX, kapasite ve hız değerleri, SC4PATH, otomata ve trafik simülatörü NAM bileşenlerinin sorumluluğundadır. Bizim paketin TGI kesişimi, seçili ağ dokularında bilinçli görsel override alanıdır. Birden fazla tam NAM controller eklenmez. Yol modunun DAT dosyasında bir controller, trafik simülatörü, örnek özellik kaynağı veya özel DLL bulunması kurulum öncesinde reddedilir.

NAM Team kaynak kodu yerel inceleme revizyonu `43071da9e4dc92a9421adf9d911b6c83ca62a6ac`. Klasörler `Controller/RUL0`, `RUL1`, `RUL2`, `INRULs` ve Scala çözücüler incelendi. [NAM kaynakları](https://github.com/NAMTeam/Network-Addon-Mod), [teknik sözlük](https://www.sc4nam.com/docs/reference/glossary/), [DLL özellikleri](https://www.sc4nam.com/docs/feature-guides/nam-dll/), [sürüm geçmişi](https://www.sc4nam.com/docs/reference/nam-version-history/).
