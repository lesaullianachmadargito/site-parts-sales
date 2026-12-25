-- Dijalankan di DuckDB dari folder utama repo.
create or replace table permintaan as select * from read_csv('data/permintaan.csv', header = true);
create or replace table barang as select * from read_csv('data/barang.csv', header = true);
create or replace table pelanggan as select * from read_csv('data/pelanggan.csv', header = true);
create or replace table peluang as select * from read_csv('data/peluang.csv', header = true);
create or replace table keluhan as select * from read_csv('data/keluhan.csv', header = true);

-- 1. Ke mana permintaan pergi
create or replace table hasil as
select hasil, count(*) as baris, sum(nilai_juta) as nilai from permintaan group by hasil order by nilai desc;

-- 2. Penjualan per bulan (barang terkirim)
create or replace table bulanan as
select strftime(tanggal, '%Y-%m') as bulan, sum(nilai_juta) filter (hasil like 'Terkirim%') as jual,
       sum(nilai_juta) filter (hasil = 'Beli di tempat lain') as hilang_stok, sum(nilai_juta) filter (hasil = 'Gugur karena harga') as hilang_harga,
       avg(case when hasil = 'Terkirim dari stok' then 1.0 else 0 end) as terpenuhi_langsung
from permintaan group by 1 order by 1;

-- 3. Kelompok barang yang paling banyak hilang karena rak kosong
create or replace table kelompok as
select b.kelompok, count(*) as baris, sum(p.nilai_juta) filter (p.hasil = 'Beli di tempat lain') as hilang_stok,
       sum(p.nilai_juta) filter (p.hasil = 'Beli di tempat lain' and b.menghentikan_unit = 1) as hilang_stok_henti,
       sum(p.nilai_juta) filter (p.hasil like 'Terkirim%') as jual
from permintaan p join barang b using (kode) group by 1 order by hilang_stok desc;

-- 4. Belanja pelanggan yang sudah masuk, dibanding perkiraan seluruh belanjanya
create or replace table porsi as
select l.kode, l.nama, l.usaha, l.unit, l.jarak_jam, l.unit * l.jam_per_unit_bulan * 0.045 as potensi_bulan,
       coalesce(sum(p.nilai_juta) filter (p.hasil like 'Terkirim%'), 0) / (329 / 30.4) as jual_bulan
from pelanggan l left join permintaan p on p.pelanggan = l.kode group by all order by l.kode;

-- 5. Peluang dan keluhan
create or replace table ringkas_peluang as
select count(*) as jumlah, sum(nilai_juta) as nilai, sum(nilai_juta * peluang) as tertimbang,
       count(*) filter (date '2026-11-30' - kontak_terakhir > 14) as dingin from peluang;
create or replace table ringkas_keluhan as
select sebab, count(*) as jumlah, avg(hari_selesai) as rata_hari, avg(case when hari_selesai <= batas_hari then 1.0 else 0 end) as tepat from keluhan group by 1 order by 2 desc;
