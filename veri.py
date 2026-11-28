"""
veri.py  -  CSV / TXT veri dosyasi okuma yardimcilari
=====================================================

Desteklenen bicimler:
  * Virgul (,), noktali virgul (;) veya sekme/bosluk ile ayrilmis dosyalar
  * Baslik satiri olan veya olmayan dosyalar (otomatik algilanir)
  * Ondalik ayirici olarak virgul kullanan dosyalar (or. "3,14" ; ile ayrilmissa)

Bu dosyada algoritma yoktur; sadece dosya okuma ve veri hazirlama vardir.
"""

import csv
import os
import random

# Basliksiz dosyalar icin sutun adlari (dosya adi, kucuk harf, uzantisiz).
_A_GRUBU = ["X", "Y", "Sinif"]
BILINEN_SUTUNLAR = {
    "aggregation": _A_GRUBU, "compound": _A_GRUBU, "pathbased": _A_GRUBU,
    "spiral": _A_GRUBU, "jain": _A_GRUBU, "flame": _A_GRUBU, "r15": _A_GRUBU,
    "iris": ["Sepal Length", "Sepal Width", "Petal Length", "Petal Width", "Class"],
    "seeds": ["Area", "Perimeter", "Compactness", "Kernel Length", "Kernel Width",
              "Asymmetry Coefficient", "Kernel Groove Length", "Class"],
    "banknote": ["Variance", "Skewness", "Curtosis", "Entropy", "Class"],
}


def sayiya_cevir(metin):
    """'3.14', '3,14', ' 7 ' gibi metinleri float'a cevirir; olmazsa None."""
    if metin is None:
        return None
    m = metin.strip().strip('"').strip("'")
    if m == "":
        return None
    try:
        return float(m)
    except ValueError:
        try:
            return float(m.replace(",", "."))
        except ValueError:
            return None


def _ayirici_bul(ornek_satirlar):
    """Ilk satirlara bakarak en tutarli ayiriciyi secer. None = bosluk/sekme."""
    en_iyi, en_iyi_puan = None, 0
    for ayirici in [",", ";"]:
        sayimlar = [s.count(ayirici) for s in ornek_satirlar]
        if min(sayimlar) > 0 and max(sayimlar) == min(sayimlar):
            puan = min(sayimlar) + 1000          # tutarli olan tercih edilir
        else:
            puan = min(sayimlar)
        if puan > en_iyi_puan:
            en_iyi, en_iyi_puan = ayirici, puan
    return en_iyi


def dosya_oku(yol):
    """
    Dosyayi okur.
    Dondurur: (basliklar, satirlar)
        basliklar : ['x', 'y', ...]
        satirlar  : [['1.2', '3.4', ...], ...]   (hucreler metin olarak)
    """
    with open(yol, encoding="utf-8-sig", errors="replace") as f:
        ham = [s.rstrip("\r\n") for s in f]
    ham = [s for s in ham if s.strip() != ""]
    if not ham:
        raise ValueError("Dosya bos.")

    ayirici = _ayirici_bul(ham[:30])
    if ayirici is None:
        # sekme ve/veya bosluk: ardisik bosluklari tek ayirici say
        satirlar = [s.split() for s in ham]
    else:
        satirlar = [[h.strip() for h in r] for r in csv.reader(ham, delimiter=ayirici)]

    # Baslik var mi?  Ilk satirda sayi olmayan hucre varsa ve ikinci satir
    # buyuk oranda sayisalsa, ilk satir basliktir.
    ilk = satirlar[0]
    baslik_var = False
    if len(satirlar) > 1:
        ilk_sayisal = sum(sayiya_cevir(h) is not None for h in ilk)
        ikinci_sayisal = sum(sayiya_cevir(h) is not None for h in satirlar[1])
        baslik_var = ilk_sayisal < ikinci_sayisal

    if baslik_var:
        basliklar = [h.strip().strip('"') or f"Sutun {i + 1}" for i, h in enumerate(ilk)]
        satirlar = satirlar[1:]
    else:
        genislik = max(len(r) for r in satirlar)
        basliklar = [f"Sutun {i + 1}" for i in range(genislik)]

    # Tum satirlari ayni genislige getir
    g = len(basliklar)
    satirlar = [(r + [""] * g)[:g] for r in satirlar]

    # Basliksiz bilinen veri kumelerinde sutunlara gercek adlarini ver
    if not baslik_var:
        ad = os.path.splitext(os.path.basename(yol))[0].lower()
        adlar = BILINEN_SUTUNLAR.get(ad)
        if adlar and len(adlar) == g:
            basliklar = list(adlar)
    return basliklar, satirlar


def sayisal_sutunlar(basliklar, satirlar):
    """Degerlerinin (neredeyse) tamami sayi olan sutunlarin indekslerini dondurur."""
    sonuc = []
    for j in range(len(basliklar)):
        dolu = [r[j] for r in satirlar if r[j].strip() != ""]
        if not dolu:
            continue
        sayisal = sum(sayiya_cevir(v) is not None for v in dolu)
        if sayisal / len(dolu) >= 0.95:
            sonuc.append(j)
    return sonuc


def noktalari_al(satirlar, xi, yi):
    """
    Secilen iki sutundan (x, y) noktalarini cikarir.
    Dondurur: (noktalar, satir_indeksleri)  - sayiya cevrilemeyen satirlar atlanir.
    """
    noktalar, indeksler = [], []
    for idx, r in enumerate(satirlar):
        x, y = sayiya_cevir(r[xi]), sayiya_cevir(r[yi])
        if x is not None and y is not None:
            noktalar.append((x, y))
            indeksler.append(idx)
    return noktalar, indeksler


def alt_kume_sec(noktalar, indeksler, limit=1000, tohum=42):
    """
    Odev: "Buyuk veri kumelerinde en cok 1.000 noktalik SABIT bir alt kume
    kullanilabilir; secim yontemi raporlanmalidir."

    Yontem: tohumu (seed) sabit 42 olan rastgele ornekleme, YERINE KOYMADAN.
    Ayni tohum her calistirmada ayni noktalari secer -> sonuc tekrarlanabilir.
    Secilen noktalar orijinal sirayla dondurulur.
    """
    if len(noktalar) <= limit:
        return noktalar, indeksler
    rng = random.Random(tohum)
    secim = sorted(rng.sample(range(len(noktalar)), limit))
    return [noktalar[i] for i in secim], [indeksler[i] for i in secim]


def sutun_bul(basliklar, sutun):
    """Sutunu indeks (int) ya da ad (str, buyuk/kucuk harf duyarsiz) ile bulur."""
    if isinstance(sutun, int):
        return sutun
    hedef = sutun.lower()
    for i, b in enumerate(basliklar):
        if b.lower() == hedef:
            return i
    for i, b in enumerate(basliklar):
        if b.lower().startswith(hedef):
            return i
    raise KeyError(f"Sutun bulunamadi: {sutun!r}. Mevcut sutunlar: {basliklar}")
