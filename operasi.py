"""
OPERASI - proses kerja gudang yang memakai struktur data dan algoritma.
Isi : Registrasi paket (Modul 1) dan uji kinerja empiris (Modul 6).
"""
import random
import time
from datetime import datetime
from struktur_data import CustomHashTable, hash_function, rak_ke_zona, simpan_paket_ke_csv
from algoritma import (bubble_sort_berat, selection_sort_expired, quick_sort_resi,
                       linear_search_nama, binary_search_resi)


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
    """Awalan rak dari kategori (1=Elektronik, 3=Kosmetik/Kesehatan, 2=lainnya) + hasil hash."""
    awalan = {"Elektronik": 1, "Kosmetik": 3, "Kesehatan": 3}.get(kategori, 2)
    return f"R-{awalan}{hash_function(kode) + 1:02d}"


def generate_resi(inventaris):
    """Angka acak 5 digit yang belum dipakai paket lain."""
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
    if not kode or not nama or not kategori:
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
    rak = "RETUR" if kondisi == "Rusak" else tentukan_rak(kode, kategori)
    paket = {"resi_id": resi, "kode_barang": kode, "nama_barang": nama,
             "kategori": kategori, "berat_kg": berat, "expired_date": exp,
             "kondisi": kondisi, "rak_tujuan": rak}
    inventaris.append(paket)
    tabel.insert(kode, paket)
    if simpan_paket_ke_csv(paket):
        print("[INFO] Paket tersimpan ke data_paket_gudang.csv.")
    if kondisi == "Rusak":
        print("[INFO] Paket rusak -> dialihkan ke RETUR.")
    print("\n+------------- LABEL RESI -------------+")
    print(f"  Resi ID : {resi}")
    print(f"  Barang  : {nama} ({kode})")
    print(f"  Berat   : {berat:.2f} kg | Exp: {exp}")
    print(f"  Rak     : {rak} (Zona {rak_ke_zona(rak)})")
    print("+--------------------------------------+")


# ======================================================================
# MODUL 6 - UJI KINERJA EMPIRIS
# ======================================================================

def waktu(fungsi, *arg):
    mulai = time.perf_counter()
    fungsi(*arg)
    return (time.perf_counter() - mulai) * 1000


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
        target = urut[-1]                      # posisi terburuk bagi linear search
        print(f"{n:>6}{waktu(bubble_sort_berat, data):>10.2f}"
              f"{waktu(selection_sort_expired, data):>11.2f}"
              f"{waktu(quick_sort_resi, data):>9.2f}"
              f"{waktu(linear_search_nama, data, target['nama_barang']):>9.3f}"
              f"{waktu(binary_search_resi, urut, target['resi_id']):>9.4f}"
              f"{waktu(tabel.search, target['kode_barang']):>9.4f}")
    print("Catatan: Hash Table (M=13) memakai chaining tetap sehingga rantai memanjang saat N besar.")
