# Sistem Manajemen Pelayanan Kesehatan Klinik

Proyek UAS Struktur Data (PIF251315) - Studi Kasus 2 (Kelompok 2)
UIN Sultan Syarif Kasim Riau - Teknik Informatika - Tahun Akademik 2025/2026

## Deskripsi
Aplikasi CLI (Python, OOP) untuk mengelola pasien, dokter, pendaftaran
pemeriksaan, antrean pasien, riwayat kunjungan, pembatalan aksi (undo), dan
informasi hubungan antar-ruang pelayanan. Semua struktur data dibuat sendiri
(tanpa dict/set bawaan Python sebagai pengganti) dan dipakai langsung oleh fitur.
Seluruh data adalah data simulasi (fiktif).

## Anggota Kelompok
| Nama | NIM | Peran |
|------|-----|-------|
| (isi) | (isi) | (isi) |

## Kebutuhan
- Python 3.10 atau lebih baru (diuji dengan Python 3.12). Tidak perlu library tambahan.
- Opsional: `matplotlib` hanya untuk membuat grafik pada `benchmark.py`
  (`pip install matplotlib`).

## Cara Menjalankan (Windows, VS Code)
Buka folder proyek (yang langsung berisi `main.py`) di VS Code, buka Terminal
(Ctrl + `), lalu:

```
python main.py                    # menjalankan aplikasi
python tests/uji_aplikasi.py      # pengujian otomatis
python benchmark.py               # pengukuran waktu dan memori (10-60 detik)
python benchmark.py --cepat       # versi singkat (100 dan 1000 data)
```
Bila perintah `python` tidak dikenali, coba `py main.py`.
Mengetik `batal` pada isian mana pun membatalkan fitur yang sedang berjalan.

Demo masing-masing struktur data (dari folder proyek):
```
python structures/dynamic_array.py     python structures/linked_list.py
python structures/stack.py             python structures/queue_ds.py
python structures/bst.py               python structures/hash_table.py
python structures/graph.py             python utils/dataset.py
```

## Menu Aplikasi dan Struktur Data
| Menu | Fitur | Struktur data |
|------|-------|---------------|
| 1. Manajemen Pasien | tambah, cari ID, cari nama, daftar urut ID, ubah, hapus | Dynamic Array + BST (kunci ID Pasien); daftar urut = inorder |
| 2. Manajemen Dokter | tambah, cari ID, cari spesialisasi, daftar, hapus, kondisi tabel | Dynamic Array + Hash Table (kunci ID Dokter) |
| 3. Pendaftaran Pemeriksaan | daftar pasien ke dokter | BST, Hash Table, Linked List, Queue, Stack |
| 4. Antrean Pasien | lihat, berikutnya, panggil, muat dari data | Queue (FIFO) |
| 5. Riwayat Pemeriksaan | riwayat per pasien, detail per ID | Linked List per pasien, BST pemeriksaan |
| 6. Ruangan | peta, jalur tercepat, telusur semua ruang | Graph tidak berarah tidak berbobot; BFS dan DFS |
| 7. Undo | lihat riwayat aksi, batalkan aksi terakhir | Stack (LIFO) |

## Struktur Folder
```
Klinik/
|-- main.py                  menu CLI
|-- benchmark.py             pengukuran waktu dan memori
|-- data/                    CSV dataset simulasi (120 pasien, 100 dokter, 10 ruang,
|                            300 pemeriksaan, 12 jalur) + generate_data.py
|-- models/                  Pasien, Dokter, Pemeriksaan, Ruang, Jalur, Aksi
|-- structures/              7 struktur data buatan sendiri
|-- services/klinik_service.py   logika aplikasi (penghubung struktur data)
|-- utils/                   dataset.py (pembaca CSV), validasi.py (validasi input)
`-- tests/uji_aplikasi.py    pengujian otomatis
```

## Catatan
- Data ada di memori selama program berjalan (tidak disimpan kembali ke CSV).
- Jangan menjalankan ulang `data/generate_data.py` kecuali perlu: perintah itu
  menimpa file CSV pasien, dokter, ruang, dan pemeriksaan.
