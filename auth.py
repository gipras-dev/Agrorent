# Login pengguna.

import database
from utils import tampil_header, tampil_judul, tampil_error


# Mencari pengguna berdasarkan email dan password
def cari_pengguna(email, password):
    baris = database.ambil_satu(
        "SELECT u.id_user, u.username, u.email, r.nama_role "
        "FROM users u JOIN roles r ON r.id_role = u.role_id "
        "WHERE u.email = %s AND u.password = %s",
        (email, password),
    )
    if baris is None:
        return None
    pengguna = {
        "id": baris[0],
        "username": baris[1],
        "email": baris[2],
        "role": baris[3],
    }
    return pengguna


# Halaman login, mengembalikan data pengguna atau None bila keluar
def login():
    tampil_header()
    tampil_judul("[LOGIN]")
    while True:
        email = input("Email (kosongkan untuk keluar): ").strip()
        if email == "":
            return None
        password = input("Password: ").strip()
        pengguna = cari_pengguna(email, password)
        if pengguna is None:
            tampil_error("Email atau password salah")
            continue
        print(">> Selamat datang, " + pengguna["username"] + " (" + pengguna["role"] + ")")
        return pengguna
