"""Pembayaran sewa dan pembayaran supir."""
import database as db
import utils as u

METODE = ["cash", "transfer"]
STATUS = ["pending", "berhasil"]


# ------------------------------------------------------------ pembayaran sewa
def kelola_pembayaran_sewa(pemesanan_id=None):
    """Admin: lihat dan edit pembayaran sewa (semua, atau satu pemesanan)."""
    while True:
        u.judul("Pembayaran Sewa")
        query = ("SELECT ps.id_pembayaran_sewa, p.id_pemesanan, p.nama_penyewa, p.jalan, p.kecamatan, "
                 "p.kabupaten, p.tanggal_mulai, p.tanggal_selesai, ps.total, ps.metode, ps.status "
                 "FROM pembayaran_sewa ps JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id")
        params = ()
        if pemesanan_id:
            query += " WHERE p.id_pemesanan = %s"
            params = (pemesanan_id,)
        rows = db.fetch_all(query + " ORDER BY ps.id_pembayaran_sewa", params)
        u.tabel(["No", "Nama Penyewa", "Lokasi Lahan", "Mulai", "Selesai", "Total", "Metode", "Status"],
                [[i, r["nama_penyewa"], f"{r['jalan']}, {r['kecamatan']}, {r['kabupaten']}",
                  u.tgl(r["tanggal_mulai"]), u.tgl(r["tanggal_selesai"]), u.rupiah(r["total"]),
                  r["metode"], r["status"]] for i, r in enumerate(rows, 1)])
        if u.menu(["Edit pembayaran"]) == 0:
            return
        r = u.pilih_nomor(rows, "Nomor pembayaran yang diedit")
        if not r:
            continue
        metode = u.input_pilihan("Metode (cash/transfer)", METODE, default=r["metode"])
        default_status = "berhasil" if metode == "cash" else r["status"]
        status = u.input_pilihan("Status (pending/berhasil)", STATUS, default=default_status)
        with db.transaction() as cur:
            cur.execute("UPDATE pembayaran_sewa SET metode=%s, status=%s WHERE id_pembayaran_sewa=%s",
                        (metode, status, r["id_pembayaran_sewa"]))
            # status pemesanan mengikuti status pembayaran sewa
            cur.execute("UPDATE pemesanan SET status=%s WHERE id_pemesanan=%s",
                        (status, r["id_pemesanan"]))
        u.pesan("Pembayaran sewa diperbarui.")


# ----------------------------------------------------------- pembayaran supir
def kelola_pembayaran_supir(user, penugasan_id=None, pemesanan_id=None):
    """Admin: lihat + edit. Supir: hanya melihat pembayaran miliknya."""
    admin = user["role"] == "admin"
    while True:
        u.judul("Pembayaran Supir")
        query = ("SELECT pb.id_pembayaran_supir, pb.total, pb.metode, pb.status, "
                 "ps.id_penugasan, ps.status AS status_tugas, us.username AS supir, p.nama_penyewa "
                 "FROM pembayaran_supir pb JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
                 "JOIN users us ON us.id_user = ps.supir_id "
                 "JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id WHERE TRUE")
        params = []
        if not admin:
            query += " AND ps.supir_id = %s"
            params.append(user["id_user"])
        if penugasan_id:
            query += " AND ps.id_penugasan = %s"
            params.append(penugasan_id)
        if pemesanan_id:
            query += " AND ps.pemesanan_id = %s"
            params.append(pemesanan_id)
        rows = db.fetch_all(query + " ORDER BY pb.id_pembayaran_supir", tuple(params))
        u.tabel(["No", "Supir", "Nama Penyewa", "Total", "Metode", "Status Bayar", "Status Tugas"],
                [[i, r["supir"], r["nama_penyewa"], u.rupiah(r["total"]), r["metode"] or "-",
                  r["status"], r["status_tugas"]] for i, r in enumerate(rows, 1)])

        if u.menu(["Edit pembayaran"] if admin else []) == 0:
            return
        r = u.pilih_nomor(rows, "Nomor pembayaran yang diedit")
        if not r:
            continue
        if r["status_tugas"] != "selesai":
            u.pesan("Supir baru dapat dibayar setelah penugasan berstatus 'selesai'.")
            continue
        metode = u.input_pilihan("Metode pembayaran (cash/transfer)", METODE, default=r["metode"])
        status = u.input_pilihan("Status (pending/berhasil)", STATUS, default=r["status"])
        db.execute("UPDATE pembayaran_supir SET metode=%s, status=%s WHERE id_pembayaran_supir=%s",
                   (metode, status, r["id_pembayaran_supir"]))
        u.pesan("Pembayaran supir diperbarui.")
