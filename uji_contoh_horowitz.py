"""Uji kebenaran implementasi memakai contoh TSP 5 simpul dari slide kuliah
Branch and Bound (matriks bobot asimetris). Hasil yang diharapkan:
  c_hat(akar)=25; c_hat(2)=35, c_hat(3)=53, c_hat(4)=25, c_hat(5)=31
  solusi optimal 1-4-2-5-3-1 dengan bobot 28; greedy 1-4-5-2-3-1 bobot 36."""
from tsp_algoritma import INF, brute_force, greedy_nearest_neighbor, branch_and_bound, program_dinamis

C = [[INF, 20, 30, 10, 11],
     [15, INF, 16, 4, 2],
     [3, 5, INF, 2, 4],
     [19, 6, 18, INF, 3],
     [16, 4, 7, 16, INF]]

def tampil(rute):  # ubah indeks 0..n-1 menjadi penomoran slide 1..n
    return "-".join(str(v + 1) for v in rute)

bnb = branch_and_bound(C)
print("c_hat akar      :", bnb["c_akar"])
print("anak simpul akar:", {f"simpul {j+1}": c for j, c in bnb["jejak"][0]["anak"]})
for e in bnb["jejak"]:
    print("  simpul-E", tampil(e["simpul_e"]), "c_hat =", e["c_hat"])
print("B&B   :", tampil(bnb["rute"]), bnb["biaya"])
bf, gr, dp = brute_force(C), greedy_nearest_neighbor(C), program_dinamis(C)
print("BF    :", tampil(bf["rute"]), bf["biaya"], "| rute dievaluasi", bf["rute_dievaluasi"])
print("Greedy:", tampil(gr["rute"]), gr["biaya"])
print("PD    :", tampil(dp["rute"]), dp["biaya"])
assert bnb["c_akar"] == 25 and bnb["biaya"] == bf["biaya"] == dp["biaya"] == 28 and gr["biaya"] == 36
assert dict(bnb["jejak"][0]["anak"]) == {1: 35, 2: 53, 3: 25, 4: 31}
print("SEMUA COCOK DENGAN SLIDE")
