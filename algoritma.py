"""
ALGORITMA - seluruh logika pengurutan, pencarian, dan penelusuran graf.
Isi : Sorting (Modul 3), Searching (Modul 4), BFS & DFS (Modul 5.2-5.3).
Fungsi di sini murni (menerima data, mengembalikan hasil) dan tidak mengimpor file proyek lain.
"""
from collections import deque


# ======================================================================
# MODUL 3 - SORTING
# ======================================================================

def bubble_sort_berat(data):
    """Berat ringan -> berat. Menukar elemen bertetangga."""
    a = data[:]
    n = len(a)
    for i in range(n - 1):
        tukar = False
        for j in range(n - 1 - i):
            if a[j]["berat_kg"] > a[j + 1]["berat_kg"]:
                a[j], a[j + 1] = a[j + 1], a[j]
                tukar = True
        if not tukar:        # sudah terurut -> berhenti (best case O(n))
            break
    return a


def selection_sort_expired(data):
    """Expired terdekat dulu (FIFO). Format YYYY-MM-DD aman dibandingkan sebagai string."""
    a = data[:]
    n = len(a)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if a[j]["expired_date"] < a[min_idx]["expired_date"]:
                min_idx = j
        if min_idx != i:     # paling banyak 1 pertukaran per putaran
            a[i], a[min_idx] = a[min_idx], a[i]
    return a


def quick_sort_resi(data):
    """Quick Sort rekursif (pivot tengah), resi_id kecil -> besar."""
    if len(data) <= 1:       # basis rekursi
        return data
    pivot = data[len(data) // 2]["resi_id"]
    kiri = [x for x in data if x["resi_id"] < pivot]
    tengah = [x for x in data if x["resi_id"] == pivot]
    kanan = [x for x in data if x["resi_id"] > pivot]
    return quick_sort_resi(kiri) + tengah + quick_sort_resi(kanan)


def is_sorted_by_resi(data):
    """True bila resi_id sudah menaik (prasyarat Binary Search)."""
    for i in range(len(data) - 1):
        if data[i]["resi_id"] > data[i + 1]["resi_id"]:
            return False
    return True


# ======================================================================
# MODUL 4 - SEARCHING
# ======================================================================

def linear_search_nama(data, kata):
    """Cari substring pada nama_barang (tanpa peduli huruf besar/kecil)."""
    return [p for p in data if kata.lower() in p["nama_barang"].lower()]


def binary_search_resi(data, resi):
    """Data HARUS terurut menurut resi_id. Mengembalikan (paket, jumlah_langkah)."""
    kiri, kanan, langkah = 0, len(data) - 1, 0
    while kiri <= kanan:
        langkah += 1
        tengah = (kiri + kanan) // 2
        if data[tengah]["resi_id"] == resi:
            return data[tengah], langkah
        if data[tengah]["resi_id"] < resi:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return None, langkah


# ======================================================================
# MODUL 5 - BFS & DFS
# ======================================================================

def bfs_jalur(graf, awal, tujuan):
    """BFS dengan Queue. Mengembalikan (jalur, jumlah_hop) atau (None, -1)."""
    antrian = deque([awal])
    induk = {awal: None}              # sekaligus penanda 'sudah dikunjungi'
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
    while x is not None:              # telusuri mundur lewat induk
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
