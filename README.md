# Link Analizi Simülatörü: PageRank ve HITS

**Ders:** Akıllı Bilgi Erişim Sistemleri ve Metin Analitiği  
**Proje:** 4.3 Web Arama ve Bağlantı Analizi (PageRank & HITS Algoritmaları)  
**GitHub deposu:** https://github.com/CerenNilsu/PageRank-HITS-Projesi

| Öğrenci Numarası | Ad ve Soyad | Görev |
|---|---|---|
| 23YÖBİ1048 | Ceren Nilsu Sevdi | Ekip lideri; tüm modüller (bireysel proje) |

Web sayfalarının popülerlik (PageRank), merkez (hub) ve otorite (authority) değerlerini
hesaplayan algoritmaların NumPy ile sıfırdan yazılmış uygulaması. Deney betiği ve
Streamlit tabanlı etkileşimli bir demo içerir.

## Gereksinimler

- **Python 3.10 veya üstü** (3.10 ve 3.14 ile test edilmiştir)
- Git
- Harici sistem kütüphanesi, veri indirme, API anahtarı veya ortam değişkeni **gerekmez**.
  Tüm graflar kod içinde sabit tohumla (seed) üretilir; `.env` dosyası kullanılmaz.
- Python bağımlılıkları `requirements.txt` içindedir: numpy, matplotlib, pandas, streamlit, pytest.

## Kurulum ve çalıştırma (sıfırdan)

### 1. Depoyu klonlayın

```bash
git clone https://github.com/CerenNilsu/PageRank-HITS-Projesi.git
cd PageRank-HITS-Projesi
```

### 2. Sanal ortam oluşturup bağımlılıkları kurun

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Ana programı çalıştırın (deneyler)

```bash
python experiments.py
```

Altı deneyin tamamını çalıştırır; ilk çalıştırmada matplotlib yazı tipi önbelleğini
kurduğu için yaklaşık 30 saniye, sonrakilerde birkaç saniye sürer. Grafikleri (`.png`) ve
sonuç tablolarını (`sonuclar.md`) `results/` klasörüne yazar. Çıktılar depoda da hazır
bulunur; komut onları aynı değerlerle yeniden üretir (yalnızca milisaniye cinsinden
süreler makineye göre değişir).

### 4. Demo arayüzünü açın

```bash
python -m streamlit run app.py
```

Tarayıcıda `http://localhost:8501` adresinde açılır. Hazır graflardan birini seçebilir veya
kendi kenar listenizi yazabilirsiniz (ör. `A -> B`). Kapatmak için terminalde `Ctrl+C`.

### 5. Testleri çalıştırın (isteğe bağlı)

```bash
python -m pytest
```

32 birim testi çalışır; PageRank ve HITS sonuçları özvektör çözümüyle karşılaştırılır.

### Komut özeti

| Komut | Ne yapar |
|---|---|
| `python experiments.py` | Ana program: tüm deneyleri çalıştırır, `results/` klasörünü üretir |
| `python -m streamlit run app.py` | Etkileşimli demo arayüzünü açar |
| `python -m pytest` | Birim testlerini çalıştırır |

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
rapor/          Teknik proje raporu (Word ve PDF)
requirements.txt  Python bağımlılıkları
```

## Teknik rapor

[rapor/Teknik_Rapor_PageRank_HITS.pdf](rapor/Teknik_Rapor_PageRank_HITS.pdf)
(Word sürümü: [rapor/Teknik_Rapor_PageRank_HITS.docx](rapor/Teknik_Rapor_PageRank_HITS.docx))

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
