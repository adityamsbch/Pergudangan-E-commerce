"""
STRUKTUR DATA - tempat data disimpan dan dimodelkan.
Isi : Custom Hash Table (Modul 2), graf gudang / Adjacency List (Modul 5.1), pemuatan CSV.
File ini tidak mengimpor file proyek lain.
"""
import csv
import os


# ======================================================================
# MODUL 2 - CUSTOM HASH TABLE (Separate Chaining)
# ======================================================================

M = 13  # ukuran array tetap, bilangan prima


def hash_function(key):
    """Jumlah nilai ASCII tiap karakter key, di-modulo M -> indeks 0..M-1."""
    total = 0
    for ch in str(key):
        total += ord(ch)
    return total % M


class CustomHashTable:
    def __init__(self, size=M):
        self.size = size
        self.table = [[] for _ in range(size)]   # tiap slot = list [key, data]
        self.count = 0

    def insert(self, key, data):
        rantai = self.table[hash_function(key)]
        for pair in rantai:
            if pair[0] == key:       # key sudah ada -> perbarui datanya
                pair[1] = data
                return
        rantai.append([key, data])   # key baru -> tambah ke rantai
        self.count += 1

    def search(self, key):
        for pair in self.table[hash_function(key)]:
            if pair[0] == key:
                return pair[1]
        return None

    def delete(self, key):
        rantai = self.table[hash_function(key)]
        for i in range(len(rantai)):
            if rantai[i][0] == key:
                rantai.pop(i)
                self.count -= 1
                return True
        return False

    def display_table(self):
        print(f"{'Slot':<5}{'Isi':<5}Rantai (kode_barang)")
        print("-" * 70)
        tabrakan = 0
        for i in range(self.size):
            isi = len(self.table[i])
            if isi > 1:
                tabrakan += isi - 1
            rantai = " -> ".join(k for k, _ in self.table[i])
            print(f"{i:<5}{isi:<5}{rantai if rantai else '(kosong)'}")
        print("-" * 70)
        terpakai = sum(1 for b in self.table if b)
        print(f"Total item: {self.count} | Slot terpakai: {terpakai}/{self.size} "
              f"| Jumlah tabrakan: {tabrakan} | Load factor: {self.count / self.size:.2f}")


# ======================================================================
# MODUL 5.1 - GRAF GUDANG (Adjacency List)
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
LORONG = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"),
          ("C", "D"), ("D", "F"), ("E", "F"), ("F", "G")]


def bangun_graf(zona, sisi):
    """Adjacency list tak berarah: setiap sisi ditulis ke kedua ujungnya."""
    graf = {z: [] for z in zona}
    for u, v in sisi:
        graf[u].append(v)
        graf[v].append(u)
    return graf


GRAF = bangun_graf(NAMA_ZONA, LORONG)


def rak_ke_zona(rak):
    """RETUR -> B, R-1xx -> C, R-2xx -> D, R-3xx -> E (selain itu None)."""
    if rak == "RETUR":
        return "B"
    return {"1": "C", "2": "D", "3": "E"}.get(rak[2:3])


# ======================================================================
# PEMUATAN DATA CSV & TAMPILAN TABEL
# ======================================================================

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_paket_gudang.csv")


def muat_csv(path=CSV_FILE):
    """Mengembalikan (inventaris, tabel_hash). Kosong bila file tidak ada."""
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


KOLOM_CSV = ["resi_id", "kode_barang", "nama_barang", "kategori",
             "berat_kg", "expired_date", "kondisi", "rak_tujuan"]


def simpan_paket_ke_csv(paket, path=CSV_FILE):
    """Tambahkan satu paket sebagai baris baru di akhir CSV. True bila berhasil."""
    try:
        baru = not os.path.exists(path) or os.path.getsize(path) == 0
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=KOLOM_CSV)
            if baru:
                w.writeheader()          # file belum ada -> tulis header dulu
            baris = dict(paket)
            baris["berat_kg"] = f"{paket['berat_kg']:.2f}"   # samakan format dengan CSV (0.50)
            w.writerow(baris)
        return True
    except OSError as e:
        print(f"[PERINGATAN] Gagal menyimpan ke CSV: {e}")
        return False


def tampil(data, batas=None):
    """Cetak data sebagai tabel; `batas` = jumlah baris maksimum."""
    print(f"{'Resi':<7}{'Kode':<8}{'Nama Barang':<40}{'Berat':>6}  {'Exp Date':<11}Rak")
    print("-" * 82)
    for p in (data if batas is None else data[:batas]):
        print(f"{p['resi_id']:<7}{p['kode_barang']:<8}{p['nama_barang'][:38]:<40}"
              f"{p['berat_kg']:>6.2f}  {p['expired_date']:<11}{p['rak_tujuan']}")
    if batas is not None and len(data) > batas:
        print(f"... ({len(data) - batas} data lainnya tidak ditampilkan)")
