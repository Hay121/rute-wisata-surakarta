"""Analisis tambahan: asimetri, snapping, bobot waktu dan jalan kaki, skenario tematik,
batas bawah RCM vs assignment problem, efek batas atas awal pada B&B, ekstrapolasi brute force.
Butuh scipy hanya untuk batas bawah assignment problem."""
import csv, json, math, os, random, statistics, time
import numpy as np
from scipy.optimize import linear_sum_assignment
from tsp_algoritma_v2 import *
from eksperimen_v2 import baca_tsplib, matriks_acak, SEED

d = json.load(open("data_surakarta.json"))
C, DUR, LOK = d["jarak_m"], d["durasi_s"], d["lokasi"]
N = len(C)
nama = [l["nama"] for l in LOK]
foot = json.load(open("fossgis_foot_raw.json"))
F = [[round(x) for x in row] for row in foot["distances"]]
FD = [[round(x) for x in row] for row in foot["durations"]]
out = {}


def asimetri(M):
    pas = [(i, j) for i in range(len(M)) for j in range(i + 1, len(M))]
    beda = [(i, j) for i, j in pas if M[i][j] != M[j][i]]
    rel = [abs(M[i][j] - M[j][i]) / ((M[i][j] + M[j][i]) / 2) for i, j in pas]
    return {"pasangan": len(pas), "asimetris": len(beda), "selisih_rata_persen": 100 * statistics.mean(rel),
            "selisih_median_persen": 100 * statistics.median(rel), "selisih_maks_persen": 100 * max(rel)}


out["asimetri_mobil"] = asimetri(C)
out["asimetri_jalan_kaki"] = asimetri(F)
out["snap_m"] = {"rata": statistics.mean(d["snap_m"]), "maks": max(d["snap_m"]),
                 "lokasi_maks": nama[d["snap_m"].index(max(d["snap_m"]))]}


def haversine(a, b):
    p1, p2 = math.radians(a["lat"]), math.radians(b["lat"])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b["lon"] - a["lon"]) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


out["contoh_pasangan"] = [{"dari": nama[i], "ke": nama[j], "mobil_m": C[i][j], "jalan_kaki_m": F[i][j],
                           "garis_lurus_m": round(haversine(LOK[i], LOK[j]))} for i, j in ((13, 8), (7, 1), (1, 7))]
out["rasio_jalan_garis_lurus"] = {
    "mobil": statistics.mean(C[i][j] / haversine(LOK[i], LOK[j]) for i in range(N) for j in range(N) if i != j),
    "jalan_kaki": statistics.mean(F[i][j] / haversine(LOK[i], LOK[j]) for i in range(N) for j in range(N) if i != j)}

# ---- studi kasus: tiga jenis bobot
def ringkas_bobot(M, lain=None):
    opt = program_dinamis(M)
    r = {"opt": opt["biaya"], "rute": opt["rute"]}
    for k, fn in (("nn", greedy_nearest_neighbor), ("ci", cheapest_insertion), ("nnls", nn_pencarian_lokal)):
        h = fn(M)
        r[k] = h["biaya"]
        r[k + "_gap"] = 100 * (h["biaya"] - opt["biaya"]) / opt["biaya"]
    return r


bobot = {"mobil_jarak": ringkas_bobot(C), "mobil_waktu": ringkas_bobot(DUR), "jalan_kaki_jarak": ringkas_bobot(F)}
rd = bobot["mobil_jarak"]["rute"]
rg = greedy_nearest_neighbor(C)["rute"]
bobot["silang"] = {
    "durasi_rute_opt_jarak_s": hitung_biaya(DUR, rd), "durasi_rute_nn_jarak_s": hitung_biaya(DUR, rg),
    "jarak_rute_opt_waktu_m": hitung_biaya(C, bobot["mobil_waktu"]["rute"]),
    "kecepatan_rute_opt_kmj": hitung_biaya(C, rd) / hitung_biaya(DUR, rd) * 3.6,
    "kecepatan_rute_nn_kmj": hitung_biaya(C, rg) / hitung_biaya(DUR, rg) * 3.6,
    "kecepatan_3ruas_akhir_nn_kmj": sum(C[a][b] for a, b in zip(rg[-4:-1], rg[-3:])) /
                                    sum(DUR[a][b] for a, b in zip(rg[-4:-1], rg[-3:])) * 3.6,
    "rute_opt_jalan_kaki": bobot["jalan_kaki_jarak"]["rute"],
    "durasi_jalan_kaki_opt_menit": hitung_biaya(FD, bobot["jalan_kaki_jarak"]["rute"]) / 60}
out["bobot"] = bobot

# ---- skenario tematik satu hari
SKENARIO = {"A": ("Sejarah dan budaya", [1, 2, 4, 8, 14]),
            "B": ("Batik dan belanja", [3, 5, 6, 7, 13]),
            "C": ("Rekreasi keluarga", [3, 9, 10, 11, 12])}
sk = {}
for kode, (judul, obj) in SKENARIO.items():
    s = [0] + obj
    sub = lambda M: [[M[i][j] for j in s] for i in s]
    a, b, c = ringkas_bobot(sub(C)), ringkas_bobot(sub(DUR)), ringkas_bobot(sub(F))
    sk[kode] = {"judul": judul, "objek": obj, "mobil": a, "waktu": b, "jalan_kaki": c,
                "rute_mobil": [s[v] for v in a["rute"]], "rute_jalan_kaki": [s[v] for v in c["rute"]],
                "jalan_kaki_menit": hitung_biaya(sub(FD), c["rute"]) / 60}
out["skenario"] = sk

# ---- batas bawah: RCM (akar B&B) vs assignment problem
def ap(M):
    A = np.array(M, dtype=float)
    np.fill_diagonal(A, A.max() * len(M) + 1)
    r, c = linear_sum_assignment(A)
    return float(A[r, c].sum())


def rcm(M):
    A = [[INF if i == j else M[i][j] for j in range(len(M))] for i in range(len(M))]
    return reduksi(A)


bb_case = branch_and_bound(C)
bd = {"surakarta15": {"opt": bb_case["biaya"], "rcm": rcm(C), "ap": ap(C)}}
Cbr = baca_tsplib("tsplib/br17.atsp")
bd["br17"] = {"opt": 39, "rcm": rcm(Cbr), "ap": ap(Cbr)}
for nm, opt in (("ftv33", 1286), ("ftv38", 1530)):
    M = baca_tsplib(f"tsplib/{nm}.atsp")
    bd[nm] = {"opt": opt, "rcm": rcm(M), "ap": ap(M)}
rasio = {"rcm": [], "ap": []}
for n in (14, 16, 18):
    rng = random.Random(SEED * 1000 + n)
    for k in range(10):
        M = matriks_acak(n, rng)
        hasil = json.load(open(f"hasil_v2/acak/n{n:02d}_i{k+1:02d}.json"))
        rasio["rcm"].append(rcm(M) / hasil["pd_m"])
        rasio["ap"].append(ap(M) / hasil["pd_m"])
bd["acak_14_18_rata_persen"] = {k: 100 * statistics.mean(v) for k, v in rasio.items()}
out["batas_bawah"] = bd

# ---- simpul dengan c_hat < optimum = simpul yang wajib diekspansi; efek batas atas awal
def efek_ub(M, label):
    t0 = time.perf_counter(); a = branch_and_bound(M, batas_waktu=60, batas_antrian=150000); ta = time.perf_counter() - t0
    ub = nn_pencarian_lokal(M)
    t0 = time.perf_counter()
    b = branch_and_bound(M, batas_atas_awal=ub["biaya"], rute_awal=ub["rute"], batas_waktu=60, batas_antrian=150000)
    tb = time.perf_counter() - t0
    return {"label": label, "ub_awal": ub["biaya"],
            "tanpa": {k: a[k] for k in ("status", "biaya", "diekspansi", "dibangkitkan", "maks_antrian")} | {"detik": ta},
            "dengan": {k: b[k] for k in ("status", "biaya", "diekspansi", "dibangkitkan", "maks_antrian")} | {"detik": tb}}


ubs = [efek_ub(C, "surakarta15"), efek_ub(Cbr, "br17")]
rng = random.Random(SEED * 1000 + 16)
for k in range(10):
    M = matriks_acak(16, rng)
    if k in (0, 6, 9):          # tiga instans n=16 yang tanpa batas atas awal tidak selesai
        ubs.append(efek_ub(M, f"acak16_{k+1}"))
out["efek_batas_atas"] = ubs

# ---- ekstrapolasi brute force dari pengukuran n = 11 dan 12
r1 = {int(r["n"]): r for r in csv.DictReader(open("ringkasan_eksperimen.csv"))}
per_rute = {n: float(r1[n]["waktu_bf_ms"]) / math.factorial(n - 1) for n in (11, 12)}
out["brute_force"] = {"per_rute_us": {n: v * 1000 for n, v in per_rute.items()},
                      "est15_tanpa_faktor_jam": per_rute[12] * math.factorial(14) / 3.6e6,
                      "est15_faktor_n_jam": per_rute[12] * 15 / 12 * math.factorial(14) / 3.6e6,
                      "rasio_per_rute_11_12": per_rute[12] / per_rute[11]}
json.dump(out, open("analisis_v2.json", "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps({k: out[k] for k in ("asimetri_mobil", "asimetri_jalan_kaki", "snap_m", "contoh_pasangan",
                                      "rasio_jalan_garis_lurus", "batas_bawah", "brute_force")}, indent=0, default=str)[:3000])
for kunci, v in out["bobot"].items():
    print(kunci, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items() if a not in ("rute",)})
for kode, v in sk.items():
    print(kode, v["judul"], "mobil", v["mobil"]["opt"], {x: round(v["mobil"][x + "_gap"], 2) for x in ("nn", "ci", "nnls")},
          "| waktu", v["waktu"]["opt"], {x: round(v["waktu"][x + "_gap"], 2) for x in ("nn", "ci", "nnls")},
          "| kaki", v["jalan_kaki"]["opt"], round(v["jalan_kaki_menit"], 1), "mnt", {x: round(v["jalan_kaki"][x + "_gap"], 2) for x in ("nn", "ci", "nnls")})
for u in ubs:
    print(u["label"], "ub", u["ub_awal"], "tanpa", u["tanpa"], "dengan", u["dengan"])
