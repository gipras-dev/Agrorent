# AgroRent - Aplikasi Penyewaan Alat Pertanian

Aplikasi console (Python + PostgreSQL) sesuai dokumen alur `alur_aplikasi_agrorent.docx`.

## Struktur file
| File | Fungsi |
|---|---|
| `main.py` | Titik masuk, dashboard admin & supir |
| `config.py` | Pengaturan koneksi PostgreSQL |
| `database.py` | Koneksi, transaksi, pembuatan tabel, data awal |
| `schema.sql` | Skema tabel |
| `utils.py` | Input tervalidasi, tabel, format rupiah/tanggal |
| `auth.py` | Login |
| `profil.py` | Profil |
| `alat.py`, `kategori.py` | Kelola alat pertanian dan kategori |
| `akun_supir.py` | Kelola akun supir |
| `pemesanan.py` | Keranjang, kelola pemesanan, detail |
| `penugasan.py` | Penugasan supir (admin & supir) |
| `laporan.py` | Laporan kerja supir |
| `pembayaran.py` | Pembayaran sewa dan pembayaran supir |

## Menjalankan
1. Pasang PostgreSQL dan Python 3.9+.
2. `pip install -r requirements.txt`
3. Sesuaikan `config.py` (atau set `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`).
   Database `agrorent` dibuat otomatis jika belum ada.
4. `python main.py`

## Akun awal
| Role | Email | Password |
|---|---|---|
| Admin | admin@agrorent.com | admin123 |
| Supir | supir1@agrorent.com | supir123 |
| Supir | supir2@agrorent.com | supir123 |

## Aturan bisnis yang dipakai
- Total sewa = harga x jumlah x jumlah hari (tanggal mulai s/d selesai, inklusif).
- Total supir = tarif supir tiap jenis alat x jumlah hari.
- Pembayaran sewa cash langsung `berhasil`, transfer `pending`; status pemesanan mengikuti pembayaran sewa.
- Pemesanan hanya bisa diedit selama statusnya belum `berhasil`.
- Stok alat dan ketersediaan supir dihitung dari tanggal pemesanan yang bertumpuk.
- Penugasan: tanggal mulai mengikuti pemesanan, tanggal selesai terisi saat supir mengubah status ke `selesai`.
- Pembayaran supir dibuat otomatis (pending, metode kosong); admin mengisi metode saat membayar,
  hanya setelah penugasan `selesai`.
- Satu laporan kerja per penugasan.
