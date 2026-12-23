from structures.linked_list import LinkedList


class Pasien:
    def __init__(self, id_pasien, nama, umur, alamat, kontak):
        self.id_pasien = id_pasien
        self.nama = nama
        self.umur = umur
        self.alamat = alamat      
        self.kontak = kontak      
        # Minggu 3: riwayat pemeriksaan pasien ini (Linked List).
        # Dengan begini riwayat pasien langsung ditemukan setelah pasien
        # dicari di BST, tanpa menyaring seluruh data pemeriksaan.
        self.riwayat = LinkedList()

    def __str__(self):
        return (f"[{self.id_pasien}] {self.nama} | {self.umur} th | "
                f"{self.alamat} | {self.kontak}")
