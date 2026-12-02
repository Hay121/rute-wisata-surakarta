"""Menambahkan hasil CI+LS ke file hasil yang sudah ada (algoritma lain tidak dijalankan ulang),
serta mengukur memori PD per n dan memori B&B saat batas sumber daya tercapai."""
import json, glob, os, random, time, tracemalloc
from tsp_algoritma_v2 import *
from eksperimen_v2 import ukur, cek_rute, baca_tsplib, matriks_acak, memori_kib, SEED

def tambah(C, berkas):
    x = json.load(open(berkas))
    h, t = ukur(ci_pencarian_lokal, C)
    cek_rute(C, h)
    x["cils_m"], x["cils_ms"] = h["biaya"], t
    json.dump(x, open(berkas, "w"))
    return x

C0 = json.load(open("data_surakarta.json"))["jarak_m"]
for f in sorted(glob.glob("hasil_v2/surakarta/*.json")):
    s = list(map(int, json.load(open(f))["simpul"].split()))
    tambah([[C0[i][j] for j in s] for i in s], f)
mem_pd = {}
for n in (10, 12, 14, 16, 18):
    rng = random.Random(SEED * 1000 + n)
    for idx in range(10):
        C = matriks_acak(n, rng)
        tambah(C, f"hasil_v2/acak/n{n:02d}_i{idx+1:02d}.json")
        if idx == 0:
            mem_pd[n] = memori_kib(program_dinamis, C) / 1024
for f in sorted(glob.glob("hasil_v2/tsplib/*.json")):
    nama = json.load(open(f))["nama"]
    tambah(baca_tsplib(f"tsplib/{nama}.atsp"), f)
print("memori PD (MiB) per n:", {k: round(v, 1) for k, v in mem_pd.items()})

# memori riil B&B saat antrian mencapai batas 150.000 simpul
def mem_bnb(C):
    tracemalloc.start(); t0 = time.perf_counter()
    h = branch_and_bound(C, batas_antrian=150000)
    dt = time.perf_counter() - t0
    _, puncak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {"status": h["status"], "mib": puncak / 2**20, "detik_dengan_tracemalloc": dt, "maks_antrian": h["maks_antrian"]}
rng = random.Random(SEED * 1000 + 18)
C18 = matriks_acak(18, rng)
mb = {"acak18_1": mem_bnb(C18), "br17": mem_bnb(baca_tsplib("tsplib/br17.atsp"))}
print("memori B&B saat batas:", mb)

# CI+LS untuk studi kasus, tiga jenis bobot, dan skenario
A = json.load(open("analisis_v2.json"))
d = json.load(open("data_surakarta.json")); foot = json.load(open("fossgis_foot_raw.json"))
M = {"mobil_jarak": d["jarak_m"], "mobil_waktu": d["durasi_s"],
     "jalan_kaki_jarak": [[round(x) for x in r] for r in foot["distances"]]}
for k, Mk in M.items():
    h = ci_pencarian_lokal(Mk); A["bobot"][k]["cils"] = h["biaya"]
    A["bobot"][k]["cils_gap"] = 100 * (h["biaya"] - A["bobot"][k]["opt"]) / A["bobot"][k]["opt"]
for kode, v in A["skenario"].items():
    s = [0] + v["objek"]
    for kunci, Mk in (("mobil", M["mobil_jarak"]), ("waktu", M["mobil_waktu"]), ("jalan_kaki", M["jalan_kaki_jarak"])):
        sub = [[Mk[i][j] for j in s] for i in s]
        h = ci_pencarian_lokal(sub); v[kunci]["cils"] = h["biaya"]
        v[kunci]["cils_gap"] = 100 * (h["biaya"] - v[kunci]["opt"]) / v[kunci]["opt"]
A["memori_pd_acak_mib"] = mem_pd
A["memori_bnb_batas"] = mb
json.dump(A, open("analisis_v2.json", "w"), indent=1, ensure_ascii=False, default=str)
print({k: (round(v["cils_gap"], 2)) for k, v in A["bobot"].items() if "cils_gap" in v})
print({k: {b: round(v[b]["cils_gap"], 2) for b in ("mobil", "waktu", "jalan_kaki")} for k, v in A["skenario"].items()})
