class NodeStack:
    def __init__(self, data):
        self.data = data
        self.bawah = None   


class Stack:
    def __init__(self):
        self.atas = None
        self._ukuran = 0

    def __len__(self):
        return self._ukuran

    def kosong(self):
        return self._ukuran == 0

    def push(self, data):
        node = NodeStack(data)
        node.bawah = self.atas
        self.atas = node
        self._ukuran += 1

    def pop(self):
        if self.atas is None:
            return None
        data = self.atas.data
        self.atas = self.atas.bawah
        self._ukuran -= 1
        return data

    def peek(self):
        if self.atas is None:
            return None
        return self.atas.data

    def tampilkan(self):
        if self.atas is None:
            print("  (stack kosong)")
            return
        saat_ini = self.atas
        nomor = 1
        while saat_ini is not None:
            penanda = "  <- atas" if nomor == 1 else ""
            print(f"  {nomor}. {saat_ini.data}{penanda}")
            saat_ini = saat_ini.bawah
            nomor += 1

if __name__ == "__main__":
    riwayat = Stack()
    print("Kosong?", riwayat.kosong())

    for aksi in ["Daftar pasien P001", "Antre pasien P001", "Periksa pasien P001"]:
        riwayat.push(aksi)
        print("push:", aksi)

    print("\nIsi stack (jumlah =", len(riwayat), "):")
    riwayat.tampilkan()

    print("\nPeek:", riwayat.peek())
    print("Pop :", riwayat.pop(), "(aksi terakhir dibatalkan lebih dulu -> LIFO)")
    print("Pop :", riwayat.pop())

    print("\nIsi setelah 2x pop (jumlah =", len(riwayat), "):")
    riwayat.tampilkan()

    print("\nPop :", riwayat.pop())
    print("Pop saat kosong:", riwayat.pop())
    print("Peek saat kosong:", riwayat.peek())