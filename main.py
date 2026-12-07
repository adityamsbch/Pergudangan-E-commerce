"""
LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0
OTAK PROGRAM: menu CLI yang mengatur alur dan memanggil 3 file lain
(struktur_data.py, algoritma.py, operasi.py).
Jalankan:  python main.py
"""
from struktur_data import GRAF, NAMA_ZONA, rak_ke_zona, muat_csv, tampil
from algoritma import (bubble_sort_berat, selection_sort_expired, quick_sort_resi,
                       is_sorted_by_resi, linear_search_nama, binary_search_resi,
                       bfs_jalur, dfs)
from operasi import registrasi_paket, benchmark


def menu_sorting(inventaris):
    print("\n--- MENU SORTING ---")
    print("1. Bubble Sort    (berat, ringan -> berat)")
    print("2. Selection Sort (expired terdekat, Pangan/Kesehatan)")
    print("3. Quick Sort     (resi_id kecil -> besar)")
    pilih = input("Pilih [1-3]: ").strip()
    if pilih == "1":
        hasil = bubble_sort_berat(inventaris)
    elif pilih == "2":
        # FIFO makanan/obat; paket rusak sudah di RETUR sehingga tidak diikutkan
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
        if is_sorted_by_resi(inventaris):      # prasyarat Binary Search
            print("[INFO] Data sudah terurut berdasarkan resi_id.")
        else:
            print("[INFO] Data belum terurut -> dijalankan Quick Sort dahulu.")
            inventaris[:] = quick_sort_resi(inventaris)
        paket, langkah = binary_search_resi(inventaris, resi)
        if paket:
            print(f"Ditemukan dalam {langkah} langkah:")
            tampil([paket])
        else:
            print(f"Resi {resi} tidak ditemukan ({langkah} langkah).")
    else:
        print("Pilihan tidak valid.")


def menu_bfs():
    print("\n--- RUTE TERPENDEK AGV (BFS) ---")
    for k, v in NAMA_ZONA.items():
        print(f"  {k} = {v}")
    tujuan = input("Zona tujuan (A-G) atau kode rak (mis. R-301): ").strip().upper()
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


def main():
    inventaris, tabel = muat_csv()
    while True:
        print("\n" + "=" * 56)
        print("     LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0")
        print("=" * 56)
        print("1. Registrasi Paket Baru (Modul 1: Validasi & Intake)")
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
            menu_bfs()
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
