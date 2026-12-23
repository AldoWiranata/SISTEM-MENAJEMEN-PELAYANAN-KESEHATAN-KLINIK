"""
tests/uji_aplikasi.py - Pengujian otomatis aplikasi klinik.
Jalankan dari folder proyek:   python tests/uji_aplikasi.py
Setiap baris memuat: nomor, fitur yang diuji, dan status LULUS/GAGAL.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT)

from services.klinik_service import KlinikService, KesalahanKlinik
from utils import validasi as v

hasil = []


def cek(fitur, kondisi):
    hasil.append((fitur, bool(kondisi)))
    print(f"{len(hasil):>3}. [{'LULUS' if kondisi else 'GAGAL'}] {fitur}")


def gagal_dengan(fungsi, *arg):
    try:
        fungsi(*arg)
    except KesalahanKlinik:
        return True
    return False


def urut_naik(arr):
    sebelumnya = None
    for p in arr:
        if sebelumnya is not None and not sebelumnya < p.id_pasien:
            return False
        sebelumnya = p.id_pasien
    return True


def isi_antrean(s):
    teks = ""
    for pm in s.antrean():
        teks = pm.id_pasien if teks == "" else teks + " " + pm.id_pasien
    return teks


def main():
    print("=== A. Pemuatan data ===")
    s = KlinikService()
    cek("Data termuat: 120 pasien, 100 dokter, 300 pemeriksaan",
        s.jumlah_pasien() == 120 and s.jumlah_dokter() == 100
        and s.jumlah_pemeriksaan() == 300)

    print("=== B. Pasien (Dynamic Array + BST) ===")
    p = s.cari_pasien("P050")
    cek("Cari P050 lewat BST ditemukan", p is not None and p.id_pasien == "P050")
    cek("Cari P999 tidak ditemukan -> None", s.cari_pasien("P999") is None)
    cek("Daftar pasien (inorder BST) terurut naik dan lengkap 120",
        len(s.daftar_pasien_terurut()) == 120
        and urut_naik(s.daftar_pasien_terurut()))
    baru = s.tambah_pasien("Tes Pasien", 25, "Jl. Uji 1", "0812-3456-7890")
    cek("Tambah pasien baru dapat ID P121 dan bisa dicari",
        baru.id_pasien == "P121" and s.cari_pasien("P121") is baru
        and s.jumlah_pasien() == 121)
    cek("Cari nama (scan array) menemukan 'Tes Pasien'",
        len(s.cari_pasien_nama("tes pasien")) == 1)
    s.ubah_pasien("P121", nama="Tes Ubah", umur=26)
    cek("Ubah data pasien tampak di hasil pencarian BST",
        s.cari_pasien("P121").nama == "Tes Ubah" and s.cari_pasien("P121").umur == 26)
    cek("Hapus pasien yang punya riwayat (P050) ditolak",
        gagal_dengan(s.hapus_pasien, "P050") and s.cari_pasien("P050") is not None)
    s.hapus_pasien("P121")
    cek("Hapus pasien tanpa riwayat (P121) berhasil",
        s.cari_pasien("P121") is None and s.jumlah_pasien() == 120)
    cek("Undo hapus mengembalikan P121",
        "dikembalikan" in s.undo() and s.cari_pasien("P121") is not None)
    cek("Undo tambah menghapus P121 lagi",
        "dihapus" in s.undo() and s.cari_pasien("P121") is None
        and s.jumlah_pasien() == 120)
    cek("Hapus/ubah pasien tidak ada -> pesan kesalahan",
        gagal_dengan(s.hapus_pasien, "P999")
        and gagal_dengan(s.ubah_pasien, "P999", "Nama"))

    print("=== C. Dokter (Dynamic Array + Hash Table) ===")
    cek("Cari D010 lewat Hash Table ditemukan",
        s.cari_dokter("D010") is not None)
    cek("Cari D999 -> None", s.cari_dokter("D999") is None)
    d = s.tambah_dokter("dr. Tes Dokter", "Umum")
    cek("Tambah dokter dapat ID D101 dan bisa dicari",
        d.id_dokter == "D101" and s.cari_dokter("D101") is d)
    cek("Cari spesialisasi 'gigi' menemukan minimal 1 dokter",
        len(s.cari_dokter_spesialisasi("gigi")) > 0)
    cek("Hapus dokter yang ada di data pemeriksaan ditolak",
        gagal_dengan(s.hapus_dokter, "D010")
        and s.cari_dokter("D010") is not None)
    s.hapus_dokter("D101")
    cek("Hapus dokter baru (tanpa pemeriksaan) berhasil",
        s.cari_dokter("D101") is None and s.jumlah_dokter() == 100)

    print("=== D. Pendaftaran, antrean (Queue), riwayat (Linked List) ===")
    s = KlinikService()
    awal = len(s.riwayat_pasien("P050"))
    pm1 = s.daftar_pemeriksaan("P050", "D010", "Demam")
    s.daftar_pemeriksaan("P001", "D001", "Batuk")
    s.daftar_pemeriksaan("P002", "D002", "Pusing")
    cek("Pendaftaran membuat ID PM0301 berstatus Menunggu",
        pm1.id_pemeriksaan == "PM0301" and pm1.status == "Menunggu")
    cek("Riwayat P050 bertambah 1 dan kunjungan terbaru di akhir",
        len(s.riwayat_pasien("P050")) == awal + 1
        and s.riwayat_pasien("P050").ekor.data is pm1)
    cek("Pemeriksaan baru bisa dicari lewat BST pemeriksaan",
        s.cari_pemeriksaan("PM0301") is pm1)
    cek("Antrean berisi 3 pasien urut kedatangan (FIFO)",
        s.jumlah_antrean() == 3 and isi_antrean(s) == "P050 P001 P002")
    cek("Pasien yang sama tidak boleh antre dua kali",
        gagal_dengan(s.daftar_pemeriksaan, "P050", "D010", "Lagi"))
    cek("Daftar dengan pasien tidak ada ditolak",
        gagal_dengan(s.daftar_pemeriksaan, "P999", "D001", "x"))
    cek("Daftar dengan dokter tidak ada ditolak",
        gagal_dengan(s.daftar_pemeriksaan, "P003", "D999", "x"))
    cek("Pasien berikutnya (front) = P050",
        s.pasien_berikutnya().id_pasien == "P050")
    dipanggil = s.panggil_berikutnya()
    cek("Panggil berikutnya mengeluarkan P050 lebih dulu, status Selesai",
        dipanggil.id_pasien == "P050" and dipanggil.status == "Selesai"
        and s.jumlah_antrean() == 2)
    cek("Urutan antrean tersisa P001 lalu P002", isi_antrean(s) == "P001 P002")

    print("=== E. Undo (Stack, LIFO) ===")
    cek("Undo panggil mengembalikan P050 ke DEPAN antrean, status Menunggu",
        "kembali ke depan" in s.undo() and isi_antrean(s) == "P050 P001 P002"
        and dipanggil.status == "Menunggu")
    cek("Undo daftar terakhir (P002) menghapus dari antrean, riwayat, array",
        "dibatalkan" in s.undo() and isi_antrean(s) == "P050 P001"
        and s.jumlah_pemeriksaan() == 302
        and s.cari_pemeriksaan("PM0303") is None)
    s.undo()
    s.undo()
    cek("Undo semua pendaftaran: antrean kosong, riwayat P050 kembali awal",
        s.jumlah_antrean() == 0 and len(s.riwayat_pasien("P050")) == awal
        and s.jumlah_pemeriksaan() == 300)
    cek("Undo saat tidak ada aksi -> pesan kesalahan",
        gagal_dengan(s.undo))
    cek("Panggil saat antrean kosong -> pesan kesalahan",
        gagal_dengan(s.panggil_berikutnya))
    s.tambah_pasien("A Satu", 20, "Jl. A", "0811-1111-1111")
    s.tambah_pasien("B Dua", 21, "Jl. B", "0811-2222-2222")
    cek("Riwayat aksi: aksi terakhir ada di puncak Stack (LIFO)",
        "B Dua" in str(s.riwayat_aksi().peek()))

    print("=== F. Muat antrean dari data ===")
    s = KlinikService()
    menunggu = 0
    for pm in s.riwayat_pasien("P050"):
        pass
    for p in s.daftar_pasien_terurut():
        for pm in p.riwayat:
            if pm.status == "Menunggu":
                menunggu += 1
    cek("Muat antrean = jumlah pemeriksaan berstatus Menunggu di data",
        s.muat_antrean_dari_data() == menunggu and s.jumlah_antrean() == menunggu)
    cek("Memuat dua kali tidak menggandakan antrean",
        s.muat_antrean_dari_data() == 0 and s.jumlah_antrean() == menunggu)

    print("=== G. Ruangan (Graph, BFS, DFS) ===")
    s = KlinikService()
    jalur = s.jalur_tercepat("R001", "R010")
    cek("Jalur tercepat R001->R010 = 4 langkah (BFS)",
        len(jalur) == 5 and jalur.ambil(0) == "R001" and jalur.ambil(4) == "R010")
    cek("Jalur ke ruang yang sama = 1 simpul",
        len(s.jalur_tercepat("R003", "R003")) == 1)
    cek("Telusur DFS dari R001 mengunjungi 10 ruang tanpa duplikat",
        len(s.telusuri_ruang("R001")) == 10)
    cek("Ruang tidak ada (R999) -> pesan kesalahan",
        gagal_dengan(s.jalur_tercepat, "R001", "R999")
        and gagal_dengan(s.telusuri_ruang, "R999"))

    print("=== H. Validasi input ===")
    cek("valid_nama: 'Budi Santoso' benar; 'B1' dan '' salah",
        v.valid_nama("Budi Santoso") and not v.valid_nama("B1")
        and not v.valid_nama(""))
    cek("valid_umur: '30' -> 30; '0', '121', 'abc', '' -> None",
        v.valid_umur("30") == 30 and v.valid_umur("0") is None
        and v.valid_umur("121") is None and v.valid_umur("abc") is None
        and v.valid_umur("") is None)
    cek("valid_kontak: '0811-1234-5678' benar; '12', 'abc' salah",
        v.valid_kontak("0811-1234-5678") and not v.valid_kontak("12")
        and not v.valid_kontak("abc"))
    cek("normalisasi_id: '5'->P005, 'p12'->P012, 'PM21'->PM0021",
        v.normalisasi_id("P", "5") == "P005"
        and v.normalisasi_id("P", "p12") == "P012"
        and v.normalisasi_id("PM", "21", 4) == "PM0021")
    cek("normalisasi_id menolak 'X5', 'P5X', 'PM0021' untuk pasien",
        v.normalisasi_id("P", "X5") is None
        and v.normalisasi_id("P", "P5X") is None
        and v.normalisasi_id("P", "PM0021") is None)

    print("=== I. Menu CLI end-to-end (main.py lewat input terpiping) ===")
    skrip = ("3\nP050\nD010\nSakit kepala\n"       # daftar
             "3\nP999\n"                           # pasien tidak ada
             "3\nP001\nD001\nbatal\n"              # dibatalkan di tengah
             "4\n1\n3\n0\n"                        # lihat antrean, panggil
             "1\n2\nP999\n0\n"                     # cari pasien tidak ada
             "1\n1\nBudi 99\nbatal\n0\n"           # nama tidak valid -> batal
             "6\n2\nR001\nR010\n0\n"               # jalur tercepat
             "7\n2\ny\n0\n"                        # undo panggil
             "9\n0\n")                             # pilihan salah, keluar
    proses = subprocess.run([sys.executable, os.path.join(ROOT, "main.py")],
                            input=skrip, capture_output=True, text=True,
                            cwd=ROOT, encoding="utf-8")
    out = proses.stdout
    cek("Program berjalan dan keluar normal (kode 0)", proses.returncode == 0)
    cek("Pendaftaran lewat menu berhasil", "Terdaftar sebagai PM0301" in out)
    cek("Pasien tidak ada ditolak dengan pesan jelas",
        "Pasien P999 belum terdaftar" in out
        and "Pasien P999 tidak ditemukan" in out)
    cek("Ketik 'batal' membatalkan fitur", "Dibatalkan." in out)
    cek("Nama tidak valid ditolak sebelum diterima", "Nama 2-40 karakter" in out)
    cek("Panggil pasien memunculkan status Selesai", "| Selesai" in out)
    cek("Jalur tercepat tampil dari R001 ke R010",
        "R001 (Pendaftaran) -> R002 (Ruang Tunggu)" in out
        and "R010 (Ruang Rawat)" in out)
    cek("Undo lewat menu mengembalikan pasien ke antrean",
        "kembali ke depan antrean" in out)
    cek("Pilihan menu salah ditolak (tidak crash)",
        "Pilih angka 0 sampai 7" in out)

    lulus = 0
    for _, ok in hasil:
        if ok:
            lulus += 1
    print()
    print(f"RINGKASAN: {lulus} dari {len(hasil)} pengujian LULUS")
    return 0 if lulus == len(hasil) else 1


if __name__ == "__main__":
    sys.exit(main())
