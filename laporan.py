"""Laporan kerja supir (satu laporan per penugasan)."""
import database as db
import utils as u


def _ambil(penugasan_id):
    return db.fetch_one("SELECT * FROM laporan_kerja WHERE penugasan_id = %s", (penugasan_id,))


def _tampilkan(lap):
    if lap is None:
        print("\n  Belum ada laporan.")
        return
    print(f"\n  Tanggal : {u.tgl(lap['tanggal'])}")
    print(f"  Isi     : {lap['isi']}")


def lihat_laporan_admin(penugasan_id):
    """Admin hanya bisa melihat."""
    u.judul("Laporan Kerja")
    _tampilkan(_ambil(penugasan_id))
    u.menu([])


def kelola_laporan_supir(penugasan_id):
    """Supir: lihat, tambah (jika belum ada), edit (jika sudah ada). Tidak bisa dihapus."""
    while True:
        u.judul("Laporan Kerja")
        lap = _ambil(penugasan_id)
        _tampilkan(lap)
        pilih = u.menu(["Edit laporan" if lap else "Tambahkan laporan"])
        if pilih == 0:
            return
        if lap:
            isi = u.input_text("Isi laporan", default=lap["isi"])
            db.execute("UPDATE laporan_kerja SET isi = %s WHERE penugasan_id = %s", (isi, penugasan_id))
            u.pesan("Laporan diperbarui.")
        else:
            isi = u.input_text("Isi laporan")
            db.execute("INSERT INTO laporan_kerja (penugasan_id, isi, tanggal) "
                       "VALUES (%s, %s, CURRENT_DATE)", (penugasan_id, isi))
            u.pesan("Laporan ditambahkan.")
