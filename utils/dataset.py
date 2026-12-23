"""
utils/dataset.py
Membaca file CSV dataset simulasi dan mengubahnya menjadi objek model
yang disimpan di DynamicArray buatan sendiri.

Urutan kolom setiap CSV (sesuai data/generate_data.py):
  pasien.csv      : id_pasien, nama, umur, alamat, kontak
  dokter.csv      : id_dokter, nama, spesialisasi
  ruang.csv       : id_ruang, nama_ruang
  pemeriksaan.csv : id_pemeriksaan, id_pasien, id_dokter, tanggal, keluhan, status
"""

import csv
import os
import sys

# agar file ini bisa dijalankan langsung dari folder klinik
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT)

from structures.dynamic_array import DynamicArray
from models.pasien import Pasien
from models.dokter import Dokter
from models.ruang import Ruang
from models.pemeriksaan import Pemeriksaan
from models.jalur import Jalur

FOLDER_DATA = os.path.join(ROOT, "data")


def _baca(nama_file, folder):
    """Baca CSV, lewati baris judul, kembalikan satu per satu tiap baris."""
    path = os.path.join(folder, nama_file)
    with open(path, newline="", encoding="utf-8") as f:
        pembaca = csv.reader(f)
        next(pembaca, None)            # lewati baris judul kolom
        for baris in pembaca:
            if len(baris) > 0:         # lewati baris kosong
                yield baris


def muat_pasien(folder=FOLDER_DATA):
    hasil = DynamicArray()
    for b in _baca("pasien.csv", folder):
        hasil.tambah(Pasien(b[0], b[1], int(b[2]), b[3], b[4]))
    return hasil


def muat_dokter(folder=FOLDER_DATA):
    hasil = DynamicArray()
    for b in _baca("dokter.csv", folder):
        hasil.tambah(Dokter(b[0], b[1], b[2]))
    return hasil


def muat_ruang(folder=FOLDER_DATA):
    hasil = DynamicArray()
    for b in _baca("ruang.csv", folder):
        hasil.tambah(Ruang(b[0], b[1]))
    return hasil


def muat_pemeriksaan(folder=FOLDER_DATA):
    hasil = DynamicArray()
    for b in _baca("pemeriksaan.csv", folder):
        hasil.tambah(Pemeriksaan(b[0], b[1], b[2], b[3], b[4], b[5]))
    return hasil


def muat_jalur(folder=FOLDER_DATA):
    """Minggu 3: jalur antar ruang (jalur.csv) untuk membangun Graph."""
    hasil = DynamicArray()
    for b in _baca("jalur.csv", folder):
        hasil.tambah(Jalur(b[0], b[1]))
    return hasil


# Demo singkat: hanya jalan jika file ini dijalankan langsung.
if __name__ == "__main__":
    from structures.bst import BST
    from structures.hash_table import HashTable
    from structures.linked_list import LinkedList

    pasien = muat_pasien()
    dokter = muat_dokter()
    ruang = muat_ruang()
    pemeriksaan = muat_pemeriksaan()

    print("=== Data yang berhasil dimuat ===")
    print("Pasien      :", len(pasien))
    print("Dokter      :", len(dokter))
    print("Ruang       :", len(ruang))
    print("Pemeriksaan :", len(pemeriksaan))

    print("\n3 pasien pertama di file:")
    for i in range(3):
        print(" ", pasien.ambil(i))

    # pasien -> BST
    pohon = BST()
    for p in pasien:
        pohon.sisip(p)
    print(f"\nBST pasien: jumlah = {len(pohon)}, tinggi = {pohon.tinggi()}")
    print("Cari P050 ->", pohon.cari("P050"))

    # dokter -> Hash Table
    tabel = HashTable(5)
    for d in dokter:
        tabel.sisip(d)
    print(f"\nHash Table dokter: n = {len(tabel)}, m = {tabel.kapasitas()}, "
          f"load factor = {tabel.load_factor():.2f}")
    print("Cari D010 ->", tabel.cari("D010"))

    # pemeriksaan -> Linked List riwayat satu pasien
    riwayat = LinkedList()
    for pm in pemeriksaan:
        if pm.id_pasien == "P050":
            riwayat.tambah_akhir(pm)
    print(f"\nRiwayat pemeriksaan P050 ({len(riwayat)} kunjungan):")
    riwayat.tampilkan()