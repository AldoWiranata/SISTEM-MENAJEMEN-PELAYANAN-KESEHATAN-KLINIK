"""
main.py - Menu CLI Sistem Manajemen Pelayanan Kesehatan Klinik.
Jalankan dari folder proyek:   python main.py
Mengetik 'batal' pada isian mana pun membatalkan fitur yang sedang berjalan.
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.klinik_service import KlinikService, KesalahanKlinik
from utils import validasi as v
from structures.dynamic_array import DynamicArray

GARIS = "=" * 66
GARIS_TIPIS = "-" * 66


# ---------------------------- tampilan ----------------------------

def judul(teks):
    print()
    print(GARIS)
    print(" " + teks)
    print(GARIS)


def baris_pasien(p):
    return f"{p.id_pasien:<6}{p.nama:<22}{p.umur:>4}  {p.alamat:<22}{p.kontak}"


def kepala_pasien():
    return f"{'ID':<6}{'Nama':<22}{'Umur':>4}  {'Alamat':<22}Kontak\n{GARIS_TIPIS}"


def baris_dokter(d):
    return f"{d.id_dokter:<6}{d.nama:<26}{d.spesialisasi}"


def kepala_dokter():
    return f"{'ID':<6}{'Nama':<26}Spesialisasi\n{GARIS_TIPIS}"


def tampil_berhalaman(kepala, data, ubah_baris, per_halaman=15):
    total = len(data)
    if total == 0:
        print("  (tidak ada data)")
        return
    print(kepala)
    nomor = 0
    for item in data:
        print(ubah_baris(item))
        nomor += 1
        if nomor % per_halaman == 0 and nomor < total:
            jawab = v.baca_mentah(f"-- {nomor}/{total} -- Enter = lanjut, "
                                  "q = berhenti: ").lower()
            if jawab == "q":
                break
    print(f"Total: {total} data")


def info_pasien(s, id_pasien):
    p = s.cari_pasien(id_pasien)
    return p.nama if p is not None else "(pasien tidak ada)"


def info_dokter(s, id_dokter):
    d = s.cari_dokter(id_dokter)
    return f"{d.nama} ({d.spesialisasi})" if d is not None else "(dokter tidak ada)"


def baris_pemeriksaan(s, pm):
    return (f"{pm.id_pemeriksaan}  {pm.tanggal}  {info_pasien(s, pm.id_pasien)}"
            f" -> {info_dokter(s, pm.id_dokter)} | {pm.keluhan} | {pm.status}")


def tampil_menu(s, nama, daftar):
    judul(nama)
    nomor = 1
    for teks in daftar:
        print(f"  {nomor}. {teks}")
        nomor += 1
    print("  0. Kembali" if nama != "SISTEM MANAJEMEN PELAYANAN KLINIK"
          else "  0. Keluar")


# ---------------------------- 1. pasien ----------------------------

def pasien_tambah(s):
    print("Tambah pasien baru (ketik 'batal' untuk membatalkan)")
    nama = v.baca_nama("  Nama    : ")
    umur = v.baca_umur("  Umur    : ")
    alamat = v.baca_teks("  Alamat  : ", "Alamat")
    kontak = v.baca_kontak("  Kontak  : ")
    p = s.tambah_pasien(nama, umur, alamat, kontak)
    print(f"[OK] Pasien tersimpan dengan ID {p.id_pasien}.")
    print("     (Dimasukkan ke Dynamic Array dan ke BST sebagai indeks ID.)")


def pasien_cari_id(s):
    id_pasien = v.baca_id("ID pasien (contoh P050): ", "P", "ID pasien")
    p = s.cari_pasien(id_pasien)
    if p is None:
        print(f"[!] Pasien {id_pasien} tidak ditemukan.")
        return
    print(kepala_pasien())
    print(baris_pasien(p))
    print(f"Jumlah riwayat pemeriksaan: {len(p.riwayat)}")


def pasien_cari_nama(s):
    kata = v.baca_teks("Kata kunci nama: ", "Kata kunci", 40)
    hasil = s.cari_pasien_nama(kata)
    if len(hasil) == 0:
        print(f"[!] Tidak ada pasien dengan nama mengandung '{kata}'.")
        return
    tampil_berhalaman(kepala_pasien(), hasil, baris_pasien)


def pasien_daftar(s):
    print(f"Daftar pasien urut ID (inorder BST, tinggi tree = "
          f"{s.tinggi_bst_pasien()} level)")
    tampil_berhalaman(kepala_pasien(), s.daftar_pasien_terurut(), baris_pasien)


def pasien_ubah(s):
    id_pasien = v.baca_id("ID pasien yang diubah: ", "P", "ID pasien")
    p = s.cari_pasien(id_pasien)
    if p is None:
        print(f"[!] Pasien {id_pasien} tidak ditemukan.")
        return
    print(baris_pasien(p))
    print("Kosongkan isian (tekan Enter) bila tidak ingin diubah.")
    nama = v.baca_nama("  Nama baru   : ", opsional=True)
    umur = v.baca_umur("  Umur baru   : ", opsional=True)
    alamat = v.baca_teks("  Alamat baru : ", "Alamat", opsional=True)
    kontak = v.baca_kontak("  Kontak baru : ", opsional=True)
    p = s.ubah_pasien(id_pasien, nama, umur, alamat, kontak)
    print("[OK] Data pasien diperbarui:")
    print(baris_pasien(p))


def pasien_hapus(s):
    id_pasien = v.baca_id("ID pasien yang dihapus: ", "P", "ID pasien")
    p = s.cari_pasien(id_pasien)
    if p is None:
        print(f"[!] Pasien {id_pasien} tidak ditemukan.")
        return
    print(baris_pasien(p))
    if not v.konfirmasi("Yakin hapus pasien ini"):
        print("Dibatalkan.")
        return
    s.hapus_pasien(id_pasien)
    print(f"[OK] Pasien {id_pasien} dihapus. (Bisa dibatalkan lewat menu Undo.)")


def menu_pasien(s):
    while True:
        tampil_menu(s, "MANAJEMEN PASIEN", [
            "Tambah pasien baru",
            "Cari pasien berdasarkan ID",
            "Cari pasien berdasarkan nama",
            "Daftar semua pasien (urut ID)",
            "Ubah data pasien",
            "Hapus pasien"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 6)
        if pilih == 0:
            return
        jalankan(s, [pasien_tambah, pasien_cari_id, pasien_cari_nama,
                     pasien_daftar, pasien_ubah, pasien_hapus][pilih - 1])


# ---------------------------- 2. dokter ----------------------------

def dokter_tambah(s):
    print("Tambah dokter baru (ketik 'batal' untuk membatalkan)")
    nama = v.baca_nama("  Nama dokter  : ")
    spesialisasi = v.baca_nama("  Spesialisasi : ")
    d = s.tambah_dokter("dr. " + nama if not nama.lower().startswith("dr")
                        else nama, spesialisasi)
    print(f"[OK] Dokter tersimpan dengan ID {d.id_dokter}.")


def dokter_cari_id(s):
    id_dokter = v.baca_id("ID dokter (contoh D010): ", "D", "ID dokter")
    d = s.cari_dokter(id_dokter)
    if d is None:
        print(f"[!] Dokter {id_dokter} tidak ditemukan.")
        return
    print(kepala_dokter())
    print(baris_dokter(d))


def dokter_cari_spesialisasi(s):
    kata = v.baca_teks("Spesialisasi (contoh Gigi): ", "Spesialisasi", 30)
    hasil = s.cari_dokter_spesialisasi(kata)
    if len(hasil) == 0:
        print(f"[!] Tidak ada dokter dengan spesialisasi '{kata}'.")
        return
    tampil_berhalaman(kepala_dokter(), hasil, baris_dokter)


def dokter_daftar(s):
    tampil_berhalaman(kepala_dokter(), s.daftar_dokter(), baris_dokter)


def dokter_hapus(s):
    id_dokter = v.baca_id("ID dokter yang dihapus: ", "D", "ID dokter")
    d = s.cari_dokter(id_dokter)
    if d is None:
        print(f"[!] Dokter {id_dokter} tidak ditemukan.")
        return
    print(baris_dokter(d))
    if not v.konfirmasi("Yakin hapus dokter ini"):
        print("Dibatalkan.")
        return
    s.hapus_dokter(id_dokter)
    print(f"[OK] Dokter {id_dokter} dihapus.")


def dokter_statistik(s):
    print("Kondisi tabel hash untuk pencarian dokter berdasarkan ID:")
    s.tampilkan_statistik_hash()


def menu_dokter(s):
    while True:
        tampil_menu(s, "MANAJEMEN DOKTER", [
            "Tambah dokter baru",
            "Cari dokter berdasarkan ID",
            "Cari dokter berdasarkan spesialisasi",
            "Daftar semua dokter",
            "Hapus dokter",
            "Kondisi tabel pencarian dokter (load factor, collision)"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 6)
        if pilih == 0:
            return
        jalankan(s, [dokter_tambah, dokter_cari_id, dokter_cari_spesialisasi,
                     dokter_daftar, dokter_hapus, dokter_statistik][pilih - 1])


# ---------------------------- 3. pendaftaran ----------------------------

def pendaftaran(s):
    judul("PENDAFTARAN PEMERIKSAAN")
    print("Ketik 'batal' pada isian mana pun untuk membatalkan.")
    id_pasien = v.baca_id("ID pasien : ", "P", "ID pasien")
    p = s.cari_pasien(id_pasien)
    if p is None:
        print(f"[!] Pasien {id_pasien} belum terdaftar. "
              "Tambahkan dulu di menu Manajemen Pasien.")
        return
    print(f"    Pasien: {p.nama}, {p.umur} th")
    id_dokter = v.baca_id("ID dokter : ", "D", "ID dokter")
    d = s.cari_dokter(id_dokter)
    if d is None:
        print(f"[!] Dokter {id_dokter} tidak ditemukan.")
        return
    print(f"    Dokter: {d.nama} ({d.spesialisasi})")
    keluhan = v.baca_teks("Keluhan   : ", "Keluhan", 40)
    pm = s.daftar_pemeriksaan(id_pasien, id_dokter, keluhan)
    print(f"[OK] Terdaftar sebagai {pm.id_pemeriksaan} tanggal {pm.tanggal}, "
          f"status {pm.status}.")
    print(f"     Nomor antrean: {s.jumlah_antrean()} "
          "(masuk di belakang antrean, dan tercatat di riwayat pasien)")


# ---------------------------- 4. antrean ----------------------------

def antrean_lihat(s):
    n = s.jumlah_antrean()
    print(f"Antrean pasien saat ini: {n} orang (yang pertama dilayani di atas)")
    if n == 0:
        print("  (antrean kosong)")
        return
    tampil = []
    nomor = 1
    for pm in s.antrean():
        penanda = "  <- berikutnya" if nomor == 1 else ""
        tampil.append(f"{nomor:>3}. {pm.id_pasien} {info_pasien(s, pm.id_pasien)}"
                      f" -> {info_dokter(s, pm.id_dokter)} | {pm.keluhan}{penanda}")
        nomor += 1

    baris = DynamicArray()
    for t in tampil:
        baris.tambah(t)
    tampil_berhalaman(GARIS_TIPIS, baris, lambda x: x)


def antrean_berikutnya(s):
    pm = s.pasien_berikutnya()
    if pm is None:
        print("[!] Antrean kosong.")
        return
    print("Pasien yang akan dipanggil berikutnya:")
    print(" ", baris_pemeriksaan(s, pm))


def antrean_panggil(s):
    pm = s.panggil_berikutnya()
    print("[OK] Memanggil pasien:")
    print(" ", baris_pemeriksaan(s, pm))
    print(f"     Sisa antrean: {s.jumlah_antrean()} orang. "
          "Pemeriksaan ditandai Selesai.")


def antrean_muat(s):
    jumlah = s.muat_antrean_dari_data()
    print(f"[OK] {jumlah} pemeriksaan berstatus Menunggu dari data simulasi "
          "dimasukkan ke antrean (urut sesuai data).")


def menu_antrean(s):
    while True:
        tampil_menu(s, "ANTREAN PASIEN", [
            "Lihat antrean",
            "Lihat pasien berikutnya",
            "Panggil pasien berikutnya",
            "Muat antrean dari data simulasi (status Menunggu)"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 4)
        if pilih == 0:
            return
        jalankan(s, [antrean_lihat, antrean_berikutnya, antrean_panggil,
                     antrean_muat][pilih - 1])


# ---------------------------- 5. riwayat ----------------------------

def riwayat_pasien(s):
    id_pasien = v.baca_id("ID pasien: ", "P", "ID pasien")
    p = s.cari_pasien(id_pasien)
    if p is None:
        print(f"[!] Pasien {id_pasien} tidak ditemukan.")
        return
    print(f"Riwayat pemeriksaan {p.id_pasien} - {p.nama} "
          f"({len(p.riwayat)} kunjungan, urut kedatangan)")
    if len(p.riwayat) == 0:
        print("  (belum ada riwayat)")
        return
    nomor = 1
    for pm in p.riwayat:
        print(f"  {nomor}. {pm.id_pemeriksaan}  {pm.tanggal}  "
              f"{info_dokter(s, pm.id_dokter)} | {pm.keluhan} | {pm.status}")
        nomor += 1


def riwayat_detail(s):
    id_pm = v.baca_id("ID pemeriksaan (contoh PM0021): ", "PM",
                      "ID pemeriksaan", 4)
    pm = s.cari_pemeriksaan(id_pm)
    if pm is None:
        print(f"[!] Pemeriksaan {id_pm} tidak ditemukan.")
        return
    print(f"ID pemeriksaan : {pm.id_pemeriksaan}")
    print(f"Pasien         : {pm.id_pasien} - {info_pasien(s, pm.id_pasien)}")
    print(f"Dokter         : {pm.id_dokter} - {info_dokter(s, pm.id_dokter)}")
    print(f"Tanggal        : {pm.tanggal}")
    print(f"Keluhan        : {pm.keluhan}")
    print(f"Status         : {pm.status}")


def menu_riwayat(s):
    while True:
        tampil_menu(s, "RIWAYAT PEMERIKSAAN", [
            "Lihat riwayat pemeriksaan seorang pasien",
            "Lihat detail pemeriksaan berdasarkan ID"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 2)
        if pilih == 0:
            return
        jalankan(s, [riwayat_pasien, riwayat_detail][pilih - 1])


# ---------------------------- 6. ruangan ----------------------------

def tampil_daftar_ruang(s):
    print("Daftar ruang pelayanan:")
    for r in s.daftar_ruang():
        print(f"  {r.id_ruang}  {r.nama_ruang}")


def ruang_peta(s):
    print("Hubungan antar ruang (graph tidak berarah, tidak berbobot):")
    s.tampilkan_peta_ruang()


def teks_jalur(s, jalur):
    bagian = ""
    for id_ruang in jalur:
        nama = f"{id_ruang} ({s.nama_ruang(id_ruang)})"
        bagian = nama if bagian == "" else bagian + " -> " + nama
    return bagian


def ruang_jalur(s):
    tampil_daftar_ruang(s)
    asal = v.baca_id("Dari ruang (contoh R001): ", "R", "ID ruang")
    tujuan = v.baca_id("Ke ruang (contoh R010)  : ", "R", "ID ruang")
    jalur = s.jalur_tercepat(asal, tujuan)
    if len(jalur) == 0:
        print("[!] Kedua ruang tidak terhubung.")
        return
    print(f"Jalur tercepat ({len(jalur) - 1} langkah):")
    print("  " + teks_jalur(s, jalur))


def ruang_telusuri(s):
    tampil_daftar_ruang(s)
    awal = v.baca_id("Mulai dari ruang (contoh R001): ", "R", "ID ruang")
    jalur = s.telusuri_ruang(awal)
    print(f"Rute keliling seluruh ruang dari {awal} ({len(jalur)} ruang):")
    print("  " + teks_jalur(s, jalur))


def menu_ruang(s):
    while True:
        tampil_menu(s, "INFORMASI DAN PENCARIAN RUANGAN", [
            "Lihat daftar ruang dan hubungannya",
            "Cari jalur tercepat antar dua ruang",
            "Telusuri semua ruang dari satu titik awal"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 3)
        if pilih == 0:
            return
        jalankan(s, [ruang_peta, ruang_jalur, ruang_telusuri][pilih - 1])


# ---------------------------- 7. undo ----------------------------

def undo_lihat(s):
    riwayat = s.riwayat_aksi()
    print("Riwayat aksi (paling atas = aksi terakhir, yang dibatalkan lebih dulu):")
    riwayat.tampilkan()


def undo_batalkan(s):
    riwayat = s.riwayat_aksi()
    aksi = riwayat.peek()
    if aksi is None:
        print("[!] Belum ada aksi yang bisa dibatalkan.")
        return
    print(f"Aksi terakhir: {aksi}")
    if not v.konfirmasi("Batalkan aksi ini"):
        print("Dibatalkan.")
        return
    print("[OK]", s.undo())


def menu_undo(s):
    while True:
        tampil_menu(s, "PEMBATALAN / UNDO", [
            "Lihat riwayat aksi",
            "Batalkan aksi terakhir"])
        pilih = v.baca_pilihan("Pilih menu: ", 0, 2)
        if pilih == 0:
            return
        jalankan(s, [undo_lihat, undo_batalkan][pilih - 1])


# ---------------------------- utama ----------------------------

def jalankan(s, fungsi):
    """Jalankan satu fitur dengan penanganan kesalahan yang ramah."""
    try:
        fungsi(s)
    except KesalahanKlinik as e:
        print(f"[GAGAL] {e}")
    except v.InputDibatalkan:
        print("Dibatalkan.")


def main():
    s = KlinikService()
    print(GARIS)
    print(" Data simulasi dimuat:")
    print(f"   {s.jumlah_pasien()} pasien, {s.jumlah_dokter()} dokter, "
          f"{s.jumlah_pemeriksaan()} pemeriksaan.")
    try:
        while True:
            tampil_menu(s, "SISTEM MANAJEMEN PELAYANAN KLINIK", [
                "Manajemen Pasien",
                "Manajemen Dokter",
                "Pendaftaran Pemeriksaan",
                "Antrean Pasien",
                "Riwayat Pemeriksaan",
                "Informasi dan Pencarian Ruangan",
                "Pembatalan / Undo"])
            print(f"  [Pasien {s.jumlah_pasien()} | Dokter {s.jumlah_dokter()} "
                  f"| Antrean {s.jumlah_antrean()}]")
            pilih = v.baca_pilihan("Pilih menu: ", 0, 7)
            if pilih == 0:
                break
            if pilih == 3:
                jalankan(s, pendaftaran)
            else:
                {1: menu_pasien, 2: menu_dokter, 4: menu_antrean,
                 5: menu_riwayat, 6: menu_ruang, 7: menu_undo}[pilih](s)
    except (v.KeluarProgram, KeyboardInterrupt):
        print()
    print("Terima kasih. Program selesai.")


if __name__ == "__main__":
    main()
