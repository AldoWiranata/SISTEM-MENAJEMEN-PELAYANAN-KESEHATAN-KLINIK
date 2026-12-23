class Pemeriksaan:
    def __init__(self, id_pemeriksaan, id_pasien, id_dokter,
                 tanggal, keluhan, status):
        self.id_pemeriksaan = id_pemeriksaan
        self.id_pasien = id_pasien
        self.id_dokter = id_dokter
        self.tanggal = tanggal
        self.keluhan = keluhan
        self.status = status

    def __str__(self):
        return (f"[{self.id_pemeriksaan}] Pasien {self.id_pasien} -> "
                f"Dokter {self.id_dokter} | {self.tanggal} | "
                f"{self.keluhan} | {self.status}")