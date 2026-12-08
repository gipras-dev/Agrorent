# Kelola kategori alat (khusus admin).

import database
from utils import menu, cetak_tabel, input_teks, input_angka, konfirmasi, tampil_judul, tampil_error


# Menampilkan tabel kategori dan mengembalikan daftar barisnya
def tampil_kategori():
    baris = database.ambil_semua("SELECT id_kategori, nama_kategori FROM kategori ORDER BY id_kategori")
    cetak_tabel(["ID", "Nama kategori"], baris)
    return baris


# Mengecek apakah nama kategori sudah dipakai kategori lain
def nama_kategori_sudah_ada(nama, id_abaikan):
    baris = database.ambil_satu(
        "SELECT id_kategori FROM kategori WHERE LOWER(nama_kategori) = LOWER(%s) AND id_kategori <> %s",
        (nama, id_abaikan),
    )
    return baris is not None


# Menambah kategori baru
def tambah_kategori():
    tampil_judul("TAMBAH KATEGORI")
    nama = input_teks("Nama kategori", maksimal=100)
    if nama_kategori_sudah_ada(nama, 0):
        tampil_error("Nama kategori sudah ada")
        return
    database.jalankan_simpan("INSERT INTO kategori (nama_kategori) VALUES (%s)", (nama,))
    print("Kategori berhasil ditambahkan.")


# Mengambil satu kategori berdasarkan id
def ambil_kategori(id_kategori):
    return database.ambil_satu(
        "SELECT id_kategori, nama_kategori FROM kategori WHERE id_kategori = %s", (id_kategori,)
    )


# Mengubah nama kategori
def edit_kategori():
    tampil_judul("EDIT KATEGORI")
    tampil_kategori()
    id_kategori = input_angka("ID kategori yang diedit (Enter = batal)", boleh_kosong=True)
    if id_kategori is None:
        return
    lama = ambil_kategori(id_kategori)
    if lama is None:
        tampil_error("Kategori tidak ditemukan")
        return
    nama = input_teks("Nama kategori", maksimal=100, default=lama[1])
    if nama_kategori_sudah_ada(nama, id_kategori):
        tampil_error("Nama kategori sudah ada")
        return
    database.jalankan_simpan("UPDATE kategori SET nama_kategori = %s WHERE id_kategori = %s", (nama, id_kategori))
    print("Kategori berhasil diubah.")


# Menghapus kategori jika belum dipakai alat
def hapus_kategori():
    tampil_judul("HAPUS KATEGORI")
    tampil_kategori()
    id_kategori = input_angka("ID kategori yang dihapus (Enter = batal)", boleh_kosong=True)
    if id_kategori is None:
        return
    if ambil_kategori(id_kategori) is None:
        tampil_error("Kategori tidak ditemukan")
        return
    dipakai = database.ambil_satu("SELECT COUNT(*) FROM alat_pertanian WHERE kategori_id = %s", (id_kategori,))
    if dipakai[0] > 0:
        tampil_error("Kategori masih dipakai oleh alat, tidak bisa dihapus")
        return
    if konfirmasi("Yakin hapus kategori ini?"):
        database.jalankan_simpan("DELETE FROM kategori WHERE id_kategori = %s", (id_kategori,))
        print("Kategori berhasil dihapus.")


# Menu kelola kategori
def menu_kategori():
    while True:
        pilihan = menu("KATEGORI ALAT", ["Lihat tabel", "Tambah", "Edit", "Hapus"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            tampil_kategori()
        elif pilihan == 2:
            tambah_kategori()
        elif pilihan == 3:
            edit_kategori()
        elif pilihan == 4:
            hapus_kategori()
