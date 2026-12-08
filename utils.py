# Fungsi bantu: input tervalidasi, cetak tabel, format rupiah dan tanggal.

from datetime import datetime

LEBAR_GARIS = 70
LEBAR_SEL_MAKS = 32

BANNER = """ 

█████╗  ██████╗ ██████╗  ██████╗ ██████╗ ███████╗███╗   ██╗████████╗
██╔══██╗██╔════╝ ██╔══██╗██╔═══██╗██╔══██╗██╔════╝████╗  ██║╚══██╔══╝
███████║██║  ███╗██████╔╝██║   ██║██████╔╝█████╗  ██╔██╗ ██║   ██║
██╔══██║██║   ██║██╔══██╗██║   ██║██╔══██╗██╔══╝  ██║╚██╗██║   ██║
██║  ██║╚██████╔╝██║  ██║╚██████╔╝██║  ██║███████╗██║ ╚████║   ██║
╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝   ╚═╝   """


# Mencetak header ASCII art AGRORENT
def tampil_header():
    print(BANNER)


# Mencetak judul halaman dengan garis pemisah =
def tampil_judul(teks):
    garis = "=" * LEBAR_GARIS
    print()
    print(garis)
    print(teks)
    print(garis)


# Mencetak pesan kesalahan diawali tanda !
def tampil_error(pesan):
    print("! " + pesan)


# Menyusun kalimat pertanyaan, lengkap dengan nilai lama bila ada
def susun_pertanyaan(pesan, default):
    if default is None:
        return pesan + ": "
    return pesan + " (Enter = tetap: " + str(default) + "): "


# Meminta teks dari pengguna sampai valid
def input_teks(pesan, boleh_kosong=False, maksimal=None, default=None):
    while True:
        teks = input(susun_pertanyaan(pesan, default)).strip()
        if teks == "" and default is not None:
            return default
        if teks == "" and not boleh_kosong:
            tampil_error("Tidak boleh kosong")
            continue
        if maksimal is not None and len(teks) > maksimal:
            tampil_error("Maksimal " + str(maksimal) + " karakter")
            continue
        return teks


# Meminta angka bulat dari pengguna sampai valid
def input_angka(pesan, minimal=None, maksimal=None, default=None, boleh_kosong=False):
    while True:
        teks = input(susun_pertanyaan(pesan, default)).strip()
        if teks == "" and default is not None:
            return default
        if teks == "" and boleh_kosong:
            return None
        if teks == "":
            tampil_error("Tidak boleh kosong")
            continue
        if not teks.isdigit():
            tampil_error("Masukkan angka bulat")
            continue
        angka = int(teks)
        if minimal is not None and angka < minimal:
            tampil_error("Angka minimal " + str(minimal))
            continue
        if maksimal is not None and angka > maksimal:
            tampil_error("Angka maksimal " + str(maksimal))
            continue
        return angka


# Meminta tanggal format YYYY-MM-DD, hasilnya objek date
def input_tanggal(pesan, default=None):
    while True:
        teks = input(susun_pertanyaan(pesan + " (YYYY-MM-DD)", default)).strip()
        if teks == "" and default is not None:
            return default
        try:
            tanggal = datetime.strptime(teks, "%Y-%m-%d").date()
        except ValueError:
            tampil_error("Format tanggal harus YYYY-MM-DD, contoh 2026-05-01")
            continue
        return tanggal


# Meminta konfirmasi Y/n, Enter dianggap Y
def konfirmasi(pesan):
    while True:
        jawaban = input(pesan + " [Y/n]: ").strip().lower()
        if jawaban == "" or jawaban == "y":
            return True
        if jawaban == "n":
            return False
        tampil_error("Jawab dengan Y atau n")


# Menampilkan menu bernomor, 0 untuk kembali, lalu mengembalikan pilihan
def menu(judul, daftar_pilihan, teks_nol="Kembali"):
    tampil_judul(judul)
    nomor = 1
    for pilihan in daftar_pilihan:
        print(str(nomor) + ". " + pilihan)
        nomor = nomor + 1
    print("0. " + teks_nol)
    return input_angka("Pilih menu", 0, len(daftar_pilihan))


# Mengubah satu isi sel menjadi teks pendek untuk tabel
def ubah_ke_teks(isi):
    if isi is None:
        return "-"
    teks = str(isi).replace("\n", " ")
    if len(teks) > LEBAR_SEL_MAKS:
        teks = teks[: LEBAR_SEL_MAKS - 3] + "..."
    return teks


# Mencetak satu baris tabel dengan lebar kolom tetap
def cetak_baris(isi_baris, lebar):
    hasil = "|"
    urutan = 0
    for isi in isi_baris:
        hasil = hasil + " " + isi.ljust(lebar[urutan]) + " |"
        urutan = urutan + 1
    print(hasil)


# Menghitung lebar tiap kolom dari judul dan isi
def hitung_lebar(judul_kolom, semua_baris):
    lebar = []
    for judul in judul_kolom:
        lebar.append(len(judul))
    for isi_baris in semua_baris:
        urutan = 0
        for isi in isi_baris:
            if len(isi) > lebar[urutan]:
                lebar[urutan] = len(isi)
            urutan = urutan + 1
    return lebar


# Mencetak tabel dengan kolom No di awal
def cetak_tabel(judul_kolom, baris):
    if len(baris) == 0:
        print("(Belum ada data)")
        return
    semua_baris = []
    nomor = 1
    for baris_asli in baris:
        isi_baris = [str(nomor)]
        for isi in baris_asli:
            isi_baris.append(ubah_ke_teks(isi))
        semua_baris.append(isi_baris)
        nomor = nomor + 1
    judul_lengkap = ["No"] + list(judul_kolom)
    lebar = hitung_lebar(judul_lengkap, semua_baris)
    garis = "+"
    for ukuran in lebar:
        garis = garis + "-" * (ukuran + 2) + "+"
    print(garis)
    cetak_baris(judul_lengkap, lebar)
    print(garis)
    for isi_baris in semua_baris:
        cetak_baris(isi_baris, lebar)
    print(garis)


# Mengubah angka menjadi format Rupiah, contoh Rp 1.500.000
def format_rupiah(angka):
    if angka is None:
        return "-"
    bulat = int(round(angka))
    teks = "{:,}".format(bulat).replace(",", ".")
    return "Rp " + teks


# Mengubah tanggal menjadi teks YYYY-MM-DD
def format_tanggal(tanggal):
    if tanggal is None:
        return "-"
    return tanggal.strftime("%Y-%m-%d")


# Menghitung jumlah hari sewa, hari mulai dan selesai ikut dihitung
def hitung_hari(tanggal_mulai, tanggal_selesai):
    selisih = tanggal_selesai - tanggal_mulai
    return selisih.days + 1


# Menggabungkan jalan, kecamatan, kabupaten menjadi satu lokasi
def gabung_lokasi(jalan, kecamatan, kabupaten):
    return jalan + ", " + kecamatan + ", " + kabupaten


# Memformat kolom uang (Rupiah) dan kolom tanggal pada setiap baris
def rapikan_baris(baris, kolom_uang=(), kolom_tanggal=()):
    hasil = []
    for isi_baris in baris:
        baru = list(isi_baris)
        for posisi in kolom_uang:
            baru[posisi] = format_rupiah(baru[posisi])
        for posisi in kolom_tanggal:
            baru[posisi] = format_tanggal(baru[posisi])
        hasil.append(baru)
    return hasil
