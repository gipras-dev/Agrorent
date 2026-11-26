"""Konfigurasi koneksi PostgreSQL.

Ubah nilai default di bawah ini, atau set environment variable
(PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE) tanpa mengubah kode.
"""
import os

DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": os.getenv("PGPORT", "5432"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "Prsti4328"),
    "dbname": os.getenv("PGDATABASE", "agrorent_db"),
}
