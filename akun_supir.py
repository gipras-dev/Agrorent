# akunsupir.py

# Kelola akun supir (khusus admin).

import database
from utils import menu, cetak_tabel, input_teks, input_angka, konfirmasi, tampil_judul, tampil_error


# Menampilkan tabel akun supir dan mengembalikan daftar barisnya
def tampil_akun_supir():
    baris = database.ambil_semua(
        "SELECT u.id_user, u.username, u.email, u.password, u.telepon "
        "FROM users u JOIN roles r ON r.id_role = u.role_id "
        "WHERE r.nama_role = 'supir' ORDER BY u.id_user"
    )
    cetak_tabel(["ID", "Username", "Email", "Password", "Telepon"], baris)
    return baris


# Mengambil satu supir berdasarkan id (None bila bukan supir)
def ambil_supir(id_user):
    return database.ambil_satu(
        "SELECT u.id_user, u.username, u.email, u.password, u.telepon "
        "FROM users u JOIN roles r ON r.id_role = u.role_id "
        "WHERE r.nama_role = 'supir' AND u.id_user = %s",
        (id_user,),
    )


# Mengecek apakah email sudah dipakai akun lain
def email_sudah_ada(email, id_abaikan):
    baris = database.ambil_satu(
        "SELECT id_user FROM users WHERE LOWER(email) = LOWER(%s) AND id_user <> %s",
        (email, id_abaikan),
    )
    return baris is not None


# Meminta email sampai tidak kembar dengan akun lain
def input_email_baru(id_abaikan, email_lama=None):
    while True:
        email = input_teks("Email", maksimal=200, default=email_lama)
        if email_sudah_ada(email, id_abaikan):
            tampil_error("Email sudah dipakai akun lain")
        else:
            return email


# Menambah akun supir baru
def tambah_akun_supir():
    tampil_judul("TAMBAH AKUN SUPIR")
    username = input_teks("Username", maksimal=200)
    email = input_email_baru(0)
    password = input_teks("Password (maks 8 karakter)", maksimal=8)
    telepon = input_teks("Telepon", maksimal=15)
    database.jalankan_simpan(
        "INSERT INTO users (role_id, username, email, password, telepon) "
        "VALUES ((SELECT id_role FROM roles WHERE nama_role = 'supir'), %s, %s, %s, %s)",
        (username, email, password, telepon),
    )
    print("Akun supir berhasil ditambahkan.")


# Mengubah data akun supir, Enter berarti tidak diubah
def edit_akun_supir():
    tampil_judul("EDIT AKUN SUPIR")
    tampil_akun_supir()
    id_user = input_angka("ID supir yang diedit (Enter = batal)", boleh_kosong=True)
    if id_user is None:
        return
    lama = ambil_supir(id_user)
    if lama is None:
        tampil_error("Supir tidak ditemukan")
        return
    username = input_teks("Username", maksimal=200, default=lama[1])
    email = input_email_baru(id_user, lama[2])
    password = input_teks("Password (maks 8 karakter)", maksimal=8, default=lama[3])
    telepon = input_teks("Telepon", maksimal=15, default=lama[4])
    database.jalankan_simpan(
        "UPDATE users SET username = %s, email = %s, password = %s, telepon = %s WHERE id_user = %s",
        (username, email, password, telepon, id_user),
    )
    print("Akun supir berhasil diubah.")


# Menghapus akun supir jika belum punya penugasan
def hapus_akun_supir():
    tampil_judul("HAPUS AKUN SUPIR")
    tampil_akun_supir()
    id_user = input_angka("ID supir yang dihapus (Enter = batal)", boleh_kosong=True)
    if id_user is None:
        return
    if ambil_supir(id_user) is None:
        tampil_error("Supir tidak ditemukan")
        return
    dipakai = database.ambil_satu("SELECT COUNT(*) FROM penugasan_supir WHERE supir_id = %s", (id_user,))
    if dipakai[0] > 0:
        tampil_error("Supir sudah punya penugasan, tidak bisa dihapus")
        return
    if konfirmasi("Yakin hapus akun supir ini?"):
        database.jalankan_simpan("DELETE FROM users WHERE id_user = %s", (id_user,))
        print("Akun supir berhasil dihapus.")


# Menu kelola akun supir
def menu_akun_supir():
    while True:
        pilihan = menu("AKUN SUPIR", ["Lihat tabel", "Tambah", "Edit", "Hapus"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            tampil_akun_supir()
        elif pilihan == 2:
            tambah_akun_supir()
        elif pilihan == 3:
            edit_akun_supir()
        elif pilihan == 4:
            hapus_akun_supir()
