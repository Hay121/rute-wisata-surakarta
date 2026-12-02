# Rute Wisata Kota Surakarta: Algoritma Eksak dan Heuristik untuk TSP Asimetris

Repositori ini berisi seluruh berkas tugas proyek Desain dan Analisis Algoritma (Kelompok 12):
makalah, slide presentasi, kode program, data, hasil eksperimen, dan demo web untuk makalah:

> Ahmad Fahmi Haykal, Daffabian Farel Rizky Putra, Panji Afan Ridhani.
> **Perbandingan Algoritma Eksak dan Heuristik untuk Rute Wisata Kota Surakarta.**
> Program Studi Informatika, Fakultas Teknologi Informasi dan Sains Data, Universitas Sebelas Maret.
> Disiapkan untuk JIP (Jurnal Informatika Polinema), SINTA 4.

Persoalannya adalah menentukan urutan kunjungan wisata yang berangkat dari Stasiun Solo Balapan,
mengunjungi setiap objek wisata tepat satu kali, lalu kembali ke stasiun dengan total jarak (atau waktu) paling kecil.
Data jaraknya adalah jarak jalan dari OpenStreetMap, sehingga jarak A → B bisa berbeda dengan B → A.
Karena itu persoalannya dimodelkan sebagai *travelling salesperson problem* asimetris (ATSP).

## Berkas tugas

| Item | Lokasi | Keterangan |
|---|---|---|
| Makalah | [`makalah/Makalah_DAA_Kelompok12_RuteWisataSurakarta.pdf`](makalah/Makalah_DAA_Kelompok12_RuteWisataSurakarta.pdf) | Naskah lengkap 8 halaman, format template JIP |
| Slide presentasi | [`slide/Slide_DAA_Kelompok12_RuteWisataSurakarta.pdf`](slide/Slide_DAA_Kelompok12_RuteWisataSurakarta.pdf) | 14 slide |
| Kode program | [`tsp_algoritma_v2.py`](tsp_algoritma_v2.py) dan skrip lain di folder utama | Tujuh algoritma, validasi, dan eksperimen (lihat [Struktur repositori](#struktur-repositori)) |
| Data dan hasil | `data_surakarta.json`, `tsplib/`, `hasil_v1/`, `hasil_v2/`, `ringkasan_*.csv` | Semua angka di makalah berasal dari berkas ini |
| Demo web | [`demo/`](demo/) | Halaman interaktif untuk presentasi, bisa dibuka di https://Hay121.github.io/rute-wisata-surakarta/demo/ |
| Jurnal tujuan | JIP (Jurnal Informatika Polinema), SINTA 4 | https://jurnal.polinema.ac.id/index.php/jip |

Cara membaca yang disarankan: makalah dulu, lalu slide, lalu jalankan `python uji_validasi.py`
untuk memastikan implementasi algoritma benar (lihat [Cara menjalankan](#cara-menjalankan)).

---

## Daftar isi

0. [Berkas tugas](#berkas-tugas)
1. [Algoritma yang dibandingkan](#algoritma-yang-dibandingkan)
2. [Hasil utama](#hasil-utama)
3. [Struktur repositori](#struktur-repositori)
4. [Persiapan](#persiapan)
5. [Cara menjalankan](#cara-menjalankan)
6. [Demo web](#demo-web)
7. [Data](#data)
8. [Catatan replikasi](#catatan-replikasi)
9. [Lisensi dan sumber data](#lisensi-dan-sumber-data)

---

## Algoritma yang dibandingkan

Semua algoritma ada di `tsp_algoritma_v2.py` dan hanya memakai pustaka standar Python.
Simpul 0 (stasiun) selalu menjadi titik awal sekaligus titik akhir.

| Jenis | Algoritma | Fungsi | Kompleksitas waktu |
|---|---|---|---|
| Eksak | Brute force (*exhaustive search*) | `brute_force` | O(n!) |
| Eksak | Branch and bound, *reduced cost matrix*, *least cost search* | `branch_and_bound` | eksponensial, bergantung pada batas bawah |
| Eksak | Program dinamis Held-Karp (bitmask) | `program_dinamis` | O(n² · 2ⁿ), memori O(n · 2ⁿ) |
| Heuristik | Nearest neighbor (NN, *greedy*) | `greedy_nearest_neighbor` | O(n²) |
| Heuristik | Cheapest insertion (CI) | `cheapest_insertion` | O(n³) |
| Heuristik | NN + pencarian lokal 2-opt dan Or-opt asimetris (NN+LS) | `nn_pencarian_lokal` | per iterasi O(n²) |
| Heuristik | CI + pencarian lokal 2-opt dan Or-opt asimetris (CI+LS) | `ci_pencarian_lokal` | per iterasi O(n²) |

Catatan implementasi:

- **Brute force** memeriksa (n − 1)! rute dan panjang tiap rute dihitung dalam O(n), sehingga waktunya O(n · (n − 1)!) = O(n!).
  Jumlah rute tidak dibagi dua menjadi (n − 1)!/2, karena pada graf asimetris rute dan kebalikannya bisa berbeda panjang.
- **Branch and bound** mengikuti skema Horowitz dkk. dengan fungsi pembatas dari Little dkk. (1963):
  ĉ(S) = ĉ(R) + A(i, j) + r. Simpul daun pertama yang diambil dari antrian prioritas adalah solusi optimal.
  Parameter opsional `batas_atas_awal` dan `rute_awal` dipakai untuk menguji efek batas atas dari heuristik.
  Untuk instans besar, eksperimen memberi batas sumber daya: berhenti jika lebih dari 60 detik atau antrian lebih dari 150.000 simpul.
- **2-opt asimetris** membalik satu segmen rute, dan biaya segmen yang dibalik dihitung ulang dengan jumlah prefiks
  arah maju dan arah balik. **Or-opt** memindahkan segmen 1 sampai 3 simpul tanpa membalik arahnya.

---

## Hasil utama

Studi kasus 15 simpul (stasiun + 14 objek wisata), bobot jarak mobil:

| Algoritma | Jarak (km) | Gap terhadap optimum | Waktu (ms, Python) |
|---|---:|---:|---:|
| Branch and bound | 28,27 | 0,00% | 230,2 |
| Program dinamis | 28,27 | 0,00% | 138,7 |
| Nearest neighbor | 33,41 | 18,20% | 0,021 |
| Cheapest insertion | 29,57 | 4,61% | 0,060 |
| NN + 2-opt/Or-opt | 30,57 | 8,14% | 0,216 |
| CI + 2-opt/Or-opt | 29,10 | 2,94% | 0,245 |
| Brute force | tidak dijalankan | | perkiraan 16,5 sampai 20,6 jam |

Rute optimal: 0 → 9 → 12 → 6 → 8 → 13 → 14 → 2 → 5 → 1 → 7 → 4 → 3 → 10 → 11 → 0 (nomor simpul ada di bagian [Data](#data)).

Ringkasan pengujian lain:

| Pengujian | Temuan |
|---|---|
| 101 subset data Surakarta (n = 5 sampai 15) | Gap rata-rata NN 15,21%, CI 6,34%, NN+LS 2,15%, CI+LS 2,29% |
| 50 instans asimetris acak (n = 10 sampai 18) | Program dinamis selalu selesai (median 1,73 detik dan 84,2 MiB pada n = 18); B&B selesai 5 dari 10 instans pada n = 18 |
| 9 instans ATSP TSPLIB (17 sampai 171 simpul) | Gap rata-rata pada 8 instans besar: NN 31,1%, CI 20,0%, NN+LS 10,4%, CI+LS 10,5% |
| Validasi | Contoh Horowitz dkk. (optimum 28) dan br17 dari TSPLIB (optimum 39) cocok |

Kesimpulan: untuk sampai 18 destinasi, program dinamis paling tepat karena selalu optimal dengan waktu dan memori yang stabil.
Untuk jumlah destinasi yang lebih besar, jalankan NN+LS dan CI+LS lalu ambil rute terbaik.

Ringkasan lengkap ada di `ringkasan_v2.csv`, `ringkasan_tsplib.csv`, dan `analisis_v2.json`.

---

## Struktur repositori

```
rute-wisata-surakarta/
│
├── makalah/                   # DOKUMEN TUGAS
│   └── Makalah_DAA_Kelompok12_RuteWisataSurakarta.pdf
├── slide/
│   └── Slide_DAA_Kelompok12_RuteWisataSurakarta.pdf
│
├── tsp_algoritma_v2.py        # KODE PROGRAM: tujuh algoritma (dipakai di makalah)
├── uji_validasi.py            # validasi: contoh Horowitz dkk. dan br17 (TSPLIB)
├── eksperimen.py              # tahap 1: subset data Surakarta + waktu brute force (hasil_v1/)
├── eksperimen_v2.py           # tahap 2: semua algoritma, instans acak, TSPLIB, memori (hasil_v2/)
├── tambah_cils.py             # menambah hasil CI+LS, memori PD per n, memori B&B saat batas tercapai
├── analisis_v2.py             # bobot waktu dan jalan kaki, skenario wisata, batas bawah, efek batas atas
├── grafik_v2.py               # membuat gambar makalah di gambar/
│                              # PENGAMBILAN DATA
├── fetch_matrix.py            # mengambil matriks jarak dan waktu mobil dari OSRM
├── fetch_jalan_kaki.py        # mengambil matriks jalan kaki dari routing.openstreetmap.de
├── ambil_geometri_rute.py     # geometri jalan rute optimal dan NN (untuk peta)
│                              # VERSI AWAL (tahap 1)
├── tsp_algoritma.py           # versi awal algoritma (dipakai eksperimen.py)
├── uji_contoh_horowitz.py     # uji cepat versi awal dengan contoh Horowitz dkk.
│                              # DATA
├── data_surakarta.json        # 15 lokasi + matriks jarak (m) dan waktu (detik) mobil
├── fossgis_foot_raw.json      # matriks jarak dan waktu jalan kaki
├── geometri_rute.json         # garis jalan rute optimal dan NN
├── tsplib/                    # 9 instans ATSP dari TSPLIB
│                              # HASIL EKSPERIMEN
├── hasil_v1/, hasil_v2/       # hasil per instans (JSON)
├── ringkasan_*.csv            # ringkasan hasil per kelompok dan per n
├── analisis_v2.json           # hasil analisis tambahan
├── lingkungan_uji.json        # spesifikasi perangkat dan versi Python saat pengujian
├── gambar/                    # gambar yang dipakai di makalah
│                              # DEMO
├── demo/                      # demo web interaktif (HTML + JavaScript)
├── requirements.txt
└── LICENSE
```

---

## Persiapan

Dibutuhkan Python 3.10 atau lebih baru. Algoritma tidak butuh pustaka tambahan.
Pustaka di `requirements.txt` hanya untuk analisis tambahan dan pembuatan gambar.

```bash
git clone https://github.com/Hay121/rute-wisata-surakarta.git
cd rute-wisata-surakarta
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Cara menjalankan

Semua perintah dijalankan dari folder utama repositori.

**1. Validasi implementasi** (sekitar 20 detik)

```bash
python uji_validasi.py
```

Keluaran yang diharapkan: ĉ akar 25 dan bobot 28 untuk contoh Horowitz dkk., panjang tur 39 untuk br17,
lalu tulisan `VALIDASI SELESAI`.

**2. Contoh pemakaian algoritma**

```python
import json
from tsp_algoritma_v2 import program_dinamis, branch_and_bound, ci_pencarian_lokal

C = json.load(open("data_surakarta.json"))["jarak_m"]   # matriks 15 x 15, satuan meter
print(program_dinamis(C)["biaya"])         # 28268
print(branch_and_bound(C)["rute"])         # [0, 9, 12, 6, 8, 13, 14, 2, 5, 1, 7, 4, 3, 10, 11, 0]
print(ci_pencarian_lokal(C)["biaya"])      # 29099
```

**3. Mengulang eksperimen makalah**

```bash
python eksperimen.py 5-11              # tahap 1, n = 5 sampai 11 (sekitar 1 menit)
python eksperimen.py 12                # n = 12, brute force cukup lama (sekitar 5 menit)
python eksperimen.py ringkas

python eksperimen_v2.py surakarta 5-15 # 101 subset Surakarta, enam algoritma + memori
python eksperimen_v2.py acak 10 12 14 16 18
python eksperimen_v2.py tsplib br17 ftv33 ftv38 ftv44 ftv47 ft53 ftv70 kro124p ftv170
python tambah_cils.py                  # CI+LS dan pengukuran memori tambahan
python eksperimen_v2.py ringkas        # ringkasan_v2.csv dan ringkasan_tsplib.csv

python analisis_v2.py                  # analisis bobot, skenario, batas bawah, batas atas
python grafik_v2.py                    # gambar di folder gambar/
```

Hasil per instans disimpan di `hasil_v1/` dan `hasil_v2/`, jadi eksperimen panjang bisa dicicil.
Untuk n = 16 dan 18 pada instans acak, B&B bisa berjalan sampai 60 detik per instans.

---

## Demo web

Folder `demo/` berisi halaman interaktif untuk presentasi. Ketujuh algoritma sudah ditulis ulang dalam JavaScript
(`demo/algo.js`) dan dijalankan langsung di browser. Fitur:

- memilih destinasi di peta atau lewat skenario (studi kasus, sejarah dan budaya, batik dan belanja, rekreasi keluarga);
- mengganti bobot: jarak mobil, waktu mobil, atau jarak jalan kaki;
- membandingkan hasil ketujuh algoritma, termasuk menjalankan brute force secara langsung sampai 12 simpul;
- menelusuri branch and bound langkah demi langkah (tombol atau panah kiri/kanan);
- melihat asimetri jarak pergi dan pulang dalam bentuk matriks warna dan peta.

Halaman memuat `rute.json` dan `peta_dasar.jpg`, jadi harus dibuka lewat server lokal, tidak cukup dengan klik dua kali:

```bash
cd demo
python -m http.server 8000
# lalu buka http://localhost:8000
```

Kesamaan hasil JavaScript dengan hasil Python bisa dicek dengan Node.js:

```bash
node demo/uji_kesamaan.js       # keluaran akhir: cek 1096 beda 0
```

Waktu yang tampil di demo diukur di browser (JavaScript), jadi lebih cepat daripada angka makalah (Python).
Panjang rutenya tetap sama.

---

## Data

| No | Lokasi | No | Lokasi |
|---:|---|---:|---|
| 0 | Stasiun Solo Balapan (awal dan akhir) | 8 | Museum Radya Pustaka |
| 1 | Keraton Kasunanan Surakarta | 9 | Taman Balekambang |
| 2 | Pura Mangkunegaran | 10 | Solo Safari |
| 3 | Pasar Gede Hardjonagoro | 11 | Masjid Raya Sheikh Zayed |
| 4 | Benteng Vastenburg | 12 | Lokananta |
| 5 | Pasar Klewer | 13 | Museum Batik Danar Hadi |
| 6 | Kampung Batik Laweyan | 14 | Monumen Pers Nasional |
| 7 | Kampung Batik Kauman | | |

- Koordinat diambil dari OpenStreetMap melalui Nominatim. Kampung Batik Laweyan dan Kauman memakai titik pusat kelurahan.
- Matriks mobil: OSRM demo server (`router.project-osrm.org`, profil *driving*), diambil 25 November 2026 pukul 00.40 WIB.
  104 dari 105 pasangan lokasi memiliki jarak pergi dan pulang yang berbeda.
- Matriks jalan kaki: `routing.openstreetmap.de` (profil *foot*), diambil 29 November 2026. Matriks ini hampir simetris.
- Format `data_surakarta.json`: `lokasi` (nama, lat, lon), `jarak_m[i][j]` (meter), `durasi_s[i][j]` (detik),
  `snap_m` (jarak koordinat ke ruas jalan terdekat).

---

## Catatan replikasi

- Seed acak: 2026 (`SEED` di `eksperimen.py` dan `eksperimen_v2.py`).
- Lingkungan uji di makalah: Linux, Intel Xeon 2,10 GHz (1 inti), Python 3.12.3 (lihat `lingkungan_uji.json`).
- Protokol waktu: setiap algoritma dijalankan minimal tiga kali sampai total minimal 50 ms
  (proses lebih dari 1 detik cukup sekali), lalu diambil median. Memori puncak diukur terpisah dengan `tracemalloc`.
- Data OpenStreetMap di server OSRM terus diperbarui. Menjalankan ulang `fetch_matrix.py` bisa memberi angka yang
  sedikit berbeda, jadi untuk mereplikasi makalah pakailah file JSON yang sudah tersimpan.
- Waktu eksekusi bergantung pada perangkat. Panjang rute, gap, dan jumlah simpul B&B tidak berubah.

---

## Lisensi dan sumber data

- Kode program: lisensi MIT (lihat `LICENSE`).
- Data lokasi, jaringan jalan, dan peta dasar di demo: © kontributor OpenStreetMap, lisensi ODbL
  (https://www.openstreetmap.org/copyright).
- Instans ATSP: TSPLIB, Reinelt (1991), Universität Heidelberg.
