# LogiRoute Engine — SmartLogistics Hub v1.0

Prototipe sistem gudang berbasis **Command-Line Interface (CLI)** untuk UAS
**Algoritma dan Pemrograman (INF102, 3 SKS)** — Program Studi Informatika, Universitas Jambi.

Program mengintegrasikan enam modul pada panduan proyek: registrasi paket, Hash Table buatan sendiri,
sorting, searching, graf gudang (BFS & DFS), dan uji kinerja empiris. Data uji adalah
`data_paket_gudang.csv` (100 paket) yang diberikan dosen.

> Hanya memakai **pustaka standar Python 3** (`csv`, `random`, `time`, `datetime`, `collections`).
> Tidak ada yang perlu di-install.

---

## 1. Cara Menjalankan

```bash
cd logiroute_engine
python main.py          # atau: python3 main.py
```

Syarat: Python 3.8+ dan `data_paket_gudang.csv` berada di folder yang sama dengan `main.py`.
Data dimuat otomatis saat program mulai; menu **8** memuat ulang (reset) data dari CSV.

---

## 2. Struktur File dan Tanggung Jawabnya

Program terdiri dari **4 file Python**. `main.py` adalah otak program: ia memuat data, menampilkan menu,
membaca pilihan pengguna, lalu memanggil tiga file lainnya.

```
logiroute_engine/
├── main.py                 # OTAK PROGRAM - menu CLI (0-8) & pengatur alur
├── struktur_data.py        # Tempat data: Hash Table, graf gudang, pemuatan CSV
├── algoritma.py            # Logika murni: sorting, searching, BFS, DFS
├── operasi.py              # Proses kerja: registrasi paket & benchmark
├── data_paket_gudang.csv   # Data inventaris dari dosen (100 paket)
└── README.md
```

| File | Isi (fungsi / kelas) | Modul & tugas pada panduan |
|---|---|---|
| `main.py` | `main()`, `menu_sorting()`, `menu_pencarian()`, `menu_bfs()`, `menu_dfs()` | Menu CLI; memanggil semua modul |
| `struktur_data.py` | `hash_function()`, `CustomHashTable` (`insert`, `search`, `delete`, `display_table`), `bangun_graf()`, `GRAF`, `rak_ke_zona()`, `muat_csv()`, `simpan_paket_ke_csv()`, `tampil()` | 2.1-2.3 Hash Table (M = 13, Separate Chaining); 5.1 Adjacency List; menu 8 |
| `algoritma.py` | `bubble_sort_berat()`, `selection_sort_expired()`, `quick_sort_resi()`, `is_sorted_by_resi()`, `linear_search_nama()`, `binary_search_resi()`, `bfs_jalur()`, `dfs()` | 3.1-3.3 Sorting; 4.1-4.2 Searching; 5.2 BFS; 5.3 DFS |
| `operasi.py` | `registrasi_paket()`, `tanggal_valid()`, `generate_resi()`, `tentukan_rak()`, `benchmark()`, `waktu()` | 1.2 registrasi + validasi; 6 uji kinerja empiris |

Alur impor satu arah (tanpa siklus):

```
main.py ──► operasi.py ──► algoritma.py
   │             └───────► struktur_data.py
   ├──────────────────────► algoritma.py
   └──────────────────────► struktur_data.py
```

`struktur_data.py` dan `algoritma.py` tidak mengimpor file proyek lain, sehingga mudah diuji sendiri.

---

## 3. Menu Program

```
========================================================
     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
========================================================
1. Registrasi Paket Baru (Modul 1: Validasi & Intake)
2. Tampilkan Status Custom Hash Table (Modul 2)
3. Menu Sorting Inventaris (Modul 3)
4. Menu Pencarian Paket (Modul 4)
5. Navigasi Jalur Terpendek AGV - BFS (Modul 5)
6. Tur Patroli Inspeksi Lorong - DFS (Modul 5)
7. Jalankan Uji Kinerja Empiris Runtime (Modul 6)
8. Muat Data Sampel CSV / Reset Data
0. Keluar dari Sistem
========================================================
```

---

## 4. Data Inventaris (`data_paket_gudang.csv`)

Kolom sesuai skema entitas pada panduan:

| Kolom | Tipe | Keterangan |
|---|---|---|
| `resi_id` | Integer (5 digit, unik) | Kunci Quick Sort & Binary Search |
| `kode_barang` | String (`PKG-01` … `PKG-100`) | Kunci Hash Table |
| `nama_barang` | String | Kunci Linear Search |
| `kategori` | String | Elektronik, Pangan, Fashion, Kosmetik, Kesehatan, Peralatan |
| `berat_kg` | Float | Kunci Bubble Sort (0,04 – 5,05 kg) |
| `expired_date` | String `YYYY-MM-DD` | Kunci Selection Sort |
| `kondisi` | `Baik` / `Rusak` | Status fisik saat inspeksi |
| `rak_tujuan` | String | `R-1xx`, `R-2xx`, `R-3xx`, atau `RETUR` |

**Ringkasan isi data**

- **100 paket**, 100 `resi_id` unik, 100 `kode_barang` unik, 41 nilai rak berbeda.
- Kategori: Elektronik 30 · Pangan 25 · Fashion 19 · Kosmetik 12 · Kesehatan 12 · Peralatan 2.
- Kondisi: **92 Baik**, **8 Rusak** (PKG-04, 08, 16, 35, 44, 51, 63, 70). Semua paket rusak berada di rak `RETUR`, dan semua paket di `RETUR` berstatus rusak.
- Sebaran zona hasil pemetaan rak → zona: **Zona D = 41**, **Zona C = 29**, **Zona E = 22**, **Zona B (RETUR) = 8**.
  Zona C berisi Elektronik dan Peralatan, Zona D berisi Pangan dan Fashion, Zona E berisi Kosmetik dan Kesehatan.
- Sasaran Selection Sort (Pangan + Kesehatan, kondisi Baik): **32 paket**; paling cepat kedaluwarsa
  *Nugget Ayam Crispy Frozen Pack 500g* (2025-04-05).

**Pemetaan rak → zona** (`rak_ke_zona` di `struktur_data.py`)

| Rak | Zona | Keterangan |
|---|---|---|
| `R-1xx` | C | Aisle 1 — Elektronik |
| `R-2xx` | D | Aisle 2 — Fashion & Pangan |
| `R-3xx` | E | Cold Storage / Obat / Kosmetik |
| `RETUR` | B | Zona Sortir Cepat |

**Catatan terhadap contoh tabel pada panduan.** Tabel contoh di panduan (misalnya resi `10521` untuk PKG-01,
dan PKG-04 di rak `R-102`) hanya ilustrasi. Program memakai nilai pada CSV: PKG-01 berresi `25613`,
dan PKG-04 (monitor, kondisi Rusak) berada di `RETUR`.

---

## 5. Penjelasan Singkat per Modul

### Modul 1 — Registrasi Paket (`operasi.py`)
Urutan: periksa kondisi → input atribut → validasi → buat resi → tentukan rak → simpan → cetak label.
Input ditolak (dengan pesan `[DITOLAK]`) bila kondisi bukan Baik/Rusak, ada isian kosong, kode barang sudah ada,
berat bukan angka atau ≤ 0, atau tanggal bukan format `YYYY-MM-DD` yang valid (mis. `2026-13-45`).
Paket **Rusak** tetap dicatat tetapi rak tujuannya dipaksa `RETUR` (Zona B).
Paket yang lolos validasi disimpan ke list, Hash Table, **dan ditambahkan ke baris baru di CSV**.
Rak paket normal = awalan kategori (Elektronik → `R-1`, Kosmetik/Kesehatan → `R-3`, lainnya → `R-2`)
ditambah hasil `hash_function(kode) + 1`.

### Modul 2 — Custom Hash Table (`struktur_data.py`)
- `hash_function(key)`: jumlah nilai ASCII karakter, lalu `% M` dengan **M = 13**.
  Contoh: `PKG-01` = 368, 368 mod 13 = slot 4.
- **Separate Chaining**: tiap slot adalah list `[key, data]`; kunci yang bertabrakan ditambahkan ke rantai yang sama.
- Pada data CSV: 100 item pada 13 slot → **87 tabrakan**, load factor **7,69**,
  rantai terpendek 6 item (slot 3) dan terpanjang 10 item (slot 0 dan 12).
  Kondisi ini disengaja agar tabrakan terlihat jelas di menu 2.

### Modul 3 — Sorting (`algoritma.py`)
| Algoritma | Kunci | Catatan |
|---|---|---|
| Bubble Sort | `berat_kg` naik | berhenti dini bila tidak ada pertukaran |
| Selection Sort | `expired_date` terdekat dulu | FIFO; hanya Pangan & Kesehatan berkondisi Baik |
| Quick Sort rekursif | `resi_id` naik | pivot tengah; list `kiri`/`tengah`/`kanan` |

Semua fungsi bekerja pada salinan sehingga data asli tidak berubah.

### Modul 4 — Searching (`algoritma.py`)
- **Linear Search**: pencarian substring pada nama barang, tidak peka huruf besar/kecil. Contoh: `kopi` → *Kopi Arabika Kerinci Single Origin 250g*.
- **Binary Search**: memakai `is_sorted_by_resi()` lebih dulu; jika data belum terurut, otomatis dijalankan `quick_sort_resi()`. Jumlah langkah ditampilkan.

### Modul 5 — Graf Gudang (`struktur_data.py` dan `algoritma.py`)
Zona A–G, 9 lorong tak berarah: `A-B, A-C, B-C, B-D, B-E, C-D, D-F, E-F, F-G`.

```
GRAF = {"A": ["B","C"], "B": ["A","C","D","E"], "C": ["A","B","D"],
        "D": ["B","C","F"], "E": ["B","F"], "F": ["D","E","G"], "G": ["F"]}
```

- **BFS** (Queue) dari A; menerima zona atau kode rak. Hasil dari A: B(1 hop), C(1), D(2: A→B→D), E(2: A→B→E), F(3: A→B→D→F), G(4: A→B→D→F→G).
- **DFS** (rekursif) dari A → urutan `A → B → C → D → F → E → G`; semua zona terhubung sehingga **tidak ada zona terisolasi**.

### Modul 6 — Benchmark (`operasi.py`)
Menjalankan semua algoritma pada data acak N = 500, 1000, 2000, 4000 (seed 42) dan mencetak waktu dalam ms.
Contoh hasil satu eksekusi (angka berbeda antar komputer):

```
     N    Bubble  Selection    Quick   Linear   Binary  HashTbl
   500     11.15       8.60     0.77    0.057   0.0057   0.0064
  1000     46.99      21.64     1.34    0.069   0.0052   0.0111
  2000    147.23      87.50     3.23    0.155   0.0044   0.0114
  4000    685.79     388.76     7.26    0.353   0.0059   0.0689
```

---

## 6. Kompleksitas Ringkas

| Algoritma | Best | Average | Worst | Ruang |
|---|---|---|---|---|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) |
| Selection Sort | O(n²) | O(n²) | O(n²) | O(1) |
| Quick Sort (implementasi ini) | O(n log n) | O(n log n) | O(n²) | O(n) |
| Linear Search | O(1) | O(n) | O(n) | O(1) |
| Binary Search | O(1) | O(log n) | O(log n) | O(1) |
| Hash Table (chaining) | O(1) | O(1 + n/M) | O(n) | O(n + M) |
| BFS / DFS | — | O(V + E) | O(V + E) | O(V) |

---

## 7. Contoh Penggunaan Cepat

1. Menu **2** → lihat distribusi slot dan 87 tabrakan.
2. Menu **3 → 2** → daftar Pangan/Kesehatan dari yang paling cepat kedaluwarsa.
3. Menu **4 → 2**, masukkan `94829` → Binary Search resi (data otomatis diurutkan dulu).
4. Menu **5**, masukkan `R-301` → rute `A -> B -> E`, 2 lompatan.
5. Menu **6** → patroli DFS dan pemeriksaan zona terisolasi.
6. Menu **1** → registrasi paket baru; coba berat `-2` atau tanggal `2026-13-45` untuk melihat validasi.

## 8. Catatan dan Batasan

- **Setiap paket baru otomatis ditambahkan sebagai baris baru di akhir `data_paket_gudang.csv`** (fungsi `simpan_paket_ke_csv()`), sehingga data tetap ada setelah program ditutup dan ikut termuat saat menu 8 atau saat program dijalankan lagi. Paket yang ditolak validasi tidak disimpan. Salin CSV asli dosen sebelum mencoba registrasi bila Anda ingin menjaga data aslinya.
- Banyak paket Pangan/Kesehatan pada CSV memiliki tanggal kedaluwarsa yang sudah lewat
  (28 dari 32 sasaran Selection Sort per 7 Desember 2026). Program tetap mengurutkannya
  karena panduan hanya meminta urutan terdekat, bukan menyaring yang sudah kedaluwarsa.
- Quick Sort memakai list baru pada setiap rekursi (sederhana, tetapi memakai memori O(n));
  versi in-place akan memakai O(log n).
- Ukuran Hash Table tetap (M = 13) dan tidak di-resize, sehingga rantai memanjang bila data bertambah.
