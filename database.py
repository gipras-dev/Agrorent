"""Koneksi PostgreSQL, pembuatan tabel, dan data awal (seed)."""
import pathlib
from contextlib import contextmanager

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor

from config import DB_CONFIG

SCHEMA_FILE = pathlib.Path(__file__).parent / "schema.sql"
_conn = None


def _buat_database_jika_belum_ada():
    cfg = dict(DB_CONFIG)
    nama = cfg["dbname"]
    cfg["dbname"] = "postgres"
    try:
        conn = psycopg2.connect(**cfg)
    except psycopg2.OperationalError:
        return  # error koneksi akan ditampilkan oleh connect()
    try:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (nama,))
            if cur.fetchone() is None:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nama)))
    except psycopg2.Error:
        pass
    finally:
        conn.close()


def connect():
    global _conn
    _buat_database_jika_belum_ada()
    _conn = psycopg2.connect(**DB_CONFIG)


@contextmanager
def transaction():
    """Satu transaksi: commit jika sukses, rollback jika ada error."""
    cur = _conn.cursor(cursor_factory=RealDictCursor)
    try:
        yield cur
        _conn.commit()
    except Exception:
        _conn.rollback()
        raise
    finally:
        cur.close()


def fetch_all(query, params=()):
    with transaction() as cur:
        cur.execute(query, params)
        return cur.fetchall()


def fetch_one(query, params=()):
    with transaction() as cur:
        cur.execute(query, params)
        return cur.fetchone()


def execute(query, params=()):
    with transaction() as cur:
        cur.execute(query, params)
        return cur.rowcount


def init_database():
    connect()
    with transaction() as cur:
        cur.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
        _seed(cur)


def _seed(cur):
    cur.execute("INSERT INTO roles (nama_role) VALUES ('admin'), ('supir') "
                "ON CONFLICT (nama_role) DO NOTHING")

    akun = [
        ("admin", "Admin AgroRent", "admin@agrorent.com", "admin123", "081234567890"),
        ("supir", "Supir Satu", "supir1@agrorent.com", "supir123", "081111111111"),
        ("supir", "Supir Dua", "supir2@agrorent.com", "supir123", "082222222222"),
    ]
    for role, username, email, pw, telp in akun:
        cur.execute(
            "INSERT INTO users (role_id, username, email, password, telepon) "
            "SELECT id_role, %s, %s, %s, %s FROM roles WHERE nama_role = %s "
            "ON CONFLICT (email) DO NOTHING",
            (username, email, pw, telp, role))

    for nama in ("Traktor", "Pemanen", "Irigasi", "Penyemprot"):
        cur.execute("INSERT INTO kategori (nama_kategori) VALUES (%s) "
                    "ON CONFLICT (nama_kategori) DO NOTHING", (nama,))

    cur.execute("SELECT COUNT(*) AS n FROM alat_pertanian")
    if cur.fetchone()["n"] == 0:
        contoh = [
            ("Traktor Roda Empat", "Traktor", 450000, 5, 150000),
            ("Traktor Tangan", "Traktor", 200000, 8, 100000),
            ("Mesin Pemanen Padi", "Pemanen", 800000, 3, 250000),
            ("Pompa Air", "Irigasi", 100000, 10, 50000),
            ("Mesin Penyemprot Hama", "Penyemprot", 75000, 12, 40000),
        ]
        for nama, kat, harga, stok, tarif in contoh:
            cur.execute(
                "INSERT INTO alat_pertanian (nama_alat, kategori_id, harga, stok, tarif_supir) "
                "SELECT %s, id_kategori, %s, %s, %s FROM kategori WHERE nama_kategori = %s",
                (nama, harga, stok, tarif, kat))
