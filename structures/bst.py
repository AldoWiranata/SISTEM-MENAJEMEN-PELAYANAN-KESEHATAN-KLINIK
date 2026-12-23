import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from structures.stack import Stack
from structures.queue_ds import Queue
from structures.dynamic_array import DynamicArray


class NodeBST:
    def __init__(self, data):
        self.data = data
        self.kiri = None
        self.kanan = None


class BST:
    def __init__(self, atribut="id_pasien"):
        self.akar = None
        self.atribut = atribut
        self._ukuran = 0

    def __len__(self):
        return self._ukuran

    def kosong(self):
        return self._ukuran == 0

    def _key(self, data):
        return getattr(data, self.atribut)

    def sisip(self, data):
        key = self._key(data)
        baru = NodeBST(data)

        if self.akar is None:
            self.akar = baru
            self._ukuran += 1
            return True

        saat_ini = self.akar
        while True:
            key_node = self._key(saat_ini.data)
            if key == key_node:
                return False
            if key < key_node:
                if saat_ini.kiri is None:
                    saat_ini.kiri = baru
                    break
                saat_ini = saat_ini.kiri
            else:
                if saat_ini.kanan is None:
                    saat_ini.kanan = baru
                    break
                saat_ini = saat_ini.kanan

        self._ukuran += 1
        return True

    def cari(self, key):
        saat_ini = self.akar
        while saat_ini is not None:
            key_node = self._key(saat_ini.data)
            if key == key_node:
                return saat_ini.data
            if key < key_node:
                saat_ini = saat_ini.kiri
            else:
                saat_ini = saat_ini.kanan
        return None

    def hapus(self, key):
        induk = None
        saat_ini = self.akar
        while saat_ini is not None and self._key(saat_ini.data) != key:
            induk = saat_ini
            if key < self._key(saat_ini.data):
                saat_ini = saat_ini.kiri
            else:
                saat_ini = saat_ini.kanan

        if saat_ini is None:
            return False

        if saat_ini.kiri is not None and saat_ini.kanan is not None:
            induk_s = saat_ini
            successor = saat_ini.kanan
            while successor.kiri is not None:
                induk_s = successor
                successor = successor.kiri
            saat_ini.data = successor.data
            induk = induk_s
            saat_ini = successor

        anak = saat_ini.kiri if saat_ini.kiri is not None else saat_ini.kanan

        if induk is None:
            self.akar = anak
        elif induk.kiri is saat_ini:
            induk.kiri = anak
        else:
            induk.kanan = anak

        self._ukuran -= 1
        return True

    def preorder(self):
        hasil = DynamicArray()
        if self.akar is None:
            return hasil
        tumpukan = Stack()
        tumpukan.push(self.akar)
        while not tumpukan.kosong():
            node = tumpukan.pop()
            hasil.tambah(node.data)
            if node.kanan is not None:
                tumpukan.push(node.kanan)
            if node.kiri is not None:
                tumpukan.push(node.kiri)
        return hasil

    def inorder(self):
        hasil = DynamicArray()
        tumpukan = Stack()
        saat_ini = self.akar
        while saat_ini is not None or not tumpukan.kosong():
            while saat_ini is not None:
                tumpukan.push(saat_ini)
                saat_ini = saat_ini.kiri
            saat_ini = tumpukan.pop()
            hasil.tambah(saat_ini.data)
            saat_ini = saat_ini.kanan
        return hasil

    def postorder(self):
        hasil = DynamicArray()
        if self.akar is None:
            return hasil
        stack1 = Stack()
        stack2 = Stack()
        stack1.push(self.akar)
        while not stack1.kosong():
            node = stack1.pop()
            stack2.push(node)
            if node.kiri is not None:
                stack1.push(node.kiri)
            if node.kanan is not None:
                stack1.push(node.kanan)
        while not stack2.kosong():
            hasil.tambah(stack2.pop().data)
        return hasil

    def tinggi(self):
        if self.akar is None:
            return 0
        antrean = Queue()
        antrean.enqueue(self.akar)
        tinggi = 0
        while not antrean.kosong():
            jumlah_level = len(antrean)
            for _ in range(jumlah_level):
                node = antrean.dequeue()
                if node.kiri is not None:
                    antrean.enqueue(node.kiri)
                if node.kanan is not None:
                    antrean.enqueue(node.kanan)
            tinggi += 1
        return tinggi

    def tampilkan_bentuk(self, maks_level=None):
        """Cetak bentuk tree menyamping (akar di kiri, anak kanan di atas).
        maks_level membatasi kedalaman yang dicetak (None = semua level)."""
        if self.akar is None:
            print("  (tree kosong)")
            return
        tumpukan = Stack()
        saat_ini = self.akar
        level = 0
        while saat_ini is not None or not tumpukan.kosong():
            while saat_ini is not None and (maks_level is None
                                            or level <= maks_level):
                tumpukan.push((saat_ini, level))
                saat_ini = saat_ini.kanan
                level += 1
            if tumpukan.kosong():
                break
            saat_ini, level = tumpukan.pop()
            print("    " * level + str(self._key(saat_ini.data)))
            saat_ini = saat_ini.kiri
            level += 1


if __name__ == "__main__":
    from models.pasien import Pasien

    def buat(id_pasien):
        return Pasien(id_pasien, "Pasien " + id_pasien[-3:], 30,
                      "Alamat simulasi", "0811-0000-0000")

    def ids(hasil):
        return " ".join(p.id_pasien for p in hasil)

    urutan = ["P004", "P002", "P006", "P001", "P003", "P005", "P007"]
    pohon = BST()
    for i in urutan:
        pohon.sisip(buat(i))

    print("=== BST seimbang (urutan sisip:", " ".join(urutan), ") ===")
    print(f"Jumlah = {len(pohon)}, tinggi = {pohon.tinggi()}")
    print("Bentuk tree (akar di kiri, anak kanan di atas):")
    pohon.tampilkan_bentuk()

    print("\nPreorder  :", ids(pohon.preorder()))
    print("Inorder   :", ids(pohon.inorder()))
    print("Postorder :", ids(pohon.postorder()))

    print("\nCari P005 ->", pohon.cari("P005"))
    print("Cari P999 ->", pohon.cari("P999"))
    print("Sisip P004 lagi (duplikat) ->", pohon.sisip(buat("P004")))

    print("\nHapus P001 (daun)           :", pohon.hapus("P001"))
    print("Hapus P002 (satu anak)      :", pohon.hapus("P002"))
    print("Hapus P004 (akar, dua anak) :", pohon.hapus("P004"))
    print("Hapus P999 (tidak ada)      :", pohon.hapus("P999"))
    print("Inorder setelah hapus :", ids(pohon.inorder()))
    print(f"Jumlah = {len(pohon)}, tinggi = {pohon.tinggi()}")
    pohon.tampilkan_bentuk()

    print("\n=== BST miring (sisip P001 sampai P007 berurutan naik) ===")
    miring = BST()
    for n in range(1, 8):
        miring.sisip(buat(f"P{n:03d}"))
    print(f"Jumlah = {len(miring)}, tinggi = {miring.tinggi()}")
    miring.tampilkan_bentuk()
    print("Inorder   :", ids(miring.inorder()))
    print("Postorder :", ids(miring.postorder()))
    print("Tree miring seperti linked list: mencari P007 harus melewati "
          "semua node (O(n)),")
    print("sedangkan tree seimbang hanya perlu sekitar log2(n) langkah.")