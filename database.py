# Koneksi database, pembuatan tabel, dan data awal.

import os
import psycopg2
import config

# Tempat menyimpan koneksi yang sedang dipakai
sambungan = {"koneksi": None}


# Membuka koneksi ke database dengan nama tertentu
def buka_koneksi(nama_database):
    koneksi = psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        dbname=nama_database,
    )
    return koneksi


# Membuat database agrorent bila belum ada
def buat_database_jika_belum_ada():
    koneksi = buka_koneksi("postgres")
    koneksi.autocommit = True
    kursor = koneksi.cursor()
    kursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (config.DB_NAMA,))
    sudah_ada = kursor.fetchone()
    if sudah_ada is None:
        kursor.execute("CREATE DATABASE " + config.DB_NAMA)
        print("Database " + config.DB_NAMA + " berhasil dibuat.")
    kursor.close()
    koneksi.close()


# Membuat semua tabel dari file schema.sql
def buat_tabel():
    lokasi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
    berkas = open(lokasi, "r", encoding="utf-8")
    isi_sql = berkas.read()
    berkas.close()
    jalankan(isi_sql)
    simpan()


# Menambah satu akun awal jika emailnya belum ada
def tambah_akun_awal(nama_role, username, email, password, telepon):
    ada = ambil_satu("SELECT id_user FROM users WHERE email = %s", (email,))
    if ada is not None:
        return
    jalankan(
        "INSERT INTO users (role_id, username, email, password, telepon) "
        "VALUES ((SELECT id_role FROM roles WHERE nama_role = %s), %s, %s, %s, %s)",
        (nama_role, username, email, password, telepon),
    )


# Mengisi role dan akun awal (admin dan dua supir)
def isi_data_awal():
    jalankan("INSERT INTO roles (nama_role) VALUES ('admin') ON CONFLICT DO NOTHING")
    jalankan("INSERT INTO roles (nama_role) VALUES ('supir') ON CONFLICT DO NOTHING")
    tambah_akun_awal("admin", "Admin", "admin@agrorent.com", "admin123", "081200000000")
    tambah_akun_awal("supir", "Supir Satu", "supir1@agrorent.com", "supir123", "081200000001")
    tambah_akun_awal("supir", "Supir Dua", "supir2@agrorent.com", "supir123", "081200000002")
    simpan()


# Menyiapkan database: buat database, tabel, dan data awal
def siapkan_database():
    buat_database_jika_belum_ada()
    sambungan["koneksi"] = buka_koneksi(config.DB_NAMA)
    buat_tabel()
    isi_data_awal()


# Mengambil semua baris hasil query
def ambil_semua(sql, parameter=None):
    kursor = sambungan["koneksi"].cursor()
    kursor.execute(sql, parameter)
    hasil = kursor.fetchall()
    kursor.close()
    return hasil


# Mengambil satu baris hasil query (None bila tidak ada)
def ambil_satu(sql, parameter=None):
    kursor = sambungan["koneksi"].cursor()
    kursor.execute(sql, parameter)
    hasil = kursor.fetchone()
    kursor.close()
    return hasil


# Menjalankan perintah tulis tanpa menyimpan permanen
def jalankan(sql, parameter=None):
    kursor = sambungan["koneksi"].cursor()
    kursor.execute(sql, parameter)
    kursor.close()


# Menjalankan INSERT ... RETURNING dan mengembalikan id baru
def jalankan_ambil_id(sql, parameter=None):
    kursor = sambungan["koneksi"].cursor()
    kursor.execute(sql, parameter)
    id_baru = kursor.fetchone()[0]
    kursor.close()
    return id_baru


# Menjalankan perintah tulis lalu langsung menyimpan permanen
def jalankan_simpan(sql, parameter=None):
    jalankan(sql, parameter)
    simpan()


# Menyimpan semua perubahan secara permanen
def simpan():
    sambungan["koneksi"].commit()


# Membatalkan perubahan yang belum disimpan
def batal():
    sambungan["koneksi"].rollback()
