"""Menulis data.js untuk halaman web."""
import json
from angka import ROOT, buka
from asumsi import *
c = buka(); H = json.load(open(ROOT / "data" / "hasil.json")); q = lambda s: [list(r) for r in c.sql(s).fetchall()]
f = lambda x: float(x) if x is not None else 0
d = dict(barang=q("select kode, kelompok, harga_juta, modal_juta, waktu_kirim_hari, menghentikan_unit, pakai_per_hari, simpangan_harian, kelas, pesan_sekarang, isi_sekarang from barang"), kosong=H["kosong_mingguan"], pilihan=H["pilihan"], kurva=H["kurva"], lam=H["lam"],
         hasil={r[0]: [r[1], round(f(r[2]), 1)] for r in q("select * from hasil")}, bulan=[[r[0], round(f(r[1])), round(f(r[2])), round(f(r[3]))] for r in q("select * from bulanan")], target=TARGET_BULAN,
         kelompok=[[r[0], round(f(r[2])), round(f(r[3]))] for r in q("select * from kelompok")], pelanggan=[[r[0], r[1], r[2], r[3], float(r[4]), round(f(r[5])), round(f(r[6]))] for r in q("select * from porsi")],
         peluang=[[*r[:6], str(r[6]), int(r[7])] for r in q("select nomor, pelanggan, kebutuhan, nilai_juta, tahap, peluang, perkiraan_tutup, date '2026-11-30' - kontak_terakhir from peluang order by nilai_juta*peluang desc")],
         keluhan=[[r[0], r[1], round(f(r[2]), 1), round(f(r[3]), 3)] for r in q("select * from ringkas_keluhan")], siklus=HARI_SIKLUS, simpan=BIAYA_SIMPAN, henti=HILANG_HENTI, biasa=HILANG_BIASA)
(ROOT / "data.js").write_text("const D=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8"); print((ROOT / "data.js").stat().st_size)
