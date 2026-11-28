"""
deney.py  -  Rapor icin toplu deneyler
======================================

Calistirma:   python deney.py

Uretilenler ('sonuclar/' klasoru):
  * deney_sonuclari.csv      : her veri kumesi ve k icin n, metrik, kume boyutlari, sure
  * olceklenebilirlik.csv    : farkli n degerleri (100, 250, 500, 1000) icin sureler
  * olceklenebilirlik.png    : sure - n grafigi
  * olcekleme_karsilastirma.png : olceklemeli / olceklemesiz sonuc (metrik gerekcesi icin)
  * <veri>_k<k>.png          : her deney icin orijinal veri + kumeleme/graf gorseli

Sure olcumune dosya okuma ve cizim DAHIL DEGILDIR. Her olcum 3 kez tekrarlanir
ve ortanca (median) deger raporlanir (isletim sistemi kaynakli dalgalanmalari
azaltmak icin).
"""

import csv
import os
import random
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from kumeleme import kumele
from veri import dosya_oku, noktalari_al, alt_kume_sec, sutun_bul

DIZIN = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(DIZIN, "veri")
SONUC = os.path.join(DIZIN, "sonuclar")
TEKRAR = 3
METRIK = "Oklid (Euclidean)"

# (ad, grup, dosya, x sutunu, y sutunu, k listesi, olcekleme)
#  - Ilk k degeri "ana" degerdir (veri kumesinin bilinen/beklenen kume sayisi).
#  - Birden fazla k verilen kumeler "farkli k'nin etkisi" deneyi icindir.
#  - A grubunda iki eksen ayni birimde oldugu icin olcekleme YOK (geometri korunur).
#  - B grubunda ozelliklerin birimleri farkli oldugu icin Min-Max olcekleme.
VERI_KUMELERI = [
    ("Aggregation", "A", "Aggregation.txt", 0, 1, [7, 3, 5, 10], "Yok"),
    ("Compound",    "A", "Compound.txt",    0, 1, [6], "Yok"),
    ("Pathbased",   "A", "Pathbased.txt",   0, 1, [3], "Yok"),
    ("Spiral",      "A", "Spiral.txt",      0, 1, [3, 2, 5], "Yok"),
    ("Jain",        "A", "Jain.txt",        0, 1, [2], "Yok"),
    ("Flame",       "A", "Flame.txt",       0, 1, [2], "Yok"),
    ("R15",         "A", "R15.txt",         0, 1, [15, 8, 20], "Yok"),
    ("Asymmetric",  "A", "Asymmetric.txt",  0, 1, [5], "Yok"),
    ("Overlap",     "A", "Overlap.txt",     0, 1, [6], "Yok"),
    ("Skewed",      "A", "Skewed.txt",      0, 1, [6], "Yok"),

    ("Old Faithful", "B", "OldFaithful.csv", "eruptions", "waiting", [2, 3, 4], "Min-Max [0,1]"),
    ("Iris",         "B", "Iris.csv",        2, 3, [3, 2, 4], "Min-Max [0,1]"),
    ("Seeds",        "B", "Seeds.txt",       3, 4, [3], "Min-Max [0,1]"),
    ("Wholesale",    "B", "Wholesale.csv",   "Milk", "Grocery", [3], "Min-Max [0,1]"),
    ("Banknote",     "B", "Banknote.txt",    0, 1, [2], "Min-Max [0,1]"),
    ("Facebook",     "B", "Facebook.csv",    "Lifetime Post Total Reach", "Lifetime Engaged Users", [3], "Min-Max [0,1]"),
    ("Mall Customers", "B", "Mall_Customers.csv", "Annual Income", "Spending Score", [5], "Min-Max [0,1]"),
    ("Raisin",       "B", "Raisin.csv",      "Area", "Perimeter", [2], "Min-Max [0,1]"),
]

OLCEK_N = [100, 250, 500, 1000]


def yukle(dosya, xs, ys):
    basliklar, satirlar = dosya_oku(os.path.join(VERI, dosya))
    xi, yi = sutun_bul(basliklar, xs), sutun_bul(basliklar, ys)
    noktalar, idx = noktalari_al(satirlar, xi, yi)
    toplam = len(noktalar)
    noktalar, _ = alt_kume_sec(noktalar, idx, 1000, tohum=42)
    return noktalar, toplam, basliklar[xi], basliklar[yi]


def olc(noktalar, k, olcekleme, metrik=METRIK):
    """TEKRAR kez calistirir, ortanca sureyi ve son sonucu dondurur."""
    sureler, sonuc = [], None
    for _ in range(TEKRAR):
        sonuc = kumele(noktalar, k, metrik, olcekleme)
        sureler.append(sonuc["sure"])
    return sonuc, statistics.median(sureler)


def renk(k):
    cmap = plt.get_cmap("tab10" if k <= 10 else "tab20" if k <= 20 else "hsv")
    return [cmap(i if k <= 20 else i / k) for i in range(k)]


def gorsel_kaydet(ad, noktalar, sonuc, xad, yad, yol):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6))
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    a1.scatter(xs, ys, s=8, color="#4a6fa5")
    a1.set_title(f"{ad} - orijinal (n={len(noktalar)})")
    cizgiler = [(noktalar[i], noktalar[j]) for i, j, _ in sonuc["secilen_kenarlar"]]
    a2.add_collection(LineCollection(cizgiler, colors="#777777", linewidths=0.6, zorder=1))
    rk = renk(sonuc["k"])
    a2.scatter(xs, ys, s=8, c=[rk[e] for e in sonuc["etiketler"]], zorder=2)
    a2.set_title(f"{ad} - Kruskal kumeleme, k={sonuc['k']}")
    for a in (a1, a2):
        a.set_xlabel(xad)
        a.set_ylabel(yad)
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(yol, dpi=130)
    plt.close(fig)


def ana_deneyler():
    print("=" * 70)
    print("1) Ana deneyler")
    print("=" * 70)
    satirlar = []
    for ad, grup, dosya, xs, ys, kler, olcekleme in VERI_KUMELERI:
        if not os.path.exists(os.path.join(VERI, dosya)):
            print(f"  [atlandi] {ad}: veri/{dosya} yok")
            continue
        try:
            noktalar, toplam, xad, yad = yukle(dosya, xs, ys)
        except Exception as e:
            print(f"  [HATA] {ad}: {e}")
            continue
        for k in kler:
            sonuc, sure = olc(noktalar, k, olcekleme)
            boyutlar = sorted(sonuc["kume_boyutlari"], reverse=True)
            satirlar.append({
                "veri_kumesi": ad, "grup": grup, "toplam_nokta": toplam, "kullanilan_n": len(noktalar),
                "x": xad, "y": yad, "algoritma": "Kruskal (single-linkage)", "metrik": METRIK,
                "olcekleme": olcekleme, "k": k, "kume_boyutlari": " ".join(map(str, boyutlar)),
                "sure_ms": round(sure * 1000, 2),
            })
            gorsel_kaydet(ad, noktalar, sonuc, xad, yad,
                          os.path.join(SONUC, f"{ad.replace(' ', '_')}_k{k}.png"))
            print(f"  {ad:<15} n={len(noktalar):>4} k={k:>2}  sure={sure * 1000:8.1f} ms  boyutlar={boyutlar}")

    if satirlar:
        with open(os.path.join(SONUC, "deney_sonuclari.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
            w.writeheader()
            w.writerows(satirlar)
    return satirlar


def olceklenebilirlik():
    print("=" * 70)
    print("2) Olceklenebilirlik: farkli n degerleri")
    print("=" * 70)
    adaylar = [v for v in VERI_KUMELERI if v[0] in ("Banknote", "Aggregation", "R15", "Raisin", "Asymmetric")]
    satirlar = []
    for ad, grup, dosya, xs, ys, kler, olcekleme in adaylar:
        if not os.path.exists(os.path.join(VERI, dosya)):
            continue
        basliklar, ham = dosya_oku(os.path.join(VERI, dosya))
        tum, _ = noktalari_al(ham, sutun_bul(basliklar, xs), sutun_bul(basliklar, ys))
        for n in OLCEK_N:
            if n > len(tum):
                continue
            alt = [tum[i] for i in sorted(random.Random(42).sample(range(len(tum)), n))]
            sonuc, sure = olc(alt, kler[0], olcekleme)
            d = sonuc["sure_detay"]
            satirlar.append({
                "veri_kumesi": ad, "n": n, "kenar_sayisi": n * (n - 1) // 2, "k": kler[0],
                "sure_ms": round(sure * 1000, 2),
                "kenar_olusturma_ms": round(d["kenar_olusturma"] * 1000, 2),
                "siralama_ms": round(d["siralama"] * 1000, 2),
                "greedy_ms": round(d["greedy_secim"] * 1000, 2),
            })
            print(f"  {ad:<12} n={n:>5}  E={n * (n - 1) // 2:>7}  sure={sure * 1000:8.1f} ms")

    if not satirlar:
        return
    with open(os.path.join(SONUC, "olceklenebilirlik.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for ad in dict.fromkeys(s["veri_kumesi"] for s in satirlar):
        ss = [s for s in satirlar if s["veri_kumesi"] == ad]
        ax.plot([s["n"] for s in ss], [s["sure_ms"] for s in ss], "o-", label=ad)
    # Teorik O(n^2) egrisi: en buyuk olcume gore olceklenmis
    enb = max(satirlar, key=lambda s: s["n"])
    c = enb["sure_ms"] / enb["n"] ** 2
    nler = list(range(100, enb["n"] + 1, 25))
    ax.plot(nler, [c * n * n for n in nler], "k--", alpha=0.5, label="c·n² (teorik)")
    ax.set_xlabel("Nokta sayisi (n)")
    ax.set_ylabel("Calisma suresi (ms)")
    ax.set_title("Kruskal kumeleme - calisma suresi vs n")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(SONUC, "olceklenebilirlik.png"), dpi=130)
    plt.close(fig)


def olcekleme_karsilastirma():
    """Metrik / olcekleme kararinin gerekcesi icin: ayni veri, olceklemeli ve olceklemesiz."""
    print("=" * 70)
    print("3) Olcekleme karsilastirmasi (Old Faithful, k=2)")
    print("=" * 70)
    if not os.path.exists(os.path.join(VERI, "OldFaithful.csv")):
        print("  [atlandi] veri/OldFaithful.csv yok")
        return
    noktalar, _, xad, yad = yukle("OldFaithful.csv", "eruptions", "waiting")
    fig, eksenler = plt.subplots(1, 2, figsize=(11, 4.6))
    for ax, olcek in zip(eksenler, ["Yok", "Min-Max [0,1]"]):
        s = kumele(noktalar, 2, METRIK, olcek)
        rk = renk(2)
        ax.scatter([p[0] for p in noktalar], [p[1] for p in noktalar], s=10,
                   c=[rk[e] for e in s["etiketler"]])
        ax.set_title(f"Olcekleme: {olcek}  ->  boyutlar {s['kume_boyutlari']}")
        ax.set_xlabel(xad)
        ax.set_ylabel(yad)
        ax.grid(alpha=0.3)
        print(f"  olcekleme={olcek:<14} kume boyutlari={s['kume_boyutlari']}")
    fig.tight_layout()
    fig.savefig(os.path.join(SONUC, "olcekleme_karsilastirma.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(SONUC, exist_ok=True)
    ana_deneyler()
    olceklenebilirlik()
    olcekleme_karsilastirma()
    print("\nBitti. Sonuclar: ", SONUC)
