# Link Analizi Simülatörü: PageRank ve HITS

**Ders:** Akıllı Bilgi Erişim Sistemleri ve Metin Analitiği
**Proje:** 4.3 Web Arama ve Bağlantı Analizi (PageRank & HITS Algoritmaları)
**Hazırlayan:** Ceren Nilsu Sevdi (23YÖBİ1048)

Web sayfalarının popülerlik (PageRank), merkez (hub) ve otorite (authority) değerlerini
hesaplayan algoritmaların NumPy ile sıfırdan yazılmış uygulaması. Deney betiği ve
Streamlit tabanlı etkileşimli bir demo içerir.

## Kurulum

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma

| Komut | Ne yapar |
|---|---|
| `python experiments.py` | Tüm deneyleri çalıştırır, grafikleri ve `results/sonuclar.md` dosyasını üretir |
| `streamlit run app.py` | Etkileşimli demo arayüzünü açar |
| `python -m pytest` | 32 birim testini çalıştırır |

## Proje yapısı

```
linkanaliz/
  graph.py      WebGraph veri yapısı, dead end / spider trap tespiti, örnek ve rastgele graflar
  pagerank.py   Geçiş matrisi, Google matrisi, Power Iteration ile PageRank, özvektör doğrulaması
  hits.py       HITS hub/authority güncellemeleri (birim L2 normu), özvektör doğrulaması
  viz.py        Graf çizimi, skor çubukları, yakınsama ve iterasyon grafikleri
experiments.py  Deney betiği (results/ klasörüne yazar)
app.py          Streamlit demo arayüzü
tests/          pytest birim testleri
results/        Üretilen grafikler ve sonuç tabloları
```

## Modüller ve kodlama görevleri

| Görev (proje kataloğu) | Uygulama |
|---|---|
| 1. Sentetik/gerçek web bağlantı grafiği (adjacency matrix) | `graph.py`: elle tanımlı örnekler, kenar listesinden okuma, topluluk yapılı rastgele web üreteci |
| 2. PageRank Power Iteration ve teleportation | `pagerank.py`: `r ← α(Pᵀr + dead-end kütlesi/n) + (1−α)/n` |
| 3. HITS hub/authority vektörlerinin birim norm ile güncellenmesi | `hits.py`: `a ← Aᵀh`, `h ← Aa`, her adımda L2 normalizasyonu |

Her iki algoritmanın sonucu, ilgili matrislerin baskın özvektörü ile karşılaştırılarak
test edilmiştir (fark < 1e-9).

## Deneyler

Ayrıntılı tablolar ve grafikler: [results/sonuclar.md](results/sonuclar.md)

1. **Örnek web:** PageRank ve HITS skorları, özvektör doğrulaması.
2. **Dead end:** Düzeltme olmadan olasılık kütlesi her iterasyonda azalır ve sıfıra gider.
   Dead end kütlesi tüm sayfalara dağıtıldığında toplam 1'de kalır.
3. **Spider trap:** Teleportation olmadan (α = 1) kapan sayfa tüm kütleyi (1.0) emer.
   α = 0.85'te bu pay 0.71'e, α = 0.50'de 0.41'e düşer.
4. **α'nın yakınsamaya etkisi** (500 sayfa, 10 topluluk, tol = 1e-10):

   | α | İterasyon | Gözlenen azalma oranı |
   |---|---|---|
   | 0.50 | 27 | 0.487 |
   | 0.85 | 105 | 0.835 |
   | 0.99 | 781 | 0.977 |

   Hata her iterasyonda yaklaşık α katına iner (|λ₂| ≤ α). α → 1 iken yakınsama
   belirgin şekilde yavaşlar.
5. **α'nın sıralamaya etkisi:** α büyüdükçe skor dağılımı eşitsizleşir. α = 0.99'da
   Top-10 sıralaması da belirgin biçimde değişir.
6. **HITS:** Liste sayfaları yüksek hub, çok bağlantı alan sayfalar yüksek authority
   skoru alır. PageRank'ten farklı olarak iki rol ayrıştırılır.
