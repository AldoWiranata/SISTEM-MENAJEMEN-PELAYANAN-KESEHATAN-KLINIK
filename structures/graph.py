import os
import sys


sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from structures.dynamic_array import DynamicArray
from structures.linked_list import LinkedList
from structures.queue_ds import Queue
from structures.stack import Stack


class Sisi:
    def __init__(self, tujuan, bobot=1):
        self.tujuan = tujuan      
        self.bobot = bobot


class Simpul:
    def __init__(self, ruang):
        self.ruang = ruang
        self.id_ruang = ruang.id_ruang
        self.tetangga = LinkedList()


class Graph:
    def __init__(self, berarah=False, berbobot=False):
        self.berarah = berarah
        self.berbobot = berbobot
        self._simpul = DynamicArray()
        self._jumlah_sisi = 0

    def jumlah_simpul(self):
        return len(self._simpul)

    def jumlah_sisi(self):
        return self._jumlah_sisi

    def jenis(self):
        arah = "berarah" if self.berarah else "tidak berarah"
        bobot = "berbobot" if self.berbobot else "tidak berbobot"
        return f"{arah}, {bobot}"

    def _indeks(self, id_ruang):
        return self._simpul.cari(id_ruang, "id_ruang")

    def tambah_simpul(self, ruang):
        if self._indeks(ruang.id_ruang) != -1:
            return False
        self._simpul.tambah(Simpul(ruang))
        return True

    def tambah_sisi(self, asal, tujuan, bobot=1):
        i = self._indeks(asal)
        j = self._indeks(tujuan)
        if i == -1 or j == -1:
            return False
        if not self.berbobot:
            bobot = 1

        simpul_asal = self._simpul.ambil(i)
        if simpul_asal.tetangga.cari(tujuan, "tujuan") is not None:
            return False

        simpul_asal.tetangga.tambah_akhir(Sisi(tujuan, bobot))
        if not self.berarah and asal != tujuan:
            simpul_tujuan = self._simpul.ambil(j)
            simpul_tujuan.tetangga.tambah_akhir(Sisi(asal, bobot))
        self._jumlah_sisi += 1
        return True

    def _buat_penanda(self):
        penanda = DynamicArray()
        for _ in range(len(self._simpul)):
            penanda.tambah(False)
        return penanda

    def bfs(self, awal):
        mulai = self._indeks(awal)
        if mulai == -1:
            return None

        dikunjungi = self._buat_penanda()
        hasil = DynamicArray()
        antrean = Queue()

        dikunjungi.ubah(mulai, True)
        antrean.enqueue(awal)

        while not antrean.kosong():
            id_sekarang = antrean.dequeue()
            hasil.tambah(id_sekarang)
            simpul = self._simpul.ambil(self._indeks(id_sekarang))
            for sisi in simpul.tetangga:
                k = self._indeks(sisi.tujuan)
                if not dikunjungi.ambil(k):
                    dikunjungi.ubah(k, True)
                    antrean.enqueue(sisi.tujuan)
        return hasil

    def dfs(self, awal):
        if self._indeks(awal) == -1:
            return None

        dikunjungi = self._buat_penanda()
        hasil = DynamicArray()
        tumpukan = Stack()
        tumpukan.push(awal)

        while not tumpukan.kosong():
            id_sekarang = tumpukan.pop()
            i = self._indeks(id_sekarang)
            if dikunjungi.ambil(i):
                continue
            dikunjungi.ubah(i, True)
            hasil.tambah(id_sekarang)

            simpul = self._simpul.ambil(i)
            tetangga = DynamicArray()
            for sisi in simpul.tetangga:
                tetangga.tambah(sisi.tujuan)
            for k in range(len(tetangga) - 1, -1, -1):
                tumpukan.push(tetangga.ambil(k))
        return hasil

    def jalur_terpendek(self, awal, tujuan):
        """Minggu 3: jalur dengan jumlah sisi paling sedikit (memakai BFS).
        None = salah satu simpul tidak ada; array kosong = tidak terhubung."""
        mulai = self._indeks(awal)
        akhir = self._indeks(tujuan)
        if mulai == -1 or akhir == -1:
            return None

        dikunjungi = self._buat_penanda()
        induk = DynamicArray()          # induk[k] = simpul asal penemu k
        for _ in range(len(self._simpul)):
            induk.tambah(-1)
        antrean = Queue()
        dikunjungi.ubah(mulai, True)
        antrean.enqueue(awal)
        ketemu = (mulai == akhir)

        while not antrean.kosong() and not ketemu:
            id_sekarang = antrean.dequeue()
            i = self._indeks(id_sekarang)
            for sisi in self._simpul.ambil(i).tetangga:
                k = self._indeks(sisi.tujuan)
                if not dikunjungi.ambil(k):
                    dikunjungi.ubah(k, True)
                    induk.ubah(k, i)
                    antrean.enqueue(sisi.tujuan)
                    if k == akhir:
                        ketemu = True
                        break

        hasil = DynamicArray()
        if not ketemu:
            return hasil
        tumpukan = Stack()              # susun mundur, lalu dibalik oleh Stack
        k = akhir
        while k != -1:
            tumpukan.push(self._simpul.ambil(k).id_ruang)
            k = induk.ambil(k)
        while not tumpukan.kosong():
            hasil.tambah(tumpukan.pop())
        return hasil

    def tampilkan(self):
        for simpul in self._simpul:
            daftar = ""
            for sisi in simpul.tetangga:
                teks = sisi.tujuan
                if self.berbobot:
                    teks += f"({sisi.bobot})"
                daftar = teks if daftar == "" else daftar + ", " + teks
            if daftar == "":
                daftar = "(tidak ada)"
            print(f"  {simpul.id_ruang} ({simpul.ruang.nama_ruang}) : {daftar}")

if __name__ == "__main__":
    from models.ruang import Ruang

    r1 = Ruang("R001", "Pendaftaran")
    r2 = Ruang("R002", "Ruang Tunggu")
    r3 = Ruang("R003", "Poli Umum")
    r4 = Ruang("R004", "Poli Gigi")
    r5 = Ruang("R005", "Laboratorium")
    r6 = Ruang("R006", "Apotek")

    def urut(hasil):
        return " -> ".join(hasil)

    def info(g):
        print(f"Jenis: {g.jenis()} | simpul = {g.jumlah_simpul()}, "
              f"sisi = {g.jumlah_sisi()}")
        print("Adjacency list:")
        g.tampilkan()

    print("=== Graph utama: ruang pelayanan klinik ===")
    g = Graph(berarah=False, berbobot=False)
    for r in [r1, r2, r3, r4, r5, r6]:
        g.tambah_simpul(r)
    g.tambah_sisi("R001", "R002")
    g.tambah_sisi("R002", "R003")
    g.tambah_sisi("R002", "R004")
    g.tambah_sisi("R003", "R005")
    g.tambah_sisi("R004", "R005")
    g.tambah_sisi("R005", "R006")
    info(g)

    print()
    print("BFS dari R001:", urut(g.bfs("R001")))
    print("DFS dari R001:", urut(g.dfs("R001")))
    print("BFS dari R006:", urut(g.bfs("R006")))
    print("DFS dari R006:", urut(g.dfs("R006")))
    print("BFS dari R999 (tidak ada):",
          "simpul tidak ditemukan" if g.bfs("R999") is None else "?")
    print("Sisi duplikat R001-R002:", g.tambah_sisi("R001", "R002"))
    print("Sisi ke R999 (tidak ada):", g.tambah_sisi("R001", "R999"))

    print("\n=== Variasi 1: tidak berarah, berbobot (jarak antar ruang, meter) ===")
    g1 = Graph(berarah=False, berbobot=True)
    for r in [r1, r2, r3]:
        g1.tambah_simpul(r)
    g1.tambah_sisi("R001", "R002", 10)
    g1.tambah_sisi("R002", "R003", 25)
    g1.tambah_sisi("R001", "R003", 40)
    info(g1)

    print("\n=== Variasi 2: berarah, tidak berbobot (alur pasien) ===")
    g2 = Graph(berarah=True, berbobot=False)
    for r in [r1, r2, r3, r5, r6]:
        g2.tambah_simpul(r)
    g2.tambah_sisi("R001", "R002")
    g2.tambah_sisi("R002", "R003")
    g2.tambah_sisi("R003", "R005")
    g2.tambah_sisi("R005", "R006")
    info(g2)
    print("BFS dari R001:", urut(g2.bfs("R001")))
    print("BFS dari R006:", urut(g2.bfs("R006")))

    print("\n=== Variasi 3: berarah, berbobot (jarak satu arah, meter) ===")
    g3 = Graph(berarah=True, berbobot=True)
    for r in [r1, r2, r3]:
        g3.tambah_simpul(r)
    g3.tambah_sisi("R001", "R002", 10)
    g3.tambah_sisi("R002", "R003", 25)
    g3.tambah_sisi("R003", "R001", 40)
    info(g3)
    print("BFS dari R001:", urut(g3.bfs("R001")))
    print("BFS dari R003:", urut(g3.bfs("R003")))