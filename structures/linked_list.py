class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.kepala = None
        self.ekor = None
        self._ukuran = 0

    def __len__(self):
        return self._ukuran

    def kosong(self):
        return self._ukuran == 0

    def tambah_awal(self, data):
        node = Node(data)
        node.next = self.kepala
        self.kepala = node
        if self.ekor is None:
            self.ekor = node
        self._ukuran += 1

    def tambah_akhir(self, data):
        node = Node(data)
        if self.kepala is None:
            self.kepala = node
            self.ekor = node
        else:
            self.ekor.next = node
            self.ekor = node
        self._ukuran += 1

    def cari(self, nilai, atribut=None):
        saat_ini = self.kepala
        while saat_ini is not None:
            elemen = saat_ini.data
            if atribut is not None:
                elemen = getattr(elemen, atribut)
            if elemen == nilai:
                return saat_ini.data
            saat_ini = saat_ini.next
        return None

    def hapus(self, nilai, atribut=None):
        sebelum = None
        saat_ini = self.kepala
        while saat_ini is not None:
            elemen = saat_ini.data
            if atribut is not None:
                elemen = getattr(elemen, atribut)
            if elemen == nilai:
                if sebelum is None:            
                    self.kepala = saat_ini.next
                else:
                    sebelum.next = saat_ini.next
                if saat_ini is self.ekor:      
                    self.ekor = sebelum
                self._ukuran -= 1
                return True
            sebelum = saat_ini
            saat_ini = saat_ini.next
        return False

    def __iter__(self):
        saat_ini = self.kepala
        while saat_ini is not None:
            yield saat_ini.data
            saat_ini = saat_ini.next

    def tampilkan(self):
        if self.kepala is None:
            print("  (kosong)")
            return
        nomor = 1
        for data in self:
            print(f"  {nomor}. {data}")
            nomor += 1

if __name__ == "__main__":
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from models.pemeriksaan import Pemeriksaan

    riwayat = LinkedList()
    riwayat.tambah_akhir(Pemeriksaan("PM001", "P001", "D001", "2026-01-10", "Demam", "Selesai"))
    riwayat.tambah_akhir(Pemeriksaan("PM002", "P001", "D002", "2026-01-17", "Batuk", "Selesai"))
    riwayat.tambah_akhir(Pemeriksaan("PM003", "P001", "D001", "2026-01-24", "Kontrol", "Menunggu"))
    riwayat.tambah_awal(Pemeriksaan("PM000", "P001", "D003", "2026-01-03", "Pusing", "Selesai"))

    print("Traversal (jumlah =", len(riwayat), "):")
    riwayat.tampilkan()

    print("\nCari PM002 ->", riwayat.cari("PM002", "id_pemeriksaan"))
    print("Cari PM999 ->", riwayat.cari("PM999", "id_pemeriksaan"))

    print("\nHapus PM000 (kepala):", riwayat.hapus("PM000", "id_pemeriksaan"))
    print("Hapus PM003 (ekor):", riwayat.hapus("PM003", "id_pemeriksaan"))
    print("Hapus PM999 (tidak ada):", riwayat.hapus("PM999", "id_pemeriksaan"))

    print("\nIsi setelah penghapusan (jumlah =", len(riwayat), "):")
    riwayat.tampilkan()