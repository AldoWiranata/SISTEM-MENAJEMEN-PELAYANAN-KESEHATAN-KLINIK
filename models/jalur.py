class Jalur:
    """Satu jalur (lorong) antara dua ruang pelayanan."""

    def __init__(self, asal, tujuan):
        self.asal = asal
        self.tujuan = tujuan

    def __str__(self):
        return f"{self.asal} - {self.tujuan}"
