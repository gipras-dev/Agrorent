"""Kelola kategori alat (admin)."""
from psycopg2 import errors

import database as db
import utils as u


def daftar_kategori(tampil=True):
    rows = db.fetch_all("SELECT id_kategori, nama_kategori FROM kategori ORDER BY id_kategori")
    if tampil:
        u.tabel(["No", "Nama Kategori"], [[i, r["nama_kategori"]] for i, r in enumerate(rows, 1)])
    return rows


def pilih_kategori(default_id=None):
    """Tampilkan daftar kategori, kembalikan id_kategori terpilih (atau None)."""
    rows = daftar_kategori()
    if not rows:
        u.pesan("Belum ada kategori. Tambahkan dulu lewat menu Kategori alat.")
        return None
    while True:
        s = input("Nomor kategori" + (" (Enter = tetap)" if default_id else "") + " (0 = batal): ").strip()
        if s == "" and default_id:
            return default_id
        if s == "0":
            return None
        if s.isdigit() and 1 <= int(s) <= len(rows):
            return rows[int(s) - 1]["id_kategori"]
        print("  ! Nomor tidak valid.")


def kelola_kategori():
    while True:
        u.judul("Kelola Kategori Alat")
        rows = daftar_kategori()
        pilih = u.menu(["Tambah kategori", "Edit kategori", "Hapus kategori"],
                       kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        try:
            if pilih == 1:
                nama = u.input_text("Nama kategori", 100)
                db.execute("INSERT INTO kategori (nama_kategori) VALUES (%s)", (nama,))
                u.pesan("Kategori ditambahkan.")
            elif pilih == 2:
                k = u.pilih_nomor(rows, "Nomor kategori yang diedit")
                if k:
                    nama = u.input_text("Nama kategori", 100, default=k["nama_kategori"])
                    db.execute("UPDATE kategori SET nama_kategori = %s WHERE id_kategori = %s",
                               (nama, k["id_kategori"]))
                    u.pesan("Kategori diperbarui.")
            elif pilih == 3:
                k = u.pilih_nomor(rows, "Nomor kategori yang dihapus")
                if k and u.konfirmasi(f"Hapus kategori '{k['nama_kategori']}'?"):
                    db.execute("DELETE FROM kategori WHERE id_kategori = %s", (k["id_kategori"],))
                    u.pesan("Kategori dihapus.")
        except errors.UniqueViolation:
            u.pesan("Gagal: nama kategori sudah ada.")
        except errors.ForeignKeyViolation:
            u.pesan("Gagal: kategori masih dipakai oleh alat pertanian.")
