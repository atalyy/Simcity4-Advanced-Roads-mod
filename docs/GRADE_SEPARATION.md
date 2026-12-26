# Grade Separation · NAM 50 uyumluluğu

Bu paket, Windows Steam 1.1.641.0 için NAM 50 sağdan trafik ve Avrupa doku profiliyle çalışacak şekilde derlenir. Aşağıdaki seviyeler ağın NAM’deki yetenekleridir. Bir seviyenin bulunması her açı, rampa veya çapraz ağ kombinasyonunun bulunduğunu göstermez. Yerleştirilen her ağ birleşimi için [manuel test rehberi](../TEST_GUIDE.md) uygulanır.

| Ağ | L-2 | L-1 | L0 | L1 · 7,5 m | L2 · 15 m | L3 · 22,5 m | L4 · 30 m |
|---|---|---|---|---|---|---|---|
| Road · iki yönlü, iki şerit | — | Road portalı ve URoad-2 | ✓ | Viyadük ve FLEX | Viyadük | — | — |
| OWR · tek yönlü | — | OWR portalı ve URoad-4 | ✓ | Viyadük ve FLEX | Viyadük | — | — |
| Avenue · bölünmüş dört şerit | — | Üstten geçen ağ olarak destekli | ✓ | Viyadük ve FLEX | Viyadük | — | — |
| NWM · AVE-2, TLA, RD, NRD, ARD ve OWR çeşitleri | — | Belgelenmiş FLEX overcrossing kombinasyonlarında üst ağ | ✓ | Ağ bazında hazır parça varsa | Ağ bazında hazır parça varsa | — | — |
| RHW-2, RHW-3 | — | Uygun RHW portalı ve URoad bağlantısı | ✓ | ✓ | ✓ | — | — |
| MIS, RHW-4 | — | Uygun RHW portalı ve URoad bağlantısı | ✓ | ✓ | ✓ | ✓ | ✓ |
| RHW-6S | — | NAM 50’de ilgili portal override’ı mevcut | ✓ | ✓ | ✓ | ✓ | ✓ |
| RHW-6C/7C/8C, RHW-8S/10S/12S | — | Üst ağ olarak uyumlu kombinasyonlar | ✓ | ✓ | ✓ | — | — |
| Demiryolu | — | Demiryolu üst ağ olarak geçilebilir | ✓ | ERRW | ERRW · 15,5 m | — | — |

L-1, oyunun Subway görünümündeki mantıksal yeraltı katmanını ifade eder. Road FLUP rota koordinatlarında yeraltı yolunun derinliği yaklaşık 10 metredir. Tekil NAM kaynağı `06702700` içinde −20, −10 ve 0 metre SC4PATH koordinatları görüldü. Bu kayıt, serbestçe çizilebilen ayrı bir L-2 katmanı veya özel L-2 portalı sağlamaz. L-2 deneysel araştırma alanıdır.

Subway aracı, NAM starter ile araç ağına dönüştürülür. Portallar araç, otobüs ve yük kamyonu taşımak üzere tasarlanmıştır. Yaya, toplu taşıma metrosu ve U-Drive-It, araç FLUP rotasına dâhil değildir. Diyagonal çapraz geçişleri, çoklu tünelleri ve desteklenmeyen portal kombinasyonlarını zorlamayın. OWR giriş/çıkış yönünü yerleştirmeden önce kontrol edin. Otomata animasyonu, simülasyonun rota sorgusundan ayrı bir göstergedir. [NAM FLUP kılavuzu](https://www.sc4nam.com/docs/feature-guides/flexible-underpasses/).

FLEX üst geçit Road, OWR ve Avenue için L1'dir. NAM aracında Tab ve Shift+Tab ağ seçer, Home ve End döndürür ve açıklığı değiştirir. Daha yüksek yollar, ilgili yükseklik starter’ı ve uygun FLEX yükseklik geçişleriyle kurulur. Page Up / Page Down için özel DLL veya kısayol yoktur. Sayısal yükseklik desteği ve geçiş çeşitleri ağ/şerit kombinasyonuna bağlıdır. [Road Viaducts](https://www.sc4nam.com/docs/feature-guides/road-viaducts/), [RHW matrisi](https://www.sc4nam.com/docs/tech-specs/realhighway/), [NAM terimleri](https://www.sc4nam.com/docs/reference/glossary/).

## Kaynak kapsamı

| İşlev | NAM 50 | SC4 Advanced Roads |
|---|---|---|
| Araç alt geçidi | FLUP portalı, Subway override starter, SC4PATH, kurallar ve gece modeli | Road ve OWR portal modellerine uyan özgün asfalt, beton, kenar işaretleri ve portal atlasları |
| Yol ve Avenue üst geçidi | L1/L2 viyadük, rampalar, FLEX araçları, kesişimler ve taşıyıcı modeller | Road, OWR ve Avenue düz viyadük tabliyeleri için beş çözünürlük |
| Yükseltilmiş RHW-4 | L1–L4, desteklenen geçişler ve rampalar | Dört seviyenin düz modellerinde paylaşılan özgün tabliye dokusu |
| Üç/dört seviyeli kavşaklar | Parça bazında geçerli NAM yükseklik ve rampa kombinasyonları | Kaynak seviyesinde örnek yerleşimlerin bağımsız SC4PATH kontrolü |
| Yaya alt/üst geçidi, bağımsız L-2, özel köprü, ses bariyeri ve menüler | Ayrı ağ ve proje gerektirir | Bu pakette yok |

Orijinal doku kodu, portal mesh'inin UV koordinatlarını yerel NAM dosyasından okuyarak özgün malzemeleri üretir. Mevcut NAM pikseli, S3D modeli, RUL, SC4PATH, LTEXT, ikon ve EXE/DLL, yeni DAT'a yazılmaz. Yoğunluk, trafik kapasitesi, inşa/bakım maliyeti ve menü girişleri NAM kaynaklarına bağlıdır. Kaldırma yalnızca karşılık gelen Grade Separation DAT'ını hedefler. Şehirlerde NAM yapıları kullanılıyorsa NAM kurulumu gereklidir.

## Profil ve çakışmalar

NAM 50’nin tek RHD controller’ı, kökte tek NAM.dll, Road/OWR/Avenue viyadükleri, FLUP ve RHW-4 bileşenleri ile Avrupa dokuları gerekir. Kurulum 28 hedef kaynak için geçerli NAM sağlayıcılarını ve dosya sırasını kontrol eder. Bu kaynakları kullanan başka bir reskin önce incelenmelidir. İzole profil, resmi arşivdeki bileşenlerden ve NAM’in Low trafik simülatöründen hazırlanabilir. Mevcut NAM kurulumunuzda farklı bir trafik simülatörü seçildiyse ikinci bir simülatör yüklemeyin.

SC4PATH statik kontrolleri koordinatları ve giriş/çıkış yönlerini karşılaştırır. Sonuçların şehir içindeki rota ve görsel doğrulaması [test raporunda](../TEST_REPORT.md) ayrı izlenir.
