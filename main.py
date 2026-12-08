# Titik masuk program AgroRent.

import psycopg2
import database
import auth
import profil
import kategori
import alat
import akun_supir
import pemesanan
import penugasan
import pembayaran
from utils import menu, tampil_error


# Dashboard untuk admin
def dashboard_admin(pengguna):
    while True:
        judul = "DASHBOARD ADMIN - " + pengguna["username"].upper()
        daftar = ["Profil", "Alat pertanian", "Kategori alat", "Akun supir",
                  "Pemesanan", "Penugasan supir", "Riwayat pembayaran"]
        pilihan = menu(judul, daftar, "Logout")
        if pilihan == 0:
            print("Anda telah logout.")
            return
        elif pilihan == 1:
            profil.tampil_profil(pengguna)
        elif pilihan == 2:
            alat.menu_alat()
        elif pilihan == 3:
            kategori.menu_kategori()
        elif pilihan == 4:
            akun_supir.menu_akun_supir()
        elif pilihan == 5:
            pemesanan.menu_pemesanan()
        elif pilihan == 6:
            penugasan.menu_penugasan_admin()
        elif pilihan == 7:
            pembayaran.menu_riwayat_admin()


# Dashboard untuk supir
def dashboard_supir(pengguna):
    while True:
        judul = "DASHBOARD SUPIR - " + pengguna["username"].upper()
        pilihan = menu(judul, ["Profil", "Penugasan supir", "Riwayat pembayaran"], "Logout")
        if pilihan == 0:
            print("Anda telah logout.")
            return
        elif pilihan == 1:
            profil.tampil_profil(pengguna)
        elif pilihan == 2:
            penugasan.menu_penugasan_supir(pengguna)
        elif pilihan == 3:
            pembayaran.riwayat_supir(pengguna)


# Menjalankan dashboard sesuai peran, dan menangkap error database
def jalankan_dashboard(pengguna):
    try:
        if pengguna["role"] == "admin":
            dashboard_admin(pengguna)
        else:
            dashboard_supir(pengguna)
    except psycopg2.Error as kesalahan:
        database.batal()
        tampil_error("Terjadi kesalahan database: " + str(kesalahan).strip())


# Program utama: login, dashboard, ulangi sampai email dikosongkan
def main():
    try:
        database.siapkan_database()
    except psycopg2.Error as kesalahan:
        tampil_error("Tidak bisa terhubung ke PostgreSQL: " + str(kesalahan).strip())
        print("Periksa pengaturan di config.py dan pastikan PostgreSQL sudah berjalan.")
        return
    while True:
        pengguna = auth.login()
        if pengguna is None:
            print("Terima kasih, sampai jumpa.")
            return
        jalankan_dashboard(pengguna)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Program dihentikan.")
