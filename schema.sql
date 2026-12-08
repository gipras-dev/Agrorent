-- Skema database AgroRent (PostgreSQL)

CREATE TABLE IF NOT EXISTS roles (
    id_role SERIAL PRIMARY KEY,
    nama_role VARCHAR(30) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id_user SERIAL PRIMARY KEY,
    role_id INTEGER NOT NULL REFERENCES roles(id_role),
    username VARCHAR(200) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    password VARCHAR(8) NOT NULL,
    telepon VARCHAR(15)
);

CREATE TABLE IF NOT EXISTS kategori (
    id_kategori SERIAL PRIMARY KEY,
    nama_kategori VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS alat_pertanian (
    id_alat SERIAL PRIMARY KEY,
    nama_alat VARCHAR(100) NOT NULL,
    kategori_id INTEGER NOT NULL REFERENCES kategori(id_kategori),
    harga NUMERIC(12,2) NOT NULL,
    stok INTEGER NOT NULL,
    tarif_supir NUMERIC(12,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS pemesanan (
    id_pemesanan SERIAL PRIMARY KEY,
    nama_penyewa VARCHAR(100) NOT NULL,
    jalan VARCHAR(100) NOT NULL,
    kecamatan VARCHAR(100) NOT NULL,
    kabupaten VARCHAR(100) NOT NULL,
    catatan TEXT,
    include_supir BOOLEAN NOT NULL DEFAULT FALSE,
    tanggal_mulai DATE NOT NULL,
    tanggal_selesai DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    tanggal_pemesanan DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE IF NOT EXISTS detail_pemesanan (
    id_detail SERIAL PRIMARY KEY,
    pemesanan_id INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    alat_id INTEGER NOT NULL REFERENCES alat_pertanian(id_alat),
    jumlah INTEGER NOT NULL,
    subtotal NUMERIC(12,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS pembayaran_sewa (
    id_pembayaran_sewa SERIAL PRIMARY KEY,
    pemesanan_id INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    total NUMERIC(12,2) NOT NULL,
    metode VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    tanggal_pembayaran DATE
);

CREATE TABLE IF NOT EXISTS penugasan_supir (
    id_penugasan SERIAL PRIMARY KEY,
    pemesanan_id INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    tanggal_mulai DATE NOT NULL,
    tanggal_selesai DATE,
    supir_id INTEGER NOT NULL REFERENCES users(id_user),
    perintah TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'belum mulai'
);

CREATE TABLE IF NOT EXISTS laporan_kerja (
    id_laporan SERIAL PRIMARY KEY,
    penugasan_id INTEGER UNIQUE NOT NULL REFERENCES penugasan_supir(id_penugasan) ON DELETE CASCADE,
    isi TEXT NOT NULL,
    tanggal DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS pembayaran_supir (
    id_pembayaran_supir SERIAL PRIMARY KEY,
    penugasan_id INTEGER NOT NULL REFERENCES penugasan_supir(id_penugasan) ON DELETE CASCADE,
    total NUMERIC(12,2) NOT NULL,
    metode VARCHAR(50),
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    tanggal_pembayaran DATE
);

-- Untuk database lama yang dibuat sebelum revisi tanggal
ALTER TABLE pemesanan ADD COLUMN IF NOT EXISTS tanggal_pemesanan DATE NOT NULL DEFAULT CURRENT_DATE;
ALTER TABLE pembayaran_sewa ADD COLUMN IF NOT EXISTS tanggal_pembayaran DATE;
ALTER TABLE pembayaran_supir ADD COLUMN IF NOT EXISTS tanggal_pembayaran DATE;


-- INSERT DATA DUMMY

BEGIN;

-- 1. Tabel roles (2 data: Admin dan Supir)
INSERT INTO roles (nama_role) VALUES
('Admin'),
('Supir');

-- 2. Tabel users (5 data: 1 Admin [id=1], 4 Supir [id=2..5])
INSERT INTO users (role_id, username, email, password, telepon) VALUES
(1, 'admin_agro', 'admin@agrorent.id', 'admin123', '081234567890'),
(2, 'budi_santoso', 'budi.supir@agrorent.id', 'supir123', '081298765431'),
(2, 'agus_setiawan', 'agus.supir@agrorent.id', 'supir123', '081298765432'),
(2, 'dedi_kurniawan', 'dedi.supir@agrorent.id', 'supir123', '081298765433'),
(2, 'eko_prasetyo', 'eko.supir@agrorent.id', 'supir123', '081298765434');

-- 3. Tabel kategori (5 data)
INSERT INTO kategori (nama_kategori) VALUES
('Pengolah Tanah'),
('Alat Tanam'),
('Alat Panen'),
('Irigasi & Penyemprotan'),
('Pasca Panen');

-- 4. Tabel alat_pertanian (5 data)
INSERT INTO alat_pertanian (nama_alat, kategori_id, harga, stok, tarif_supir) VALUES
('Traktor Roda Dua Quick G1000', 1, 350000.00, 5, 100000.00),
('Rice Transplanter Indo Jarwo', 2, 450000.00, 3, 125000.00),
('Combine Harvester Mini Kubota', 3, 1200000.00, 2, 200000.00),
('Pompa Air Irigasi Honda WB30XN', 4, 150000.00, 8, 75000.00),
('Power Thresher Perontok Padi', 5, 250000.00, 4, 90000.00);

-- 5. Tabel pemesanan (5 data)
INSERT INTO pemesanan (nama_penyewa, jalan, kecamatan, kabupaten, catatan, include_supir, tanggal_mulai, tanggal_selesai, status, tanggal_pemesanan) VALUES
('Hendra Wijaya', 'Jl. Melati No. 12', 'Sumbersari', 'Jember', 'Lahan sawah dekat irigasi utama', TRUE, '2026-12-01', '2026-12-02', 'selesai', '2026-11-28'),
('Siti Aminah', 'Jl. Diponegoro No. 45', 'Rambipuji', 'Jember', 'Akses jalan muat truk engkel', TRUE, '2026-12-03', '2026-12-05', 'selesai', '2026-11-30'),
('Bambang Sutrisno', 'Jl. Raya Puger No. 8', 'Puger', 'Jember', 'Butuh operator berpengalaman', TRUE, '2026-12-06', '2026-12-07', 'berjalan', '2026-12-02'),
('Rina Marlina', 'Jl. Kartini No. 19', 'Tanggul', 'Jember', 'Lahan kering seluas 2 hektar', TRUE, '2026-12-08', '2026-12-09', 'dikonfirmasi', '2026-12-04'),
('Slamet Riyadi', 'Jl. Ahmad Yani No. 77', 'Ambulu', 'Jember', 'Mohon datang pukul 07.00 WIB', TRUE, '2026-12-10', '2026-12-11', 'pending', '2026-12-05');

-- 6. Tabel detail_pemesanan (5 data)
INSERT INTO detail_pemesanan (pemesanan_id, alat_id, jumlah, subtotal) VALUES
(1, 1, 1, 700000.00),   -- 1 Traktor x 350.000 x 2 hari
(2, 2, 1, 1350000.00),  -- 1 Transplanter x 450.000 x 3 hari
(3, 3, 1, 2400000.00),  -- 1 Harvester x 1.200.000 x 2 hari
(4, 4, 2, 600000.00),   -- 2 Pompa Air x 150.000 x 2 hari
(5, 5, 1, 500000.00);   -- 1 Thresher x 250.000 x 2 hari

-- 7. Tabel pembayaran_sewa (5 data - termasuk akumulasi tarif supir)
INSERT INTO pembayaran_sewa (pemesanan_id, total, metode, status, tanggal_pembayaran) VALUES
(1, 900000.00, 'Transfer Bank', 'lunas', '2026-11-29'),
(2, 1725000.00, 'QRIS', 'lunas', '2026-12-01'),
(3, 2800000.00, 'Transfer Bank', 'lunas', '2026-12-03'),
(4, 750000.00, 'Tunai', 'lunas', '2026-12-05'),
(5, 680000.00, 'Transfer Bank', 'pending', NULL);

-- 8. Tabel penugasan_supir (5 data - supir_id merujuk ke user id 2..5)
INSERT INTO penugasan_supir (pemesanan_id, tanggal_mulai, tanggal_selesai, supir_id, perintah, status) VALUES
(1, '2026-12-01', '2026-12-02', 2, 'Bajak lahan sawah blok utara seluas 1,5 Ha', 'selesai'),
(2, '2026-12-03', '2026-12-05', 3, 'Tanam bibit padi varietas Ciherang', 'selesai'),
(3, '2026-12-06', NULL, 4, 'Panen padi lahan milik Pak Bambang', 'sedang bekerja'),
(4, '2026-12-08', NULL, 5, 'Operasikan 2 unit pompa pengairan sawah', 'belum mulai'),
(5, '2026-12-10', NULL, 2, 'Perontokan hasil panen di gudang desa', 'belum mulai');

-- 9. Tabel laporan_kerja (5 data - 1 laporan unik untuk tiap penugasan_id 1..5)
INSERT INTO laporan_kerja (penugasan_id, isi, tanggal) VALUES
(1, 'Pembajakan selesai 100%, kondisi mesin traktor aman dan bersih.', '2026-12-02'),
(2, 'Penanaman bibit selesai tepat waktu tanpa kendala teknis.', '2026-12-05'),
(3, 'Hari pertama panen berjalan lancar, tercapai 60% luas lahan.', '2026-12-06'),
(4, 'Pengecekan unit pompa dan selang selesai, siap berangkat besok pagi.', '2026-12-07'),
(5, 'Menunggu konfirmasi pelunasan sebelum unit diberangkatkan.', '2026-12-08');

-- 10. Tabel pembayaran_supir (5 data)
INSERT INTO pembayaran_supir (penugasan_id, total, metode, status, tanggal_pembayaran) VALUES
(1, 200000.00, 'Transfer Bank', 'lunas', '2026-12-03'),
(2, 375000.00, 'Transfer Bank', 'lunas', '2026-12-06'),
(3, 400000.00, 'Tunai', 'pending', NULL),
(4, 150000.00, NULL, 'pending', NULL),
(5, 180000.00, NULL, 'pending', NULL);
