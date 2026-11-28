"""
veri_indir.py  -  Veri kumelerini 'veri/' klasorune indirir.
Calistirma:  python veri_indir.py

Indirilemeyen dosyalar icin ekrana elle indirme talimati yazilir.
"""

import io
import os
import urllib.request
import zipfile

KLASOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri")
SIPU = "https://cs.joensuu.fi/sipu/datasets/"
UCI_OLD = "https://archive.ics.uci.edu/ml/machine-learning-databases/"
UCI = "https://archive.ics.uci.edu/static/public/"

# (kaydedilecek ad, [denenecek URL'ler])
DOSYALAR = [
    # --- A grubu (UEF / SIPU)
    ("Aggregation.txt", [SIPU + "Aggregation.txt"]),
    ("Compound.txt", [SIPU + "Compound.txt"]),
    ("Pathbased.txt", [SIPU + "pathbased.txt"]),
    ("Spiral.txt", [SIPU + "spiral.txt"]),
    ("Jain.txt", [SIPU + "jain.txt"]),
    ("Flame.txt", [SIPU + "flame.txt"]),
    ("R15.txt", [SIPU + "R15.txt"]),
    # --- B grubu
    ("OldFaithful.csv", ["https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/faithful.csv"]),
    ("Iris.csv", [UCI_OLD + "iris/iris.data"]),
    ("Seeds.txt", [UCI_OLD + "00236/seeds_dataset.txt"]),
    ("Wholesale.csv", [UCI_OLD + "00292/Wholesale%20customers%20data.csv"]),
    ("Banknote.txt", [UCI_OLD + "00267/data_banknote_authentication.txt"]),
]

# ZIP icinden cikarilacaklar: (kaydedilecek ad, URL, zip icindeki dosya adinin sonu)
ZIPLER = [
    ("Facebook.csv", UCI + "368/facebook+metrics.zip", "dataset_Facebook.csv"),
]

ELLE = """
Elle indirilmesi gerekebilecek veri kumeleri (indirip 'veri/' klasorune koyun):
  * Asymmetric, Overlap, Skewed : https://cs.joensuu.fi/sipu/datasets/
  * Mall Customers              : https://www.kaggle.com/datasets/vjchoudhary7/customer-segmentation-tutorial-in-python
                                  (dosya adi: Mall_Customers.csv)
  * Raisin                      : https://archive.ics.uci.edu/dataset/850/raisin
                                  (xlsx'i Excel ile acip 'Raisin.csv' olarak kaydedin)
Odev icin en az 6 A + 4 B grubu yeterli; yukaridaki otomatik indirmeler bunu karsilar.
"""


def indir(url):
    istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(istek, timeout=30) as yanit:
        return yanit.read()


def main():
    os.makedirs(KLASOR, exist_ok=True)
    for ad, urller in DOSYALAR:
        hedef = os.path.join(KLASOR, ad)
        if os.path.exists(hedef):
            print(f"[var]    {ad}")
            continue
        for url in urller:
            try:
                veri = indir(url)
                with open(hedef, "wb") as f:
                    f.write(veri)
                print(f"[indi]   {ad}  ({len(veri):,} bayt)")
                break
            except Exception as e:
                print(f"[HATA]   {ad}  <- {url}  ({e})")

    for ad, url, ic_ad in ZIPLER:
        hedef = os.path.join(KLASOR, ad)
        if os.path.exists(hedef):
            print(f"[var]    {ad}")
            continue
        try:
            z = zipfile.ZipFile(io.BytesIO(indir(url)))
            uye = next(m for m in z.namelist() if m.endswith(ic_ad))
            with open(hedef, "wb") as f:
                f.write(z.read(uye))
            print(f"[indi]   {ad}")
        except Exception as e:
            print(f"[HATA]   {ad}  <- {url}  ({e})")

    print(ELLE)


if __name__ == "__main__":
    main()
