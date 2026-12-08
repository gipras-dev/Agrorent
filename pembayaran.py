# Pembayaran sewa dan pembayaran supir.
# Pembayaran berstatus "berhasil" terkunci dan tidak bisa diedit lagi.

import database
from utils import (menu, cetak_tabel, input_angka, konfirmasi, tampil_judul,
                   tampil_error, rapikan_baris, gabung_lokasi)


# Memilih metode pembayaran (cash atau transfer)
def pilih_metode(metode_lama=None):
    print("Metode: 1. cash  2. transfer")
    default = None
    if metode_lama == "cash":
        default = 1
    if metode_lama == "transfer":
        default = 2
    pilihan = input_angka("Pilih metode", 1, 2, default=default)
    if pilihan == 1:
        return "cash"
    return "transfer"


# Memilih status pembayaran (pending atau berhasil)
def pilih_status(status_lama):
    print("Status: 1. pending  2. berhasil")
    default = 1
    if status_lama == "berhasil":
        default = 2
    pilihan = input_angka("Pilih status", 1, 2, default=default)
    if pilihan == 1:
        return "pending"
    return "berhasil"


# Mengambil pembayaran sewa milik satu pemesanan
def ambil_pembayaran_sewa(id_pemesanan):
    return database.ambil_satu(
        "SELECT id_pembayaran_sewa, total, metode, status, tanggal_pembayaran "
        "FROM pembayaran_sewa WHERE pemesanan_id = %s",
        (id_pemesanan,),
    )


# Mengambil pembayaran supir milik satu penugasan
def ambil_pembayaran_supir(id_penugasan):
    return database.ambil_satu(
        "SELECT pb.id_pembayaran_supir, pb.total, pb.metode, pb.status, "
        "pb.tanggal_pembayaran, ps.status, ps.pemesanan_id "
        "FROM pembayaran_supir pb JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
        "WHERE pb.penugasan_id = %s",
        (id_penugasan,),
    )


# Menyimpan perubahan pembayaran sewa dan menyamakan status pemesanan
def simpan_pembayaran_sewa(id_pemesanan, metode, status):
    if status == "berhasil":
        tanggal = "CURRENT_DATE"
    else:
        tanggal = "NULL"
    database.jalankan(
        "UPDATE pembayaran_sewa SET metode = %s, status = %s, tanggal_pembayaran = " + tanggal
        + " WHERE pemesanan_id = %s",
        (metode, status, id_pemesanan),
    )
    database.jalankan("UPDATE pemesanan SET status = %s WHERE id_pemesanan = %s", (status, id_pemesanan))
    database.simpan()


# Admin mengubah pembayaran sewa milik pemesanan terpilih
def edit_pembayaran_sewa(id_pemesanan):
    pembayaran = ambil_pembayaran_sewa(id_pemesanan)
    if pembayaran is None:
        tampil_error("Pembayaran sewa tidak ditemukan")
        return
    if pembayaran[3] == "berhasil":
        tampil_error("Pembayaran sudah berhasil dan tidak bisa diedit")
        return
    metode = pilih_metode(pembayaran[2])
    if metode == "cash":
        status = "berhasil"
        print("Pembayaran cash langsung berstatus berhasil.")
    else:
        status = pilih_status(pembayaran[3])
    if konfirmasi("Simpan perubahan?"):
        simpan_pembayaran_sewa(id_pemesanan, metode, status)
        print("Pembayaran sewa berhasil diubah.")


# Admin mengubah pembayaran supir, hanya jika penugasan sudah selesai
def edit_pembayaran_supir(id_penugasan):
    pembayaran = ambil_pembayaran_supir(id_penugasan)
    if pembayaran is None:
        tampil_error("Pembayaran supir tidak ditemukan")
        return
    if pembayaran[3] == "berhasil":
        tampil_error("Pembayaran sudah berhasil dan tidak bisa diedit")
        return
    if pembayaran[5] != "selesai":
        tampil_error("Pembayaran supir baru bisa diproses setelah penugasan selesai")
        return
    metode = pilih_metode(pembayaran[2])
    status = pilih_status(pembayaran[3])
    if not konfirmasi("Simpan perubahan?"):
        return
    if status == "berhasil":
        tanggal = "CURRENT_DATE"
    else:
        tanggal = "NULL"
    database.jalankan_simpan(
        "UPDATE pembayaran_supir SET metode = %s, status = %s, tanggal_pembayaran = " + tanggal
        + " WHERE penugasan_id = %s",
        (metode, status, id_penugasan),
    )
    print("Pembayaran supir berhasil diubah.")


# Menampilkan pembayaran sewa satu pemesanan
def tampil_pembayaran_sewa(id_pemesanan):
    print("Pembayaran sewa:")
    baris = database.ambil_semua(
        "SELECT id_pembayaran_sewa, total, metode, status, tanggal_pembayaran "
        "FROM pembayaran_sewa WHERE pemesanan_id = %s",
        (id_pemesanan,),
    )
    cetak_tabel(["ID", "Total", "Metode", "Status", "Tanggal bayar"], rapikan_baris(baris, (1,), (4,)))


# Menampilkan pembayaran supir satu pemesanan
def tampil_pembayaran_supir_pemesanan(id_pemesanan):
    print("Pembayaran supir:")
    baris = database.ambil_semua(
        "SELECT ps.id_penugasan, u.username, pb.total, pb.metode, pb.status, "
        "pb.tanggal_pembayaran, ps.status "
        "FROM pembayaran_supir pb "
        "JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
        "JOIN users u ON u.id_user = ps.supir_id "
        "WHERE ps.pemesanan_id = %s",
        (id_pemesanan,),
    )
    cetak_tabel(
        ["ID penugasan", "Supir", "Total", "Metode", "Status", "Tanggal bayar", "Status tugas"],
        rapikan_baris(baris, (2,), (5,)),
    )


# Menu pembayaran dari detail pemesanan (tanpa meminta nomor pembayaran)
def menu_pembayaran_pemesanan(id_pemesanan, include_supir):
    while True:
        tampil_judul("PEMBAYARAN PEMESANAN " + str(id_pemesanan))
        tampil_pembayaran_sewa(id_pemesanan)
        daftar = ["Edit pembayaran sewa"]
        if include_supir:
            tampil_pembayaran_supir_pemesanan(id_pemesanan)
            daftar.append("Edit pembayaran supir")
        pilihan = menu("MENU PEMBAYARAN", daftar)
        if pilihan == 0:
            return
        elif pilihan == 1:
            edit_pembayaran_sewa(id_pemesanan)
        elif pilihan == 2:
            id_penugasan = ambil_id_penugasan(id_pemesanan)
            edit_pembayaran_supir(id_penugasan)


# Mencari id penugasan milik satu pemesanan
def ambil_id_penugasan(id_pemesanan):
    baris = database.ambil_satu(
        "SELECT id_penugasan FROM penugasan_supir WHERE pemesanan_id = %s", (id_pemesanan,)
    )
    return baris[0]


# Admin melihat semua pembayaran sewa
def riwayat_sewa_admin():
    tampil_judul("RIWAYAT PEMBAYARAN SEWA")
    baris = database.ambil_semua(
        "SELECT pb.id_pembayaran_sewa, p.id_pemesanan, p.nama_penyewa, pb.total, "
        "pb.metode, pb.status, pb.tanggal_pembayaran "
        "FROM pembayaran_sewa pb JOIN pemesanan p ON p.id_pemesanan = pb.pemesanan_id "
        "ORDER BY pb.id_pembayaran_sewa"
    )
    cetak_tabel(
        ["ID", "ID pemesanan", "Penyewa", "Total", "Metode", "Status", "Tanggal bayar"],
        rapikan_baris(baris, (3,), (6,)),
    )


# Admin melihat semua pembayaran supir
def riwayat_supir_admin():
    tampil_judul("RIWAYAT PEMBAYARAN SUPIR")
    baris = database.ambil_semua(
        "SELECT pb.id_pembayaran_supir, ps.id_penugasan, u.username, pb.total, "
        "pb.metode, pb.status, pb.tanggal_pembayaran "
        "FROM pembayaran_supir pb "
        "JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
        "JOIN users u ON u.id_user = ps.supir_id "
        "ORDER BY pb.id_pembayaran_supir"
    )
    cetak_tabel(
        ["ID", "ID penugasan", "Supir", "Total", "Metode", "Status", "Tanggal bayar"],
        rapikan_baris(baris, (3,), (6,)),
    )


# Menu riwayat pembayaran untuk admin
def menu_riwayat_admin():
    while True:
        pilihan = menu("RIWAYAT PEMBAYARAN", ["Pembayaran sewa", "Pembayaran supir"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            riwayat_sewa_admin()
        elif pilihan == 2:
            riwayat_supir_admin()


# Supir melihat semua pembayaran jasa miliknya (hanya lihat)
def riwayat_supir(pengguna):
    tampil_judul("RIWAYAT PEMBAYARAN JASA - " + pengguna["username"].upper())
    baris = database.ambil_semua(
        "SELECT ps.id_penugasan, p.jalan, p.kecamatan, p.kabupaten, pb.total, "
        "pb.metode, pb.status, pb.tanggal_pembayaran "
        "FROM pembayaran_supir pb "
        "JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
        "JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id "
        "WHERE ps.supir_id = %s ORDER BY ps.id_penugasan",
        (pengguna["id"],),
    )
    tampil = []
    for isi in baris:
        lokasi = gabung_lokasi(isi[1], isi[2], isi[3])
        tampil.append([isi[0], lokasi, isi[4], isi[5], isi[6], isi[7]])
    tampil = rapikan_baris(tampil, (2,), (5,))
    cetak_tabel(["ID penugasan", "Lokasi lahan", "Total", "Metode", "Status", "Tanggal bayar"], tampil)


# Supir melihat pembayaran satu penugasan miliknya
def lihat_pembayaran_supir_milik(id_penugasan, id_supir):
    tampil_judul("PEMBAYARAN PENUGASAN " + str(id_penugasan))
    baris = database.ambil_semua(
        "SELECT pb.total, pb.metode, pb.status, pb.tanggal_pembayaran "
        "FROM pembayaran_supir pb JOIN penugasan_supir ps ON ps.id_penugasan = pb.penugasan_id "
        "WHERE ps.id_penugasan = %s AND ps.supir_id = %s",
        (id_penugasan, id_supir),
    )
    cetak_tabel(["Total", "Metode", "Status", "Tanggal bayar"], rapikan_baris(baris, (0,), (3,)))
