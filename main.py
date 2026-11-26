"""AgroRent - aplikasi penyewaan alat pertanian (console).

Jalankan:  python main.py
"""
import psycopg2

import akun_supir
import alat
import auth
import database as db
import kategori
import pembayaran
import pemesanan
import penugasan
import profil
import utils as u


def dashboard_admin(user):
    while True:
        u.judul(f"Dashboard Admin - {user['username']}")
        pilih = u.menu(["Profil", "Alat pertanian", "Kategori alat", "Akun supir",
                        "Pemesanan", "Penugasan supir", "Riwayat pembayaran"], kembali="Logout")
        if pilih == 0:
            return
        if pilih == 1:
            profil.tampil_profil(user)
        elif pilih == 2:
            alat.kelola_alat()
        elif pilih == 3:
            kategori.kelola_kategori()
        elif pilih == 4:
            akun_supir.kelola_supir()
        elif pilih == 5:
            pemesanan.kelola_pemesanan()
        elif pilih == 6:
            penugasan.menu_admin(user)
        else:
            riwayat_pembayaran_admin(user)


def riwayat_pembayaran_admin(user):
    while True:
        u.judul("Riwayat Pembayaran")
        pilih = u.menu(["Pembayaran sewa", "Pembayaran supir"], kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        if pilih == 1:
            pembayaran.kelola_pembayaran_sewa()
        else:
            pembayaran.kelola_pembayaran_supir(user)


def dashboard_supir(user):
    while True:
        u.judul(f"Dashboard Supir - {user['username']}")
        pilih = u.menu(["Profil", "Penugasan supir", "Riwayat pembayaran"], kembali="Logout")
        if pilih == 0:
            return
        if pilih == 1:
            profil.tampil_profil(user)
        elif pilih == 2:
            penugasan.menu_supir(user)
        else:
            pembayaran.kelola_pembayaran_supir(user)


def main():
    try:
        db.init_database()
    except psycopg2.Error as e:
        print("Gagal terhubung ke PostgreSQL. Periksa config.py / environment variable.")
        print(f"Detail: {str(e).strip()}")
        return

    try:
        while True:
            user = auth.login()
            if user is None:
                break
            if user["role"] == "admin":
                dashboard_admin(user)
            else:
                dashboard_supir(user)
            u.pesan("Anda telah logout.")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
    print("Terima kasih telah menggunakan AgroRent.")


if __name__ == "__main__":
    main()
