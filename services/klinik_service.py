"""
services/klinik_service.py
Logika aplikasi klinik. Di sinilah struktur data dihubungkan ke fitur:

  Dynamic Array : daftar pasien, dokter, ruang, pemeriksaan (data utama)
  BST           : indeks pasien (kunci id_pasien) dan indeks pemeriksaan
  Hash Table    : indeks dokter (kunci id_dokter)
  Linked List   : riwayat pemeriksaan tiap pasien (pasien.riwayat)
  Queue         : antrean pasien yang akan diperiksa (FIFO)
  Stack         : riwayat aksi untuk undo (LIFO)
  Graph         : hubungan antar ruang (BFS jalur tercepat, DFS telusur)

Kelas ini tidak memakai dict/set. Semua kesalahan bisnis dilaporkan lewat
KesalahanKlinik supaya menu CLI bisa menampilkan pesan yang jelas.
"""

import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT)

from structures.dynamic_array import DynamicArray
from structures.bst import BST
from structures.hash_table import HashTable
from structures.queue_ds import Queue
from structures.stack import Stack
from structures.graph import Graph
from models.pasien import Pasien
from models.dokter import Dokter
from models.pemeriksaan import Pemeriksaan
from models.aksi import Aksi
from utils import dataset

MENUNGGU = "Menunggu"
SELESAI = "Selesai"

A_TAMBAH_PASIEN = "Tambah pasien"
A_HAPUS_PASIEN = "Hapus pasien"
A_DAFTAR = "Daftar pemeriksaan"
A_PANGGIL = "Panggil pasien"


class KesalahanKlinik(Exception):
    """Kesalahan aturan bisnis (data tidak ditemukan, aturan dilanggar, dst)."""


def _angka_id(teks_id, panjang_prefix):
    bagian = teks_id[panjang_prefix:]
    if bagian != "" and bagian.isdigit():
        return int(bagian)
    return 0


class KlinikService:
    def __init__(self, folder_data=dataset.FOLDER_DATA):
        # --- pasien: Dynamic Array + BST ---
        self._pasien = dataset.muat_pasien(folder_data)
        self._bst_pasien = BST("id_pasien")
        self._no_pasien = 0
        for p in self._pasien:
            self._bst_pasien.sisip(p)
            self._no_pasien = max(self._no_pasien, _angka_id(p.id_pasien, 1))

        # --- dokter: Dynamic Array + Hash Table ---
        self._dokter = dataset.muat_dokter(folder_data)
        self._tabel_dokter = HashTable(5, "id_dokter")
        self._no_dokter = 0
        for d in self._dokter:
            self._tabel_dokter.sisip(d)
            self._no_dokter = max(self._no_dokter, _angka_id(d.id_dokter, 1))

        # --- ruang: Dynamic Array + Graph (tidak berarah, tidak berbobot) ---
        self._ruang = dataset.muat_ruang(folder_data)
        self._graph = Graph(berarah=False, berbobot=False)
        for r in self._ruang:
            self._graph.tambah_simpul(r)
        for j in dataset.muat_jalur(folder_data):
            self._graph.tambah_sisi(j.asal, j.tujuan)

        # --- pemeriksaan: Dynamic Array + BST + Linked List per pasien ---
        self._pemeriksaan = dataset.muat_pemeriksaan(folder_data)
        self._bst_pemeriksaan = BST("id_pemeriksaan")
        self._no_pm = 0
        for pm in self._pemeriksaan:
            self._bst_pemeriksaan.sisip(pm)
            self._no_pm = max(self._no_pm, _angka_id(pm.id_pemeriksaan, 2))
            pasien = self._bst_pasien.cari(pm.id_pasien)
            if pasien is not None:
                pasien.riwayat.tambah_akhir(pm)

        # --- antrean (Queue) dan riwayat aksi (Stack) mulai kosong ---
        self._antrean = Queue()
        self._aksi = Stack()

    # ================= ringkasan =================
    def jumlah_pasien(self):
        return len(self._pasien)

    def jumlah_dokter(self):
        return len(self._dokter)

    def jumlah_antrean(self):
        return len(self._antrean)

    def jumlah_pemeriksaan(self):
        return len(self._pemeriksaan)

    def tinggi_bst_pasien(self):
        return self._bst_pasien.tinggi()

    # ================= pasien =================
    def tambah_pasien(self, nama, umur, alamat, kontak):
        if self._no_pasien >= 999:
            raise KesalahanKlinik("Nomor ID pasien sudah mencapai P999.")
        self._no_pasien += 1
        p = Pasien(f"P{self._no_pasien:03d}", nama, umur, alamat, kontak)
        self._pasien.tambah(p)
        self._bst_pasien.sisip(p)
        self._aksi.push(Aksi(A_TAMBAH_PASIEN, p, f"{p.id_pasien} {p.nama}"))
        return p

    def cari_pasien(self, id_pasien):
        """Pencarian lewat BST (O(log n) bila tree seimbang)."""
        return self._bst_pasien.cari(id_pasien)

    def cari_pasien_nama(self, kata):
        """Pencarian nama lewat penelusuran Dynamic Array (O(n))."""
        hasil = DynamicArray()
        kata = kata.lower()
        for p in self._pasien:
            if kata in p.nama.lower():
                hasil.tambah(p)
        return hasil

    def daftar_pasien_terurut(self):
        """Inorder BST: pasien urut ID tanpa perlu mengurutkan lagi."""
        return self._bst_pasien.inorder()

    def ubah_pasien(self, id_pasien, nama=None, umur=None, alamat=None,
                    kontak=None):
        p = self.cari_pasien(id_pasien)
        if p is None:
            raise KesalahanKlinik(f"Pasien {id_pasien} tidak ditemukan.")
        if nama is not None:
            p.nama = nama
        if umur is not None:
            p.umur = umur
        if alamat is not None:
            p.alamat = alamat
        if kontak is not None:
            p.kontak = kontak
        return p

    def _lepas_pasien(self, p):
        self._bst_pasien.hapus(p.id_pasien)
        indeks = self._pasien.cari(p.id_pasien, "id_pasien")
        if indeks != -1:
            self._pasien.hapus(indeks)

    def hapus_pasien(self, id_pasien):
        p = self.cari_pasien(id_pasien)
        if p is None:
            raise KesalahanKlinik(f"Pasien {id_pasien} tidak ditemukan.")
        if len(p.riwayat) > 0:
            raise KesalahanKlinik(
                f"Pasien {id_pasien} punya {len(p.riwayat)} riwayat pemeriksaan "
                "dan tidak boleh dihapus (menjaga konsistensi data).")
        self._lepas_pasien(p)
        self._aksi.push(Aksi(A_HAPUS_PASIEN, p, f"{p.id_pasien} {p.nama}"))
        return p

    # ================= dokter =================
    def tambah_dokter(self, nama, spesialisasi):
        if self._no_dokter >= 999:
            raise KesalahanKlinik("Nomor ID dokter sudah mencapai D999.")
        self._no_dokter += 1
        d = Dokter(f"D{self._no_dokter:03d}", nama, spesialisasi)
        self._dokter.tambah(d)
        self._tabel_dokter.sisip(d)
        return d

    def cari_dokter(self, id_dokter):
        """Pencarian lewat Hash Table (rata-rata O(1))."""
        return self._tabel_dokter.cari(id_dokter)

    def cari_dokter_spesialisasi(self, kata):
        hasil = DynamicArray()
        kata = kata.lower()
        for d in self._dokter:
            if kata in d.spesialisasi.lower():
                hasil.tambah(d)
        return hasil

    def daftar_dokter(self):
        return self._dokter

    def hapus_dokter(self, id_dokter):
        d = self.cari_dokter(id_dokter)
        if d is None:
            raise KesalahanKlinik(f"Dokter {id_dokter} tidak ditemukan.")
        for pm in self._pemeriksaan:
            if pm.id_dokter == id_dokter:
                raise KesalahanKlinik(
                    f"Dokter {id_dokter} masih tercatat pada data pemeriksaan "
                    "dan tidak boleh dihapus.")
        self._tabel_dokter.hapus(id_dokter)
        self._dokter.hapus(self._dokter.cari(id_dokter, "id_dokter"))
        return d

    def tampilkan_statistik_hash(self):
        self._tabel_dokter.ringkasan()

    # ================= pemeriksaan & antrean =================
    def daftar_pemeriksaan(self, id_pasien, id_dokter, keluhan):
        pasien = self.cari_pasien(id_pasien)
        if pasien is None:
            raise KesalahanKlinik(f"Pasien {id_pasien} tidak ditemukan. "
                                  "Daftarkan dulu di menu Manajemen Pasien.")
        if self.cari_dokter(id_dokter) is None:
            raise KesalahanKlinik(f"Dokter {id_dokter} tidak ditemukan.")
        if self._antrean.contains(id_pasien, "id_pasien"):
            raise KesalahanKlinik(f"Pasien {id_pasien} sudah ada dalam antrean.")
        self._no_pm += 1
        pm = Pemeriksaan(f"PM{self._no_pm:04d}", id_pasien, id_dokter,
                         date.today().isoformat(), keluhan, MENUNGGU)
        self._pemeriksaan.tambah(pm)
        self._bst_pemeriksaan.sisip(pm)
        pasien.riwayat.tambah_akhir(pm)
        self._antrean.enqueue(pm)
        self._aksi.push(Aksi(A_DAFTAR, pm,
                             f"{pm.id_pemeriksaan} pasien {pm.id_pasien}"))
        return pm

    def antrean(self):
        return self._antrean

    def pasien_berikutnya(self):
        return self._antrean.front()

    def panggil_berikutnya(self):
        pm = self._antrean.dequeue()
        if pm is None:
            raise KesalahanKlinik("Antrean kosong, tidak ada pasien untuk dipanggil.")
        pm.status = SELESAI
        self._aksi.push(Aksi(A_PANGGIL, pm,
                             f"{pm.id_pemeriksaan} pasien {pm.id_pasien}"))
        return pm

    def muat_antrean_dari_data(self):
        """Masukkan pemeriksaan berstatus Menunggu (urut data) ke antrean."""
        jumlah = 0
        for pm in self._pemeriksaan:
            if pm.status == MENUNGGU and not self._antrean.contains(
                    pm.id_pemeriksaan, "id_pemeriksaan"):
                self._antrean.enqueue(pm)
                jumlah += 1
        return jumlah

    def _bangun_ulang_antrean(self, lewati=None, depan=None):
        """Queue tidak punya operasi hapus-di-tengah / sisip-di-depan, jadi
        antrean dibangun ulang hanya dengan enqueue dan dequeue (tetap FIFO)."""
        baru = Queue()
        if depan is not None:
            baru.enqueue(depan)
        while not self._antrean.kosong():
            pm = self._antrean.dequeue()
            if pm is not lewati:
                baru.enqueue(pm)
        self._antrean = baru

    # ================= riwayat =================
    def riwayat_pasien(self, id_pasien):
        p = self.cari_pasien(id_pasien)
        if p is None:
            raise KesalahanKlinik(f"Pasien {id_pasien} tidak ditemukan.")
        return p.riwayat

    def cari_pemeriksaan(self, id_pemeriksaan):
        return self._bst_pemeriksaan.cari(id_pemeriksaan)

    # ================= undo =================
    def riwayat_aksi(self):
        return self._aksi

    def undo(self):
        aksi = self._aksi.pop()
        if aksi is None:
            raise KesalahanKlinik("Belum ada aksi yang bisa dibatalkan.")
        d = aksi.data

        if aksi.jenis == A_TAMBAH_PASIEN:
            self._lepas_pasien(d)
            return f"Pasien {d.id_pasien} ({d.nama}) dihapus kembali."

        if aksi.jenis == A_HAPUS_PASIEN:
            self._pasien.tambah(d)
            self._bst_pasien.sisip(d)
            return f"Pasien {d.id_pasien} ({d.nama}) dikembalikan."

        if aksi.jenis == A_DAFTAR:
            self._bangun_ulang_antrean(lewati=d)
            self._bst_pemeriksaan.hapus(d.id_pemeriksaan)
            self._pemeriksaan.hapus(
                self._pemeriksaan.cari(d.id_pemeriksaan, "id_pemeriksaan"))
            pasien = self.cari_pasien(d.id_pasien)
            if pasien is not None:
                pasien.riwayat.hapus(d.id_pemeriksaan, "id_pemeriksaan")
            return (f"Pendaftaran {d.id_pemeriksaan} (pasien {d.id_pasien}) "
                    "dibatalkan dan dikeluarkan dari antrean.")

        if aksi.jenis == A_PANGGIL:
            d.status = MENUNGGU
            self._bangun_ulang_antrean(depan=d)
            return (f"Pemanggilan {d.id_pemeriksaan} dibatalkan, pasien "
                    f"{d.id_pasien} kembali ke depan antrean.")

        raise KesalahanKlinik("Jenis aksi tidak dikenal.")

    # ================= ruang =================
    def daftar_ruang(self):
        return self._ruang

    def ruang_ada(self, id_ruang):
        return self._graph.bfs(id_ruang) is not None

    def tampilkan_peta_ruang(self):
        self._graph.tampilkan()

    def jalur_tercepat(self, asal, tujuan):
        hasil = self._graph.jalur_terpendek(asal, tujuan)
        if hasil is None:
            raise KesalahanKlinik("ID ruang asal atau tujuan tidak ditemukan.")
        return hasil

    def telusuri_ruang(self, awal):
        hasil = self._graph.dfs(awal)
        if hasil is None:
            raise KesalahanKlinik(f"Ruang {awal} tidak ditemukan.")
        return hasil

    def nama_ruang(self, id_ruang):
        i = self._ruang.cari(id_ruang, "id_ruang")
        return self._ruang.ambil(i).nama_ruang if i != -1 else "?"
