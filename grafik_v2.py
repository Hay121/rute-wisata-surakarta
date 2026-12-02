"""Gambar makalah versi 2:
gambar1_alur_penelitian.png, gambar2_peta_rute.png (peta dasar OSM, skala, arah utara, legenda),
gambar3_waktu_boxplot.png (sebaran waktu B&B dan program dinamis)."""
import glob, io, json, math, os, urllib.request
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch
from PIL import Image

plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 8, "axes.linewidth": 0.6, "savefig.dpi": 300})
LEBAR = 3.15
os.makedirs("gambar", exist_ok=True)


def alur_penelitian():
    langkah = [
        ("Identifikasi masalah", "urutan kunjungan objek wisata Kota Surakarta"),
        ("Pengumpulan data", "koordinat OpenStreetMap, matriks OSRM mobil dan jalan kaki"),
        ("Pemodelan", "graf berarah lengkap (TSP asimetris), tiga jenis bobot"),
        ("Implementasi tujuh algoritma", "BF, B&B, PD (eksak); NN, CI, NN+LS, CI+LS (heuristik)"),
        ("Validasi", "contoh Horowitz dkk. dan instans br17 (TSPLIB)"),
        ("Pengujian", "studi kasus, skenario, subset, instans acak, TSPLIB"),
        ("Analisis dan kesimpulan", "jarak, gap, waktu, memori, ruang pencarian"),
    ]
    tk, jr = 0.62, 0.28
    total = len(langkah) * tk + (len(langkah) - 1) * jr
    fig = plt.figure(figsize=(LEBAR * 0.95, total * 0.52))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 10); ax.set_ylim(-0.06, total + 0.06); ax.axis("off")
    y = total
    for k, (judul, isi) in enumerate(langkah):
        y0 = y - tk
        ax.add_patch(FancyBboxPatch((0.15, y0), 9.7, tk, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc="#f2f2f2" if k % 2 == 0 else "white", ec="black", lw=0.7))
        ax.text(5, y0 + tk * 0.64, judul, ha="center", va="center", fontsize=7.2, fontweight="bold")
        ax.text(5, y0 + tk * 0.28, isi, ha="center", va="center", fontsize=6.6)
        if k < len(langkah) - 1:
            ax.annotate("", xy=(5, y0 - jr + 0.02), xytext=(5, y0 - 0.02),
                        arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black", mutation_scale=7))
        y = y0 - jr
    fig.savefig("gambar/gambar1_alur_penelitian.png")
    plt.close(fig)


# ------------------------------------------------------------------ peta
Z = 14
def ke_piksel(lon, lat, z=Z):
    n = 2 ** z * 256
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def peta_dasar(lon0, lat0, lon1, lat1):
    x0, y0 = ke_piksel(lon0, lat1)
    x1, y1 = ke_piksel(lon1, lat0)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    kanvas = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), "white")
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            berkas = f"tiles/{Z}_{tx}_{ty}.png"
            if not os.path.exists(berkas):
                os.makedirs("tiles", exist_ok=True)
                req = urllib.request.Request(f"https://tile.openstreetmap.org/{Z}/{tx}/{ty}.png",
                                             headers={"User-Agent": "student-research-tsp/1.0 (makalah strategi algoritma)"})
                open(berkas, "wb").write(urllib.request.urlopen(req, timeout=30).read())
            kanvas.paste(Image.open(berkas).convert("RGB"), ((tx - tx0) * 256, (ty - ty0) * 256))
    kanvas = Image.blend(kanvas, Image.new("RGB", kanvas.size, "white"), 0.45)   # dibuat pudar
    return kanvas, tx0 * 256, ty0 * 256, (x0, y0, x1, y1)


def peta_rute():
    data = json.load(open("data_surakarta.json"))
    geo = json.load(open("geometri_rute.json"))
    L = data["lokasi"]
    lon0, lat0, lon1, lat1 = 110.789, -7.5815, 110.863, -7.5495
    img, ox, oy, (x0, y0, x1, y1) = peta_dasar(lon0, lat0, lon1, lat1)
    geser = {1: (5, -7), 5: (-10, -4), 7: (-10, 3), 3: (5, 1), 4: (5, -6), 8: (-9, 3), 13: (2, -9),
             14: (-4, 5), 2: (4, 3), 0: (5, 4), 9: (-3, 5), 11: (4, 3), 12: (-4, 5), 6: (-4, -9), 10: (-3, 5)}
    fig, axes = plt.subplots(2, 1, figsize=(LEBAR, 3.55))
    for ax, kunci, judul, warna in ((axes[0], "greedy", "(a) Greedy nearest neighbor: 33,41 km", "#b03a2e"),
                                    (axes[1], "optimal", "(b) Branch and bound dan program dinamis: 28,27 km", "#1f4e9a")):
        ax.imshow(img, extent=(ox, ox + img.size[0], oy + img.size[1], oy), zorder=0)
        xs, ys = zip(*[ke_piksel(lo, la) for lo, la in geo[kunci]["koordinat"]])
        ax.plot(xs, ys, color=warna, lw=1.1, zorder=2, solid_capstyle="round")
        # panah arah perjalanan di sepanjang rute (penting karena grafnya asimetris)
        seg = [math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(len(xs) - 1)]
        total, jarak_panah = sum(seg), 62.0
        target, kum, i = jarak_panah / 2, 0.0, 0
        while target < total - 10 and i < len(seg):
            while i < len(seg) and kum + seg[i] < target:
                kum += seg[i]; i += 1
            if i >= len(seg):
                break
            if seg[i] > 0:
                t = (target - kum) / seg[i]
                px, py = xs[i] + t * (xs[i + 1] - xs[i]), ys[i] + t * (ys[i + 1] - ys[i])
                ux, uy = (xs[i + 1] - xs[i]) / seg[i], (ys[i + 1] - ys[i]) / seg[i]
                ax.annotate("", xy=(px + ux * 3, py + uy * 3), xytext=(px - ux * 3, py - uy * 3),
                            arrowprops=dict(arrowstyle="-|>", color=warna, lw=0, mutation_scale=7), zorder=3)
            target += jarak_panah
        for i, l in enumerate(L):
            x, y = ke_piksel(l["lon"], l["lat"])
            awal = i == 0
            ax.scatter(x, y, s=32 if awal else 15, marker="s" if awal else "o", color="black" if awal else "white",
                       edgecolor="black", lw=0.6, zorder=4)
            t = ax.annotate(str(i), (x, y), xytext=geser.get(i, (3, 2)), textcoords="offset points",
                            fontsize=6.2, fontweight="bold", zorder=5)
            t.set_path_effects([pe.withStroke(linewidth=1.6, foreground="white")])
        ax.set_xlim(x0, x1); ax.set_ylim(y1, y0)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(judul, fontsize=7.4, pad=2)
        # skala 1 km
        mpp = 156543.03392 * math.cos(math.radians(-7.565)) / 2 ** Z
        pk = 1000 / mpp
        bx, by = x0 + (x1 - x0) * 0.04, y1 - (y1 - y0) * 0.08
        ax.plot([bx, bx + pk], [by, by], color="black", lw=1.6, zorder=6)
        for xx in (bx, bx + pk):
            ax.plot([xx, xx], [by - 4, by + 4], color="black", lw=0.8, zorder=6)
        ax.text(bx + pk / 2, by - 7, "1 km", ha="center", va="bottom", fontsize=6, zorder=6,
                path_effects=[pe.withStroke(linewidth=1.5, foreground="white")])
        # arah utara
        ux, uy = x1 - (x1 - x0) * 0.04, y0 + (y1 - y0) * 0.10
        ax.annotate("", xy=(ux, uy), xytext=(ux, uy + (y1 - y0) * 0.16),
                    arrowprops=dict(arrowstyle="-|>", lw=0.9, color="black", mutation_scale=8), zorder=6)
        ax.text(ux, uy - 2, "U", ha="center", va="bottom", fontsize=7, fontweight="bold", zorder=6,
                path_effects=[pe.withStroke(linewidth=1.5, foreground="white")])
        ax.text(x1 - 3, y1 - 3, "Peta dasar © kontributor OpenStreetMap", ha="right", va="bottom", fontsize=4.8,
                zorder=6, path_effects=[pe.withStroke(linewidth=1.2, foreground="white")])
    tanda = [Line2D([], [], marker="s", ls="", color="black", ms=4.5, label="Stasiun (titik awal/akhir)"),
             Line2D([], [], marker="o", ls="", mfc="white", mec="black", ms=4, label="Objek wisata"),
             Line2D([], [], color="#b03a2e", lw=1.1, marker=">", ms=4, label="Rute greedy (panah = arah)"),
             Line2D([], [], color="#1f4e9a", lw=1.1, marker=">", ms=4, label="Rute optimal (panah = arah)")]
    fig.legend(handles=tanda, loc="lower center", ncol=2, fontsize=6.2, frameon=False, bbox_to_anchor=(0.5, 0.0),
               handletextpad=0.4, columnspacing=1.2)
    fig.tight_layout(h_pad=0.4, rect=(0, 0.075, 1, 1))
    fig.savefig("gambar/gambar2_peta_rute.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def boxplot_waktu():
    def muat(kel):
        return [json.load(open(f)) for f in sorted(glob.glob(f"hasil_v2/{kel}/*.json"))]
    fig, axes = plt.subplots(2, 1, figsize=(LEBAR, 4.1))
    for ax, kel, ns, judul in ((axes[0], "surakarta", list(range(5, 15)), "(a) Subset data Surakarta (10 instans per n)"),
                               (axes[1], "acak", [10, 12, 14, 16, 18], "(b) Instans asimetris acak (10 instans per n)")):
        b = muat(kel)
        pos_b, pos_p, dat_b, dat_p = [], [], [], []
        for k, n in enumerate(ns):
            xs = [x for x in b if x["n"] == n]
            dat_b.append([x["bnb_ms"] for x in xs if x["bnb_status"] == "optimal"])
            dat_p.append([x["pd_ms"] for x in xs])
            pos_b.append(k - 0.18); pos_p.append(k + 0.18)
        st = dict(widths=0.32, patch_artist=True, showfliers=True, flierprops=dict(marker="o", ms=2, mec="black"),
                  medianprops=dict(color="black", lw=0.9), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
        bb = ax.boxplot(dat_b, positions=pos_b, **st)
        bp = ax.boxplot(dat_p, positions=pos_p, **st)
        for p in bb["boxes"]: p.set(facecolor="white", lw=0.6)
        for p in bp["boxes"]: p.set(facecolor="#bdbdbd", lw=0.6)
        if kel == "surakarta":
            bf = [[x["bf_ms"] for x in b if x["n"] == n and x.get("bf_ms")] for n in ns]
            kx = [k for k, v in enumerate(bf) if v]
            ax.plot(kx, [sorted(v)[len(v) // 2] for v in bf if v], marker="s", ms=2.8, lw=0.8, color="black",
                    mfc="white", label="Brute force (median)")
        ax.set_yscale("log")
        ax.set_xticks(range(len(ns)))
        if kel == "acak":
            ax.set_xticklabels([f"{n}\n({sum(1 for x in b if x['n'] == n and x['bnb_status'] == 'optimal')}/10)" for n in ns])
        else:
            ax.set_xticklabels([str(n) for n in ns])
        ax.set_title(judul, fontsize=7.4, pad=2)
        ax.set_ylabel("Waktu (ms)", fontsize=7)
        ax.grid(axis="y", lw=0.3, color="#dddddd")
        ax.tick_params(labelsize=6.5)
        hand = [plt.Rectangle((0, 0), 1, 1, fc="white", ec="black", lw=0.6),
                plt.Rectangle((0, 0), 1, 1, fc="#bdbdbd", ec="black", lw=0.6)]
        lab = ["Branch and bound", "Program dinamis"]
        if kel == "surakarta":
            hand.append(Line2D([], [], marker="s", ms=2.8, lw=0.8, color="black", mfc="white")); lab.append("Brute force (median)")
        ax.legend(hand, lab, fontsize=5.8, frameon=False, loc="upper left")
    axes[1].set_xlabel("Jumlah simpul n", fontsize=7)
    fig.tight_layout(h_pad=0.6)
    fig.savefig("gambar/gambar3_waktu_boxplot.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


if __name__ == "__main__":
    alur_penelitian()
    peta_rute()
    boxplot_waktu()
    print("gambar selesai")
