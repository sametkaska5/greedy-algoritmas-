"""
app.py  -  Greedy (Kruskal) Graf Tabanlı Kümeleme - Masaüstü Uygulaması
=======================================================================

Çalıştırma:   python app.py

Arayüz Tkinter, grafikler matplotlib ile çizilir (yardımcı kütüphaneler
serbest). Kümeleme algoritmasının kendisi kumeleme.py içinde, bizim
kodumuzdur.

Görünümler:
  - Veri Tablosu      : dosyanın içeriği (+ kümeleme sonrası "Küme" sütunu)
  - 1) Orijinal Veri  : noktaların tek renkli dağılımı
  - 2) Kümeleme       : aynı noktalar, küme numarasına göre renkli
  - 3) Graf Görünümü  : greedy algoritmanın seçtiği kenarlar (aç/kapa)
"""

import os
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.collections import LineCollection
import matplotlib.pyplot as plt

from kumeleme import kumele, METRIKLER, OLCEKLEMELER
from veri import dosya_oku, sayisal_sutunlar, noktalari_al, alt_kume_sec

ALT_KUME_LIMITI = 1000
PROJE_DIZINI = os.path.dirname(os.path.abspath(__file__))


def renkler(k):
    """k küme için birbirinden ayırt edilebilir renk listesi."""
    if k <= 10:
        cmap = plt.get_cmap("tab10")
        return [cmap(i) for i in range(k)]
    if k <= 20:
        cmap = plt.get_cmap("tab20")
        return [cmap(i) for i in range(k)]
    cmap = plt.get_cmap("hsv")
    return [cmap(i / k) for i in range(k)]


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Greedy (Kruskal) Graf Tabanlı Kümeleme")
        self.geometry("1350x820")
        self.minsize(1000, 650)

        # Durum
        self.dosya_yolu = None
        self.basliklar = []
        self.satirlar = []
        self.sayisal = []          # sayısal sütunların indeksleri
        self.noktalar = []         # kümelemede kullanılan (x, y) noktaları
        self.indeksler = []        # bu noktaların tablodaki satır numaraları
        self.sonuc = None

        self._arayuz_kur()

    # ------------------------------------------------------------------ UI
    def _arayuz_kur(self):
        sol = ttk.Frame(self, padding=8)
        sol.pack(side=tk.LEFT, fill=tk.Y)
        sag = ttk.Frame(self, padding=(0, 8, 8, 8))
        sag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- Veri
        kutu = ttk.LabelFrame(sol, text="Veri", padding=6)
        kutu.pack(fill=tk.X, pady=(0, 6))
        ttk.Button(kutu, text="📂  Veri Dosyası Aç (CSV / TXT)", command=self.dosya_ac).pack(fill=tk.X)
        self.lbl_dosya = ttk.Label(kutu, text="Dosya seçilmedi", wraplength=270, foreground="gray")
        self.lbl_dosya.pack(anchor="w", pady=(4, 0))
        self.lbl_nokta = ttk.Label(kutu, text="Toplam nokta: -", font=("Segoe UI", 10, "bold"))
        self.lbl_nokta.pack(anchor="w")
        self.lbl_kullanilan = ttk.Label(kutu, text="", foreground="gray")
        self.lbl_kullanilan.pack(anchor="w")

        # --- Parametreler
        kutu = ttk.LabelFrame(sol, text="Parametreler", padding=6)
        kutu.pack(fill=tk.X, pady=(0, 6))
        kutu.columnconfigure(1, weight=1)

        ttk.Label(kutu, text="X özelliği:").grid(row=0, column=0, sticky="w", pady=2)
        self.cb_x = ttk.Combobox(kutu, state="readonly", width=24)
        self.cb_x.grid(row=0, column=1, sticky="ew", pady=2)
        ttk.Label(kutu, text="Y özelliği:").grid(row=1, column=0, sticky="w", pady=2)
        self.cb_y = ttk.Combobox(kutu, state="readonly", width=24)
        self.cb_y.grid(row=1, column=1, sticky="ew", pady=2)
        self.cb_x.bind("<<ComboboxSelected>>", lambda e: self.secim_degisti())
        self.cb_y.bind("<<ComboboxSelected>>", lambda e: self.secim_degisti())

        ttk.Label(kutu, text="Küme sayısı (k):").grid(row=2, column=0, sticky="w", pady=2)
        self.k_var = tk.StringVar(value="3")
        self.sp_k = ttk.Spinbox(kutu, from_=1, to=1000, textvariable=self.k_var, width=8)
        self.sp_k.grid(row=2, column=1, sticky="w", pady=2)

        ttk.Label(kutu, text="Uzaklık metriği:").grid(row=3, column=0, sticky="w", pady=2)
        self.cb_metrik = ttk.Combobox(kutu, state="readonly", values=list(METRIKLER), width=24)
        self.cb_metrik.current(0)
        self.cb_metrik.grid(row=3, column=1, sticky="ew", pady=2)

        ttk.Label(kutu, text="Ölçekleme:").grid(row=4, column=0, sticky="w", pady=2)
        self.cb_olcek = ttk.Combobox(kutu, state="readonly", values=list(OLCEKLEMELER), width=24)
        self.cb_olcek.current(0)
        self.cb_olcek.grid(row=4, column=1, sticky="ew", pady=2)

        ttk.Label(kutu, text="Nokta sayısı (n):").grid(row=5, column=0, sticky="w", pady=2)
        self.n_var = tk.StringVar(value=str(ALT_KUME_LIMITI))
        self.sp_n = ttk.Spinbox(kutu, from_=2, to=100000, textvariable=self.n_var, width=8,
                                command=self.secim_degisti)
        self.sp_n.grid(row=5, column=1, sticky="w", pady=2)
        self.sp_n.bind("<Return>", lambda e: self.secim_degisti())
        self.sp_n.bind("<FocusOut>", lambda e: self.secim_degisti())
        ttk.Label(kutu, text="(toplamdan az ise sabit rastgele alt küme, seed=42)",
                  foreground="gray").grid(row=6, column=0, columnspan=2, sticky="w")

        ttk.Button(sol, text="▶  KÜMELE", command=self.kumele_calistir).pack(fill=tk.X, pady=(0, 6), ipady=4)

        # --- Görünüm / kayıt
        kutu = ttk.LabelFrame(sol, text="Görünüm ve Kayıt", padding=6)
        kutu.pack(fill=tk.X, pady=(0, 6))
        self.kenar_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(kutu, text="Graf görünümünde kenarları göster",
                        variable=self.kenar_var, command=self.graf_ciz).pack(anchor="w")
        ttk.Button(kutu, text="💾  Küme üyeliklerini CSV kaydet", command=self.csv_kaydet).pack(fill=tk.X, pady=(4, 0))
        ttk.Button(kutu, text="🖼  Grafikleri PNG kaydet", command=self.png_kaydet).pack(fill=tk.X, pady=(4, 0))

        # --- Sonuçlar
        kutu = ttk.LabelFrame(sol, text="Sonuçlar", padding=6)
        kutu.pack(fill=tk.BOTH, expand=True)
        self.txt = tk.Text(kutu, width=38, height=18, font=("Consolas", 9), wrap="none")
        sb = ttk.Scrollbar(kutu, command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt.pack(fill=tk.BOTH, expand=True)

        # --- Sekmeler
        self.nb = ttk.Notebook(sag)
        self.nb.pack(fill=tk.BOTH, expand=True)

        tablo_cerceve = ttk.Frame(self.nb)
        self.nb.add(tablo_cerceve, text="Veri Tablosu")
        self.tablo = ttk.Treeview(tablo_cerceve, show="headings")
        ys = ttk.Scrollbar(tablo_cerceve, orient="vertical", command=self.tablo.yview)
        xs = ttk.Scrollbar(tablo_cerceve, orient="horizontal", command=self.tablo.xview)
        self.tablo.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side=tk.RIGHT, fill=tk.Y)
        xs.pack(side=tk.BOTTOM, fill=tk.X)
        self.tablo.pack(fill=tk.BOTH, expand=True)

        self.fig_orj, self.ax_orj, self.cv_orj = self._grafik_sekmesi("1) Orijinal Veri")
        self.fig_kum, self.ax_kum, self.cv_kum = self._grafik_sekmesi("2) Kümeleme Sonucu")
        self.fig_graf, self.ax_graf, self.cv_graf = self._grafik_sekmesi("3) Graf Görünümü")

    def _grafik_sekmesi(self, baslik):
        cerceve = ttk.Frame(self.nb)
        self.nb.add(cerceve, text=baslik)
        fig = Figure(figsize=(8, 6), dpi=100)
        ax = fig.add_subplot(111)
        canvas = FigureCanvasTkAgg(fig, master=cerceve)
        # Araç çubuğu: yakınlaştırma / kaydırma (isteğe bağlı özellik)
        NavigationToolbar2Tk(canvas, cerceve).update()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        return fig, ax, canvas

    # ------------------------------------------------------------- Veri
    def dosya_ac(self):
        baslangic = os.path.join(PROJE_DIZINI, "veri")
        yol = filedialog.askopenfilename(
            title="Veri dosyası seç",
            initialdir=baslangic if os.path.isdir(baslangic) else PROJE_DIZINI,
            filetypes=[("Veri dosyaları", "*.csv *.txt *.data *.dat"), ("Tüm dosyalar", "*.*")])
        if not yol:
            return
        try:
            basliklar, satirlar = dosya_oku(yol)
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya okunamadı:\n{e}")
            return
        sayisal = sayisal_sutunlar(basliklar, satirlar)
        if len(sayisal) < 2:
            messagebox.showerror("Hata", "Dosyada en az iki sayısal sütun bulunmalıdır.")
            return

        self.dosya_yolu = yol
        self.basliklar, self.satirlar, self.sayisal = basliklar, satirlar, sayisal
        adlar = [basliklar[i] for i in sayisal]
        self.cb_x["values"] = adlar
        self.cb_y["values"] = adlar
        self.cb_x.current(0)
        self.cb_y.current(1)
        self.lbl_dosya.config(text=os.path.basename(yol))
        self.lbl_nokta.config(text=f"Toplam nokta: {len(satirlar)}")
        self.n_var.set(str(min(ALT_KUME_LIMITI, len(satirlar))))
        self.secim_degisti()

    def secim_degisti(self):
        """X/Y seçimi veya alt küme ayarı değişince noktaları yeniden hazırla."""
        if not self.satirlar:
            return
        xi = self.sayisal[self.cb_x.current()]
        yi = self.sayisal[self.cb_y.current()]
        noktalar, indeksler = noktalari_al(self.satirlar, xi, yi)
        toplam = len(noktalar)
        try:
            istenen = int(self.n_var.get())
        except ValueError:
            istenen = min(ALT_KUME_LIMITI, toplam)
        istenen = max(2, min(istenen, toplam)) if toplam >= 2 else toplam
        self.n_var.set(str(istenen))
        self.sp_n.config(to=max(2, toplam))
        noktalar, indeksler = alt_kume_sec(noktalar, indeksler, istenen, tohum=42)
        self.noktalar, self.indeksler = noktalar, indeksler
        self.sp_k.config(to=max(1, len(noktalar)))
        try:
            if int(self.k_var.get()) > len(noktalar):
                self.k_var.set(str(len(noktalar)))
        except ValueError:
            pass

        if len(noktalar) < len(self.satirlar):
            self.lbl_kullanilan.config(
                text=f"Kümelemede kullanılan: {len(noktalar)} nokta\n(sabit alt küme, seed=42)")
        else:
            self.lbl_kullanilan.config(text=f"Kümelemede kullanılan: {len(noktalar)} nokta")

        self.sonuc = None
        self.tabloyu_doldur()
        self.orijinal_ciz()
        self.kumeleme_ciz()
        self.graf_ciz()
        self._yaz("Parametreleri seçip ▶ KÜMELE'ye basın.\n")

    def tabloyu_doldur(self):
        etiket_sozlugu = {}
        if self.sonuc:
            for idx, e in zip(self.indeksler, self.sonuc["etiketler"]):
                etiket_sozlugu[idx] = e + 1         # kullanıcıya 1'den başlat

        sutunlar = ["#"] + self.basliklar + (["Küme"] if self.sonuc else [])
        self.tablo.delete(*self.tablo.get_children())
        self.tablo["columns"] = [f"c{i}" for i in range(len(sutunlar))]
        for i, ad in enumerate(sutunlar):
            self.tablo.heading(f"c{i}", text=ad)
            self.tablo.column(f"c{i}", width=60 if i == 0 else 110, anchor="center", stretch=False)
        for idx, r in enumerate(self.satirlar):
            degerler = [idx + 1] + r
            if self.sonuc:
                degerler.append(etiket_sozlugu.get(idx, "-"))
            self.tablo.insert("", tk.END, values=degerler)

    # ---------------------------------------------------------- Kümeleme
    def kumele_calistir(self):
        if not self.noktalar:
            messagebox.showwarning("Uyarı", "Önce bir veri dosyası açın.")
            return
        n = len(self.noktalar)
        try:
            k = int(self.k_var.get())
        except ValueError:
            messagebox.showerror("Hata", "k bir tam sayı olmalıdır.")
            return
        if not 1 <= k <= n:
            messagebox.showerror("Hata", f"k, 1 ile {n} arasında olmalıdır.")
            return
        if n > 2000 and not messagebox.askyesno(
                "Uyarı", f"{n} nokta için {n * (n - 1) // 2:,} kenar oluşturulacak.\n"
                         "Bu uzun sürebilir ve çok bellek kullanabilir. Devam edilsin mi?"):
            return

        self.config(cursor="watch")
        self.update_idletasks()
        try:
            self.sonuc = kumele(self.noktalar, k, self.cb_metrik.get(), self.cb_olcek.get())
        finally:
            self.config(cursor="")

        self._sonuclari_yaz()
        self.tabloyu_doldur()
        self.kumeleme_ciz()
        self.graf_ciz()
        self.nb.select(2)                            # Kümeleme sekmesine geç

    def _sonuclari_yaz(self):
        s = self.sonuc
        d = s["sure_detay"]
        satirlar = [
            f"Dosya     : {os.path.basename(self.dosya_yolu)}",
            f"X / Y     : {self.cb_x.get()} / {self.cb_y.get()}",
            f"Nokta (n) : {s['n']}   (toplam satır: {len(self.satirlar)})",
            f"Algoritma : Kruskal tabanlı greedy",
            f"            (single-linkage)",
            f"Metrik    : {s['metrik']}",
            f"Ölçekleme : {s['olcekleme']}",
            f"k         : {s['k']}",
            f"Kenar (E) : {s['n'] * (s['n'] - 1) // 2:,} incelenebilir",
            f"Seçilen   : {len(s['secilen_kenarlar'])} kenar (n-k)",
            "",
            f"ÇALIŞMA SÜRESİ: {s['sure'] * 1000:.1f} ms",
            f"  ölçekleme       : {d['olcekleme'] * 1000:8.1f} ms",
            f"  kenar oluşturma : {d['kenar_olusturma'] * 1000:8.1f} ms",
            f"  sıralama        : {d['siralama'] * 1000:8.1f} ms",
            f"  greedy seçim    : {d['greedy_secim'] * 1000:8.1f} ms",
            f"  etiketleme      : {d['etiketleme'] * 1000:8.1f} ms",
            "  (dosya okuma ve çizim hariç)",
            "",
            "KÜME BOYUTLARI:",
        ]
        for i, b in enumerate(s["kume_boyutlari"]):
            satirlar.append(f"  Küme {i + 1:>3}: {b:>5} nokta")
        satirlar.append("")
        satirlar.append("Küme üyelikleri: 'Veri Tablosu'")
        satirlar.append("sekmesindeki 'Küme' sütununda.")
        self._yaz("\n".join(satirlar))

    def _yaz(self, metin):
        self.txt.delete("1.0", tk.END)
        self.txt.insert(tk.END, metin)

    # ------------------------------------------------------------ Çizim
    def _eksen_hazirla(self, ax, baslik):
        ax.clear()
        ax.set_title(baslik, fontsize=11)
        ax.set_xlabel(self.cb_x.get() or "x")
        ax.set_ylabel(self.cb_y.get() or "y")
        ax.grid(True, alpha=0.3)

    def _nokta_boyu(self):
        n = len(self.noktalar)
        return 25 if n <= 300 else (12 if n <= 800 else 7)

    def orijinal_ciz(self):
        ax = self.ax_orj
        self._eksen_hazirla(ax, f"Orijinal veri  (n = {len(self.noktalar)})")
        if self.noktalar:
            xs = [p[0] for p in self.noktalar]
            ys = [p[1] for p in self.noktalar]
            ax.scatter(xs, ys, s=self._nokta_boyu(), color="#4a6fa5", edgecolors="none")
        self.fig_orj.tight_layout()
        self.cv_orj.draw()

    def _renkli_noktalar(self, ax, lejant=True):
        s = self.sonuc
        k = s["k"]
        rk = renkler(k)
        boy = self._nokta_boyu()
        for c in range(k):
            xs = [p[0] for p, e in zip(self.noktalar, s["etiketler"]) if e == c]
            ys = [p[1] for p, e in zip(self.noktalar, s["etiketler"]) if e == c]
            ax.scatter(xs, ys, s=boy, color=rk[c], edgecolors="none",
                       label=f"Küme {c + 1} ({len(xs)})", zorder=3)
        if lejant and k <= 15:
            ax.legend(fontsize=8, markerscale=1.5, loc="best", framealpha=0.85)

    def kumeleme_ciz(self):
        ax = self.ax_kum
        if not self.sonuc:
            self._eksen_hazirla(ax, "Kümeleme sonucu (henüz çalıştırılmadı)")
        else:
            s = self.sonuc
            self._eksen_hazirla(ax, f"Kruskal kümeleme: k = {s['k']}, {s['metrik']}, "
                                    f"ölçekleme: {s['olcekleme']}")
            self._renkli_noktalar(ax)
        self.fig_kum.tight_layout()
        self.cv_kum.draw()

    def graf_ciz(self):
        ax = self.ax_graf
        if not self.sonuc:
            self._eksen_hazirla(ax, "Graf görünümü (henüz çalıştırılmadı)")
        else:
            s = self.sonuc
            self._eksen_hazirla(ax, f"Greedy algoritmanın seçtiği {len(s['secilen_kenarlar'])} kenar "
                                    f"(k = {s['k']})")
            if self.kenar_var.get():
                cizgiler = [(self.noktalar[i], self.noktalar[j]) for i, j, _ in s["secilen_kenarlar"]]
                ax.add_collection(LineCollection(cizgiler, colors="#555555", linewidths=0.8,
                                                 alpha=0.8, zorder=2))
            self._renkli_noktalar(ax, lejant=False)
            ax.autoscale_view()
        self.fig_graf.tight_layout()
        self.cv_graf.draw()

    # ------------------------------------------------------------ Kayıt
    def csv_kaydet(self):
        if not self.sonuc:
            messagebox.showwarning("Uyarı", "Önce kümeleme çalıştırın.")
            return
        ad = os.path.splitext(os.path.basename(self.dosya_yolu))[0]
        yol = filedialog.asksaveasfilename(defaultextension=".csv",
                                           initialfile=f"{ad}_k{self.sonuc['k']}_kumeler.csv",
                                           filetypes=[("CSV", "*.csv")])
        if not yol:
            return
        with open(yol, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow([self.cb_x.get(), self.cb_y.get(), "kume"])
            for p, e in zip(self.noktalar, self.sonuc["etiketler"]):
                w.writerow([p[0], p[1], e + 1])
        messagebox.showinfo("Kaydedildi", yol)

    def png_kaydet(self):
        if not self.sonuc:
            messagebox.showwarning("Uyarı", "Önce kümeleme çalıştırın.")
            return
        klasor = filedialog.askdirectory(title="PNG'lerin kaydedileceği klasör")
        if not klasor:
            return
        ad = os.path.splitext(os.path.basename(self.dosya_yolu))[0]
        k = self.sonuc["k"]
        self.fig_orj.savefig(os.path.join(klasor, f"{ad}_orijinal.png"), dpi=150)
        self.fig_kum.savefig(os.path.join(klasor, f"{ad}_k{k}_kumeler.png"), dpi=150)
        self.fig_graf.savefig(os.path.join(klasor, f"{ad}_k{k}_graf.png"), dpi=150)
        messagebox.showinfo("Kaydedildi", f"3 grafik kaydedildi:\n{klasor}")


if __name__ == "__main__":
    Uygulama().mainloop()
