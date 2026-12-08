# Kelola alat pertanian (khusus admin).

import database
import kategori
from utils import (menu, cetak_tabel, input_teks, input_angka, konfirmasi,
                   tampil_judul, tampil_error, format_rupiah)


# Menampilkan tabel alat dan mengembalikan daftar barisnya
def tampil_alat():
    baris = database.ambil_semua(
        "SELECT a.id_alat, a.nama_alat, k.nama_kategori, a.harga, a.stok, a.tarif_supir "
        "FROM alat_pertanian a JOIN kategori k ON k.id_kategori = a.kategori_id "
        "ORDER BY a.id_alat"
    )
    tampil = []
    for isi in baris:
        tampil.append([isi[0], isi[1], isi[2], format_rupiah(isi[3]), isi[4], format_rupiah(isi[5])])
    cetak_tabel(["ID", "Nama alat", "Kategori", "Harga/hari", "Stok", "Tarif supir/hari"], tampil)
    return baris


# Meminta admin memilih kategori yang ada, mengembalikan id atau None
def pilih_kategori(id_lama=None):
    daftar = kategori.tampil_kategori()
    if len(daftar) == 0:
        tampil_error("Belum ada kategori, tambahkan kategori dulu")
        return None
    while True:
        id_kategori = input_angka("ID kategori", default=id_lama)
        if kategori.ambil_kategori(id_kategori) is not None:
            return id_kategori
        tampil_error("Kategori tidak ditemukan")


# Menambah alat baru
def tambah_alat():
    tampil_judul("TAMBAH ALAT PERTANIAN")
    nama = input_teks("Nama alat", maksimal=100)
    id_kategori = pilih_kategori()
    if id_kategori is None:
        return
    harga = input_angka("Harga sewa per hari (Rp)", minimal=0)
    stok = input_angka("Stok", minimal=0)
    tarif = input_angka("Tarif supir per hari (Rp)", minimal=0)
    database.jalankan_simpan(
        "INSERT INTO alat_pertanian (nama_alat, kategori_id, harga, stok, tarif_supir) "
        "VALUES (%s, %s, %s, %s, %s)",
        (nama, id_kategori, harga, stok, tarif),
    )
    print("Alat berhasil ditambahkan.")


# Mengambil satu alat berdasarkan id
def ambil_alat(id_alat):
    return database.ambil_satu(
        "SELECT id_alat, nama_alat, kategori_id, harga, stok, tarif_supir "
        "FROM alat_pertanian WHERE id_alat = %s",
        (id_alat,),
    )


# Mengubah data alat, Enter berarti tidak diubah
def edit_alat():
    tampil_judul("EDIT ALAT PERTANIAN")
    tampil_alat()
    id_alat = input_angka("ID alat yang diedit (Enter = batal)", boleh_kosong=True)
    if id_alat is None:
        return
    lama = ambil_alat(id_alat)
    if lama is None:
        tampil_error("Alat tidak ditemukan")
        return
    nama = input_teks("Nama alat", maksimal=100, default=lama[1])
    id_kategori = pilih_kategori(lama[2])
    harga = input_angka("Harga sewa per hari (Rp)", minimal=0, default=int(lama[3]))
    stok = input_angka("Stok", minimal=0, default=lama[4])
    tarif = input_angka("Tarif supir per hari (Rp)", minimal=0, default=int(lama[5]))
    database.jalankan_simpan(
        "UPDATE alat_pertanian SET nama_alat = %s, kategori_id = %s, harga = %s, "
        "stok = %s, tarif_supir = %s WHERE id_alat = %s",
        (nama, id_kategori, harga, stok, tarif, id_alat),
    )
    print("Alat berhasil diubah.")


# Menghapus alat jika belum pernah dipesan
def hapus_alat():
    tampil_judul("HAPUS ALAT PERTANIAN")
    tampil_alat()
    id_alat = input_angka("ID alat yang dihapus (Enter = batal)", boleh_kosong=True)
    if id_alat is None:
        return
    if ambil_alat(id_alat) is None:
        tampil_error("Alat tidak ditemukan")
        return
    dipakai = database.ambil_satu("SELECT COUNT(*) FROM detail_pemesanan WHERE alat_id = %s", (id_alat,))
    if dipakai[0] > 0:
        tampil_error("Alat sudah ada di pemesanan, tidak bisa dihapus")
        return
    if konfirmasi("Yakin hapus alat ini?"):
        database.jalankan_simpan("DELETE FROM alat_pertanian WHERE id_alat = %s", (id_alat,))
        print("Alat berhasil dihapus.")


# Menu kelola alat pertanian
def menu_alat():
    while True:
        pilihan = menu("ALAT PERTANIAN", ["Lihat tabel", "Tambah", "Edit", "Hapus"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            tampil_alat()
        elif pilihan == 2:
            tambah_alat()
        elif pilihan == 3:
            edit_alat()
        elif pilihan == 4:
            hapus_alat()
