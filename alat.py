"""Kelola alat pertanian (admin)."""
from psycopg2 import errors

import database as db
import kategori
import utils as u


def daftar_alat():
    rows = db.fetch_all(
        "SELECT a.id_alat, a.nama_alat, k.nama_kategori, a.kategori_id, a.harga, a.stok, a.tarif_supir "
        "FROM alat_pertanian a JOIN kategori k ON k.id_kategori = a.kategori_id ORDER BY a.id_alat")
    u.tabel(["No", "Nama Alat", "Kategori", "Harga/hari", "Stok", "Tarif Supir/hari"],
            [[i, r["nama_alat"], r["nama_kategori"], u.rupiah(r["harga"]), r["stok"],
              u.rupiah(r["tarif_supir"])] for i, r in enumerate(rows, 1)])
    return rows


def kelola_alat():
    while True:
        u.judul("Kelola Alat Pertanian")
        rows = daftar_alat()
        pilih = u.menu(["Tambahkan alat", "Edit alat", "Hapus alat"], kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        if pilih == 1:
            _tambah()
        elif pilih == 2:
            _edit(rows)
        else:
            _hapus(rows)


def _tambah():
    u.judul("Tambah Alat")
    nama = u.input_text("Nama alat", 100)
    kat = kategori.pilih_kategori()
    if kat is None:
        return
    harga = u.input_uang("Harga sewa per hari (Rp)")
    stok = u.input_angka("Stok", 0)
    tarif = u.input_uang("Tarif supir per hari (Rp)")
    db.execute("INSERT INTO alat_pertanian (nama_alat, kategori_id, harga, stok, tarif_supir) "
               "VALUES (%s, %s, %s, %s, %s)", (nama, kat, harga, stok, tarif))
    u.pesan("Alat berhasil ditambahkan.")


def _edit(rows):
    a = u.pilih_nomor(rows, "Nomor alat yang diedit")
    if not a:
        return
    print("(Enter = pertahankan nilai lama)")
    nama = u.input_text("Nama alat", 100, default=a["nama_alat"])
    kat = kategori.pilih_kategori(default_id=a["kategori_id"])
    if kat is None:
        return
    harga = u.input_uang("Harga sewa per hari (Rp)", default=a["harga"])
    stok = u.input_angka("Stok", 0, default=a["stok"])
    tarif = u.input_uang("Tarif supir per hari (Rp)", default=a["tarif_supir"])
    db.execute("UPDATE alat_pertanian SET nama_alat=%s, kategori_id=%s, harga=%s, stok=%s, "
               "tarif_supir=%s WHERE id_alat=%s", (nama, kat, harga, stok, tarif, a["id_alat"]))
    u.pesan("Alat berhasil diperbarui.")


def _hapus(rows):
    a = u.pilih_nomor(rows, "Nomor alat yang dihapus")
    if not a or not u.konfirmasi(f"Hapus alat '{a['nama_alat']}'?"):
        return
    try:
        db.execute("DELETE FROM alat_pertanian WHERE id_alat = %s", (a["id_alat"],))
        u.pesan("Alat berhasil dihapus.")
    except errors.ForeignKeyViolation:
        u.pesan("Gagal: alat ini sudah pernah dipakai pada pemesanan.")
