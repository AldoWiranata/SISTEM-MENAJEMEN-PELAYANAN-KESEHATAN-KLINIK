class Ruang:
    def __init__(self, id_ruang, nama_ruang):
        self.id_ruang = id_ruang
        self.nama_ruang = nama_ruang

    def __str__(self):
        return f"[{self.id_ruang}] {self.nama_ruang}"