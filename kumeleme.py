import math
import time


# 1. Uzaklık Metrikleri 
def oklid(p1, p2):
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.sqrt(dx * dx + dy * dy)


def manhattan(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def chebyshev(p1, p2):
    return max(abs(p1[0] - p2[0]), abs(p1[1] - p2[1]))


METRIKLER = {
    "Oklid (Euclidean)": oklid,
    "Manhattan": manhattan,
    "Chebyshev": chebyshev,
}


# 3. Özellik Ölçekleme
def olcekleme_yok(noktalar):
    return list(noktalar)


def min_max_olcekle(noktalar):
    # Tüm noktaları [0, 1] aralığına çeker
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    fark_x = max_x - min_x
    fark_y = max_y - min_y
    if fark_x == 0:
        fark_x = 1.0
    if fark_y == 0:
        fark_y = 1.0

    yeni_noktalar = []
    for x, y in noktalar:
        nx = (x - min_x) / fark_x
        ny = (y - min_y) / fark_y
        yeni_noktalar.append((nx, ny))
    return yeni_noktalar


def z_skor_olcekle(noktalar):
    n = len(noktalar)
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]

    ort_x = sum(xs) / n
    ort_y = sum(ys) / n

    std_x = math.sqrt(sum((x - ort_x) ** 2 for x in xs) / n)
    std_y = math.sqrt(sum((y - ort_y) ** 2 for y in ys) / n)
    if std_x == 0:
        std_x = 1.0
    if std_y == 0:
        std_y = 1.0

    yeni_noktalar = []
    for x, y in noktalar:
        yeni_noktalar.append(((x - ort_x) / std_x, (y - ort_y) / std_y))
    return yeni_noktalar


OLCEKLEMELER = {
    "Min-Max [0,1]": min_max_olcekle,
    "Z-skor": z_skor_olcekle,
    "Yok": olcekleme_yok,
}


# 4. Kruskal Tabanlı Kümeleme Algoritması
def kruskal_kumeleme(noktalar, k, metrik):
    n = len(noktalar)
    if k < 1 or k > n:
        raise ValueError(f"k değeri 1 ile {n} arasında olmalı.")

    t0 = time.perf_counter() #hassas süreyi ölçer

    # Adım 1: Tüm nokta çiftleri arasındaki kenarları oluştur
    kenarlar = []
    for i in range(n):
        for j in range(i + 1, n): #tekrarı önelemek için i+1 ile başlatıyoruz 
            mesafe = metrik(noktalar[i], noktalar[j])
            kenarlar.append((mesafe, i, j))
    t1 = time.perf_counter()

    # Adım 2: Kenarları ağırlığa (mesafeye) göre küçükten büyüğe sırala
    kenarlar.sort()
    t2 = time.perf_counter()

    # Adım 3: Greedy seçim - küme sayısı k olana kadar en kısa kenarları ekle
    # Her noktanın küme numarası bir listede tutulur. Başta her nokta ayrı bir kümedir.
    kume_no = list(range(n))
    kume_sayisi = n
    secilen_kenarlar = []

    for mesafe, i, j in kenarlar:
        if kume_sayisi == k:
            break  # İstenen küme sayısına ulaştık, dur!
        if kume_no[i] != kume_no[j]:  # farklı kümelerdeyse (aynı kümedeyse döngü oluşur)
            
            eski, yeni = kume_no[j], kume_no[i] # j'nin kümesindeki tüm noktaları i'nin kümesine al
            for t in range(n):
                if kume_no[t] == eski:
                    kume_no[t] = yeni
            kume_sayisi -= 1
            secilen_kenarlar.append((i, j, mesafe))
    t3 = time.perf_counter()

    # Adım 4: Her noktaya 0'dan k-1'e kadar düzenli bir küme numarası ver
    eski_to_yeni = {}
    etiketler = []
    for i in range(n):
        if kume_no[i] not in eski_to_yeni:
            eski_to_yeni[kume_no[i]] = len(eski_to_yeni)
        etiketler.append(eski_to_yeni[kume_no[i]])
    t4 = time.perf_counter()

    sureler = {
        "kenar_olusturma": t1 - t0,
        "siralama": t2 - t1,
        "greedy_secim": t3 - t2,
        "etiketleme": t4 - t3,
    }
    return etiketler, secilen_kenarlar, sureler


def kumele(noktalar, k, metrik_adi="Oklid (Euclidean)", olcekleme_adi="Min-Max [0,1]"):
    metrik = METRIKLER[metrik_adi]
    olcekle = OLCEKLEMELER[olcekleme_adi]

    t0 = time.perf_counter()
    olcekli = olcekle(noktalar)
    t_olcek = time.perf_counter() - t0

    etiketler, secilen_kenarlar, sureler = kruskal_kumeleme(olcekli, k, metrik)
    sureler["olcekleme"] = t_olcek
    toplam_sure = sum(sureler.values())

    kume_boyutlari = [0] * k
    for e in etiketler:
        kume_boyutlari[e] += 1

    return {
        "etiketler": etiketler,
        "secilen_kenarlar": secilen_kenarlar,
        "kume_boyutlari": kume_boyutlari,
        "sure": toplam_sure,
        "sure_detay": sureler,
        "n": len(noktalar),
        "k": k,
        "metrik": metrik_adi,
        "olcekleme": olcekleme_adi,
    }


if __name__ == "__main__":
    # Basit test
    ornek_noktalar = [(0, 0), (0, 1), (1, 0), (10, 10), (10, 11), (11, 10)]
    sonuc = kumele(ornek_noktalar, k=2)
    print("Etiketler      :", sonuc["etiketler"])
    print("Küme boyutları :", sonuc["kume_boyutlari"])
    print("Seçilen kenar  :", len(sonuc["secilen_kenarlar"]))
