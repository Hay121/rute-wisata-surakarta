"""Mengambil geometri jalan (polyline) untuk rute hasil algoritma dari OSRM,
dipakai hanya untuk menggambar peta rute pada makalah."""
import json, urllib.request
from tsp_algoritma import greedy_nearest_neighbor, branch_and_bound

data = json.load(open("data_surakarta.json"))
C, L = data["jarak_m"], data["lokasi"]

def geometri(rute):
    coords = ";".join(f"{L[v]['lon']},{L[v]['lat']}" for v in rute)
    url = (f"https://router.project-osrm.org/route/v1/driving/{coords}"
           "?overview=full&geometries=geojson&continue_straight=false")
    r = json.load(urllib.request.urlopen(url, timeout=60))
    assert r["code"] == "Ok"
    return {"koordinat": r["routes"][0]["geometry"]["coordinates"],
            "jarak_osrm_m": r["routes"][0]["distance"]}

hasil = {}
for nama, fungsi in (("greedy", greedy_nearest_neighbor), ("optimal", branch_and_bound)):
    rute = fungsi(C)["rute"]
    g = geometri(rute)
    g["rute"] = rute
    g["biaya_matriks_m"] = sum(C[rute[k]][rute[k+1]] for k in range(len(rute)-1))
    g["durasi_matriks_s"] = sum(data["durasi_s"][rute[k]][rute[k+1]] for k in range(len(rute)-1))
    hasil[nama] = g
    print(nama, g["biaya_matriks_m"], round(g["jarak_osrm_m"]), "durasi menit", round(g["durasi_matriks_s"]/60,1))
json.dump(hasil, open("geometri_rute.json", "w"))
