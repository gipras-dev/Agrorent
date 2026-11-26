"""Fungsi bantu: input tervalidasi, tabel, dan format tampilan."""
from datetime import datetime
from decimal import Decimal


# ---------- tampilan ----------
def garis(ch="=", n=64):
    print(ch * n)


def judul(teks):
    print()
    garis()
    print(teks.upper())
    garis()


def pesan(teks):
    print(f"\n>> {teks}")


def pause():
    input("\nTekan Enter untuk melanjutkan...")


def rupiah(nilai):
    if nilai is None:
        return "-"
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


def tgl(d):
    return d.strftime("%Y-%m-%d") if d else "-"


def tabel(headers, rows):
    """Cetak tabel sederhana."""
    if not rows:
        print("  (data kosong)")
        return
    data = []
    for r in rows:
        data.append([("-" if c is None else str(c))[:45] for c in r])
    lebar = [len(h) for h in headers]
    for r in data:
        for i, c in enumerate(r):
            lebar[i] = max(lebar[i], len(c))
    pemisah = "+" + "+".join("-" * (w + 2) for w in lebar) + "+"
    print(pemisah)
    print("| " + " | ".join(h.ljust(lebar[i]) for i, h in enumerate(headers)) + " |")
    print(pemisah)
    for r in data:
        print("| " + " | ".join(c.ljust(lebar[i]) for i, c in enumerate(r)) + " |")
    print(pemisah)


def menu(opsi, kembali="Kembali"):
    """Tampilkan menu bernomor, kembalikan angka pilihan (0 = kembali)."""
    print()
    for i, o in enumerate(opsi, 1):
        print(f"  {i}. {o}")
    print(f"  0. {kembali}")
    while True:
        s = input("Pilih menu: ").strip()
        if s.isdigit() and 0 <= int(s) <= len(opsi):
            return int(s)
        print("  ! Pilihan tidak valid.")


# ---------- input ----------
def input_text(label, max_len=None, wajib=True, default=None):
    """Input teks. Jika default diberikan, Enter = pakai nilai lama."""
    while True:
        if default not in (None, ""):
            v = input(f"{label} [{default}]: ").strip()
        else:
            v = input(f"{label}: ").strip()
        if v == "":
            if default is not None:
                return default
            if wajib:
                print("  ! Tidak boleh kosong.")
                continue
            return None
        if max_len and len(v) > max_len:
            print(f"  ! Maksimal {max_len} karakter.")
            continue
        return v


def input_angka(label, minimum=0, maksimum=None, default=None):
    while True:
        s = input(f"{label}" + (f" [{default}]" if default is not None else "") + ": ").strip()
        if s == "" and default is not None:
            return default
        if not s.lstrip("-").isdigit():
            print("  ! Masukkan angka bulat.")
            continue
        n = int(s)
        if n < minimum:
            print(f"  ! Minimal {minimum}.")
            continue
        if maksimum is not None and n > maksimum:
            print(f"  ! Maksimal {maksimum}.")
            continue
        return n


def input_uang(label, default=None):
    d = int(default) if default is not None else None
    return Decimal(input_angka(label, 0, default=d))


def input_tanggal(label, default=None):
    while True:
        s = input(f"{label}" + (f" [{tgl(default)}]" if default else "") + ": ").strip()
        if s == "" and default:
            return default
        try:
            return datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            print("  ! Format tanggal harus YYYY-MM-DD (contoh 2026-12-31).")


def input_pilihan(label, pilihan, default=None):
    while True:
        s = input(f"{label}" + (f" [{default}]" if default else "") + ": ").strip().lower()
        if s == "" and default:
            return default
        if s in pilihan:
            return s
        print(f"  ! Pilih salah satu: {', '.join(pilihan)}")


def konfirmasi(label, default=False):
    petunjuk = "[Y/n]" if default else "[y/N]"
    while True:
        s = input(f"{label} {petunjuk}: ").strip().lower()
        if s == "":
            return default
        if s in ("y", "ya"):
            return True
        if s in ("n", "t", "tidak"):
            return False
        print("  ! Jawab y atau n.")


def pilih_nomor(daftar, label="Masukkan nomor", nol="batal"):
    """Pilih satu baris dari daftar berdasarkan nomor urut. None jika 0/kosong."""
    if not daftar:
        print("  ! Data kosong.")
        return None
    while True:
        s = input(f"{label} (0 = {nol}): ").strip()
        if s == "0":
            return None
        if s.isdigit() and 1 <= int(s) <= len(daftar):
            return daftar[int(s) - 1]
        print("  ! Nomor tidak valid.")
