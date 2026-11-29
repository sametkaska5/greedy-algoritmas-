# Greedy Algoritmalar ile Graf Tabanlı Kümeleme

CENG301 Algoritma Analizi ve Tasarımı, 2. Bireysel Ödev  
Algoritma: **Kruskal tabanlı greedy kümeleme (single-linkage)**  
Dil: **Python 3** (arayüz: Tkinter, grafikler: matplotlib)

## Kurulum

1. Python 3.10 veya daha yeni bir sürüm kurun (https://www.python.org, kurulumda *Add to PATH* seçeneğini işaretleyin).
2. Gerekli kütüphaneyi kurun:
   ```
   python -m pip install -r requirements.txt
   ```
   Tkinter, Python ile birlikte gelir.

## Çalıştırma

```
python veri_indir.py     # veri kümelerini veri/ klasörüne indirir (bir kez)
python app.py            # masaüstü uygulaması
python kumeleme.py       # algoritmanın kendi kendine testi
```

## Uygulamanın kullanımı

1. **Veri Dosyası Aç** ile bir CSV/TXT dosyası seçin. Veri, *Veri Tablosu* sekmesinde gösterilir ve toplam nokta sayısı sol panelde yazar.
2. **X / Y özelliği** olarak iki sayısal sütun seçin.
3. **k**, **uzaklık metriği** (Öklid / Manhattan / Chebyshev) ve **ölçekleme** (Min-Max / Z-skor / Yok) değerlerini seçin.
4. **KÜMELE** düğmesine basın. Sonuçlar şöyle görüntülenir:
   - *Sonuçlar* paneli: çalışma süresi (adım adım), her kümedeki nokta sayısı
   - *Veri Tablosu*: her satırın küme numarası (`Küme` sütunu)
   - 1-) Orijinal Veri*, 2-) Kümeleme Sonucu*, 3-) Graf Görünümü* (kenarlar aç/kapa)
5. Küme üyelikleri CSV olarak, grafikler PNG olarak kaydedilebilir.

**Nokta sayısı (n)** kutusundan kümelemede kullanılacak nokta sayısı seçilebilir (varsayılan: en çok 1000). Toplamdan az nokta seçilirse **sabit rastgele alt küme** kullanılır: tohum (seed) 42, yerine koymadan seçilir; aynı n her zaman aynı noktaları verir. Toplam nokta sayısına eşitse tüm veri kullanılır.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `kumeleme.py` | Uzaklık metrikleri, ölçekleme, **Kruskal kümeleme** (hazır MST/clustering kütüphanesi yok) |
| `veri.py` | CSV/TXT okuma, ayırıcı ve başlık algılama, sayısal sütun bulma, alt küme seçimi |
| `app.py` | Tkinter masaüstü arayüzü |
| `veri_indir.py` | Veri kümelerini indirme |
| `Teknik_Rapor_Son.pdf` | Algoritma açıklaması, sözde kod, karmaşıklık analizi ve deneysel sonuçları içeren teknik rapor |
| `sonuçlar.xlsx` / `tablo ve görseller.docx` | Deneysel sonuç tabloları ve kümeleme görselleri |

## Kaynaklar

- Kleinberg, J., Tardos, É. *Algorithm Design*, Bölüm 4.7 "Clustering" (Kruskal ile k-kümeleme).
- Cormen, T. H. vd. *Introduction to Algorithms*, 4. baskı, Bölüm 19 (Disjoint Sets) ve 21 (Minimum Spanning Trees).
- Fränti, P., Sieranoja, S. *K-means properties on six clustering benchmark datasets*, Applied Intelligence, 2018. Veri kümeleri: https://cs.joensuu.fi/sipu/datasets/
- UCI Machine Learning Repository: https://archive.ics.uci.edu
