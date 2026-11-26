"""Keranjang, kelola pemesanan, dan detail pemesanan (admin)."""
from decimal import Decimal

import database as db
import pembayaran
import utils as u

# Alat beserta stok yang masih tersedia pada rentang tanggal tertentu.
SQL_ALAT_TERSEDIA = """
SELECT a.id_alat, a.nama_alat, k.nama_kategori, a.harga, a.tarif_supir,
       GREATEST(a.stok - COALESCE((
           SELECT SUM(d.jumlah) FROM detail_pemesanan d
           JOIN pemesanan p ON p.id_pemesanan = d.pemesanan_id
           WHERE d.alat_id = a.id_alat
             AND p.tanggal_mulai <= %s AND p.tanggal_selesai >= %s
             AND (%s IS NULL OR p.id_pemesanan <> %s)
       ), 0), 0) AS tersedia
FROM alat_pertanian a JOIN kategori k ON k.id_kategori = a.kategori_id
ORDER BY a.id_alat
"""

# Supir yang tidak punya penugasan pada pemesanan lain di rentang tanggal tsb
# (ketersediaan supir mengikuti tanggal pemesanan).
SQL_SUPIR_TERSEDIA = """
SELECT u.id_user, u.username FROM users u
JOIN roles r ON r.id_role = u.role_id
WHERE r.nama_role = 'supir' AND u.id_user NOT IN (
    SELECT ps.supir_id FROM penugasan_supir ps
    JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id
    WHERE p.tanggal_mulai <= %s AND p.tanggal_selesai >= %s
      AND (%s IS NULL OR p.id_pemesanan <> %s))
ORDER BY u.username
"""


def jumlah_hari(mulai, selesai):
    return (selesai - mulai).days + 1


# ---------------------------------------------------------------- keranjang
def keranjang(exclude_id=None):
    """Pilih tanggal lalu alat. Kembalikan (mulai, selesai, daftar_item) atau None."""
    u.judul("Keranjang")
    print("Masukkan range tanggal penyewaan untuk mengecek alat yang tersedia.")
    while True:
        mulai = u.input_tanggal("Tanggal mulai   (YYYY-MM-DD)")
        selesai = u.input_tanggal("Tanggal selesai (YYYY-MM-DD)")
        if selesai < mulai:
            print("  ! Tanggal selesai tidak boleh sebelum tanggal mulai.")
            continue
        break
    hari = jumlah_hari(mulai, selesai)
    isi = {}  # id_alat -> item

    while True:
        alat = db.fetch_all(SQL_ALAT_TERSEDIA, (selesai, mulai, exclude_id, exclude_id))
        print(f"\nAlat tersedia {u.tgl(mulai)} s/d {u.tgl(selesai)} ({hari} hari):")
        u.tabel(["No", "Nama Alat", "Kategori", "Harga/hari", "Stok"],
                [[i, a["nama_alat"], a["nama_kategori"], u.rupiah(a["harga"]), a["tersedia"]]
                 for i, a in enumerate(alat, 1)])
        if isi:
            print("\nKeranjang:")
            u.tabel(["No", "Nama Alat", "Jumlah", "Subtotal"],
                    [[i, it["nama_alat"], it["jumlah"], u.rupiah(it["harga"] * it["jumlah"] * hari)]
                     for i, it in enumerate(isi.values(), 1)])
        else:
            print("\nKeranjang masih kosong.")

        pilih = u.pilih_nomor(alat, "Nomor alat yang dipesan", nol="selesai")
        if pilih is None:
            if isi:
                return mulai, selesai, list(isi.values())
            if u.konfirmasi("Keranjang kosong. Batalkan pemesanan?", default=True):
                return None
            continue
        if pilih["tersedia"] <= 0:
            print("  ! Stok alat ini habis pada tanggal tersebut.")
            continue
        jml = u.input_angka("Jumlah (0 = hapus dari keranjang)", 0, pilih["tersedia"])
        if jml == 0:
            isi.pop(pilih["id_alat"], None)
        else:
            isi[pilih["id_alat"]] = {"id_alat": pilih["id_alat"], "nama_alat": pilih["nama_alat"],
                                     "harga": pilih["harga"], "tarif_supir": pilih["tarif_supir"],
                                     "jumlah": jml}


def pilih_supir(mulai, selesai, exclude_id=None, current_id=None):
    """Tampilkan supir yang tersedia (nama saja), kembalikan id_user atau None."""
    rows = db.fetch_all(SQL_SUPIR_TERSEDIA, (selesai, mulai, exclude_id, exclude_id))
    if not rows:
        print("  ! Tidak ada supir yang tersedia pada rentang tanggal tersebut.")
        return None
    print("\nSupir yang tersedia:")
    u.tabel(["No", "Nama Supir"], [[i, r["username"]] for i, r in enumerate(rows, 1)])
    ada_current = current_id in [r["id_user"] for r in rows]
    while True:
        s = input("Nomor supir" + (" (Enter = tetap supir saat ini)" if ada_current else "")
                  + " (0 = batal): ").strip()
        if s == "" and ada_current:
            return current_id
        if s == "0":
            return None
        if s.isdigit() and 1 <= int(s) <= len(rows):
            return rows[int(s) - 1]["id_user"]
        print("  ! Nomor tidak valid.")


# ------------------------------------------------------------ helper simpan
def _simpan_detail(cur, pid, items, hari):
    for it in items:
        cur.execute("INSERT INTO detail_pemesanan (pemesanan_id, alat_id, jumlah, subtotal) "
                    "VALUES (%s, %s, %s, %s)",
                    (pid, it["id_alat"], it["jumlah"], it["harga"] * it["jumlah"] * hari))


def hitung_biaya(cur, pid):
    """Total sewa = jumlah subtotal. Total supir = tarif supir tiap jenis alat x jumlah hari."""
    cur.execute(
        "SELECT COALESCE(SUM(d.subtotal), 0) AS sewa, "
        "       COALESCE(SUM(a.tarif_supir), 0) * (p.tanggal_selesai - p.tanggal_mulai + 1) AS supir "
        "FROM pemesanan p "
        "JOIN detail_pemesanan d ON d.pemesanan_id = p.id_pemesanan "
        "JOIN alat_pertanian a ON a.id_alat = d.alat_id "
        "WHERE p.id_pemesanan = %s GROUP BY p.id_pemesanan", (pid,))
    r = cur.fetchone()
    return r["sewa"], r["supir"]


def _buat_penugasan(cur, pid, mulai, supir_id, perintah, total_supir):
    cur.execute("INSERT INTO penugasan_supir (pemesanan_id, tanggal_mulai, tanggal_selesai, "
                "supir_id, perintah, status) VALUES (%s, %s, NULL, %s, %s, 'belum mulai') "
                "RETURNING id_penugasan", (pid, mulai, supir_id, perintah))
    id_tugas = cur.fetchone()["id_penugasan"]
    cur.execute("INSERT INTO pembayaran_supir (penugasan_id, total, metode, status) "
                "VALUES (%s, %s, NULL, 'pending')", (id_tugas, total_supir))


# ------------------------------------------------------------------ daftar
def daftar_pemesanan():
    rows = db.fetch_all("SELECT * FROM pemesanan ORDER BY id_pemesanan")
    u.tabel(["No", "Nama Penyewa", "Lokasi Lahan", "Mulai", "Selesai", "Supir", "Status"],
            [[i, r["nama_penyewa"], f"{r['jalan']}, {r['kecamatan']}, {r['kabupaten']}",
              u.tgl(r["tanggal_mulai"]), u.tgl(r["tanggal_selesai"]),
              "Ya" if r["include_supir"] else "Tidak", r["status"]]
             for i, r in enumerate(rows, 1)])
    return rows


def kelola_pemesanan():
    while True:
        u.judul("Kelola Pemesanan")
        rows = daftar_pemesanan()
        pilih = u.menu(["Tambah pemesanan", "Edit pemesanan (hanya status pending)",
                        "Hapus pemesanan", "Detail"], kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        if pilih == 1:
            tambah_pemesanan()
        elif pilih == 2:
            edit_pemesanan(rows)
        elif pilih == 3:
            hapus_pemesanan(rows)
        else:
            p = u.pilih_nomor(rows, "Nomor pemesanan")
            if p:
                menu_detail(p["id_pemesanan"])


# ------------------------------------------------------------------ tambah
def tambah_pemesanan():
    hasil = keranjang()
    if not hasil:
        u.pesan("Pemesanan dibatalkan.")
        return
    mulai, selesai, items = hasil
    hari = jumlah_hari(mulai, selesai)

    u.judul("Data Pemesanan")
    nama = u.input_text("Nama penyewa", 100)
    print("Lokasi lahan:")
    jalan = u.input_text("  Jalan", 100)
    kec = u.input_text("  Kecamatan", 100)
    kab = u.input_text("  Kabupaten", 100)
    catatan = u.input_text("  Catatan (kosongkan jika tidak ada)", wajib=False)
    include = u.konfirmasi("Include supir?")
    supir_id = perintah = None
    if include:
        supir_id = pilih_supir(mulai, selesai)
        if supir_id is None:
            u.pesan("Supir tidak dipilih. Pemesanan dibatalkan.")
            return
        perintah = u.input_text("Perintah untuk supir")
    metode = u.input_pilihan("Metode pembayaran sewa (cash/transfer)", ["cash", "transfer"])

    est_sewa = sum(it["harga"] * it["jumlah"] * hari for it in items)
    est_supir = sum(it["tarif_supir"] for it in items) * hari if include else 0
    print(f"\nTotal sewa  : {u.rupiah(est_sewa)} ({hari} hari)")
    if include:
        print(f"Total supir : {u.rupiah(est_supir)}")
    if not u.konfirmasi("Simpan pemesanan?", default=True):
        u.pesan("Pemesanan dibatalkan.")
        return

    status = "berhasil" if metode == "cash" else "pending"
    with db.transaction() as cur:
        cur.execute("INSERT INTO pemesanan (nama_penyewa, jalan, kecamatan, kabupaten, catatan, "
                    "include_supir, tanggal_mulai, tanggal_selesai, status) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_pemesanan",
                    (nama, jalan, kec, kab, catatan, include, mulai, selesai, status))
        pid = cur.fetchone()["id_pemesanan"]
        _simpan_detail(cur, pid, items, hari)
        sewa, supir = hitung_biaya(cur, pid)
        cur.execute("INSERT INTO pembayaran_sewa (pemesanan_id, total, metode, status) "
                    "VALUES (%s, %s, %s, %s)", (pid, sewa, metode, status))
        if include:
            _buat_penugasan(cur, pid, mulai, supir_id, perintah, supir)
    u.pesan(f"Pemesanan berhasil dibuat (status: {status}).")


# -------------------------------------------------------------------- edit
def edit_pemesanan(daftar):
    p = u.pilih_nomor(daftar, "Nomor pemesanan yang diedit")
    if not p:
        return
    if p["status"] == "berhasil":
        u.pesan("Pemesanan berstatus 'berhasil' tidak dapat diedit.")
        return
    pid = p["id_pemesanan"]
    print("(Enter = pertahankan nilai lama)")
    nama = u.input_text("Nama penyewa", 100, default=p["nama_penyewa"])
    jalan = u.input_text("Jalan", 100, default=p["jalan"])
    kec = u.input_text("Kecamatan", 100, default=p["kecamatan"])
    kab = u.input_text("Kabupaten", 100, default=p["kabupaten"])
    catatan = u.input_text("Catatan (isi '-' untuk menghapus)", wajib=False, default=p["catatan"] or "")
    if catatan in ("", "-"):
        catatan = None

    mulai, selesai, items = p["tanggal_mulai"], p["tanggal_selesai"], None
    if u.konfirmasi("Ubah tanggal dan alat yang disewa?"):
        hasil = keranjang(exclude_id=pid)
        if hasil:
            mulai, selesai, items = hasil
        else:
            u.pesan("Tanggal dan alat tidak diubah.")

    lama = db.fetch_one("SELECT * FROM penugasan_supir WHERE pemesanan_id = %s", (pid,))
    include = u.konfirmasi("Include supir?", default=lama is not None)
    supir_id = perintah = None
    if include:
        supir_id = pilih_supir(mulai, selesai, exclude_id=pid,
                               current_id=lama["supir_id"] if lama else None)
        if supir_id is None:
            u.pesan("Supir tidak dipilih. Perubahan dibatalkan.")
            return
        perintah = u.input_text("Perintah untuk supir", default=lama["perintah"] if lama else None)
    elif lama and lama["status"] != "belum mulai":
        if not u.konfirmasi("Penugasan supir sudah berjalan. Tetap dihapus?"):
            return

    with db.transaction() as cur:
        cur.execute("UPDATE pemesanan SET nama_penyewa=%s, jalan=%s, kecamatan=%s, kabupaten=%s, "
                    "catatan=%s, include_supir=%s, tanggal_mulai=%s, tanggal_selesai=%s "
                    "WHERE id_pemesanan=%s",
                    (nama, jalan, kec, kab, catatan, include, mulai, selesai, pid))
        if items is not None:
            cur.execute("DELETE FROM detail_pemesanan WHERE pemesanan_id = %s", (pid,))
            _simpan_detail(cur, pid, items, jumlah_hari(mulai, selesai))
        sewa, supir = hitung_biaya(cur, pid)
        cur.execute("UPDATE pembayaran_sewa SET total = %s WHERE pemesanan_id = %s", (sewa, pid))
        if include and lama:
            cur.execute("UPDATE penugasan_supir SET supir_id=%s, perintah=%s, tanggal_mulai=%s "
                        "WHERE id_penugasan=%s", (supir_id, perintah, mulai, lama["id_penugasan"]))
            cur.execute("UPDATE pembayaran_supir SET total=%s WHERE penugasan_id=%s",
                        (supir, lama["id_penugasan"]))
        elif include:
            _buat_penugasan(cur, pid, mulai, supir_id, perintah, supir)
        elif lama:
            # penghapusan penugasan dilakukan lewat edit pemesanan (laporan & pembayaran ikut terhapus)
            cur.execute("DELETE FROM penugasan_supir WHERE id_penugasan = %s", (lama["id_penugasan"],))
    u.pesan("Pemesanan berhasil diperbarui.")


# ------------------------------------------------------------------- hapus
def hapus_pemesanan(daftar):
    p = u.pilih_nomor(daftar, "Nomor pemesanan yang dihapus")
    if p and u.konfirmasi(f"Hapus pemesanan atas nama '{p['nama_penyewa']}'? "
                          "(pembayaran & penugasan terkait ikut terhapus)"):
        db.execute("DELETE FROM pemesanan WHERE id_pemesanan = %s", (p["id_pemesanan"],))
        u.pesan("Pemesanan dihapus.")


# ------------------------------------------------------------------ detail
def menu_detail(pid):
    while True:
        u.judul("Detail Pemesanan")
        pilih = u.menu(["Lihat detail", "Lihat pembayaran"])
        if pilih == 0:
            return
        if pilih == 1:
            detail_pemesanan(pid)
        else:
            menu_pembayaran(pid)


def menu_pembayaran(pid):
    p = db.fetch_one("SELECT include_supir FROM pemesanan WHERE id_pemesanan = %s", (pid,))
    opsi = ["Lihat pembayaran sewa"]
    if p["include_supir"]:
        opsi.append("Lihat pembayaran supir")
    while True:
        u.judul("Pembayaran Pemesanan")
        pilih = u.menu(opsi)
        if pilih == 0:
            return
        if pilih == 1:
            pembayaran.kelola_pembayaran_sewa(pemesanan_id=pid)
        else:
            pembayaran.kelola_pembayaran_supir({"role": "admin"}, pemesanan_id=pid)


def detail_pemesanan(pid):
    while True:
        u.judul("Detail Pemesanan")
        rows = db.fetch_all(
            "SELECT d.id_detail, a.nama_alat, k.nama_kategori, a.harga, a.tarif_supir, d.jumlah, d.subtotal "
            "FROM detail_pemesanan d JOIN alat_pertanian a ON a.id_alat = d.alat_id "
            "JOIN kategori k ON k.id_kategori = a.kategori_id "
            "WHERE d.pemesanan_id = %s ORDER BY d.id_detail", (pid,))
        u.tabel(["No", "Nama Alat", "Jumlah"],
                [[i, r["nama_alat"], r["jumlah"]] for i, r in enumerate(rows, 1)])
        pilih = u.menu(["Lihat detail alat"])
        if pilih == 0:
            return
        r = u.pilih_nomor(rows, "Nomor detail yang dilihat")
        if r:
            print(f"\n  Nama alat   : {r['nama_alat']}")
            print(f"  Kategori    : {r['nama_kategori']}")
            print(f"  Harga/hari  : {u.rupiah(r['harga'])}")
            print(f"  Tarif supir : {u.rupiah(r['tarif_supir'])} /hari")
            print(f"  Jumlah      : {r['jumlah']}")
            print(f"  Subtotal    : {u.rupiah(r['subtotal'])}")
            u.pause()
