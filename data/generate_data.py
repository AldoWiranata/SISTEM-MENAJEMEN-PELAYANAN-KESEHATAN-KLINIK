"""
data/generate_data.py
Membuat dataset simulasi (CSV) untuk aplikasi klinik. Semua data fiktif.

Jalankan dari folder klinik:   python data/generate_data.py

==================== BAGIAN 1: ISI DATA (BOLEH DIUBAH) ====================
Daftar nama, spesialisasi, keluhan, dan nama ruang di bawah ini boleh
diganti sesuai selera. Aturan agar program tetap aman:
  - Nama hanya huruf, spasi, titik, apostrof, tanda hubung (tanpa angka).
  - Daftar boleh ditambah/dikurangi, tapi jangan dikosongkan.
  - Daftar RUANG harus tetap berisi TEPAT 10 nama (R001 sampai R010),
    karena hubungan antar ruang (data/jalur.csv) memakai ID itu.
  - Isi STATUS jangan diganti (dipakai sebagai contoh status pemeriksaan).
  - Setelah mengubah, jalankan ulang file ini lalu jalankan program lagi.
===========================================================================
"""

import csv
import os
import random
from datetime import date, timedelta

NAMA_DEPAN = ["Budi", "Siti", "Andi", "Rina", "Dewi", "Agus", "Wati", "Joko",
              "Putri", "Eko", "Fitri", "Hadi", "Lestari", "Rudi", "Sari",
              "Bayu", "Nanda", "Tono", "Yuni", "Zaki"]
NAMA_BELAKANG = ["Santoso", "Aminah", "Pratama", "Wijaya", "Hartono", "Lestari",
                 "Saputra", "Rahayu", "Kurniawan", "Utami", "Hidayat", "Wulandari",
                 "Nugroho", "Susanti", "Firmansyah"]
SPESIALISASI = ["Umum", "Gigi", "Anak", "Jantung", "Mata", "THT", "Kulit",
                "Saraf", "Penyakit Dalam", "Kandungan"]
KELUHAN = ["Demam", "Batuk", "Pusing", "Sakit perut", "Sakit gigi", "Flu",
           "Nyeri sendi", "Sesak napas", "Mual", "Kontrol rutin"]
RUANG = ["Pendaftaran", "Ruang Tunggu", "Poli Umum", "Poli Gigi", "Poli Anak",
         "Laboratorium", "Apotek", "Ruang Tindakan", "Kasir", "Ruang Rawat"]
STATUS = ["Selesai", "Menunggu", "Dibatalkan"]

# Pola alamat dan kontak simulasi (n = nomor urut pasien, 1 sampai 120).
# Boleh diubah polanya, tapi pastikan kontak berisi 8-15 angka.
def buat_alamat():
    return f"Jl. Simulasi No. {random.randint(1, 99)}"


def buat_kontak(n):
    return f"0811-0000-{n:04d}"


# ===================== BAGIAN 2: JUMLAH DATA (JANGAN DIUBAH) ================
# Jumlah ini dipakai untuk syarat tugas (minimal 100 record) dan hasil
# pengujian/benchmark. Jangan diubah tanpa alasan.
JUMLAH_PASIEN = 120
JUMLAH_DOKTER = 100
JUMLAH_PEMERIKSAAN = 300
SEED = 42
# ===========================================================================

FOLDER = os.path.dirname(os.path.abspath(__file__))


def buat_nama():
    return random.choice(NAMA_DEPAN) + " " + random.choice(NAMA_BELAKANG)


def tulis_csv(nama_file, judul_kolom, baris):
    path = os.path.join(FOLDER, nama_file)
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f)
        penulis.writerow(judul_kolom)
        penulis.writerows(baris)
    print(f"{nama_file}: {len(baris)} record")


def main():
    random.seed(SEED)

    pasien = []
    for n in range(1, JUMLAH_PASIEN + 1):
        nama = buat_nama()
        umur = random.randint(1, 90)
        alamat = buat_alamat()
        pasien.append([f"P{n:03d}", nama, umur, alamat, buat_kontak(n)])
    random.shuffle(pasien)      # urutan diacak agar BST tidak miring
    tulis_csv("pasien.csv",
              ["id_pasien", "nama", "umur", "alamat", "kontak"], pasien)

    dokter = []
    for n in range(1, JUMLAH_DOKTER + 1):
        dokter.append([f"D{n:03d}", "dr. " + buat_nama(),
                       random.choice(SPESIALISASI)])
    tulis_csv("dokter.csv", ["id_dokter", "nama", "spesialisasi"], dokter)

    ruang = []
    for n, nama in enumerate(RUANG, start=1):
        ruang.append([f"R{n:03d}", nama])
    tulis_csv("ruang.csv", ["id_ruang", "nama_ruang"], ruang)

    id_pasien = [p[0] for p in pasien]
    id_dokter = [d[0] for d in dokter]
    awal = date(2026, 1, 1)
    pemeriksaan = []
    for n in range(1, JUMLAH_PEMERIKSAAN + 1):
        tanggal = awal + timedelta(days=random.randint(0, 120))
        pemeriksaan.append([f"PM{n:04d}", random.choice(id_pasien),
                            random.choice(id_dokter), tanggal.isoformat(),
                            random.choice(KELUHAN), random.choice(STATUS)])
    pemeriksaan.sort(key=lambda baris: baris[3])
    tulis_csv("pemeriksaan.csv",
              ["id_pemeriksaan", "id_pasien", "id_dokter",
               "tanggal", "keluhan", "status"], pemeriksaan)


if __name__ == "__main__":
    main()