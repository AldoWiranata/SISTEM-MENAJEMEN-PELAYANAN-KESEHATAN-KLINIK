class NodeQueue:
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    def __init__(self):
        self.depan = None
        self.belakang = None
        self._ukuran = 0

    def __len__(self):
        return self._ukuran

    def kosong(self):
        return self._ukuran == 0

    def enqueue(self, data):
        node = NodeQueue(data)
        if self.belakang is None:
            self.depan = node
            self.belakang = node
        else:
            self.belakang.next = node
            self.belakang = node
        self._ukuran += 1

    def dequeue(self):
        if self.depan is None:
            return None
        data = self.depan.data
        self.depan = self.depan.next
        if self.depan is None:
            self.belakang = None
        self._ukuran -= 1
        return data

    def front(self):
        if self.depan is None:
            return None
        return self.depan.data

    def __iter__(self):
        """Telusuri isi antrean dari depan ke belakang."""
        saat_ini = self.depan
        while saat_ini is not None:
            yield saat_ini.data
            saat_ini = saat_ini.next

    def contains(self, nilai, atribut=None):
        """True jika ada elemen yang sama dengan nilai (atau atributnya)."""
        for data in self:
            elemen = data
            if atribut is not None:
                elemen = getattr(data, atribut)
            if elemen == nilai:
                return True
        return False

    def tampilkan(self):
        if self.depan is None:
            print("  (antrean kosong)")
            return
        nomor = 1
        for data in self:
            penanda = "  <- depan" if nomor == 1 else ""
            print(f"  {nomor}. {data}{penanda}")
            nomor += 1


if __name__ == "__main__":
    antrean = Queue()
    print("Kosong?", antrean.kosong())

    for pasien in ["Pasien P001", "Pasien P002", "Pasien P003"]:
        antrean.enqueue(pasien)
        print("enqueue:", pasien)

    print("\nIsi antrean (jumlah =", len(antrean), "):")
    antrean.tampilkan()

    print("\nAda 'Pasien P002'?", antrean.contains("Pasien P002"))
    print("Ada 'Pasien P999'?", antrean.contains("Pasien P999"))

    print("\nFront:", antrean.front())
    print("Dequeue:", antrean.dequeue(), "(yang datang pertama dilayani dulu -> FIFO)")
    print("Dequeue:", antrean.dequeue())

    print("\nIsi setelah 2x dequeue (jumlah =", len(antrean), "):")
    antrean.tampilkan()

    print("\nDequeue:", antrean.dequeue())
    print("Dequeue saat kosong:", antrean.dequeue())
    print("Front saat kosong:", antrean.front())