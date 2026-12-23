class Dokter:
    def __init__(self, id_dokter, nama, spesialisasi):
        self.id_dokter = id_dokter
        self.nama = nama
        self.spesialisasi = spesialisasi

    def __str__(self):
        return f"[{self.id_dokter}] {self.nama} | {self.spesialisasi}"