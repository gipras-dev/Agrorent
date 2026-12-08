# Laporan kerja supir. Satu penugasan hanya punya satu laporan, dan tidak bisa dihapus.

import database
from utils import tampil_judul, input_teks, tampil_error, format_tanggal


# Mengambil laporan milik satu penugasan (None bila belum ada)
def ambil_laporan(id_penugasan):
    return database.ambil_satu(
        "SELECT isi, tanggal FROM laporan_kerja WHERE penugasan_id = %s", (id_penugasan,)
    )


# Menampilkan laporan kerja satu penugasan
def lihat_laporan(id_penugasan):
    tampil_judul("LAPORAN KERJA - PENUGASAN " + str(id_penugasan))
    laporan = ambil_laporan(id_penugasan)
    if laporan is None:
        print("(Laporan belum dibuat)")
        return
    print("Tanggal : " + format_tanggal(laporan[1]))
    print("Isi     : " + laporan[0])


# Membuat laporan baru atau mengubah laporan yang sudah ada
def isi_laporan(id_penugasan):
    tampil_judul("ISI LAPORAN KERJA - PENUGASAN " + str(id_penugasan))
    lama = ambil_laporan(id_penugasan)
    if lama is None:
        isi = input_teks("Isi laporan")
        database.jalankan_simpan(
            "INSERT INTO laporan_kerja (penugasan_id, isi, tanggal) VALUES (%s, %s, CURRENT_DATE)",
            (id_penugasan, isi),
        )
        print("Laporan berhasil dibuat.")
    else:
        isi = input_teks("Isi laporan", default=lama[0])
        database.jalankan_simpan(
            "UPDATE laporan_kerja SET isi = %s WHERE penugasan_id = %s", (isi, id_penugasan)
        )
        print("Laporan berhasil diubah.")
