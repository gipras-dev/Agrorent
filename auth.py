"""Login."""
import database as db
import utils as u


def login():
    """Minta email & password. Kembalikan dict user, atau None jika batal."""
    u.judul("Login AgroRent")
    print("(kosongkan email lalu Enter untuk keluar)")
    for _ in range(5):
        email = input("Email    : ").strip()
        if email == "":
            return None
        password = input("Password : ").strip()
        user = db.fetch_one(
            "SELECT u.id_user, u.username, u.email, u.password, u.telepon, r.nama_role AS role "
            "FROM users u JOIN roles r ON r.id_role = u.role_id "
            "WHERE u.email = %s AND u.password = %s", (email, password))
        if user:
            u.pesan(f"Selamat datang, {user['username']} ({user['role']}).")
            return user
        print("  ! Email atau password salah.")
    u.pesan("Terlalu banyak percobaan login.")
    return None
