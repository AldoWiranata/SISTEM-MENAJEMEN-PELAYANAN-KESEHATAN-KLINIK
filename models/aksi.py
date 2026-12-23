class Aksi:
    """Catatan satu aksi pelayanan yang bisa dibatalkan (disimpan di Stack)."""

    def __init__(self, jenis, data, keterangan):
        self.jenis = jenis            # nama aksi, dipakai untuk memilih cara undo
        self.data = data              # objek yang terkena aksi
        self.keterangan = keterangan  # teks ringkas untuk ditampilkan

    def __str__(self):
        return f"{self.jenis}: {self.keterangan}"
