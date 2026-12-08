# Menampilkan profil pengguna yang sedang login.

import database
from utils import tampil_judul


# Menampilkan username, email, password, dan telepon
def tampil_profil(pengguna):
    baris = database.ambil_satu(
        "SELECT username, email, password, telepon FROM users WHERE id_user = %s",
        (pengguna["id"],),
    )
    tampil_judul("PROFIL")
    print("Username : " + baris[0])
    print("Email    : " + baris[1])
    print("Password : " + baris[2])
    if baris[3] is None:
        print("Telepon  : -")
    else:
        print("Telepon  : " + baris[3])
