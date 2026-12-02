"""Validasi implementasi dengan instans terdokumentasi:
1) contoh TSP 5 simpul Horowitz dkk. (matriks asimetris, optimum 28, c_hat akar 25)
2) instans br17 dari TSPLIB (ATSP, optimum 39)."""
import time
from tsp_algoritma_v2 import *
from eksperimen_v2 import baca_tsplib

H = [[INF, 20, 30, 10, 11], [15, INF, 16, 4, 2], [3, 5, INF, 2, 4], [19, 6, 18, INF, 3], [16, 4, 7, 16, INF]]
b = branch_and_bound(H)
anak = dict(b["jejak"][0]["anak"])
print("Horowitz: c_akar", b["c_akar"], "anak", anak, "B&B", b["biaya"], [v + 1 for v in b["rute"]],
      "| BF", brute_force(H)["biaya"], "PD", program_dinamis(H)["biaya"], "NN", greedy_nearest_neighbor(H)["biaya"],
      "CI", cheapest_insertion(H)["biaya"], "NN+LS", nn_pencarian_lokal(H)["biaya"])
assert b["c_akar"] == 25 and anak == {1: 35, 2: 53, 3: 25, 4: 31} and b["biaya"] == 28
C = baca_tsplib("tsplib/br17.atsp")
t = time.perf_counter(); p = program_dinamis(C); tp = time.perf_counter() - t
print("br17 n =", len(C), "| PD", p["biaya"], "%.2f s" % tp, "| NN", greedy_nearest_neighbor(C)["biaya"],
      "CI", cheapest_insertion(C)["biaya"], "NN+LS", nn_pencarian_lokal(C)["biaya"])
assert p["biaya"] == 39
t = time.perf_counter(); bb = branch_and_bound(C, batas_waktu=60, batas_antrian=150000); tb = time.perf_counter() - t
print("br17 B&B:", bb["status"], bb["biaya"], "lb", bb["batas_bawah"], "akar", bb["c_akar"], "dibangkitkan",
      bb["dibangkitkan"], "diekspansi", bb["diekspansi"], "%.1f s" % tb)
print("VALIDASI SELESAI")
