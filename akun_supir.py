"""Kelola akun supir (admin)."""
from psycopg2 import errors

import database as db
import utils as u


def _input_email(default=None):
    while True:
        e = u.input_text("Email", 200, default=default)
        if "@" in e and "." in e.split("@")[-1]:
            return e
        print("  ! Format email tidak valid.")


def _input_telepon(default=None):
    while True:
        t = u.input_text("Nomor telepon", 15, default=default)
        if t.lstrip("+").isdigit():
            return t
        print("  ! Telepon hanya boleh berisi angka.")


def daftar_supir():
    rows = db.fetch_all(
        "SELECT u.id_user, u.username, u.email, u.password, u.telepon FROM users u "
        "JOIN roles r ON r.id_role = u.role_id WHERE r.nama_role = 'supir' ORDER BY u.id_user")
    u.tabel(["No", "Username", "Email", "Password", "Telepon"],
            [[i, r["username"], r["email"], r["password"], r["telepon"]] for i, r in enumerate(rows, 1)])
    return rows


def kelola_supir():
    while True:
        u.judul("Kelola Akun Supir")
        rows = daftar_supir()
        pilih = u.menu(["Tambah supir", "Edit supir", "Hapus supir"], kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        try:
            if pilih == 1:
                _tambah()
            elif pilih == 2:
                _edit(rows)
            else:
                _hapus(rows)
        except errors.UniqueViolation:
            u.pesan("Gagal: email sudah dipakai akun lain.")
        except errors.ForeignKeyViolation:
            u.pesan("Gagal: supir ini masih punya data penugasan.")


def _tambah():
    u.judul("Tambah Supir")
    username = u.input_text("Username", 200)
    email = _input_email()
    password = u.input_text("Password (maks 8 karakter)", 8)
    telepon = _input_telepon()
    db.execute("INSERT INTO users (role_id, username, email, password, telepon) "
               "SELECT id_role, %s, %s, %s, %s FROM roles WHERE nama_role = 'supir'",
               (username, email, password, telepon))
    u.pesan("Akun supir ditambahkan.")


def _edit(rows):
    s = u.pilih_nomor(rows, "Nomor supir yang diedit")
    if not s:
        return
    print("(Enter = pertahankan nilai lama)")
    username = u.input_text("Username", 200, default=s["username"])
    email = _input_email(default=s["email"])
    password = u.input_text("Password (maks 8 karakter)", 8, default=s["password"])
    telepon = _input_telepon(default=s["telepon"])
    db.execute("UPDATE users SET username=%s, email=%s, password=%s, telepon=%s WHERE id_user=%s",
               (username, email, password, telepon, s["id_user"]))
    u.pesan("Akun supir diperbarui.")


def _hapus(rows):
    s = u.pilih_nomor(rows, "Nomor supir yang dihapus")
    if s and u.konfirmasi(f"Hapus akun supir '{s['username']}'?"):
        db.execute("DELETE FROM users WHERE id_user = %s", (s["id_user"],))
        u.pesan("Akun supir dihapus.")
