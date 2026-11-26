"""Penugasan supir (admin dan supir)."""
import database as db
import laporan
import pembayaran
import pemesanan
import utils as u

SQL_TUGAS = """
SELECT ps.id_penugasan, ps.pemesanan_id, ps.tanggal_mulai, ps.tanggal_selesai, ps.supir_id,
       ps.perintah, ps.status, us.username AS supir, p.nama_penyewa, p.jalan, p.kecamatan,
       p.kabupaten, p.tanggal_mulai AS pesan_mulai, p.tanggal_selesai AS pesan_selesai
FROM penugasan_supir ps
JOIN users us ON us.id_user = ps.supir_id
JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id
"""

URUTAN_STATUS = ["belum mulai", "dikerjakan", "selesai"]


def _ambil(supir_id=None, id_penugasan=None):
    query, params, kondisi = SQL_TUGAS, [], []
    if supir_id:
        kondisi.append("ps.supir_id = %s")
        params.append(supir_id)
    if id_penugasan:
        kondisi.append("ps.id_penugasan = %s")
        params.append(id_penugasan)
    if kondisi:
        query += " WHERE " + " AND ".join(kondisi)
    return db.fetch_all(query + " ORDER BY ps.id_penugasan", tuple(params))


def _tampil(rows, dengan_supir=True):
    headers = ["No"] + (["Supir"] if dengan_supir else []) + \
              ["Nama Penyewa", "Lokasi Lahan", "Mulai", "Selesai", "Perintah", "Status"]
    data = []
    for i, r in enumerate(rows, 1):
        baris = [i] + ([r["supir"]] if dengan_supir else []) + [
            r["nama_penyewa"], f"{r['jalan']}, {r['kecamatan']}, {r['kabupaten']}",
            u.tgl(r["tanggal_mulai"]), u.tgl(r["tanggal_selesai"]), r["perintah"], r["status"]]
        data.append(baris)
    u.tabel(headers, data)


# ------------------------------------------------------------------- admin
def menu_admin(user):
    while True:
        u.judul("Penugasan Supir")
        rows = _ambil()
        _tampil(rows)
        pilih = u.menu(["Edit penugasan (selain status)", "Lihat laporan", "Pembayaran supir"],
                       kembali="Kembali ke dashboard")
        if pilih == 0:
            return
        if pilih == 1:
            _edit(rows)
        elif pilih == 2:
            r = u.pilih_nomor(rows, "Nomor penugasan yang dilihat laporannya")
            if r:
                laporan.lihat_laporan_admin(r["id_penugasan"])
        else:
            r = u.pilih_nomor(rows, "Nomor penugasan")
            if r:
                pembayaran.kelola_pembayaran_supir(user, penugasan_id=r["id_penugasan"])


def _edit(rows):
    r = u.pilih_nomor(rows, "Nomor penugasan yang diedit")
    if not r:
        return
    if r["status"] == "selesai":
        u.pesan("Penugasan berstatus 'selesai' tidak dapat diedit.")
        return
    print("(Enter = pertahankan nilai lama; status hanya diubah oleh supir)")
    supir_id = pemesanan.pilih_supir(r["pesan_mulai"], r["pesan_selesai"],
                                     exclude_id=r["pemesanan_id"], current_id=r["supir_id"])
    if supir_id is None:
        u.pesan("Perubahan dibatalkan.")
        return
    perintah = u.input_text("Perintah untuk supir", default=r["perintah"])
    db.execute("UPDATE penugasan_supir SET supir_id=%s, perintah=%s WHERE id_penugasan=%s",
               (supir_id, perintah, r["id_penugasan"]))
    u.pesan("Penugasan diperbarui.")


# ------------------------------------------------------------------- supir
def menu_supir(user):
    while True:
        u.judul("Penugasan Supir")
        rows = _ambil(supir_id=user["id_user"])
        _tampil(rows, dengan_supir=False)
        if u.menu(["Pilih penugasan"], kembali="Kembali ke dashboard") == 0:
            return
        r = u.pilih_nomor(rows, "Nomor penugasan")
        if r:
            _kelola_satu(user, r["id_penugasan"])


def _kelola_satu(user, id_penugasan):
    while True:
        u.judul("Penugasan Terpilih")
        rows = _ambil(supir_id=user["id_user"], id_penugasan=id_penugasan)
        _tampil(rows, dengan_supir=False)
        r = rows[0]
        pilih = u.menu(["Ubah status penugasan", "Lihat laporan kerja", "Lihat pembayaran"])
        if pilih == 0:
            return
        if pilih == 1:
            _ubah_status(r)
        elif pilih == 2:
            laporan.kelola_laporan_supir(id_penugasan)
        else:
            pembayaran.kelola_pembayaran_supir(user, penugasan_id=id_penugasan)


def _ubah_status(r):
    idx = URUTAN_STATUS.index(r["status"])
    if idx == len(URUTAN_STATUS) - 1:
        u.pesan("Penugasan sudah selesai, status tidak bisa diubah lagi.")
        return
    berikut = URUTAN_STATUS[idx + 1]
    if not u.konfirmasi(f"Ubah status dari '{r['status']}' menjadi '{berikut}'?", default=True):
        return
    if berikut == "selesai":
        # tanggal selesai terisi otomatis pada hari supir menandai selesai
        db.execute("UPDATE penugasan_supir SET status = %s, tanggal_selesai = CURRENT_DATE "
                   "WHERE id_penugasan = %s", (berikut, r["id_penugasan"]))
    else:
        db.execute("UPDATE penugasan_supir SET status = %s WHERE id_penugasan = %s",
                   (berikut, r["id_penugasan"]))
    u.pesan(f"Status penugasan sekarang '{berikut}'.")
