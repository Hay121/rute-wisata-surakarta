"""
Eksperimen versi 2.
  python eksperimen_v2.py surakarta 5-15   subset data Surakarta (101 instans, seed 2026)
  python eksperimen_v2.py acak 10 12 14    matriks asimetris acak independen (10 instans per n)
  python eksperimen_v2.py tsplib br17 ...  instans ATSP dari TSPLIB
  python eksperimen_v2.py ringkas          membuat file ringkasan CSV
Waktu: setiap algoritma diulang minimal 3 kali sampai total >= 50 ms (proses > 1 detik cukup
sekali), yang dilaporkan median. Memori puncak diukur terpisah dengan tracemalloc.
"""
import csv, json, math, os, platform, random, statistics, sys, time, tracemalloc
from tsp_algoritma_v2 import (brute_force, branch_and_bound, program_dinamis,
                              greedy_nearest_neighbor, cheapest_insertion, nn_pencarian_lokal, ci_pencarian_lokal, hitung_biaya)

SEED = 2026
HEUR = {"nn": greedy_nearest_neighbor, "ci": cheapest_insertion, "nnls": nn_pencarian_lokal, "cils": ci_pencarian_lokal}
BATAS_BNB = dict(batas_waktu=60, batas_antrian=150_000)
OPT_TSPLIB = {"br17": 39, "ftv33": 1286, "ftv38": 1530, "ftv44": 1613, "ftv47": 1776,
              "ft53": 6905, "ftv70": 1950, "kro124p": 36230, "ftv170": 2755}


def ukur(fungsi, C, **kw):
    waktu = []
    while len(waktu) < 3 or sum(waktu) < 0.05:
        t0 = time.perf_counter()
        hasil = fungsi(C, **kw)
        waktu.append(time.perf_counter() - t0)
        if waktu[-1] > 1.0:
            break
    return hasil, statistics.median(waktu) * 1000


def memori_kib(fungsi, C, **kw):
    tracemalloc.start()
    fungsi(C, **kw)
    _, puncak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return puncak / 1024


def cek_rute(C, h):
    n = len(C)
    r = h["rute"]
    assert r[0] == 0 and r[-1] == 0 and sorted(r[:-1]) == list(range(n)), "rute tidak valid"
    assert hitung_biaya(C, r) == h["biaya"], "biaya tidak cocok"


def baca_tsplib(path):
    teks = open(path).read().split()
    dim = int(teks[teks.index("DIMENSION:") + 1]) if "DIMENSION:" in teks else \
        int(teks[teks.index("DIMENSION") + 2])
    angka = [int(x) for x in teks[teks.index("EDGE_WEIGHT_SECTION") + 1:] if x.lstrip("-").isdigit()]
    return [angka[i * dim:(i + 1) * dim] for i in range(dim)]


def jalankan(C, bf_ms=None, dp=True, bnb=True, memori=False, bnb_kw=None):
    r = {"n": len(C)}
    for k, fn in HEUR.items():
        h, t = ukur(fn, C)
        cek_rute(C, h)
        r[f"{k}_m"], r[f"{k}_ms"] = h["biaya"], t
    if dp:
        h, t = ukur(program_dinamis, C)
        cek_rute(C, h)
        r.update(pd_m=h["biaya"], pd_ms=t, pd_status=h["status"])
        if memori:
            r["pd_kib"] = memori_kib(program_dinamis, C)
    if bnb:
        kw = bnb_kw or {}
        h, t = ukur(branch_and_bound, C, **kw)
        r.update(bnb_status=h["status"], bnb_m=h["biaya"], bnb_lb=h["batas_bawah"], bnb_ms=t,
                 bnb_akar=h["c_akar"], bnb_dibangkitkan=h["dibangkitkan"], bnb_diekspansi=h["diekspansi"],
                 bnb_maks_antrian=h["maks_antrian"])
        if h["status"] == "optimal":
            cek_rute(C, h)
            if memori:
                r["bnb_kib"] = memori_kib(branch_and_bound, C, **kw)
    if bf_ms is not None:
        r["bf_ms"] = bf_ms
    if dp and bnb and r.get("bnb_status") == "optimal":
        assert r["bnb_m"] == r["pd_m"], "B&B dan PD harus sama"
    return r


def simpan(folder, nama, r):
    os.makedirs(folder, exist_ok=True)
    json.dump(r, open(os.path.join(folder, nama), "w"))


def surakarta(n_list):
    from eksperimen import daftar_instans          # subset yang sama dengan eksperimen versi 1
    C = json.load(open("data_surakarta.json"))["jarak_m"]
    semua = daftar_instans(C)
    for n in n_list:
        for idx, s in enumerate(semua[n]):
            simpul = [0] + s
            Cs = [[C[i][j] for j in simpul] for i in simpul]
            bf_ms = None
            lama = f"hasil_v1/n{n:02d}_i{idx+1:02d}.json"
            if os.path.exists(lama):
                v1 = json.load(open(lama))
                assert v1["simpul"] == " ".join(map(str, simpul))
                bf_ms = float(v1["waktu_bf_ms"]) if v1["waktu_bf_ms"] != "" else None
            r = jalankan(Cs, bf_ms=bf_ms, memori=True)
            r.update(instans=idx + 1, simpul=" ".join(map(str, simpul)))
            simpan("hasil_v2/surakarta", f"n{n:02d}_i{idx+1:02d}.json", r)
            print(f"n={n} #{idx+1} opt={r['pd_m']} nn={r['nn_m']} ci={r['ci_m']} nnls={r['nnls_m']} "
                  f"bnb={r['bnb_ms']:.1f}ms pd={r['pd_ms']:.1f}ms", flush=True)


def matriks_acak(n, rng):
    """Titik acak dalam persegi 10 km x 10 km, c_ij = jarak Euclidean x (1 + u_ij), u_ij ~ U(0; 0,6).
    Faktor u_ij diambil terpisah untuk tiap arah sehingga matriksnya asimetris."""
    titik = [(rng.uniform(0, 10000), rng.uniform(0, 10000)) for _ in range(n)]
    return [[0 if i == j else round(math.dist(titik[i], titik[j]) * (1 + rng.uniform(0, 0.6)))
             for j in range(n)] for i in range(n)]


def acak(n_list, jumlah=10):
    for n in n_list:
        rng = random.Random(SEED * 1000 + n)
        for idx in range(jumlah):
            berkas = f"hasil_v2/acak/n{n:02d}_i{idx+1:02d}.json"
            C = matriks_acak(n, rng)
            if os.path.exists(berkas):
                continue
            r = jalankan(C, dp=n <= 18, bnb_kw=BATAS_BNB)
            r.update(instans=idx + 1)
            simpan("hasil_v2/acak", os.path.basename(berkas), r)
            print(f"acak n={n} #{idx+1} pd={r.get('pd_m')} bnb={r['bnb_status']} {r['bnb_ms']:.0f}ms "
                  f"nn={r['nn_m']} nnls={r['nnls_m']}", flush=True)


def tsplib(nama_list):
    for nama in nama_list:
        C = baca_tsplib(f"tsplib/{nama}.atsp")
        n = len(C)
        r = jalankan(C, dp=n <= 17, bnb=n <= 40, memori=n <= 17, bnb_kw=BATAS_BNB)
        r.update(nama=nama, optimum=OPT_TSPLIB[nama])
        simpan("hasil_v2/tsplib", f"{nama}.json", r)
        print(nama, n, {k: r[k] for k in r if k.endswith("_m") or k in ("bnb_status", "bnb_ms", "pd_ms")}, flush=True)


def q(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    f, c = math.floor(k), math.ceil(k)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def ringkas():
    out = []
    for kel in ("surakarta", "acak"):
        folder = f"hasil_v2/{kel}"
        if not os.path.isdir(folder):
            continue
        baris = [json.load(open(os.path.join(folder, f))) for f in sorted(os.listdir(folder))]
        for n in sorted({b["n"] for b in baris}):
            b = [x for x in baris if x["n"] == n]
            opt = [x["pd_m"] if "pd_m" in x else (x["bnb_m"] if x["bnb_status"] == "optimal" else None) for x in b]
            row = {"kelompok": kel, "n": n, "instans": len(b)}
            for alg in ("bf", "nn", "ci", "nnls", "cils", "bnb", "pd"):
                ts = [x[f"{alg}_ms"] for x in b if x.get(f"{alg}_ms") is not None
                      and (alg != "bnb" or x["bnb_status"] == "optimal")]
                if ts:
                    row[f"{alg}_med"] = round(statistics.median(ts), 4)
                    row[f"{alg}_q1"] = round(q(ts, 0.25), 4)
                    row[f"{alg}_q3"] = round(q(ts, 0.75), 4)
            for h in ("nn", "ci", "nnls", "cils"):
                gaps = [100 * (x[f"{h}_m"] - o) / o for x, o in zip(b, opt) if o]
                if gaps:
                    row[f"gap_{h}_rata"] = round(statistics.mean(gaps), 2)
                    row[f"gap_{h}_maks"] = round(max(gaps), 2)
                    row[f"{h}_optimal"] = sum(1 for g in gaps if g == 0)
            row["bnb_selesai"] = sum(1 for x in b if x["bnb_status"] == "optimal")
            gen = [x["bnb_dibangkitkan"] for x in b if x["bnb_status"] == "optimal"]
            if gen:
                row["bnb_simpul_med"] = statistics.median(gen)
            for m in ("bnb_kib", "pd_kib"):
                v = [x[m] for x in b if m in x]
                if v:
                    row[m + "_med"] = round(statistics.median(v), 1)
            if "pd_status" in b[0]:
                row["pd_status"] = b[0]["pd_status"]
            out.append(row)
    kunci = sorted({k for r in out for k in r}, key=lambda k: (k not in ("kelompok", "n", "instans"), k))
    with open("ringkasan_v2.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kunci)
        w.writeheader()
        w.writerows(out)
    if os.path.isdir("hasil_v2/tsplib"):
        tb = [json.load(open(os.path.join("hasil_v2/tsplib", f))) for f in sorted(os.listdir("hasil_v2/tsplib"))]
        with open("ringkasan_tsplib.csv", "w", newline="") as f:
            ks = sorted({k for r in tb for k in r})
            w = csv.DictWriter(f, fieldnames=ks)
            w.writeheader()
            w.writerows(tb)
    json.dump({"python": platform.python_version(), "sistem": platform.platform()},
              open("lingkungan_uji.json", "w"), indent=1)
    print("ringkasan selesai")


if __name__ == "__main__":
    perintah = sys.argv[1]
    if perintah == "surakarta":
        a, _, b = sys.argv[2].partition("-")
        surakarta(range(int(a), int(b or a) + 1))
    elif perintah == "acak":
        acak([int(x) for x in sys.argv[2:]])
    elif perintah == "tsplib":
        tsplib(sys.argv[2:])
    elif perintah == "ringkas":
        ringkas()
