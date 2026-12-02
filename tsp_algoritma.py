"""
Implementasi empat strategi algoritma untuk Travelling Salesperson Problem (TSP)
pada graf berarah (matriks jarak boleh asimetris).

Strategi yang diimplementasikan (sesuai materi kuliah Strategi Algoritma):
  1. Brute force (exhaustive search)
  2. Greedy (nearest neighbor)
  3. Branch and Bound dengan reduced cost matrix (least cost search)
  4. Program dinamis (Held-Karp), program dinamis maju

Simpul 0 selalu dianggap sebagai titik awal sekaligus titik akhir perjalanan.
Semua fungsi mengembalikan dict berisi rute, total biaya, dan statistik proses.
"""
import heapq
import itertools

INF = float("inf")


def hitung_biaya(C, rute):
    """Menghitung total bobot rute tertutup, misalnya [0, 3, 1, 2, 0]."""
    return sum(C[rute[k]][rute[k + 1]] for k in range(len(rute) - 1))


# ---------------------------------------------------------------------------
# 1. BRUTE FORCE (EXHAUSTIVE SEARCH)
# ---------------------------------------------------------------------------
def brute_force(C):
    """Enumerasi semua (n-1)! permutasi simpul selain simpul awal.
    Karena graf asimetris, rute dan kebalikannya bobotnya bisa berbeda,
    jadi trik (n-1)!/2 tidak bisa dipakai."""
    n = len(C)
    terbaik, rute_terbaik, jumlah_rute = INF, None, 0
    for perm in itertools.permutations(range(1, n)):
        jumlah_rute += 1
        biaya = C[0][perm[0]]
        for k in range(len(perm) - 1):
            biaya += C[perm[k]][perm[k + 1]]
        biaya += C[perm[-1]][0]
        if biaya < terbaik:
            terbaik, rute_terbaik = biaya, perm
    return {"rute": [0, *rute_terbaik, 0], "biaya": terbaik,
            "rute_dievaluasi": jumlah_rute}


# ---------------------------------------------------------------------------
# 2. GREEDY (NEAREST NEIGHBOR)
# ---------------------------------------------------------------------------
def greedy_nearest_neighbor(C):
    """Fungsi seleksi: dari simpul terakhir, pilih simpul belum dikunjungi
    yang jaraknya paling kecil (optimum lokal). Jika seri, ambil indeks terkecil."""
    n = len(C)
    rute, dikunjungi = [0], {0}
    while len(rute) < n:
        i = rute[-1]
        j = min((v for v in range(n) if v not in dikunjungi), key=lambda v: (C[i][v], v))
        rute.append(j)
        dikunjungi.add(j)
    rute.append(0)
    return {"rute": rute, "biaya": hitung_biaya(C, rute)}


# ---------------------------------------------------------------------------
# 3. BRANCH AND BOUND DENGAN REDUCED COST MATRIX
# ---------------------------------------------------------------------------
def reduksi(M):
    """Mereduksi baris lalu kolom matriks M (in-place).
    Mengembalikan r = total semua pengurang. Baris/kolom yang isinya
    tak hingga semua dilewati."""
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


def branch_and_bound(C):
    """Least cost search. Setiap simpul ruang status menyimpan:
    (c_hat, nomor_urut, rute_parsial, matriks_tereduksi).
    c_hat(S) = c_hat(R) + A(i, j) + r  untuk simpul bukan daun,
    c_hat(S) = bobot tur sebenarnya   untuk simpul daun."""
    n = len(C)
    A = [[INF if i == j else C[i][j] for j in range(n)] for i in range(n)]
    c_akar = reduksi(A)

    urut = itertools.count()  # pemecah seri: yang dibangkitkan lebih dulu diambil lebih dulu
    antrian = [(c_akar, next(urut), [0], A)]
    batas_atas = INF          # bobot tur terbaik yang sudah ditemukan
    dibangkitkan, diekspansi, dibunuh, maks_antrian = 1, 0, 0, 1
    jejak = []                # catatan simpul-E (untuk ditampilkan di makalah)

    while antrian:
        c_hat, _, rute, M = heapq.heappop(antrian)
        if c_hat >= batas_atas and len(rute) < n:
            # simpul hidup ini tidak mungkin menghasilkan tur yang lebih baik
            dibunuh += 1
            continue
        if len(rute) == n:   # simpul daun yang paling murah -> solusi optimal
            return {"rute": rute + [0], "biaya": c_hat, "c_akar": c_akar,
                    "dibangkitkan": dibangkitkan, "diekspansi": diekspansi,
                    "dibunuh": dibunuh + len(antrian), "maks_antrian": maks_antrian,
                    "jejak": jejak}

        diekspansi += 1
        i = rute[-1]
        anak = []
        for j in range(1, n):
            if j in rute:
                continue
            if len(rute) + 1 == n:            # anak berupa daun
                rute_baru = rute + [j]
                biaya = hitung_biaya(C, rute_baru + [0])
                B = None
            else:
                B = [baris[:] for baris in M]
                for k in range(n):            # (a) baris i dan kolom j jadi tak hingga
                    B[i][k] = INF
                    B[k][j] = INF
                B[j][0] = INF                 # (b) cegah sisi (j, 1) terlalu awal
                r = reduksi(B)                # (c) reduksi ulang
                biaya = c_hat + M[i][j] + r
                rute_baru = rute + [j]
            dibangkitkan += 1
            anak.append((rute_baru[-1], biaya))
            if biaya < batas_atas:
                heapq.heappush(antrian, (biaya, next(urut), rute_baru, B))
                if len(rute_baru) == n:
                    batas_atas = biaya
            else:
                dibunuh += 1
        maks_antrian = max(maks_antrian, len(antrian))
        if len(jejak) < 30:
            jejak.append({"simpul_e": rute[:], "c_hat": c_hat, "anak": anak})

    raise RuntimeError("Tidak ada tur yang ditemukan")


# ---------------------------------------------------------------------------
# 4. PROGRAM DINAMIS (HELD-KARP)
# ---------------------------------------------------------------------------
def program_dinamis(C):
    """Program dinamis maju.
    Tahap k  : banyaknya simpul (selain simpul awal) yang sudah dikunjungi.
    Status   : (S, j) = himpunan simpul yang sudah dikunjungi dan simpul terakhir j.
    Basis    : f(1, {j}, j) = C[0][j]
    Rekurens : f(S, j) = min_{i di S, i != j} { f(S - {j}, i) + C[i][j] }
    Himpunan S disimpan sebagai bitmask."""
    n = len(C)
    m = n - 1                      # simpul 1..n-1 dipetakan ke bit 0..m-1
    PENUH = (1 << m) - 1
    f = [[INF] * m for _ in range(1 << m)]
    asal = [[-1] * m for _ in range(1 << m)]
    for j in range(m):
        f[1 << j][j] = C[0][j + 1]
    status = m
    for S in range(1, 1 << m):
        for j in range(m):
            if not (S >> j) & 1 or f[S][j] == INF:
                continue
            nilai = f[S][j]
            for k in range(m):
                if (S >> k) & 1:
                    continue
                T = S | (1 << k)
                kandidat = nilai + C[j + 1][k + 1]
                if kandidat < f[T][k]:
                    if f[T][k] == INF:
                        status += 1
                    f[T][k] = kandidat
                    asal[T][k] = j
    # tutup tur: kembali ke simpul 0
    biaya, akhir = min((f[PENUH][j] + C[j + 1][0], j) for j in range(m))
    # rekonstruksi solusi secara mundur
    rute, S, j = [], PENUH, akhir
    while j != -1:
        rute.append(j + 1)
        S, j = S & ~(1 << j), asal[S][j]
    rute.reverse()
    return {"rute": [0, *rute, 0], "biaya": biaya, "status": status}
