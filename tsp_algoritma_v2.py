"""
Implementasi algoritma untuk Travelling Salesperson Problem (TSP) asimetris.
Simpul 0 selalu menjadi titik awal sekaligus titik akhir perjalanan.

Algoritma eksak : brute force, branch and bound (reduced cost matrix), program dinamis (Held-Karp)
Algoritma heuristik : greedy nearest neighbor (NN), cheapest insertion (CI),
                      NN + pencarian lokal 2-opt dan Or-opt versi asimetris (NN+LS)
Semua fungsi hanya memakai pustaka standar Python.
"""
import heapq
import itertools
import time

INF = float("inf")


def hitung_biaya(C, rute):
    """Total bobot rute tertutup, contoh [0, 3, 1, 2, 0]."""
    return sum(C[rute[k]][rute[k + 1]] for k in range(len(rute) - 1))


# --------------------------------------------------------------------------- eksak
def brute_force(C):
    """Memeriksa semua (n-1)! permutasi. Graf asimetris, jadi tidak bisa dibagi dua."""
    n = len(C)
    terbaik, rute_terbaik, jumlah = INF, None, 0
    for perm in itertools.permutations(range(1, n)):
        jumlah += 1
        biaya = C[0][perm[0]]
        for k in range(len(perm) - 1):
            biaya += C[perm[k]][perm[k + 1]]
        biaya += C[perm[-1]][0]
        if biaya < terbaik:
            terbaik, rute_terbaik = biaya, perm
    return {"rute": [0, *rute_terbaik, 0], "biaya": terbaik, "rute_dievaluasi": jumlah}


def reduksi(M):
    """Reduksi baris lalu kolom (in-place). Mengembalikan total pengurang r."""
    n = len(M)
    r = 0
    for i in range(n):
        m = min(M[i])
        if 0 < m < INF:
            M[i] = [x - m for x in M[i]]
            r += m
    for j in range(n):
        m = min(M[i][j] for i in range(n))
        if 0 < m < INF:
            for i in range(n):
                M[i][j] -= m
            r += m
    return r


def branch_and_bound(C, batas_atas_awal=None, rute_awal=None, batas_waktu=None, batas_antrian=None):
    """Least cost search dengan fungsi pembatas reduced cost matrix.

    c_hat(akar) = r hasil reduksi matriks awal
    c_hat(S)    = c_hat(R) + A(i, j) + r       (simpul bukan daun)
    c_hat(S)    = bobot tur sebenarnya          (simpul daun)

    Simpul diambil dari antrian prioritas berdasarkan c_hat terkecil. Simpul daun pertama
    yang diambil adalah solusi optimal. Batas atas (bobot tur terbaik yang sudah diketahui,
    dari daun yang sudah dibangkitkan atau dari batas_atas_awal) hanya dipakai untuk tidak
    memasukkan simpul yang c_hat >= batas atas ke antrian, sehingga yang berkurang adalah
    ukuran antrian, bukan jumlah simpul yang diekspansi.
    """
    t0 = time.perf_counter()
    n = len(C)
    A = [[INF if i == j else C[i][j] for j in range(n)] for i in range(n)]
    c_akar = reduksi(A)
    urut = itertools.count()
    antrian = [(c_akar, next(urut), [0], A)]
    batas_atas = INF if batas_atas_awal is None else batas_atas_awal
    rute_terbaik = rute_awal
    dibangkitkan, diekspansi, dipangkas, maks_antrian = 1, 0, 0, 1
    jejak = []

    def hasil(status, rute, biaya, lb):
        return {"status": status, "rute": rute, "biaya": biaya, "c_akar": c_akar, "batas_bawah": lb,
                "dibangkitkan": dibangkitkan, "diekspansi": diekspansi, "dipangkas": dipangkas,
                "maks_antrian": maks_antrian, "jejak": jejak}

    while antrian:
        if (batas_waktu and diekspansi % 200 == 0 and time.perf_counter() - t0 > batas_waktu) or \
           (batas_antrian and len(antrian) > batas_antrian):
            return hasil("berhenti", rute_terbaik, batas_atas, antrian[0][0])
        c_hat, _, rute, M = heapq.heappop(antrian)
        if len(rute) == n:                       # daun termurah -> optimal
            return hasil("optimal", rute + [0], c_hat, c_hat)
        if c_hat >= batas_atas:                  # tidak mungkin lebih baik dari tur yang diketahui
            dipangkas += 1 + len(antrian)
            break
        diekspansi += 1
        i = rute[-1]
        anak = []
        for j in range(1, n):
            if j in rute:
                continue
            if len(rute) + 1 == n:               # anak berupa daun
                rute_baru = rute + [j]
                biaya, B = hitung_biaya(C, rute_baru + [0]), None
            else:
                B = [baris[:] for baris in M]
                for k in range(n):               # (a) baris i dan kolom j menjadi tak hingga
                    B[i][k] = INF
                    B[k][j] = INF
                B[j][0] = INF                    # (b) cegah kembali ke simpul awal terlalu cepat
                biaya = c_hat + M[i][j] + reduksi(B)   # (c) reduksi ulang
                rute_baru = rute + [j]
            dibangkitkan += 1
            anak.append((j, biaya))
            if biaya < batas_atas:
                heapq.heappush(antrian, (biaya, next(urut), rute_baru, B))
                if len(rute_baru) == n:
                    batas_atas, rute_terbaik = biaya, rute_baru + [0]
            else:
                dipangkas += 1
        maks_antrian = max(maks_antrian, len(antrian))
        if len(jejak) < 30:
            jejak.append({"simpul_e": rute[:], "c_hat": c_hat, "anak": anak})
    # antrian habis: tur batas atas (dari daun atau dari batas_atas_awal) sudah optimal
    return hasil("optimal", rute_terbaik, batas_atas, batas_atas)


def program_dinamis(C):
    """Held-Karp, program dinamis maju.
    Status (S, j): himpunan simpul S yang sudah dikunjungi (bitmask), j = simpul terakhir.
    f({j}, j) = C[0][j];  f(S, j) = min_{i in S - {j}} f(S - {j}, i) + C[i][j]."""
    n = len(C)
    m = n - 1
    PENUH = (1 << m) - 1
    f = [[INF] * m for _ in range(1 << m)]
    asal = [[-1] * m for _ in range(1 << m)]
    for j in range(m):
        f[1 << j][j] = C[0][j + 1]
    status = m
    for S in range(1, 1 << m):
        fS = f[S]
        for j in range(m):
            nilai = fS[j]
            if nilai == INF or not (S >> j) & 1:
                continue
            Cj = C[j + 1]
            for k in range(m):
                if (S >> k) & 1:
                    continue
                T = S | (1 << k)
                kandidat = nilai + Cj[k + 1]
                if kandidat < f[T][k]:
                    if f[T][k] == INF:
                        status += 1
                    f[T][k] = kandidat
                    asal[T][k] = j
    biaya, akhir = min((f[PENUH][j] + C[j + 1][0], j) for j in range(m))
    rute, S, j = [], PENUH, akhir
    while j != -1:
        rute.append(j + 1)
        S, j = S & ~(1 << j), asal[S][j]
    rute.reverse()
    return {"rute": [0, *rute, 0], "biaya": biaya, "status": status}


# --------------------------------------------------------------------------- heuristik
def greedy_nearest_neighbor(C):
    """Greedy: dari simpul terakhir pilih simpul belum dikunjungi yang paling dekat."""
    n = len(C)
    rute, dikunjungi = [0], {0}
    while len(rute) < n:
        i = rute[-1]
        j = min((v for v in range(n) if v not in dikunjungi), key=lambda v: (C[i][v], v))
        rute.append(j)
        dikunjungi.add(j)
    rute.append(0)
    return {"rute": rute, "biaya": hitung_biaya(C, rute)}


def cheapest_insertion(C):
    """Cheapest insertion: mulai dari subtur 0 -> k -> 0 termurah, lalu setiap langkah
    menyisipkan simpul v di antara (a, b) dengan tambahan C[a][v] + C[v][b] - C[a][b] terkecil."""
    n = len(C)
    if n == 2:
        return {"rute": [0, 1, 0], "biaya": C[0][1] + C[1][0]}
    k = min(range(1, n), key=lambda v: (C[0][v] + C[v][0], v))
    tur, sisa = [0, k, 0], set(range(1, n)) - {k}
    while sisa:
        terbaik = None
        for v in sorted(sisa):
            for p in range(len(tur) - 1):
                a, b = tur[p], tur[p + 1]
                d = C[a][v] + C[v][b] - C[a][b]
                if terbaik is None or d < terbaik[0]:
                    terbaik = (d, v, p)
        _, v, p = terbaik
        tur.insert(p + 1, v)
        sisa.remove(v)
    return {"rute": tur, "biaya": hitung_biaya(C, tur)}


def pencarian_lokal(C, rute_awal):
    """Perbaikan lokal versi asimetris (first improvement):
    - 2-opt: membalik segmen t[i..j]; biaya segmen terbalik dihitung dengan prefix sum
      arah maju (F) dan arah balik (B), karena C[a][b] != C[b][a].
    - Or-opt: memindahkan segmen 1-3 simpul ke posisi lain tanpa membalik arahnya.
    Berhenti jika tidak ada langkah yang memperpendek rute."""
    t = rute_awal[:-1]
    n = len(t)
    langkah = 0
    while True:
        F, B = [0] * (n + 1), [0] * (n + 1)
        for k in range(n):
            a, b = t[k], t[(k + 1) % n]
            F[k + 1] = F[k] + C[a][b]
            B[k + 1] = B[k] + C[b][a]
        membaik = False
        for i in range(1, n - 1):
            a = t[i - 1]
            for j in range(i + 1, n):
                c, d = t[j], t[(j + 1) % n]
                lama = C[a][t[i]] + (F[j] - F[i]) + C[c][d]
                baru = C[a][c] + (B[j] - B[i]) + C[t[i]][d]
                if baru < lama:
                    t[i:j + 1] = t[i:j + 1][::-1]
                    membaik = True
                    break
            if membaik:
                break
        if not membaik:
            for L in (1, 2, 3):
                for i in range(1, n - L + 1):
                    seg = t[i:i + L]
                    a, b = t[i - 1], t[(i + L) % n]
                    hemat = C[a][seg[0]] + C[seg[-1]][b] - C[a][b]
                    sisa = t[:i] + t[i + L:]
                    m = len(sisa)
                    for p in range(m):
                        if p == i - 1:
                            continue
                        x, y = sisa[p], sisa[(p + 1) % m]
                        if C[x][seg[0]] + C[seg[-1]][y] - C[x][y] < hemat:
                            t = sisa[:p + 1] + seg + sisa[p + 1:]
                            membaik = True
                            break
                    if membaik:
                        break
                if membaik:
                    break
        if not membaik:
            break
        langkah += 1
    k = t.index(0)
    t = t[k:] + t[:k] + [0]
    return {"rute": t, "biaya": hitung_biaya(C, t), "langkah_perbaikan": langkah}


def nn_pencarian_lokal(C):
    """NN+LS: rute nearest neighbor diperbaiki dengan 2-opt dan Or-opt."""
    return pencarian_lokal(C, greedy_nearest_neighbor(C)["rute"])


def ci_pencarian_lokal(C):
    """CI+LS: rute cheapest insertion diperbaiki dengan 2-opt dan Or-opt."""
    return pencarian_lokal(C, cheapest_insertion(C)["rute"])
