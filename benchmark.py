"""
benchmark.py - Pengukuran waktu eksekusi dan memori struktur data buatan sendiri.
Jalankan dari folder proyek:
    python benchmark.py            (ukuran 100, 1000, 10000)
    python benchmark.py --cepat    (hanya 100 dan 1000)

Metode:
  - Data: objek Pasien dengan ID acak (random.Random(42), hasil selalu sama).
  - Insert : waktu memasukkan N data satu per satu.
  - Search : 1000 pencarian ID yang ADA (dipilih acak), waktu total.
  - Delete : menghapus 50 ID acak yang ada, waktu total.
  - Tiap pengukuran diulang 3 kali, diambil nilai tengah (median).
  - BST miring: ID dimasukkan berurutan naik (kasus terburuk BST).
Hasil disimpan di hasil/hasil_benchmark.csv (grafik hasil/*.png bila matplotlib ada).
"""

import os
import random
import sys
import time
import tracemalloc

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(ROOT)

from structures.dynamic_array import DynamicArray
from structures.linked_list import LinkedList
from structures.bst import BST
from structures.hash_table import HashTable
from models.pasien import Pasien

K_CARI = 1000
K_HAPUS = 50
ULANG = 3


def buat_data(n, acak=True):
    rnd = random.Random(42)
    ids = [f"P{i:05d}" for i in range(1, n + 1)]
    if acak:
        rnd.shuffle(ids)
    return [Pasien(i, "Nama", 30, "Alamat simulasi", "0811-0000-0000")
            for i in ids]


# ---- pembangun struktur ----
def bangun_array(data):
    s = DynamicArray()
    for x in data:
        s.tambah(x)
    return s


def bangun_list(data):
    s = LinkedList()
    for x in data:
        s.tambah_akhir(x)
    return s


def bangun_bst(data):
    s = BST("id_pasien")
    for x in data:
        s.sisip(x)
    return s


def bangun_hash(data):
    s = HashTable(5, "id_pasien")
    for x in data:
        s.sisip(x)
    return s


# ---- operasi cari / hapus (satu kunci) ----
def cari_array(s, k):
    return s.cari(k, "id_pasien")


def cari_list(s, k):
    return s.cari(k, "id_pasien")


def cari_bst(s, k):
    return s.cari(k)


def cari_hash(s, k):
    return s.cari(k)


def hapus_array(s, k):
    s.hapus(s.cari(k, "id_pasien"))


def hapus_list(s, k):
    s.hapus(k, "id_pasien")


def hapus_bst(s, k):
    s.hapus(k)


def hapus_hash(s, k):
    s.hapus(k)


STRUKTUR = [
    ("Dynamic Array", bangun_array, cari_array, hapus_array),
    ("Linked List", bangun_list, cari_list, hapus_list),
    ("BST (acak)", bangun_bst, cari_bst, hapus_bst),
    ("Hash Table", bangun_hash, cari_hash, hapus_hash),
]


def median(nilai):
    urut = sorted(nilai)
    return urut[len(urut) // 2]


def ukur(fungsi):
    awal = time.perf_counter()
    fungsi()
    return time.perf_counter() - awal


def ukur_semua(ukuran):
    baris = []   # (struktur, operasi, n, detik)
    for n in ukuran:
        print(f"  mengukur n = {n} ...", flush=True)
        data = buat_data(n)
        rnd = random.Random(7)
        kunci_cari = [rnd.choice(data).id_pasien for _ in range(K_CARI)]
        kunci_hapus = [x.id_pasien for x in rnd.sample(data, min(K_HAPUS, n))]

        for nama, bangun, cari, hapus in STRUKTUR:
            t_ins = []
            for _ in range(ULANG):
                t_ins.append(ukur(lambda: bangun(data)))
            s = bangun(data)

            def lakukan_cari():
                for k in kunci_cari:
                    cari(s, k)
            t_cari = [ukur(lakukan_cari) for _ in range(ULANG)]

            t_hapus = []
            for _ in range(ULANG):
                s2 = bangun(data)

                def lakukan_hapus():
                    for k in kunci_hapus:
                        hapus(s2, k)
                t_hapus.append(ukur(lakukan_hapus))

            baris.append((nama, "Insert", n, median(t_ins)))
            baris.append((nama, "Search", n, median(t_cari)))
            baris.append((nama, "Delete", n, median(t_hapus)))

        # BST miring (ID berurutan naik)
        urut = buat_data(n, acak=False)
        t_ins = []
        for _ in range(ULANG if n <= 1000 else 1):
            t_ins.append(ukur(lambda: bangun_bst(urut)))
        miring = bangun_bst(urut)
        kunci_m = [rnd.choice(urut).id_pasien for _ in range(K_CARI)]

        def cari_miring():
            for k in kunci_m:
                miring.cari(k)
        t_cari = [ukur(cari_miring) for _ in range(ULANG)]
        baris.append(("BST (miring)", "Insert", n, median(t_ins)))
        baris.append(("BST (miring)", "Search", n, median(t_cari)))
        baris.append(("BST (miring)", "tinggi", n, miring.tinggi()))
    return baris


def ukur_memori(ukuran):
    hasil = []   # (struktur, n, byte)
    for n in ukuran:
        data = buat_data(n)       # objek dibuat dulu, tidak ikut dihitung
        for nama, bangun, _, _ in STRUKTUR:
            tracemalloc.start()
            s = bangun(data)
            saat_ini, _ = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            hasil.append((nama, n, saat_ini))
            del s
    return hasil


def cetak_tabel(baris, ukuran):
    print()
    print("WAKTU EKSEKUSI (detik)  | Insert: N data | Search: "
          f"{K_CARI} pencarian | Delete: {K_HAPUS} penghapusan")
    kolom = "".join(f"{n:>12}" for n in ukuran)
    print(f"{'Struktur data':<16}{'Operasi':<9}{kolom}")
    print("-" * (25 + 12 * len(ukuran)))
    kombinasi = []
    for nama, op, _, _ in baris:
        if (nama, op) not in kombinasi:
            kombinasi.append((nama, op))
    for nama, op in kombinasi:
        teks = f"{nama:<16}{op:<9}"
        for n in ukuran:
            for b in baris:
                if b[0] == nama and b[1] == op and b[2] == n:
                    teks += f"{b[3]:>12.5f}" if op != "tinggi" else f"{int(b[3]):>12}"
        print(teks)


def cetak_memori(memori, ukuran):
    print()
    print("MEMORI WADAH STRUKTUR (KB, tanpa objek Pasien itu sendiri)")
    print(f"{'Struktur data':<16}" + "".join(f"{n:>12}" for n in ukuran))
    print("-" * (16 + 12 * len(ukuran)))
    for nama, _, _, _ in STRUKTUR:
        teks = f"{nama:<16}"
        for n in ukuran:
            for m in memori:
                if m[0] == nama and m[1] == n:
                    teks += f"{m[2] / 1024:>12.1f}"
        print(teks)


def simpan_csv(baris, memori):
    os.makedirs(os.path.join(ROOT, "hasil"), exist_ok=True)
    path = os.path.join(ROOT, "hasil", "hasil_benchmark.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("struktur,operasi,n,nilai\n")
        for b in baris:
            f.write(f"{b[0]},{b[1]},{b[2]},{b[3]}\n")
        for m in memori:
            f.write(f"{m[0]},memori_byte,{m[1]},{m[2]}\n")
    print(f"\nHasil disimpan di {path}")


def buat_grafik(baris, ukuran):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tidak terpasang: grafik dilewati "
              "(pip install matplotlib untuk membuat grafik).")
        return
    for op in ("Insert", "Search", "Delete"):
        plt.figure(figsize=(6, 4))
        for nama in ("Dynamic Array", "Linked List", "BST (acak)",
                     "Hash Table", "BST (miring)"):
            titik = [b[3] for n in ukuran for b in baris
                     if b[0] == nama and b[1] == op and b[2] == n]
            if len(titik) == len(ukuran):
                plt.plot(ukuran, titik, marker="o", label=nama)
        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel("Jumlah data (n)")
        plt.ylabel("Waktu (detik)")
        plt.title(f"Waktu {op}")
        plt.legend()
        plt.grid(True, which="both", alpha=0.3)
        plt.tight_layout()
        path = os.path.join(ROOT, "hasil", f"grafik_{op.lower()}.png")
        plt.savefig(path, dpi=150)
        plt.close()
        print(f"Grafik disimpan: {path}")


def main():
    ukuran = (100, 1000) if "--cepat" in sys.argv else (100, 1000, 10000)
    print("BENCHMARK STRUKTUR DATA (python", sys.version.split()[0] + ")")
    baris = ukur_semua(ukuran)
    memori = ukur_memori(ukuran)
    cetak_tabel(baris, ukuran)
    cetak_memori(memori, ukuran)
    simpan_csv(baris, memori)
    buat_grafik(baris, ukuran)


if __name__ == "__main__":
    main()
