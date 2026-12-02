"""Ambil geometri jalan untuk setiap pasangan arah (i -> j), dipakai hanya untuk menggambar garis rute di demo.
Pemakaian: python ambil_geometri_pasangan.py ../data_surakarta.json mobil|kaki keluaran.json"""
import json, sys, time, urllib.request, concurrent.futures as cf
D = json.load(open(sys.argv[1]))
L = D["lokasi"]; N = len(L)
profil = sys.argv[2]
out_path = sys.argv[3]
base = {"mobil": "https://router.project-osrm.org/route/v1/driving/",
        "kaki": "https://routing.openstreetmap.de/routed-foot/route/v1/driving/"}[profil]

def simplify(pts, tol):
    # Douglas-Peucker dalam derajat (kira-kira)
    if len(pts) < 3: return pts
    import math
    def d(p, a, b):
        ax, ay = a; bx, by = b; px, py = p
        dx, dy = bx-ax, by-ay
        if dx == dy == 0: return math.hypot(px-ax, py-ay)
        t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-ax-t*dx, py-ay-t*dy)
    st = [(0, len(pts)-1)]; keep = {0, len(pts)-1}
    while st:
        a, b = st.pop()
        mx, idx = 0, None
        for k in range(a+1, b):
            v = d(pts[k], pts[a], pts[b])
            if v > mx: mx, idx = v, k
        if idx is not None and mx > tol:
            keep.add(idx); st += [(a, idx), (idx, b)]
    return [pts[k] for k in sorted(keep)]

def ambil(ij):
    i, j = ij
    url = f"{base}{L[i]['lon']},{L[i]['lat']};{L[j]['lon']},{L[j]['lat']}?overview=full&geometries=geojson"
    for coba in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "student-research-tsp/1.0 (demo makalah)"})
            r = json.load(urllib.request.urlopen(req, timeout=40))
            if r.get("code") == "Ok":
                g = r["routes"][0]["geometry"]["coordinates"]
                g = simplify(g, 0.00004)
                return ij, {"d": round(r["routes"][0]["distance"]), "g": [[round(x, 5), round(y, 5)] for x, y in g]}
        except Exception as e:
            time.sleep(1.5 * (coba + 1))
    return ij, None

pasang = [(i, j) for i in range(N) for j in range(N) if i != j]
hasil = {}
with cf.ThreadPoolExecutor(max_workers=3) as ex:
    for ij, v in ex.map(ambil, pasang):
        hasil[f"{ij[0]}-{ij[1]}"] = v
gagal = [k for k, v in hasil.items() if v is None]
json.dump(hasil, open(out_path, "w"))
print(profil, "selesai:", len(hasil) - len(gagal), "berhasil,", len(gagal), "gagal", gagal[:10])
