import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from structures.dynamic_array import DynamicArray
from structures.linked_list import LinkedList


class HashTable:
    def __init__(self, kapasitas_awal=5, atribut="id_dokter", batas_load=0.75):
        if kapasitas_awal < 1:
            kapasitas_awal = 1
        self._kapasitas = kapasitas_awal
        self._tabel = [None] * self._kapasitas
        self._ukuran = 0
        self.atribut = atribut
        self.batas_load = batas_load
        # statistik untuk analisis dan demo
        self.jumlah_bentrok = 0       # collision saat sisip (bukan saat rehash)
        self.jumlah_resize = 0
        self.riwayat_kapasitas = DynamicArray()
        self.riwayat_kapasitas.tambah(self._kapasitas)

    def __len__(self):
        return self._ukuran

    def kapasitas(self):
        return self._kapasitas

    def load_factor(self):
        return self._ukuran / self._kapasitas

    def _key(self, data):
        return getattr(data, self.atribut)

    def fungsi_hash(self, key):
        h = 0
        for karakter in str(key):
            h = h * 31 + ord(karakter)
        return h

    def indeks(self, key, kapasitas=None):
        if kapasitas is None:
            kapasitas = self._kapasitas
        return self.fungsi_hash(key) % kapasitas

    def bentrok(self, key):
        bucket = self._tabel[self.indeks(key)]
        return bucket is not None and len(bucket) > 0

    def sisip(self, data):
        key = self._key(data)
        i = self.indeks(key)
        if self._tabel[i] is None:
            self._tabel[i] = LinkedList()
        bucket = self._tabel[i]

        if bucket.cari(key, self.atribut) is not None:
            return False                              # duplikat ditolak

        if len(bucket) > 0:
            self.jumlah_bentrok += 1                  # collision -> chaining
        bucket.tambah_akhir(data)
        self._ukuran += 1

        if self.load_factor() > self.batas_load:
            self._resize(self._kapasitas * 2)
        return True

    def cari(self, key):
        bucket = self._tabel[self.indeks(key)]
        if bucket is None:
            return None
        return bucket.cari(key, self.atribut)

    def hapus(self, key):
        bucket = self._tabel[self.indeks(key)]
        if bucket is None:
            return False
        if bucket.hapus(key, self.atribut):
            self._ukuran -= 1
            return True
        return False

    def _resize(self, kapasitas_baru):
        tabel_baru = [None] * kapasitas_baru
        for bucket in self._tabel:
            if bucket is None:
                continue
            for data in bucket:
                i = self.indeks(self._key(data), kapasitas_baru)
                if tabel_baru[i] is None:
                    tabel_baru[i] = LinkedList()
                tabel_baru[i].tambah_akhir(data)
        self._tabel = tabel_baru
        self._kapasitas = kapasitas_baru
        self.jumlah_resize += 1
        self.riwayat_kapasitas.tambah(kapasitas_baru)

    def rantai_terpanjang(self):
        terpanjang = 0
        for bucket in self._tabel:
            if bucket is not None and len(bucket) > terpanjang:
                terpanjang = len(bucket)
        return terpanjang

    def bucket_kosong(self):
        kosong = 0
        for bucket in self._tabel:
            if bucket is None or len(bucket) == 0:
                kosong += 1
        return kosong

    def ringkasan(self):
        riwayat = ""
        for kap in self.riwayat_kapasitas:
            riwayat = str(kap) if riwayat == "" else riwayat + " -> " + str(kap)
        print(f"  Jumlah elemen (n)  : {self._ukuran}")
        print(f"  Kapasitas (m)      : {self._kapasitas}")
        print(f"  Load factor (n/m)  : {self.load_factor():.3f} "
              f"(batas {self.batas_load})")
        print(f"  Jumlah collision   : {self.jumlah_bentrok}")
        print(f"  Jumlah resize      : {self.jumlah_resize}")
        print(f"  Riwayat kapasitas  : {riwayat}")
        print(f"  Rantai terpanjang  : {self.rantai_terpanjang()}")
        print(f"  Bucket kosong      : {self.bucket_kosong()} dari {self._kapasitas}")

    def tampilkan(self, maks_bucket=None):
        batas = self._kapasitas
        if maks_bucket is not None and maks_bucket < batas:
            batas = maks_bucket
        for i in range(batas):
            bucket = self._tabel[i]
            if bucket is None or len(bucket) == 0:
                print(f"  [{i}] (kosong)")
            else:
                isi = " -> ".join(str(self._key(d)) for d in bucket)
                print(f"  [{i}] {isi}")
        if batas < self._kapasitas:
            print(f"  ... ({self._kapasitas - batas} bucket lainnya tidak ditampilkan)")


if __name__ == "__main__":
    from models.dokter import Dokter

    def ringkas(t):
        print(f"Jumlah (n) = {len(t)}, kapasitas (m) = {t.kapasitas()}, "
              f"load factor = {t.load_factor():.2f}")

    tabel = HashTable(5)
    ringkas(tabel)

    print("\n--- Fungsi hash ---")
    for kode in ["D001", "D006"]:
        print(f"Nilai hash {kode} = {tabel.fungsi_hash(kode)} "
              f"-> indeks {tabel.indeks(kode)} (m=5)")

    print("\n--- Insert dan collision ---")
    data_awal = [
        ("D001", "dr. Siti Aminah", "Umum"),
        ("D006", "dr. Budi Hartono", "Gigi"),
        ("D003", "dr. Rina Wijaya", "Anak"),
    ]
    for kode, nama, spesialis in data_awal:
        ada_bentrok = tabel.bentrok(kode)
        tabel.sisip(Dokter(kode, nama, spesialis))
        catatan = "  <- COLLISION, ditangani chaining" if ada_bentrok else ""
        print(f"sisip {kode} -> indeks {tabel.indeks(kode)}{catatan}")

    ringkas(tabel)
    tabel.tampilkan()

    print("\n--- Resizing ---")
    kap_sebelum = tabel.kapasitas()
    print(f"Sebelum sisip D002: n = {len(tabel)}, m = {kap_sebelum}, "
          f"load factor jika ditambah = {(len(tabel) + 1) / kap_sebelum:.2f} "
          f"(batas {tabel.batas_load})")
    tabel.sisip(Dokter("D002", "dr. Andi Pratama", "Jantung"))
    print(f"sisip D002: kapasitas {kap_sebelum} -> {tabel.kapasitas()}")
    ringkas(tabel)
    tabel.tampilkan()

    print("\n--- Search ---")
    print("Cari D006 ->", tabel.cari("D006"))
    print("Cari D999 ->", tabel.cari("D999"))
    print("Sisip D001 lagi (duplikat) ->",
          tabel.sisip(Dokter("D001", "dr. Lain", "Umum")))

    print("\n--- Delete ---")
    print("Hapus D001 :", tabel.hapus("D001"))
    print("Hapus D999 :", tabel.hapus("D999"))
    ringkas(tabel)
    tabel.tampilkan()

    print("\n--- Statistik ---")
    tabel.ringkasan()