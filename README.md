# Link Analizi Simülatörü: PageRank ve HITS

**Ders:** Akıllı Bilgi Erişim Sistemleri ve Metin Analitiği  
**Proje:** 4.3 Web Arama ve Bağlantı Analizi (PageRank & HITS Algoritmaları)  
**GitHub deposu:** https://github.com/CerenNilsu/PageRank-HITS-Projesi

| Öğrenci Numarası | Ad ve Soyad | Görev |
|---|---|---|
| 23YÖBİ1048 | Ceren Nilsu Sevdi | Ekip lideri; tüm modüller (bireysel proje) |

Web sayfalarının popülerlik (PageRank), merkez (hub) ve otorite (authority) değerlerini
hesaplayan algoritmaların NumPy ile sıfırdan yazılmış uygulamasıdır. Dead end ve spider trap
sorunlarının PageRank'i nasıl bozduğunu ve teleportation ile nasıl çözüldüğünü, sönümleme
faktörü α'nın yakınsama hızına etkisini deneylerle gösterir; Streamlit tabanlı etkileşimli
bir demo arayüzü içerir.

## Ön Koşullar

- **Python:** `3.10` veya üzeri (3.10 ve 3.14 ile test edilmiştir)
- **Git:** Depoyu klonlamak için kurulu olmalıdır
- **Ek Sistem Bağımlılıkları (Varsa):** Yok

## Kurulum

1. Depoyu klonlayın ve proje dizinine girin:
   ```bash
   git clone https://github.com/CerenNilsu/PageRank-HITS-Projesi.git
   cd PageRank-HITS-Projesi
   ```

2. Sanal ortam oluşturun ve aktifleştirin:
   ```bash
   python -m venv .venv
   ```
   (macOS'ta `python` komutu yoksa `python3 -m venv .venv` kullanın.)

   - **Linux / macOS:**
     ```bash
     source .venv/bin/activate
     ```
   - **Windows (PowerShell):**
     ```bash
     .venv\Scripts\Activate.ps1
     ```

3. Gerekli Python paketlerini yükleyin:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Ortam değişkenlerini ayarlayın (gerekiyorsa):

   **Gerekmez.** Proje API anahtarı, şifre veya ortam değişkeni kullanmaz; bu nedenle
   `.env` / `.env.example` dosyası yoktur.

## Veri ve Model Hazırlığı (Varsa)

**Gerekmez.** Dışarıdan veri seti veya model indirilmez. Deneylerde kullanılan tüm web
grafları kod içinde (`linkanaliz/graph.py`) sabit tohumla (seed) üretilir, bu yüzden her
çalıştırmada aynı sonuçlar elde edilir.

## Çalıştırma

Ana betiği başlatmak için (tüm deneyleri çalıştırır):

```bash
python experiments.py
```

Beklenen çıktı:
- Konsolda her deney için `Deney 1: ...`, `kaydedildi: results/...png` satırları ve en sonda
  `Rapor yazıldı: results/sonuclar.md` mesajı.
- `results/` klasöründe 9 grafik (`.png`) ve tüm sonuç tablolarını içeren `sonuclar.md`.
  Çıktılar depoda da hazır bulunur; komut onları aynı değerlerle yeniden üretir (yalnızca
  milisaniye cinsinden süreler makineye göre değişir).
- İlk çalıştırmada matplotlib yazı tipi önbelleğini kurduğu için yaklaşık 30 saniye,
  sonrakilerde birkaç saniye sürer.

### Demo arayüzü

```bash
python -m streamlit run app.py
```

Beklenen çıktı: tarayıcıda `http://localhost:8501` adresinde "Link Analizi Simülatörü"
sayfası açılır. Hazır graflardan birini seçebilir veya kendi kenar listenizi yazabilirsiniz
(ör. `A -> B`); PageRank, α karşılaştırması ve HITS sekmeleri bulunur. Kapatmak için
terminalde `Ctrl+C`.

### Testler

```bash
python -m pytest
```

Beklenen çıktı: `32 passed`. PageRank ve HITS sonuçları özvektör çözümüyle karşılaştırılır.

### Komut özeti

| Komut | Ne yapar |
|---|---|
| `python experiments.py` | Ana program: tüm deneyleri çalıştırır, `results/` klasörünü üretir |
| `python -m streamlit run app.py` | Etkileşimli demo arayüzünü açar |
| `python -m pytest` | Birim testlerini çalıştırır |

## Proje Yapısı

```text
PageRank-HITS-Projesi/
├── README.md
├── requirements.txt          Python bağımlılıkları
├── pyproject.toml            pytest ayarları
├── .gitignore
├── experiments.py            Ana betik: tüm deneyleri çalıştırır
├── app.py                    Streamlit demo arayüzü
├── linkanaliz/               Algoritma paketi
│   ├── __init__.py
│   ├── graph.py              WebGraph veri yapısı, dead end / spider trap tespiti, graf üreticileri
│   ├── pagerank.py           Geçiş ve Google matrisi, Power Iteration ile PageRank
│   ├── hits.py               HITS hub/authority güncellemeleri (birim L2 normu)
│   └── viz.py                Graf çizimi ve grafik fonksiyonları
├── tests/
│   └── test_linkanaliz.py    32 birim testi
├── results/                  Deney çıktıları: 9 grafik (.png) ve sonuclar.md
└── rapor/                    Teknik proje raporu (PDF ve Word)
```

Projede `.env.example`, `data/` ve `models/` yoktur: ortam değişkeni, harici veri seti veya
model dosyası kullanılmaz.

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
