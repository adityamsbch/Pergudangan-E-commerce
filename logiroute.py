"""
LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
Mata Kuliah : Algoritma dan Pemrograman (INF102)
Program     : Prototipe CLI sistem gudang (6 modul)

Cara menjalankan:
    python logiroute.py
Pastikan file 'data_paket_gudang.csv' berada di folder yang sama.

Modul:
    1. Registrasi paket (validasi & intake)
    2. Custom Hash Table (Separate Chaining)
    3. Sorting  : Bubble, Selection, Quick (rekursif)
    4. Searching: Linear & Binary
    5. Graf     : BFS (rute terpendek) & DFS (patroli)
    6. Benchmark runtime empiris
Hanya memakai pustaka standar Python (csv, random, time, datetime, collections).
"""

import csv
import os
import random
import time
from collections import deque
from datetime import datetime

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_paket_gudang.csv")
M = 13  # ukuran tabel hash (bilangan prima)


# ======================================================================
# MODUL 2 - CUSTOM HASH TABLE (Separate Chaining)
# ======================================================================
def hash_function(key):
    """Jumlah nilai ASCII setiap karakter key, lalu di-modulo M."""
    total = 0
    for ch in str(key):
        total += ord(ch)
    return total % M


class CustomHashTable:
    def __init__(self, size=M):
        self.size = size
        self.table = [[] for _ in range(size)]  # tiap slot = list [key, data]
        self.count = 0

    def insert(self, key, data):
        idx = hash_function(key)
        for pair in self.table[idx]:          # key sudah ada -> perbarui
            if pair[0] == key:
                pair[1] = data
                return
        self.table[idx].append([key, data])   # key baru -> tambah ke rantai
        self.count += 1

    def search(self, key):
        idx = hash_function(key)
        for pair in self.table[idx]:
            if pair[0] == key:
                return pair[1]
        return None

    def delete(self, key):
        idx = hash_function(key)
        for i in range(len(self.table[idx])):
            if self.table[idx][i][0] == key:
                self.table[idx].pop(i)
                self.count -= 1
                return True
        return False

    def display_table(self):
        print(f"{'Slot':<5}{'Isi':<5}Rantai (kode_barang)")
        print("-" * 70)
        collision = 0
        for i in range(self.size):
            isi = len(self.table[i])
            if isi > 1:
                collision += isi - 1
            rantai = " -> ".join(k for k, d in self.table[i])
            print(f"{i:<5}{isi:<5}{rantai if rantai else '(kosong)'}")
        print("-" * 70)
        terpakai = sum(1 for b in self.table if b)
        print(f"Total item: {self.count} | Slot terpakai: {terpakai}/{self.size} "
              f"| Jumlah tabrakan: {collision} | Load factor: {self.count / self.size:.2f}")


# ======================================================================
# MODUL 3 - SORTING
# ======================================================================
def bubble_sort_berat(data):
    """Urut berat_kg naik. Menukar elemen bertetangga."""
    a = data[:]
    n = len(a)
    for i in range(n - 1):
        tukar = False
        for j in range(n - 1 - i):
            if a[j]["berat_kg"] > a[j + 1]["berat_kg"]:
                a[j], a[j + 1] = a[j + 1], a[j]
                tukar = True
        if not tukar:      # sudah terurut -> berhenti lebih awal (best case O(n))
            break
    return a


def selection_sort_expired(data):
    """Urut expired_date terdekat dulu (FIFO). Format YYYY-MM-DD bisa dibandingkan sebagai string."""
    a = data[:]
    n = len(a)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if a[j]["expired_date"] < a[min_idx]["expired_date"]:
                min_idx = j
        if min_idx != i:                       # maksimal 1 pertukaran per putaran
            a[i], a[min_idx] = a[min_idx], a[i]
    return a


def quick_sort_resi(data):
    """Quick Sort rekursif, pivot = elemen tengah, urut resi_id naik."""
    if len(data) <= 1:                         # basis rekursi
        return data
    pivot = data[len(data) // 2]["resi_id"]
    kiri = [x for x in data if x["resi_id"] < pivot]
    tengah = [x for x in data if x["resi_id"] == pivot]
    kanan = [x for x in data if x["resi_id"] > pivot]
    return quick_sort_resi(kiri) + tengah + quick_sort_resi(kanan)


def is_sorted_by_resi(data):
    for i in range(len(data) - 1):
        if data[i]["resi_id"] > data[i + 1]["resi_id"]:
            return False
    return True


# ======================================================================
# MODUL 4 - SEARCHING
# ======================================================================
def linear_search_nama(data, kata):
    """Cari substring (tidak peka huruf besar/kecil) pada nama_barang. Data boleh acak."""
    hasil = []
    for p in data:
        if kata.lower() in p["nama_barang"].lower():
            hasil.append(p)
    return hasil


def binary_search_resi(data, resi):
    """Cari resi_id pada data TERURUT. Mengembalikan (paket, jumlah_langkah)."""
    kiri, kanan, langkah = 0, len(data) - 1, 0
    while kiri <= kanan:
        langkah += 1
        tengah = (kiri + kanan) // 2
        if data[tengah]["resi_id"] == resi:
            return data[tengah], langkah
        elif data[tengah]["resi_id"] < resi:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return None, langkah


# ======================================================================
# MODUL 5 - GRAF GUDANG (Adjacency List), BFS & DFS
# ======================================================================
NAMA_ZONA = {
    "A": "Dock Penerimaan (Inbound Gate)",
    "B": "Zona Sortir Cepat",
    "C": "Rak Aisle 1 (Elektronik)",
    "D": "Rak Aisle 2 (Fashion & Pangan)",
    "E": "Zona Cold Storage",
    "F": "Area Pengepakan (Packing Station)",
    "G": "Dock Pengiriman (Outbound Gate)",
}
SISI = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"),
        ("C", "D"), ("D", "F"), ("E", "F"), ("F", "G")]


def bangun_graf(zona, sisi):
    graf = {z: [] for z in zona}
    for u, v in sisi:          # undirected -> dua arah
        graf[u].append(v)
        graf[v].append(u)
    return graf


GRAF = bangun_graf(NAMA_ZONA, SISI)


def rak_ke_zona(rak):
    """Pemetaan rak -> zona: R-1xx=C, R-2xx=D, R-3xx=E, RETUR=B."""
    if rak == "RETUR":
        return "B"
    return {"1": "C", "2": "D", "3": "E"}.get(rak[2], None)


def bfs_jalur(graf, awal, tujuan):
    """BFS memakai Queue. Mengembalikan (jalur, hop) atau (None, -1)."""
    antrian = deque([awal])
    induk = {awal: None}               # sekaligus penanda 'sudah dikunjungi'
    while antrian:
        u = antrian.popleft()
        if u == tujuan:
            break
        for v in graf[u]:
            if v not in induk:
                induk[v] = u
                antrian.append(v)
    if tujuan not in induk:
        return None, -1
    jalur, x = [], tujuan
    while x is not None:               # rekonstruksi dari tujuan ke awal
        jalur.append(x)
        x = induk[x]
    jalur.reverse()
    return jalur, len(jalur) - 1


def dfs(graf, u, dikunjungi=None):
    """DFS rekursif. Mengembalikan urutan kunjungan."""
    if dikunjungi is None:
        dikunjungi = []
    dikunjungi.append(u)
    for v in graf[u]:
        if v not in dikunjungi:
            dfs(graf, v, dikunjungi)
    return dikunjungi


# ======================================================================
# MODUL 1 - REGISTRASI PAKET
# ======================================================================
def tanggal_valid(teks):
    try:
        datetime.strptime(teks, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def tentukan_rak(kode, kategori):
    """Hashing kode_barang -> nomor rak. Awalan rak ditentukan kategori."""
    awalan = {"Elektronik": 1, "Kosmetik": 3, "Kesehatan": 3}.get(kategori, 2)
    return f"R-{awalan}{hash_function(kode) + 1:02d}"


def generate_resi(inventaris):
    ada = {p["resi_id"] for p in inventaris}
    while True:
        resi = random.randint(10000, 99999)
        if resi not in ada:
            return resi


def registrasi_paket(inventaris, tabel):
    print("\n--- REGISTRASI PAKET BARU ---")
    kondisi = input("Kondisi fisik (Baik/Rusak)           : ").strip().capitalize()
    if kondisi not in ("Baik", "Rusak"):
        print("[DITOLAK] Kondisi harus 'Baik' atau 'Rusak'.")
        return
    kode = input("Kode barang (mis. PKG-101)           : ").strip().upper()
    nama = input("Nama barang                          : ").strip()
    kategori = input("Kategori (Elektronik/Pangan/...)   : ").strip().capitalize()
    if kode == "" or nama == "" or kategori == "":
        print("[DITOLAK] Kode, nama, dan kategori tidak boleh kosong.")
        return
    if tabel.search(kode) is not None:
        print("[DITOLAK] Kode barang sudah terdaftar.")
        return
    try:
        berat = float(input("Berat (kg)                           : "))
    except ValueError:
        print("[DITOLAK] Berat harus berupa angka.")
        return
    if berat <= 0:
        print("[DITOLAK] Berat harus lebih dari 0.")
        return
    exp = input("Tanggal kedaluwarsa (YYYY-MM-DD)     : ").strip()
    if not tanggal_valid(exp):
        print("[DITOLAK] Format tanggal tidak valid (gunakan YYYY-MM-DD).")
        return

    resi = generate_resi(inventaris)
    # Paket rusak tetap dicatat, tetapi diarahkan ke area RETUR (Zona B)
    rak = "RETUR" if kondisi == "Rusak" else tentukan_rak(kode, kategori)
    paket = {"resi_id": resi, "kode_barang": kode, "nama_barang": nama,
             "kategori": kategori, "berat_kg": berat, "expired_date": exp,
             "kondisi": kondisi, "rak_tujuan": rak}
    inventaris.append(paket)
    tabel.insert(kode, paket)
    if kondisi == "Rusak":
        print("[INFO] Paket rusak -> dialihkan ke RETUR.")
    print("\n+------------- LABEL RESI -------------+")
    print(f"  Resi ID : {resi}")
    print(f"  Barang  : {nama} ({kode})")
    print(f"  Berat   : {berat:.2f} kg | Exp: {exp}")
    print(f"  Rak     : {rak} (Zona {rak_ke_zona(rak)})")
    print("+--------------------------------------+")


# ======================================================================
# DATA & TAMPILAN
# ======================================================================
def muat_csv(path=CSV_FILE):
    inventaris, tabel = [], CustomHashTable()
    if not os.path.exists(path):
        print(f"[ERROR] File '{path}' tidak ditemukan.")
        return inventaris, tabel
    with open(path, newline="", encoding="utf-8") as f:
        for baris in csv.DictReader(f):
            baris["resi_id"] = int(baris["resi_id"])
            baris["berat_kg"] = float(baris["berat_kg"])
            inventaris.append(baris)
            tabel.insert(baris["kode_barang"], baris)
    return inventaris, tabel


def tampil(data, batas=None):
    print(f"{'Resi':<7}{'Kode':<8}{'Nama Barang':<40}{'Berat':>6}  {'Exp Date':<11}{'Rak'}")
    print("-" * 82)
    for p in (data if batas is None else data[:batas]):
        print(f"{p['resi_id']:<7}{p['kode_barang']:<8}{p['nama_barang'][:38]:<40}"
              f"{p['berat_kg']:>6.2f}  {p['expired_date']:<11}{p['rak_tujuan']}")
    if batas is not None and len(data) > batas:
        print(f"... ({len(data) - batas} data lainnya tidak ditampilkan)")


# ======================================================================
# MENU
# ======================================================================
def menu_sorting(inventaris):
    print("\n--- MENU SORTING ---")
    print("1. Bubble Sort    (berat, ringan -> berat)")
    print("2. Selection Sort (expired terdekat, Pangan/Kesehatan/Kosmetik)")
    print("3. Quick Sort     (resi_id kecil -> besar)")
    pilih = input("Pilih [1-3]: ").strip()
    if pilih == "1":
        hasil = bubble_sort_berat(inventaris)
    elif pilih == "2":
        # FIFO makanan/obat; paket rusak sudah ke RETUR sehingga tidak diikutkan
        sasaran = [p for p in inventaris
                   if p["kategori"] in ("Pangan", "Kesehatan") and p["kondisi"] == "Baik"]
        hasil = selection_sort_expired(sasaran)
    elif pilih == "3":
        hasil = quick_sort_resi(inventaris)
    else:
        print("Pilihan tidak valid.")
        return
    tampil(hasil, 15)


def menu_pencarian(inventaris):
    print("\n--- MENU PENCARIAN ---")
    print("1. Linear Search (nama barang, parsial)")
    print("2. Binary Search (resi_id)")
    pilih = input("Pilih [1-2]: ").strip()
    if pilih == "1":
        kata = input("Kata kunci nama barang: ").strip()
        hasil = linear_search_nama(inventaris, kata)
        if hasil:
            print(f"Ditemukan {len(hasil)} paket:")
            tampil(hasil)
        else:
            print("Tidak ada paket yang cocok.")
    elif pilih == "2":
        try:
            resi = int(input("Masukkan resi_id: "))
        except ValueError:
            print("Resi harus angka.")
            return
        # Prasyarat: data harus terurut. Jika belum, urutkan dengan Quick Sort.
        if not is_sorted_by_resi(inventaris):
            print("[INFO] Data belum terurut -> dijalankan Quick Sort dahulu.")
            inventaris[:] = quick_sort_resi(inventaris)
        else:
            print("[INFO] Data sudah terurut berdasarkan resi_id.")
        paket, langkah = binary_search_resi(inventaris, resi)
        if paket:
            print(f"Ditemukan dalam {langkah} langkah:")
            tampil([paket])
        else:
            print(f"Resi {resi} tidak ditemukan ({langkah} langkah).")
    else:
        print("Pilihan tidak valid.")


def menu_bfs(inventaris):
    print("\n--- RUTE TERPENDEK AGV (BFS) ---")
    for k, v in NAMA_ZONA.items():
        print(f"  {k} = {v}")
    tujuan = input("Masukkan zona tujuan (A-G) atau kode rak (mis. R-301): ").strip().upper()
    if tujuan.startswith("R"):
        tujuan = rak_ke_zona(tujuan)
    if tujuan not in GRAF:
        print("Tujuan tidak dikenal.")
        return
    jalur, hop = bfs_jalur(GRAF, "A", tujuan)
    if jalur is None:
        print("Zona tidak dapat dijangkau dari Dock Penerimaan.")
    else:
        print("Rute terpendek :", " -> ".join(jalur))
        print("Jumlah lompatan:", hop)


def menu_dfs():
    print("\n--- TUR PATROLI INSPEKSI (DFS) ---")
    urutan = dfs(GRAF, "A")
    print("Urutan kunjungan:", " -> ".join(urutan))
    terisolasi = [z for z in GRAF if z not in urutan]
    if terisolasi:
        print("Zona TERISOLASI :", ", ".join(terisolasi))
    else:
        print("Semua zona terhubung, tidak ada zona terisolasi.")


def waktu(fungsi, *arg):
    mulai = time.perf_counter()
    fungsi(*arg)
    return (time.perf_counter() - mulai) * 1000  # milidetik


def benchmark():
    print("\n--- UJI KINERJA EMPIRIS (ms) ---")
    random.seed(42)
    print(f"{'N':>6}{'Bubble':>10}{'Selection':>11}{'Quick':>9}{'Linear':>9}{'Binary':>9}{'HashTbl':>9}")
    for n in (500, 1000, 2000, 4000):
        data = [{"resi_id": i, "kode_barang": f"PKG-{i}", "nama_barang": f"Barang {i}",
                 "berat_kg": random.random() * 10,
                 "expired_date": f"20{random.randint(25, 30)}-{random.randint(1, 12):02d}-15",
                 "rak_tujuan": "R-101"} for i in random.sample(range(10000, 99999), n)]
        tabel = CustomHashTable()
        for p in data:
            tabel.insert(p["kode_barang"], p)
        urut = quick_sort_resi(data)
        target = urut[-1]  # kasus terburuk bagi linear search (di ujung)
        t_bub = waktu(bubble_sort_berat, data)
        t_sel = waktu(selection_sort_expired, data)
        t_qs = waktu(quick_sort_resi, data)
        t_lin = waktu(linear_search_nama, data, target["nama_barang"])
        t_bin = waktu(binary_search_resi, urut, target["resi_id"])
        t_hash = waktu(tabel.search, target["kode_barang"])
        print(f"{n:>6}{t_bub:>10.2f}{t_sel:>11.2f}{t_qs:>9.2f}{t_lin:>9.3f}{t_bin:>9.4f}{t_hash:>9.4f}")
    print("Catatan: Hash Table (M=13) memakai chaining tetap sehingga rantai memanjang saat N besar.")


def main():
    inventaris, tabel = muat_csv()
    while True:
        print("\n" + "=" * 56)
        print("     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0")
        print("=" * 56)
        print("1. Registrasi Paket Baru (Modul 1)")
        print("2. Tampilkan Status Custom Hash Table (Modul 2)")
        print("3. Menu Sorting Inventaris (Modul 3)")
        print("4. Menu Pencarian Paket (Modul 4)")
        print("5. Navigasi Jalur Terpendek AGV - BFS (Modul 5)")
        print("6. Tur Patroli Inspeksi Lorong - DFS (Modul 5)")
        print("7. Jalankan Uji Kinerja Empiris Runtime (Modul 6)")
        print("8. Muat Data Sampel CSV / Reset Data")
        print("0. Keluar dari Sistem")
        print("=" * 56)
        try:
            pilih = input("Pilih Menu [0-8]: ").strip()
        except EOFError:
            break
        if pilih == "1":
            registrasi_paket(inventaris, tabel)
        elif pilih == "2":
            tabel.display_table()
        elif pilih == "3":
            menu_sorting(inventaris)
        elif pilih == "4":
            menu_pencarian(inventaris)
        elif pilih == "5":
            menu_bfs(inventaris)
        elif pilih == "6":
            menu_dfs()
        elif pilih == "7":
            benchmark()
        elif pilih == "8":
            inventaris, tabel = muat_csv()
            print(f"Data dimuat: {len(inventaris)} paket.")
        elif pilih == "0":
            print("Terima kasih. Sistem ditutup.")
            break
        else:
            print("Pilihan tidak valid, coba lagi.")


if __name__ == "__main__":
    main()
