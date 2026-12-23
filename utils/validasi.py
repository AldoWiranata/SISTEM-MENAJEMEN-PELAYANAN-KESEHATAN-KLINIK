"""
utils/validasi.py
Validasi input pengguna. Fungsi valid_* murni (tanpa input/print) supaya
mudah diuji. Fungsi baca_* mengulang pertanyaan sampai input benar.
Mengetik 'batal' pada isian mana pun membatalkan fitur yang sedang berjalan.
"""

ANGKA = "0123456789"


class KeluarProgram(Exception):
    """Dilempar saat input habis (Ctrl+Z / Ctrl+D) agar program berhenti rapi."""


class InputDibatalkan(Exception):
    """Dilempar saat pengguna mengetik 'batal'."""


# ---------- fungsi murni (dipakai juga oleh pengujian) ----------

def semua_dalam(teks, karakter_boleh):
    for c in teks:
        if c not in karakter_boleh:
            return False
    return True


def valid_nama(teks):
    """2-40 karakter; hanya huruf, spasi, titik, apostrof, tanda hubung."""
    if len(teks) < 2 or len(teks) > 40:
        return False
    ada_huruf = False
    for c in teks:
        if c.isalpha():
            ada_huruf = True
        elif c not in " .'-":
            return False
    return ada_huruf


def valid_teks(teks, maks=60):
    return 1 <= len(teks) <= maks


def valid_umur(teks):
    """Mengembalikan umur (int) bila 1-120, selain itu None."""
    if teks == "" or not semua_dalam(teks, ANGKA) or len(teks) > 3:
        return None
    umur = int(teks)
    if umur < 1 or umur > 120:
        return None
    return umur


def valid_kontak(teks):
    """Hanya angka dan tanda hubung, dengan 8-15 angka."""
    if not semua_dalam(teks, ANGKA + "-"):
        return False
    jumlah_angka = 0
    for c in teks:
        if c in ANGKA:
            jumlah_angka += 1
    return 8 <= jumlah_angka <= 15


def normalisasi_id(prefix, teks, panjang=3):
    """'5' -> 'P005', 'p12' -> 'P012', 'PM0021' tetap. None bila tidak valid."""
    t = teks.strip().upper()
    if t == "":
        return None
    if semua_dalam(t, ANGKA):
        angka = t
    elif t.startswith(prefix):
        angka = t[len(prefix):]
        if angka == "" or not semua_dalam(angka, ANGKA):
            return None
    else:
        return None
    if len(angka) > panjang:
        return None
    return prefix + angka.zfill(panjang)


# ---------- fungsi interaktif ----------

def baca_mentah(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        raise KeluarProgram()


def baca(prompt):
    teks = baca_mentah(prompt)
    if teks.lower() == "batal":
        raise InputDibatalkan()
    return teks


def baca_nama(prompt, opsional=False):
    while True:
        teks = baca(prompt)
        if teks == "" and opsional:
            return None
        if valid_nama(teks):
            return teks
        print("  ! Nama 2-40 karakter, hanya huruf, spasi, titik, apostrof, "
              "tanda hubung.")


def baca_teks(prompt, nama_isian, maks=60, opsional=False):
    while True:
        teks = baca(prompt)
        if teks == "" and opsional:
            return None
        if valid_teks(teks, maks):
            return teks
        print(f"  ! {nama_isian} tidak boleh kosong dan maksimal {maks} karakter.")


def baca_umur(prompt, opsional=False):
    while True:
        teks = baca(prompt)
        if teks == "" and opsional:
            return None
        umur = valid_umur(teks)
        if umur is not None:
            return umur
        print("  ! Umur harus angka bulat 1 sampai 120.")


def baca_kontak(prompt, opsional=False):
    while True:
        teks = baca(prompt)
        if teks == "" and opsional:
            return None
        if valid_kontak(teks):
            return teks
        print("  ! Kontak hanya angka dan tanda '-', berisi 8 sampai 15 angka.")


def baca_id(prompt, prefix, nama_id, panjang=3):
    contoh = prefix + "1".zfill(panjang)
    while True:
        id_valid = normalisasi_id(prefix, baca(prompt), panjang)
        if id_valid is not None:
            return id_valid
        print(f"  ! Format {nama_id} tidak valid. Contoh: {contoh} (atau cukup angka 1).")


def baca_pilihan(prompt, minimal, maksimal):
    while True:
        teks = baca_mentah(prompt)
        if teks != "" and semua_dalam(teks, ANGKA) and len(teks) <= 3:
            nomor = int(teks)
            if minimal <= nomor <= maksimal:
                return nomor
        print(f"  ! Pilih angka {minimal} sampai {maksimal}.")


def konfirmasi(prompt):
    while True:
        jawab = baca_mentah(prompt + " (y/n): ").lower()
        if jawab in ("y", "ya"):
            return True
        if jawab in ("n", "tidak"):
            return False
        print("  ! Jawab y atau n.")
