# Deney Sonuçları

Bu dosya `python experiments.py` ile otomatik üretilmiştir.

## Deney 1: Örnek web üzerinde PageRank ve HITS

| Sayfa | PageRank | Hub | Authority | Gelen bağlantı | Giden bağlantı |
|---|---|---|---|---|---|
| A | 0.1848 | 0.3044 | 0.4622 | 2 | 2 |
| B | 0.1035 | 0.5052 | 0.1445 | 1 | 2 |
| C | 0.2455 | 0.6898 | 0.4964 | 3 | 3 |
| D | 0.1386 | 0.2009 | 0.5675 | 2 | 1 |
| E | 0.2123 | 0.2834 | 0.4230 | 2 | 2 |
| F | 0.1152 | 0.2357 | 0.1346 | 1 | 1 |

- PageRank 47 iterasyonda yakınsadı (0.34 ms), toplam kütle = 1.000000.
- Özvektör çözümü ile en büyük fark: 1.67e-11
- HITS 78 iterasyonda yakınsadı; özvektör farkı: hub 3.26e-11, authority 4.82e-11

![](1_ornek_web_pagerank.png)

![](1_ornek_web_hits.png)


## Deney 2: Dead End (ölü yol)

D sayfasının hiç dışa bağlantısı yok. Geçiş matrisinde D'nin satırı sıfır olduğu için matris stokastik değildir; gezgin D'ye geldiğinde kaybolur.

| Yöntem | Toplam kütle (son) | Skorlar (A / B / C / D) |
|---|---|---|
| Düzeltmesiz, α = 1 | 1.01e-09 | 0.0000 / 0.0000 / 0.0000 / 0.0000 |
| Teleport + düzeltme, α = 0.85 | 1.000000 | 0.3411 / 0.1924 / 0.1924 / 0.2742 |

Düzeltmesiz durumda toplam olasılık her iterasyonda azalarak sıfıra gider; skorlar anlamsızlaşır. Dead end'deki kütle tüm sayfalara eşit dağıtılınca toplam her adımda 1 kalır.

![](2_dead_end.png)


## Deney 3: Spider Trap (örümcek kapanı)

C sayfası yalnızca kendine bağlanıyor. Gezgin C'ye girince çıkamaz; teleportation olmadan tüm olasılık kütlesi C'de toplanır.

| α | C'nin PageRank'i | İterasyon |
|---|---|---|
| 1.00 | 1.0000 | 71 |
| 0.99 | 0.9732 | 69 |
| 0.85 | 0.7058 | 47 |
| 0.50 | 0.4118 | 23 |

Teleportation, gezgine her adımda (1 - α) olasılıkla kapandan kaçma şansı verir. α küçüldükçe kapanın emdiği pay azalır.

![](3_spider_trap.png)

![](3_spider_trap_bar.png)


## Deney 4: Sönümleme faktörü α'nın yakınsamaya etkisi

Graf: Rastgele Web (500 sayfa, 10 topluluk), 2894 bağlantı, 25 dead end. Durma ölçütü: ||r_{t+1} - r_t||₁ < 1e-10.

| α | İterasyon | Teorik üst sınır (log(ε/2) / log α) | Gözlenen azalma oranı | Süre (ms) | Toplam kütle | İterasyon (topluluksuz graf) |
|---|---|---|---|---|---|---|
| 0.50 | 27 | 35 | 0.487 | 0.7 | 1.000000 | 16 |
| 0.85 | 105 | 146 | 0.835 | 2.8 | 1.000000 | 24 |
| 0.99 | 781 | 2361 | 0.977 | 20.9 | 1.000000 | 29 |

Google matrisinin ikinci en büyük özdeğeri |λ₂| ≤ α olduğundan hata her iterasyonda en fazla α katına iner (noktalı çizgiler). Gözlenen azalma oranı (son iterasyonlarda r_{t+1}/r_t) her durumda α'nın hemen altındadır. α → 1 iken yakınsama belirgin şekilde yavaşlar: α = 0.99'da 0.85'e göre yaklaşık 7 kat daha fazla iterasyon gerekir. Gerçek web gibi topluluk (site) yapısı olan graflarda |λ₂| α'ya çok yakın olur, bu yüzden teorik sınır gerçekçidir. Yapısız rastgele grafta ise gezgin topluluklar arasında hızlı karıştığı için yakınsama çok daha hızlıdır (son sütun). α = 0.85, hız ile bağlantı yapısına sadakat arasında bir dengedir.

![](4_alpha_yakinsama.png)

![](4_alpha_iterasyon.png)

## Deney 5: α'nın sıralamaya etkisi

| α | Top-10 örtüşmesi (α = 0.85 ile) | En yüksek skor | Gini (eşitsizlik) |
|---|---|---|---|
| 0.50 | 9/10 | 0.0089 | 0.265 |
| 0.85 | 10/10 | 0.0162 | 0.483 |
| 0.99 | 4/10 | 0.0501 | 0.671 |

α küçüldükçe teleportation baskın olur ve skorlar uniform dağılıma yaklaşır (Gini düşer). α büyüdükçe bağlantı yapısı daha belirleyici olur; popüler sayfalar daha yüksek pay alır. α = 0.99'da ise sıralama da belirgin biçimde değişir: kütle, dışarıya az bağlantı veren toplulukların içinde birikir (spider trap etkisine benzer). Bu, α'nın 1'e çok yakın seçilmemesinin ikinci nedenidir.


## Deney 6: HITS (hub ve authority)

| Sayfa | Hub | Authority | PageRank |
|---|---|---|---|
| H1 | 0.6574 | 0.0000 | 0.2122 |
| H2 | 0.4530 | 0.0000 | 0.1784 |
| H3 | 0.4894 | 0.0000 | 0.0214 |
| X1 | 0.0000 | 0.7331 | 0.1847 |
| X2 | 0.2044 | 0.4318 | 0.1574 |
| X3 | 0.0000 | 0.5255 | 0.2244 |
| Y | 0.2851 | 0.0000 | 0.0214 |

HITS 17 iterasyonda yakınsadı. H1-H3 çok sayıda otoriteye bağlandığı için yüksek hub, X1-X3 çok sayıda hub'dan bağlantı aldığı için yüksek authority skoru alır. PageRank tek bir popülerlik skoru verirken HITS iki farklı rolü ayırt eder.

![](6_hits.png)

![](6_hits_yakinsama.png)

