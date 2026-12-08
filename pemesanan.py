# Pemesanan sewa alat: keranjang, simpan, edit, hapus, dan detail (khusus admin).

import database
import pembayaran
from utils import (menu, cetak_tabel, input_teks, input_angka, input_tanggal, konfirmasi,
                   tampil_judul, tampil_error, format_rupiah, format_tanggal,
                   hitung_hari, gabung_lokasi, rapikan_baris)


# ---------------------------------------------------------------
# Bagian 1: cek stok dan supir
# ---------------------------------------------------------------

# Meminta tanggal mulai dan selesai, selesai tidak boleh sebelum mulai
def input_rentang_tanggal(mulai_lama=None, selesai_lama=None):
    while True:
        mulai = input_tanggal("Tanggal mulai", default=mulai_lama)
        selesai = input_tanggal("Tanggal selesai", default=selesai_lama)
        if selesai < mulai:
            tampil_error("Tanggal selesai tidak boleh sebelum tanggal mulai")
        else:
            return mulai, selesai


# Menghitung sisa stok satu alat pada rentang tanggal (abaikan satu pemesanan)
def hitung_sisa_stok(id_alat, mulai, selesai, id_abaikan):
    baris = database.ambil_satu(
        "SELECT a.stok - COALESCE(("
        "  SELECT SUM(d.jumlah) FROM detail_pemesanan d "
        "  JOIN pemesanan p ON p.id_pemesanan = d.pemesanan_id "
        "  WHERE d.alat_id = a.id_alat AND p.tanggal_mulai <= %s "
        "  AND p.tanggal_selesai >= %s AND p.id_pemesanan <> %s), 0) "
        "FROM alat_pertanian a WHERE a.id_alat = %s",
        (selesai, mulai, id_abaikan, id_alat),
    )
    if baris is None:
        return 0
    return int(baris[0])


# Menampilkan alat beserta sisa stok pada rentang tanggal
def tampil_alat_tersedia(mulai, selesai):
    semua_alat = database.ambil_semua(
        "SELECT id_alat, nama_alat, harga, tarif_supir FROM alat_pertanian ORDER BY id_alat"
    )
    tampil = []
    for alat in semua_alat:
        sisa = hitung_sisa_stok(alat[0], mulai, selesai, 0)
        tampil.append([alat[0], alat[1], format_rupiah(alat[2]), format_rupiah(alat[3]), sisa])
    cetak_tabel(["ID", "Nama alat", "Harga/hari", "Tarif supir/hari", "Sisa stok"], tampil)


# Mengambil daftar supir yang tidak bentrok pada rentang tanggal
def ambil_supir_tersedia(mulai, selesai, id_abaikan):
    return database.ambil_semua(
        "SELECT u.id_user, u.username, u.telepon FROM users u "
        "JOIN roles r ON r.id_role = u.role_id "
        "WHERE r.nama_role = 'supir' AND u.id_user NOT IN ("
        "  SELECT ps.supir_id FROM penugasan_supir ps "
        "  JOIN pemesanan p ON p.id_pemesanan = ps.pemesanan_id "
        "  WHERE p.tanggal_mulai <= %s AND p.tanggal_selesai >= %s AND p.id_pemesanan <> %s) "
        "ORDER BY u.id_user",
        (selesai, mulai, id_abaikan),
    )


# Meminta admin memilih supir yang tersedia, mengembalikan id supir atau None
def pilih_supir(mulai, selesai):
    daftar = ambil_supir_tersedia(mulai, selesai, 0)
    if len(daftar) == 0:
        tampil_error("Tidak ada supir yang tersedia pada tanggal itu")
        return None
    print("Supir yang tersedia:")
    cetak_tabel(["ID", "Username", "Telepon"], daftar)
    while True:
        id_supir = input_angka("ID supir")
        for supir in daftar:
            if supir[0] == id_supir:
                return id_supir
        tampil_error("Pilih ID supir dari tabel di atas")


# ---------------------------------------------------------------
# Bagian 2: keranjang dan perhitungan total
# ---------------------------------------------------------------

# Menambah satu alat ke keranjang (dictionary id_alat -> jumlah)
def tambah_ke_keranjang(keranjang, id_alat, mulai, selesai):
    sisa = hitung_sisa_stok(id_alat, mulai, selesai, 0)
    sudah_di_keranjang = 0
    if id_alat in keranjang:
        sudah_di_keranjang = keranjang[id_alat]
    boleh_tambah = sisa - sudah_di_keranjang
    if boleh_tambah <= 0:
        tampil_error("Stok alat tidak cukup pada tanggal itu")
        return
    jumlah = input_angka("Jumlah (maks " + str(boleh_tambah) + ")", 1, boleh_tambah)
    keranjang[id_alat] = sudah_di_keranjang + jumlah
    print("Masuk keranjang.")


# Menampilkan isi keranjang saat ini
def tampil_keranjang(keranjang):
    baris = []
    for id_alat in keranjang:
        alat = database.ambil_satu("SELECT nama_alat FROM alat_pertanian WHERE id_alat = %s", (id_alat,))
        baris.append([id_alat, alat[0], keranjang[id_alat]])
    print("Isi keranjang:")
    cetak_tabel(["ID", "Nama alat", "Jumlah"], baris)


# Mengisi keranjang sampai admin menekan Enter untuk lanjut
def isi_keranjang(mulai, selesai):
    keranjang = {}
    while True:
        tampil_alat_tersedia(mulai, selesai)
        id_alat = input_angka("ID alat (Enter = lanjut)", boleh_kosong=True)
        if id_alat is None and len(keranjang) == 0:
            tampil_error("Keranjang masih kosong, pilih minimal satu alat")
        elif id_alat is None:
            return keranjang
        elif database.ambil_satu("SELECT id_alat FROM alat_pertanian WHERE id_alat = %s", (id_alat,)) is None:
            tampil_error("Alat tidak ditemukan")
        else:
            tambah_ke_keranjang(keranjang, id_alat, mulai, selesai)
            tampil_keranjang(keranjang)


# Menghitung total sewa, total supir, dan subtotal tiap alat
def hitung_total(keranjang, hari):
    total_sewa = 0
    total_tarif_supir = 0
    daftar_detail = []
    for id_alat in keranjang:
        alat = database.ambil_satu("SELECT harga, tarif_supir FROM alat_pertanian WHERE id_alat = %s", (id_alat,))
        subtotal = alat[0] * keranjang[id_alat] * hari
        daftar_detail.append([id_alat, keranjang[id_alat], subtotal])
        total_sewa = total_sewa + subtotal
        total_tarif_supir = total_tarif_supir + alat[1]
    total_supir = total_tarif_supir * hari
    return total_sewa, total_supir, daftar_detail


# ---------------------------------------------------------------
# Bagian 3: tambah pemesanan
# ---------------------------------------------------------------

# Meminta data penyewa dan lokasi lahan, mengembalikan dictionary
def input_data_penyewa():
    data = {}
    data["nama"] = input_teks("Nama penyewa", maksimal=100)
    data["jalan"] = input_teks("Jalan", maksimal=100)
    data["kecamatan"] = input_teks("Kecamatan", maksimal=100)
    data["kabupaten"] = input_teks("Kabupaten", maksimal=100)
    data["catatan"] = input_teks("Catatan (boleh kosong)", boleh_kosong=True)
    return data


# Menampilkan ringkasan sebelum pemesanan disimpan
def tampil_ringkasan(data, hari, total_sewa, total_supir):
    tampil_judul("RINGKASAN PEMESANAN")
    print("Penyewa        : " + data["nama"])
    print("Lokasi lahan   : " + gabung_lokasi(data["jalan"], data["kecamatan"], data["kabupaten"]))
    print("Tanggal sewa   : " + format_tanggal(data["mulai"]) + " s/d " + format_tanggal(data["selesai"]))
    print("Jumlah hari    : " + str(hari))
    print("Metode bayar   : " + data["metode"])
    print("Total sewa     : " + format_rupiah(total_sewa))
    if data["include_supir"]:
        print("Total supir    : " + format_rupiah(total_supir))
    else:
        print("Total supir    : - (tanpa supir)")


# Menyimpan pemesanan, detail, pembayaran sewa, dan penugasan supir
def simpan_pemesanan(data, daftar_detail, total_sewa, total_supir):
    if data["metode"] == "cash":
        status = "berhasil"
    else:
        status = "pending"
    id_pemesanan = database.jalankan_ambil_id(
        "INSERT INTO pemesanan (nama_penyewa, jalan, kecamatan, kabupaten, catatan, "
        "include_supir, tanggal_mulai, tanggal_selesai, status, tanggal_pemesanan) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE) RETURNING id_pemesanan",
        (data["nama"], data["jalan"], data["kecamatan"], data["kabupaten"], data["catatan"],
         data["include_supir"], data["mulai"], data["selesai"], status),
    )
    for detail in daftar_detail:
        database.jalankan(
            "INSERT INTO detail_pemesanan (pemesanan_id, alat_id, jumlah, subtotal) VALUES (%s, %s, %s, %s)",
            (id_pemesanan, detail[0], detail[1], detail[2]),
        )
    simpan_pembayaran_awal(id_pemesanan, data, total_sewa, status)
    if data["include_supir"]:
        simpan_penugasan_awal(id_pemesanan, data, total_supir)
    database.simpan()
    return id_pemesanan


# Membuat pembayaran sewa awal (cash langsung berhasil dan berisi tanggal)
def simpan_pembayaran_awal(id_pemesanan, data, total_sewa, status):
    tanggal = "NULL"
    if status == "berhasil":
        tanggal = "CURRENT_DATE"
    database.jalankan(
        "INSERT INTO pembayaran_sewa (pemesanan_id, total, metode, status, tanggal_pembayaran) "
        "VALUES (%s, %s, %s, %s, " + tanggal + ")",
        (id_pemesanan, total_sewa, data["metode"], status),
    )


# Membuat penugasan supir dan pembayaran supir (status pending, metode kosong)
def simpan_penugasan_awal(id_pemesanan, data, total_supir):
    id_penugasan = database.jalankan_ambil_id(
        "INSERT INTO penugasan_supir (pemesanan_id, tanggal_mulai, supir_id, perintah, status) "
        "VALUES (%s, %s, %s, %s, 'belum mulai') RETURNING id_penugasan",
        (id_pemesanan, data["mulai"], data["id_supir"], data["perintah"]),
    )
    database.jalankan(
        "INSERT INTO pembayaran_supir (penugasan_id, total, metode, status) VALUES (%s, %s, NULL, 'pending')",
        (id_penugasan, total_supir),
    )


# Menanyakan apakah pakai supir, lalu memilih supir dan perintah
def input_data_supir(data):
    data["include_supir"] = False
    data["id_supir"] = None
    data["perintah"] = None
    if not konfirmasi("Pakai supir?"):
        return
    id_supir = pilih_supir(data["mulai"], data["selesai"])
    if id_supir is None:
        print("Pemesanan dilanjutkan tanpa supir.")
        return
    data["include_supir"] = True
    data["id_supir"] = id_supir
    data["perintah"] = input_teks("Perintah penugasan untuk supir")


# Alur lengkap tambah pemesanan
def tambah_pemesanan():
    tampil_judul("TAMBAH PEMESANAN")
    data = {}
    data["mulai"], data["selesai"] = input_rentang_tanggal()
    hari = hitung_hari(data["mulai"], data["selesai"])
    keranjang = isi_keranjang(data["mulai"], data["selesai"])
    data.update(input_data_penyewa())
    input_data_supir(data)
    data["metode"] = pembayaran.pilih_metode()
    total_sewa, total_supir, daftar_detail = hitung_total(keranjang, hari)
    if not data["include_supir"]:
        total_supir = 0
    tampil_ringkasan(data, hari, total_sewa, total_supir)
    if not konfirmasi("Simpan pemesanan ini?"):
        print("Pemesanan dibatalkan.")
        return
    id_pemesanan = simpan_pemesanan(data, daftar_detail, total_sewa, total_supir)
    print("Pemesanan berhasil disimpan dengan ID " + str(id_pemesanan) + ".")


# ---------------------------------------------------------------
# Bagian 4: daftar, edit, hapus
# ---------------------------------------------------------------

# Menampilkan daftar semua pemesanan
def tampil_daftar_pemesanan():
    baris = database.ambil_semua(
        "SELECT id_pemesanan, nama_penyewa, jalan, kecamatan, kabupaten, tanggal_mulai, "
        "tanggal_selesai, include_supir, tanggal_pemesanan, status "
        "FROM pemesanan ORDER BY id_pemesanan"
    )
    tampil = []
    for isi in baris:
        supir = "Tidak"
        if isi[7]:
            supir = "Ya"
        lokasi = gabung_lokasi(isi[2], isi[3], isi[4])
        tampil.append([isi[0], isi[1], lokasi, isi[5], isi[6], supir, isi[8], isi[9]])
    tampil = rapikan_baris(tampil, (), (3, 4, 6))
    cetak_tabel(["ID", "Penyewa", "Lokasi lahan", "Mulai", "Selesai", "Supir", "Tgl pesan", "Status"], tampil)


# Mengambil satu pemesanan berdasarkan id
def ambil_pemesanan(id_pemesanan):
    return database.ambil_satu(
        "SELECT id_pemesanan, nama_penyewa, jalan, kecamatan, kabupaten, catatan, "
        "include_supir, tanggal_mulai, tanggal_selesai, status FROM pemesanan WHERE id_pemesanan = %s",
        (id_pemesanan,),
    )


# Meminta ID pemesanan lalu mengembalikan datanya (None bila batal atau salah)
def pilih_pemesanan(pesan):
    id_pemesanan = input_angka(pesan + " (Enter = batal)", boleh_kosong=True)
    if id_pemesanan is None:
        return None
    data = ambil_pemesanan(id_pemesanan)
    if data is None:
        tampil_error("Pemesanan tidak ditemukan")
    return data


# Mengubah nama penyewa, lokasi, dan catatan
def ubah_data_penyewa(data):
    nama = input_teks("Nama penyewa", maksimal=100, default=data[1])
    jalan = input_teks("Jalan", maksimal=100, default=data[2])
    kecamatan = input_teks("Kecamatan", maksimal=100, default=data[3])
    kabupaten = input_teks("Kabupaten", maksimal=100, default=data[4])
    catatan = input_teks("Catatan", boleh_kosong=True, default=data[5])
    database.jalankan_simpan(
        "UPDATE pemesanan SET nama_penyewa = %s, jalan = %s, kecamatan = %s, "
        "kabupaten = %s, catatan = %s WHERE id_pemesanan = %s",
        (nama, jalan, kecamatan, kabupaten, catatan, data[0]),
    )
    print("Data pemesanan berhasil diubah.")


# Mengecek stok semua alat pesanan untuk tanggal baru, True bila cukup
def stok_cukup_untuk_tanggal(id_pemesanan, mulai, selesai):
    detail = database.ambil_semua(
        "SELECT alat_id, jumlah FROM detail_pemesanan WHERE pemesanan_id = %s", (id_pemesanan,)
    )
    for isi in detail:
        sisa = hitung_sisa_stok(isi[0], mulai, selesai, id_pemesanan)
        if sisa < isi[1]:
            tampil_error("Stok alat ID " + str(isi[0]) + " tidak cukup pada tanggal baru")
            return False
    return True


# Mengecek supir pemesanan ini masih bebas pada tanggal baru, True bila bebas
def supir_bebas_untuk_tanggal(id_pemesanan, mulai, selesai):
    penugasan = database.ambil_satu(
        "SELECT supir_id FROM penugasan_supir WHERE pemesanan_id = %s", (id_pemesanan,)
    )
    if penugasan is None:
        return True
    tersedia = ambil_supir_tersedia(mulai, selesai, id_pemesanan)
    for supir in tersedia:
        if supir[0] == penugasan[0]:
            return True
    tampil_error("Supir yang ditugaskan bentrok pada tanggal baru")
    return False


# Menghitung ulang subtotal detail dan total pembayaran sesuai jumlah hari baru
def hitung_ulang_total(id_pemesanan, hari_lama, hari_baru):
    detail = database.ambil_semua(
        "SELECT id_detail, subtotal FROM detail_pemesanan WHERE pemesanan_id = %s", (id_pemesanan,)
    )
    total_sewa = 0
    for isi in detail:
        subtotal_baru = isi[1] / hari_lama * hari_baru
        database.jalankan("UPDATE detail_pemesanan SET subtotal = %s WHERE id_detail = %s", (subtotal_baru, isi[0]))
        total_sewa = total_sewa + subtotal_baru
    database.jalankan("UPDATE pembayaran_sewa SET total = %s WHERE pemesanan_id = %s", (total_sewa, id_pemesanan))
    database.jalankan(
        "UPDATE pembayaran_supir SET total = total / %s * %s WHERE penugasan_id IN "
        "(SELECT id_penugasan FROM penugasan_supir WHERE pemesanan_id = %s)",
        (hari_lama, hari_baru, id_pemesanan),
    )


# Mengubah tanggal sewa, lalu mengecek ulang stok, supir, dan total
def ubah_tanggal_sewa(data):
    mulai, selesai = input_rentang_tanggal(data[7], data[8])
    if not stok_cukup_untuk_tanggal(data[0], mulai, selesai):
        return
    if not supir_bebas_untuk_tanggal(data[0], mulai, selesai):
        return
    hari_lama = hitung_hari(data[7], data[8])
    hari_baru = hitung_hari(mulai, selesai)
    database.jalankan(
        "UPDATE pemesanan SET tanggal_mulai = %s, tanggal_selesai = %s WHERE id_pemesanan = %s",
        (mulai, selesai, data[0]),
    )
    database.jalankan("UPDATE penugasan_supir SET tanggal_mulai = %s WHERE pemesanan_id = %s", (mulai, data[0]))
    hitung_ulang_total(data[0], hari_lama, hari_baru)
    database.simpan()
    print("Tanggal sewa berhasil diubah, total dihitung ulang.")


# Edit pemesanan, hanya boleh selama status belum berhasil
def edit_pemesanan():
    tampil_judul("EDIT PEMESANAN")
    tampil_daftar_pemesanan()
    data = pilih_pemesanan("ID pemesanan yang diedit")
    if data is None:
        return
    if data[9] == "berhasil":
        tampil_error("Pemesanan berstatus berhasil tidak bisa diedit")
        return
    pilihan = menu("EDIT PEMESANAN " + str(data[0]), ["Data penyewa, lokasi, catatan", "Tanggal sewa"])
    if pilihan == 1:
        ubah_data_penyewa(data)
    elif pilihan == 2:
        ubah_tanggal_sewa(data)


# Hapus pemesanan (beserta detail, pembayaran, dan penugasannya)
def hapus_pemesanan():
    tampil_judul("HAPUS PEMESANAN")
    tampil_daftar_pemesanan()
    data = pilih_pemesanan("ID pemesanan yang dihapus")
    if data is None:
        return
    if data[9] == "berhasil":
        tampil_error("Pemesanan berstatus berhasil tidak bisa dihapus")
        return
    if konfirmasi("Yakin hapus pemesanan ini beserta detail dan penugasannya?"):
        database.jalankan_simpan("DELETE FROM pemesanan WHERE id_pemesanan = %s", (data[0],))
        print("Pemesanan berhasil dihapus.")


# ---------------------------------------------------------------
# Bagian 5: detail pemesanan
# ---------------------------------------------------------------

# Menampilkan rincian satu alat dalam pemesanan
def tampil_rincian_alat(id_pemesanan, id_alat):
    baris = database.ambil_satu(
        "SELECT a.nama_alat, k.nama_kategori, a.harga, a.tarif_supir, d.jumlah, d.subtotal "
        "FROM detail_pemesanan d JOIN alat_pertanian a ON a.id_alat = d.alat_id "
        "JOIN kategori k ON k.id_kategori = a.kategori_id "
        "WHERE d.pemesanan_id = %s AND d.alat_id = %s",
        (id_pemesanan, id_alat),
    )
    if baris is None:
        tampil_error("Alat tidak ada di pemesanan ini")
        return
    tampil_judul("RINCIAN ALAT")
    print("Nama alat       : " + baris[0])
    print("Kategori        : " + baris[1])
    print("Harga per hari  : " + format_rupiah(baris[2]))
    print("Tarif supir/hari: " + format_rupiah(baris[3]))
    print("Jumlah          : " + str(baris[4]))
    print("Subtotal        : " + format_rupiah(baris[5]))


# Menampilkan tabel alat dalam pemesanan, lalu rincian satu alat
def lihat_detail(id_pemesanan):
    tampil_judul("DETAIL PEMESANAN " + str(id_pemesanan))
    baris = database.ambil_semua(
        "SELECT a.id_alat, a.nama_alat, d.jumlah, d.subtotal "
        "FROM detail_pemesanan d JOIN alat_pertanian a ON a.id_alat = d.alat_id "
        "WHERE d.pemesanan_id = %s ORDER BY d.id_detail",
        (id_pemesanan,),
    )
    cetak_tabel(["ID alat", "Nama alat", "Jumlah", "Subtotal"], rapikan_baris(baris, (3,)))
    id_alat = input_angka("ID alat untuk melihat rincian (Enter = kembali)", boleh_kosong=True)
    if id_alat is not None:
        tampil_rincian_alat(id_pemesanan, id_alat)


# Menu detail pemesanan: lihat detail atau lihat pembayaran
def menu_detail():
    tampil_daftar_pemesanan()
    data = pilih_pemesanan("Nomor (ID) pemesanan")
    if data is None:
        return
    while True:
        pilihan = menu("DETAIL PEMESANAN " + str(data[0]), ["Lihat detail", "Lihat pembayaran"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            lihat_detail(data[0])
        elif pilihan == 2:
            pembayaran.menu_pembayaran_pemesanan(data[0], data[6])


# Menu kelola pemesanan
def menu_pemesanan():
    while True:
        pilihan = menu("PEMESANAN", ["Lihat daftar", "Tambah", "Edit", "Hapus", "Detail"])
        if pilihan == 0:
            return
        elif pilihan == 1:
            tampil_daftar_pemesanan()
        elif pilihan == 2:
            tambah_pemesanan()
        elif pilihan == 3:
            edit_pemesanan()
        elif pilihan == 4:
            hapus_pemesanan()
        elif pilihan == 5:
            menu_detail()
