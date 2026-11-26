-- Skema database AgroRent (PostgreSQL)

CREATE TABLE IF NOT EXISTS roles (
    id_role     SERIAL PRIMARY KEY,
    nama_role   VARCHAR(30) NOT NULL UNIQUE      -- admin dan supir
);

CREATE TABLE IF NOT EXISTS users (
    id_user     SERIAL PRIMARY KEY,
    role_id     INTEGER NOT NULL REFERENCES roles(id_role),
    username    VARCHAR(200) NOT NULL,
    email       VARCHAR(200) NOT NULL UNIQUE,
    password    VARCHAR(8) NOT NULL,
    telepon     VARCHAR(15) NOT NULL
);

CREATE TABLE IF NOT EXISTS kategori (
    id_kategori     SERIAL PRIMARY KEY,
    nama_kategori   VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS alat_pertanian (
    id_alat         SERIAL PRIMARY KEY,
    nama_alat       VARCHAR(100) NOT NULL,
    kategori_id     INTEGER NOT NULL REFERENCES kategori(id_kategori),
    harga           NUMERIC(12,2) NOT NULL,      -- harga sewa per hari
    stok            INTEGER NOT NULL,
    tarif_supir     NUMERIC(12,2) NOT NULL       -- tarif supir per hari untuk alat ini
);

CREATE TABLE IF NOT EXISTS pemesanan (
    id_pemesanan    SERIAL PRIMARY KEY,
    nama_penyewa    VARCHAR(100) NOT NULL,
    jalan           VARCHAR(100) NOT NULL,
    kecamatan       VARCHAR(100) NOT NULL,
    kabupaten       VARCHAR(100) NOT NULL,
    catatan         TEXT,
    include_supir   BOOLEAN NOT NULL DEFAULT FALSE,
    tanggal_mulai   DATE NOT NULL,
    tanggal_selesai DATE NOT NULL,
    status          VARCHAR(20) NOT NULL         -- 'pending' atau 'berhasil'
);

CREATE TABLE IF NOT EXISTS detail_pemesanan (
    id_detail       SERIAL PRIMARY KEY,
    pemesanan_id    INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    alat_id         INTEGER NOT NULL REFERENCES alat_pertanian(id_alat),
    jumlah          INTEGER NOT NULL,
    subtotal        NUMERIC(12,2) NOT NULL
);

CREATE TABLE IF NOT EXISTS pembayaran_sewa (
    id_pembayaran_sewa  SERIAL PRIMARY KEY,
    pemesanan_id    INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    total           NUMERIC(12,2) NOT NULL,
    metode          VARCHAR(50) NOT NULL,        -- 'cash' atau 'transfer'
    status          VARCHAR(20) NOT NULL         -- 'pending' atau 'berhasil'
);

CREATE TABLE IF NOT EXISTS penugasan_supir (
    id_penugasan    SERIAL PRIMARY KEY,
    pemesanan_id    INTEGER NOT NULL REFERENCES pemesanan(id_pemesanan) ON DELETE CASCADE,
    tanggal_mulai   DATE NOT NULL,               -- mengikuti tanggal pemesanan
    tanggal_selesai DATE,                        -- NULL sampai supir mengubah status ke 'selesai'
    supir_id        INTEGER NOT NULL REFERENCES users(id_user),
    perintah        TEXT NOT NULL,
    status          VARCHAR(20) NOT NULL         -- 'belum mulai', 'dikerjakan', 'selesai'
);

CREATE TABLE IF NOT EXISTS laporan_kerja (
    id_laporan      SERIAL PRIMARY KEY,
    penugasan_id    INTEGER NOT NULL UNIQUE REFERENCES penugasan_supir(id_penugasan) ON DELETE CASCADE,
    isi             TEXT NOT NULL,
    tanggal         DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS pembayaran_supir (
    id_pembayaran_supir SERIAL PRIMARY KEY,
    penugasan_id    INTEGER NOT NULL REFERENCES penugasan_supir(id_penugasan) ON DELETE CASCADE,
    total           NUMERIC(12,2) NOT NULL,
    metode          VARCHAR(50),                 -- cash atau transfer, diisi saat supir dibayar
    status          VARCHAR(20) NOT NULL         -- 'pending' atau 'berhasil'
);
