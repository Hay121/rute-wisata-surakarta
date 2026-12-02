"""
Eksperimen perbandingan empat strategi algoritma TSP pada data rute wisata
Kota Surakarta (matriks jarak jalan asimetris dari OSRM/OpenStreetMap).

Skenario:
  - Ukuran n = 5 sampai 15 simpul (n sudah termasuk Stasiun Solo Balapan).
  - Untuk setiap n < 15 diambil 10 subset objek wisata secara acak (seed tetap
    = 2026) agar hasilnya bisa diulang. Untuk n = 15 hanya ada satu instans.
  - Brute force hanya dijalankan sampai n = 12 karena waktunya tumbuh faktorial.
Keluaran: folder hasil/ (per instans), lalu hasil_eksperimen.csv dan
ringkasan_eksperimen.csv setelah menjalankan: python eksperimen.py ringkas
"""
import csv
import json
import os
import sys
import math
import platform
import random
import statistics
import time

from tsp_algoritma import (brute_force, greedy_nearest_neighbor,
                           branch_and_bound, program_dinamis)

SEED = 2026
JUMLAH_SUBSET = 10
N_MIN, N_MAKS = 5, 15
BATAS_BRUTE_FORCE = 12


def ukur(fungsi, C, ulang_min=3, waktu_min=0.05):
    """Menjalankan fungsi beberapa kali, mengembalikan (hasil, median waktu dalam ms)."""
    waktu = []
    while len(waktu) < ulang_min or sum(waktu) < waktu_min:
        t0 = time.perf_counter()
        hasil = fungsi(C)
        waktu.append(time.perf_counter() - t0)
        if waktu[-1] > 1.0:          # proses lama cukup diukur sekali
            break
    return hasil, statistics.median(waktu) * 1000


def sub_matriks(C, simpul):
    return [[C[i][j] for j in simpul] for i in simpul]


def daftar_instans(C):
    """Membangkitkan semua subset uji secara deterministik (seed tetap)."""
    acak = random.Random(SEED)
    wisata = list(range(1, len(C)))
    semua = {}
    for n in range(N_MIN, N_MAKS + 1):
        k = n - 1
        if k == len(wisata):
            semua[n] = [wisata[:]]
            continue
        daftar = []
        while len(daftar) < JUMLAH_SUBSET:
            s = sorted(acak.sample(wisata, k))
            if s not in daftar:
                daftar.append(s)
        semua[n] = daftar
    return semua


def jalankan(n_list, instans=None):
    """Menjalankan eksperimen untuk ukuran n tertentu, hasil per instans
    disimpan ke folder hasil/ supaya eksperimen panjang bisa dicicil."""
    data = json.load(open("data_surakarta.json"))
    C = data["jarak_m"]
    semua = daftar_instans(C)
    os.makedirs("hasil_v1", exist_ok=True)
    for n in n_list:
        for idx, s in enumerate(semua[n]):
            if instans and (idx + 1) not in instans:
                continue
            simpul = [0] + s
            Cs = sub_matriks(C, simpul)
            gr, t_gr = ukur(greedy_nearest_neighbor, Cs)
            bb, t_bb = ukur(branch_and_bound, Cs)
            pd, t_pd = ukur(program_dinamis, Cs)
            assert bb["biaya"] == pd["biaya"], "B&B dan PD harus sama-sama optimal"
            r = {"n": n, "instans": idx + 1, "simpul": " ".join(map(str, simpul)),
                 "optimal_m": bb["biaya"], "greedy_m": gr["biaya"],
                 "gap_greedy_persen": round(100 * (gr["biaya"] - bb["biaya"]) / bb["biaya"], 3),
                 "waktu_greedy_ms": t_gr, "waktu_bnb_ms": t_bb, "waktu_pd_ms": t_pd,
                 "bnb_dibangkitkan": bb["dibangkitkan"], "bnb_diekspansi": bb["diekspansi"],
                 "pd_status": pd["status"], "waktu_bf_ms": "", "bf_rute": ""}
            if n <= BATAS_BRUTE_FORCE:
                bf, t_bf = ukur(brute_force, Cs, ulang_min=1 if n >= 10 else 3)
                assert bf["biaya"] == bb["biaya"], "Brute force harus sama dengan B&B"
                r["waktu_bf_ms"], r["bf_rute"] = t_bf, bf["rute_dievaluasi"]
            json.dump(r, open(f"hasil_v1/n{n:02d}_i{idx+1:02d}.json", "w"))
            print(f"n={n:2d} #{idx+1:2d} opt={bb['biaya']:6d} greedy={gr['biaya']:6d} "
                  f"bnb={t_bb:9.2f}ms pd={t_pd:9.2f}ms bf={r['waktu_bf_ms']}", flush=True)


def ringkas():
    """Menggabungkan semua hasil per instans menjadi dua file CSV."""
    baris = [json.load(open(os.path.join("hasil_v1", f))) for f in sorted(os.listdir("hasil_v1"))]
    with open("hasil_eksperimen.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
        w.writeheader()
        w.writerows(baris)
    ringkasan = []
    for n in range(N_MIN, N_MAKS + 1):
        b = [r for r in baris if r["n"] == n]
        mean = lambda key: statistics.mean(float(r[key]) for r in b)
        ringkasan.append({
            "n": n, "jumlah_instans": len(b),
            "rute_bf": math.factorial(n - 1),
            "waktu_bf_ms": round(mean("waktu_bf_ms"), 3) if n <= BATAS_BRUTE_FORCE else "",
            "waktu_greedy_ms": round(mean("waktu_greedy_ms"), 4),
            "waktu_bnb_ms": round(mean("waktu_bnb_ms"), 3),
            "waktu_pd_ms": round(mean("waktu_pd_ms"), 3),
            "bnb_dibangkitkan": round(mean("bnb_dibangkitkan"), 1),
            "bnb_diekspansi": round(mean("bnb_diekspansi"), 1),
            "pd_status": round(mean("pd_status")),
            "gap_rata2_persen": round(mean("gap_greedy_persen"), 2),
            "gap_maks_persen": round(max(r["gap_greedy_persen"] for r in b), 2),
            "greedy_optimal": sum(1 for r in b if r["gap_greedy_persen"] == 0),
        })
    with open("ringkasan_eksperimen.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ringkasan[0].keys()))
        w.writeheader()
        w.writerows(ringkasan)
    json.dump({"python": platform.python_version(), "sistem": platform.platform(),
               "prosesor": platform.processor()}, open("lingkungan_uji.json", "w"), indent=1)
    print("ringkasan selesai:", len(baris), "instans")


if __name__ == "__main__":
    # contoh: python eksperimen.py 5-11      -> jalankan n = 5..11
    #         python eksperimen.py 12 1-5    -> n = 12, instans 1..5
    #         python eksperimen.py ringkas   -> gabungkan hasil
    if len(sys.argv) > 1 and sys.argv[1] == "ringkas":
        ringkas()
    else:
        a, _, b = (sys.argv[1] if len(sys.argv) > 1 else f"{N_MIN}-{N_MAKS}").partition("-")
        n_list = list(range(int(a), int(b or a) + 1))
        inst = None
        if len(sys.argv) > 2:
            p, _, q = sys.argv[2].partition("-")
            inst = set(range(int(p), int(q or p) + 1))
        jalankan(n_list, inst)
