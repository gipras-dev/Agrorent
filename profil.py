"""Profil (admin dan supir)."""
import database as db
import utils as u


def tampil_profil(user):
    while True:
        p = db.fetch_one("SELECT username, email, password, telepon FROM users WHERE id_user = %s",
                         (user["id_user"],))
        u.judul("Profil")
        print(f"  Username : {p['username']}")
        print(f"  Email    : {p['email']}")
        print(f"  Password : {p['password']}")
        print(f"  Telepon  : {p['telepon']}")
        if u.menu([], kembali="Kembali ke dashboard") == 0:
            return
