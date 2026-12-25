# Rak Site: penjualan dan stok suku cadang di lokasi tambang

Satu site menjual 64 jenis suku cadang alat berat ke 8 pelanggan. Target meleset 10%. Proyek ini mencari sebabnya, menguji empat pilihan, lalu menyiapkan alat kerja untuk kepala penjualan site.

**Halaman:** https://lesaullianachmadargito.github.io/site-parts-sales/

Distributor, pelanggan, barang, harga, dan seluruh data fiktif (simulasi 5 Januari sampai 29 November 2026).

## Temuan

| Angka | Nilai |
|---|---|
| Penjualan terhadap target | 90,3% |
| Hilang karena rak kosong | Rp1.382 juta |
| Hilang karena harga | Rp846 juta |
| Diskon tambahan 5% | laba kotor turun 15,4% |
| Stok diatur ulang, modal sama | laba kotor naik 1,7% |
| Tambahan stok sekitar Rp250 juta | laba kotor naik sekitar Rp71 juta dalam lima bulan |

Aturan stok dihitung dari 25 minggu pertama dan diuji pada 22 minggu berikutnya, 40 kali simulasi per pilihan.

## Isi

- `python/asumsi.py`: semua anggapan
- `python/simulasi.py`: permintaan, stok harian, dan empat pilihan
- `sql/angka.sql`: angka utama di DuckDB
- `python/buat_excel.py`: `files/buku-kerja-site.xlsx`, 9 lembar dan 5.493 rumus. Dua belas angka dicocokkan dengan SQL.

## Menjalankan

```
pip install numpy duckdb openpyxl
cd python
python simulasi.py && python data_lain.py && python buat_excel.py && python buat_halaman.py
```
