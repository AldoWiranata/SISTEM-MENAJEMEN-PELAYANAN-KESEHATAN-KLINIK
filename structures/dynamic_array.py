class DynamicArray:
    def __init__(self, kapasitas_awal=4):
        if kapasitas_awal < 1:
            kapasitas_awal = 1
        self._kapasitas = kapasitas_awal
        self._ukuran = 0
        self._data = [None] * self._kapasitas

    def __len__(self):
        return self._ukuran

    def kapasitas(self):
        return self._kapasitas

    def kosong(self):
        return self._ukuran == 0

    def _cek_indeks(self, indeks):
        if indeks < 0 or indeks >= self._ukuran:
            raise IndexError(
                f"Indeks {indeks} di luar jangkauan (ukuran={self._ukuran})")

    def _resize(self, kapasitas_baru):
        data_baru = [None] * kapasitas_baru
        for i in range(self._ukuran):
            data_baru[i] = self._data[i]
        self._data = data_baru
        self._kapasitas = kapasitas_baru

    def tambah(self, item):
        if self._ukuran == self._kapasitas:
            self._resize(self._kapasitas * 2)
        self._data[self._ukuran] = item
        self._ukuran += 1

    def sisipkan(self, indeks, item):
        if indeks < 0 or indeks > self._ukuran:
            raise IndexError(
                f"Indeks {indeks} di luar jangkauan (ukuran={self._ukuran})")
        if self._ukuran == self._kapasitas:
            self._resize(self._kapasitas * 2)
        for i in range(self._ukuran, indeks, -1):
            self._data[i] = self._data[i - 1]
        self._data[indeks] = item
        self._ukuran += 1

    def ambil(self, indeks):
        self._cek_indeks(indeks)
        return self._data[indeks]

    def ubah(self, indeks, item_baru):
        self._cek_indeks(indeks)
        self._data[indeks] = item_baru

    def hapus(self, indeks):
        self._cek_indeks(indeks)
        item = self._data[indeks]
        for i in range(indeks, self._ukuran - 1):
            self._data[i] = self._data[i + 1]
        self._data[self._ukuran - 1] = None
        self._ukuran -= 1
        return item

    def cari(self, nilai, atribut=None):
        for i in range(self._ukuran):
            elemen = self._data[i]
            if atribut is not None:
                elemen = getattr(elemen, atribut)
            if elemen == nilai:
                return i
        return -1

    def __getitem__(self, indeks):
        return self.ambil(indeks)

    def __iter__(self):
        for i in range(self._ukuran):
            yield self._data[i]

    def tampilkan(self):
        print(f"Ukuran={self._ukuran}, Kapasitas={self._kapasitas}")
        if self._ukuran == 0:
            print("  (kosong)")
        for i in range(self._ukuran):
            print(f"  [{i}] {self._data[i]}")

if __name__ == "__main__":
    arr = DynamicArray(2)
    print("Kapasitas awal:", arr.kapasitas())

    for huruf in ["A", "B", "C", "D", "E"]:
        arr.tambah(huruf)
        print(f"tambah {huruf} -> ukuran={len(arr)}, "
              f"kapasitas={arr.kapasitas()}")

    print("\nSisipkan X di indeks 1, ubah indeks 0 jadi Z:")
    arr.sisipkan(1, "X")
    arr.ubah(0, "Z")
    arr.tampilkan()

    print("\nHapus indeks 2:", arr.hapus(2))
    arr.tampilkan()

    print("\nCari 'D' ->", arr.cari("D"))
    print("Cari 'Q' ->", arr.cari("Q"))

    try:
        arr.ambil(10)
    except IndexError as e:
        print("Error tertangkap:", e)