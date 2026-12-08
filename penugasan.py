# Penugasan supir. Admin hanya melihat, supir mengubah status dan mengisi laporan.

import database
import laporan
import pembayaran
from utils import (menu, cetak_tabel, input_angka, konfirmasi, tampil_judul,
                   tampil_error, rapikan_baris, gabung_lokasi)

URUTAN_STATUS = ["belum mulai", "dikerjakan", "selesai"]


# Mengubah baris penugasan menjadi baris tabel (tanpa nama penyewa)
def siapkan_baris(baris, dengan_supir):
    hasil = []
    for isi in baris:
        lokasi = gabung_lokasi(isi[2], isi[3], isi[4])
        satu_baris = [isi[0]]
        if dengan_supir:
            satu_baris.append(isi[1])
        satu_baris = satu_baris + [lokasi, isi[5], isi[6], isi[7], isi[8]]
        hasil.append(satu_baris)
    return hasil


# Admin melihat daftar semua penugasan
def tampil_penugasan_admin():
    baris = database.ambil_semua(
        "SELECT ps.id_penugasan, u.username, p.jalan, p.kecamatan, p.kabupaten, "
        "ps.tanggal_mulai, ps.tanggal_selesai, ps.perintah, ps.status "
        "FROM penugasan_supir ps "
        "JOIN users u ON u.id_user = ps.supir_id "
        "JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id "
        "ORDER BY ps.id_penugasan"
    )
    tampil = rapikan_baris(siapkan_baris(baris, True), (), (3, 4))
    cetak_tabel(["ID", "Supir", "Lokasi lahan", "Tanggal mulai", "Tanggal selesai", "Perintah", "Status"], tampil)


# Supir melihat daftar penugasan miliknya saja
def tampil_penugasan_supir(id_supir):
    baris = database.ambil_semua(
        "SELECT ps.id_penugasan, u.username, p.jalan, p.kecamatan, p.kabupaten, "
        "ps.tanggal_mulai, ps.tanggal_selesai, ps.perintah, ps.status "
        "FROM penugasan_supir ps "
        "JOIN users u ON u.id_user = ps.supir_id "
        "JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id "
        "WHERE ps.supir_id = %s ORDER BY ps.id_penugasan",
        (id_supir,),
    )
    tampil = rapikan_baris(siapkan_baris(baris, False), (), (2, 3))
    cetak_tabel(["ID", "Lokasi lahan", "Tanggal mulai", "Tanggal selesai", "Perintah", "Status"], tampil)


# Menu penugasan untuk admin (hanya lihat)
def menu_penugasan_admin():
    while True:
        tampil_judul("DAFTAR PENUGASAN SUPIR")
        tampil_penugasan_admin()
        pilihan = menu("PENUGASAN SUPIR", ["Lihat laporan kerja", "Pembayaran supir"])
        if pilihan == 0:
            return
        id_penugasan = input_angka("ID penugasan (Enter = batal)", boleh_kosong=True)
        if id_penugasan is None:
            continue
        ada = database.ambil_satu("SELECT id_penugasan FROM penugasan_supir WHERE id_penugasan = %s", (id_penugasan,))
        if ada is None:
            tampil_error("Penugasan tidak ditemukan")
        elif pilihan == 1:
            laporan.lihat_laporan(id_penugasan)
        elif pilihan == 2:
            menu_pembayaran_supir_admin(id_penugasan)


# Admin melihat dan memproses pembayaran supir satu penugasan
def menu_pembayaran_supir_admin(id_penugasan):
    while True:
        tampil_judul("PEMBAYARAN SUPIR - PENUGASAN " + str(id_penugasan))
        data = pembayaran.ambil_pembayaran_supir(id_penugasan)
        tampil = rapikan_baris([[data[1], data[2], data[3], data[4], data[5]]], (0,), (3,))
        cetak_tabel(["Total", "Metode", "Status", "Tanggal bayar", "Status tugas"], tampil)
        pilihan = menu("MENU PEMBAYARAN SUPIR", ["Edit pembayaran"])
        if pilihan == 0:
            return
        pembayaran.edit_pembayaran_supir(id_penugasan)


# Supir memilih satu penugasan miliknya: id bila ada, 0 bila tidak ada, None bila batal
def pilih_penugasan_milik(id_supir):
    id_penugasan = input_angka("ID penugasan (Enter = batal)", boleh_kosong=True)
    if id_penugasan is None:
        return None
    baris = database.ambil_satu(
        "SELECT id_penugasan FROM penugasan_supir WHERE id_penugasan = %s AND supir_id = %s",
        (id_penugasan, id_supir),
    )
    if baris is None:
        tampil_error("Penugasan tidak ditemukan")
        return 0
    return id_penugasan


# Supir mengubah status penugasan hanya satu langkah ke depan
def ubah_status(id_penugasan, id_supir):
    baris = database.ambil_satu(
        "SELECT status FROM penugasan_supir WHERE id_penugasan = %s AND supir_id = %s",
        (id_penugasan, id_supir),
    )
    urutan = URUTAN_STATUS.index(baris[0])
    if urutan == len(URUTAN_STATUS) - 1:
        tampil_error("Penugasan sudah selesai, status tidak bisa diubah lagi")
        return
    status_baru = URUTAN_STATUS[urutan + 1]
    if not konfirmasi("Ubah status dari '" + baris[0] + "' menjadi '" + status_baru + "'?"):
        return
    if status_baru == "selesai":
        database.jalankan("UPDATE penugasan_supir SET tanggal_selesai = CURRENT_DATE WHERE id_penugasan = %s", (id_penugasan,))
    database.jalankan("UPDATE penugasan_supir SET status = %s WHERE id_penugasan = %s", (status_baru, id_penugasan))
    database.simpan()
    print("Status berhasil diubah menjadi " + status_baru + ".")


# Menu satu penugasan untuk supir
def menu_satu_penugasan(id_penugasan, id_supir):
    while True:
        pilihan = menu(
            "PENUGASAN " + str(id_penugasan),
            ["Ubah status", "Lihat laporan kerja", "Isi atau edit laporan kerja", "Lihat pembayaran"],
        )
        if pilihan == 0:
            return
        elif pilihan == 1:
            ubah_status(id_penugasan, id_supir)
        elif pilihan == 2:
            laporan.lihat_laporan(id_penugasan)
        elif pilihan == 3:
            laporan.isi_laporan(id_penugasan)
        elif pilihan == 4:
            pembayaran.lihat_pembayaran_supir_milik(id_penugasan, id_supir)


# Menu penugasan untuk supir
def menu_penugasan_supir(pengguna):
    while True:
        tampil_judul("PENUGASAN SUPIR - " + pengguna["username"].upper())
        tampil_penugasan_supir(pengguna["id"])
        print("Pilih ID penugasan untuk membuka menunya, atau kosongkan untuk kembali.")
        id_penugasan = pilih_penugasan_milik(pengguna["id"])
        if id_penugasan is None:
            return
        if id_penugasan > 0:
            menu_satu_penugasan(id_penugasan, pengguna["id"])
