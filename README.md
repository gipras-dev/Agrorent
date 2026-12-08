# AgroRent - Aplikasi CLI Sewa Alat Pertanian

Aplikasi konsol Python + PostgreSQL untuk mencatat pemesanan sewa alat pertanian,
penugasan supir, dan pembayarannya. Kode memakai Python dasar supaya mudah dibaca pemula.

## Cara menjalankan
1. Pasang Python 3.9+ dan PostgreSQL, pastikan PostgreSQL berjalan.
2. Pasang library: `pip install -r requirements.txt`
3. Sesuaikan koneksi di `config.py` (host, port, user, password).
4. Jalankan: `python main.py` (lebar terminal minimal 70 karakter agar header utuh).

Database `agrorent`, semua tabel, dan akun awal dibuat otomatis saat pertama dijalankan.

## Akun awal
| Peran | Email | Password |
|---|---|---|
| Admin | admin@agrorent.com | admin123 |
| Supir | supir1@agrorent.com | supir123 |
| Supir | supir2@agrorent.com | supir123 |

## Struktur file
main.py (dashboard), config.py, database.py, schema.sql, utils.py, auth.py, profil.py,
kategori.py, alat.py, akun_supir.py, pemesanan.py, penugasan.py, laporan.py, pembayaran.py

## Catatan keputusan
- Tanggal pembayaran terisi saat status menjadi "berhasil" (cash langsung terisi).
- Admin hanya melihat penugasan, tanpa menu edit.
- Pemesanan berstatus "berhasil" tidak bisa diedit maupun dihapus.
- Edit pemesanan: data penyewa/lokasi/catatan dan tanggal sewa (stok, supir, dan total dicek ulang).
- Alat, kategori, atau supir yang sudah dipakai tidak bisa dihapus.
