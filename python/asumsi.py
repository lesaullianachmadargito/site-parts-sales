"""Semua anggapan ada di sini. Distributor, site, pelanggan, barang, harga, dan data seluruhnya fiktif."""
from datetime import date

BENIH = 20261225
MULAI = date(2026, 1, 5)              # Senin
HARI = 329                            # sampai 29 November 2026
HARI_UJI = 175                        # 29 Juni 2026: aturan stok dihitung dari hari sebelumnya, diuji sesudahnya
TARGET_BULAN = 1_450                  # juta rupiah per bulan
ULANGAN = 40

# kode: nama, jenis usaha, jumlah unit, jam per unit per bulan, porsi belanja yang sudah masuk ke kita, jarak jam
PELANGGAN = {
    "P01": ("Bara Lintas Utara", "Tambang batu bara", 46, 520, .46, 1.2),
    "P02": ("Karya Gali Mandiri", "Kontraktor tambang", 38, 540, .38, 1.5),
    "P03": ("Meratus Angkut", "Kontraktor angkutan", 52, 460, .22, 2.0),
    "P04": ("Tirta Mineral", "Tambang mineral", 24, 480, .31, 3.5),
    "P05": ("Sawit Hulu Makmur", "Perkebunan dan pabrik sawit", 18, 260, .28, 2.5),
    "P06": ("Jalan Raya Borneo", "Konstruksi jalan", 21, 300, .34, 1.8),
    "P07": ("Hutan Lestari Jaya", "Kehutanan", 15, 280, .18, 4.0),
    "P08": ("Dermaga Curah Timur", "Pelabuhan curah", 12, 410, .41, 1.0),
}
BELANJA_PER_JAM = 0.045               # juta rupiah suku cadang per unit per jam kerja (anggapan)

# kelompok: jumlah barang, harga jual juta (min, maks), margin, rata-rata permintaan per minggu (min, maks), waktu kirim hari (min, maks), porsi yang menghentikan unit
KELOMPOK = {
    "Selang dan sambungan hidrolik": (12, .35, 3.2, .31, 1.6, 9.0, 7, 16, .70),
    "Filter dan pelumasan": (12, .18, 1.6, .24, 4.0, 18.0, 6, 14, .20),
    "Gigi bucket dan pelat aus": (12, .9, 7.5, .27, 1.2, 7.0, 14, 35, .45),
    "Kerangka bawah": (9, 4.5, 38.0, .22, .15, .9, 25, 48, .75),
    "Kelistrikan dan lampu": (10, .25, 6.5, .33, .8, 5.0, 8, 24, .35),
    "Komponen vessel dan trailer": (9, 1.2, 16.0, .28, .3, 2.0, 18, 40, .55),
}
# aturan stok sekarang: sama untuk semua barang
SEKARANG_PESAN, SEKARANG_ISI = 21, 45      # pesan ulang saat stok < 21 hari pemakaian, isi sampai 45 hari
# aturan usulan: cadangan mengikuti waktu kirim, laba yang hilang bila kosong, dan modal yang tertahan
BIAYA_SIMPAN = .20                     # per tahun dari nilai modal
HARI_SIKLUS = {"A": 12, "B": 18, "C": 32}

# pembeli yang menemukan rak kosong
HILANG_HENTI, HILANG_BIASA = .82, .40      # peluang membeli di tempat lain
HILANG_HARGA = .055                        # penawaran gugur karena harga
DISKON_TAMBAHAN = .05                      # pilihan A
HILANG_HARGA_DISKON = .022
