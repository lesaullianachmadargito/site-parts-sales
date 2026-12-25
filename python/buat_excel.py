"""Buku kerja site. Angka laporan dihitung dengan rumus dari lembar Permintaan."""
import json
from datetime import date
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Font, PatternFill
from angka import ROOT, buka
from asumsi import *
from xl import Buku, L
c = buka(); H = json.load(open(ROOT / "data" / "hasil.json")); wb = Workbook(); wb.remove(wb.active); b = Buku(wb, "2F4858")
q = lambda s: c.sql(s).fetchall()
merah, kuning, hijau = (PatternFill("solid", bgColor=x) for x in ("F6CFC8", "FCE8B2", "CFE8D5"))
ring = b.lembar("Ringkasan", "Ringkasan site", "Distributor suku cadang fiktif, data simulasi 5 Januari sampai 29 November 2026. Nilai dalam juta rupiah.", [44, 18, 18, 18, 18, 18])
tgt = b.lembar("Target", "Target dan penjualan per bulan", "Ubah target di sel kuning. Penjualan dihitung dari barang yang benar-benar terkirim.", [12, 12, 13, 12, 15, 15, 14])
stk = b.lembar("Stok", "Batas pesan ulang per barang", "Cadangan mengikuti waktu kirim, laba yang hilang bila rak kosong, dan modal yang tertahan. Pemakaian dihitung dari 25 minggu pertama.", [9, 29, 10, 10, 9, 11, 10, 10, 7, 11, 11, 8, 10, 10, 10, 10, 12])
pen = b.lembar("Penawaran", "Batas bawah harga saat negosiasi", "Isi sel kuning. Lembar ini menunjukkan sisa laba dan berapa banyak barang tambahan yang harus terjual untuk menutup diskon.", [42, 18, 4, 46, 16])
pel = b.lembar("Peluang", "Peluang yang masih terbuka", "Nilai tertimbang = nilai x peluang pada tahapnya. Kontak lebih dari 14 hari ditandai.", [9, 10, 28, 11, 24, 9, 13, 13, 12, 12, 24])
plg = b.lembar("Pelanggan", "Pelanggan dan rencana kunjungan", "Perkiraan belanja = jumlah unit x jam kerja x biaya suku cadang per jam. Kunjungan dibagi menurut belanja yang belum masuk dan jarak.", [8, 24, 26, 8, 12, 13, 13, 11, 13, 10, 12, 12])
kel = b.lembar("Keluhan", "Catatan keluhan", "Batas 3 hari, garansi komponen 7 hari.", [9, 12, 10, 30, 12, 11, 11, 4, 30, 10, 12, 14])
per = b.lembar("Periksa", "Pemeriksaan", "Angka utama Excel dibandingkan dengan SQL. Selisih harus nol.", [48, 18, 18, 12, 10])
prm = b.lembar("Permintaan", "Semua permintaan pelanggan", "Satu baris per barang yang diminta, termasuk yang gagal dijual.", [9, 12, 8, 11, 9, 11, 21, 12, 9])

rows = q("select nomor, tanggal, kode, pelanggan, jumlah, nilai_juta, hasil, tunggu_hari from permintaan order by nomor")
b.judul(prm, 4, ["Nomor", "Tanggal", "Kode", "Pelanggan", "Jumlah", "Nilai", "Hasil", "Tunggu (hari)", "Bulan"])
for i, r in enumerate(rows, 5):
    for j, v in enumerate(r, 1): prm.cell(i, j, v)
    prm.cell(i, 2).number_format = "dd/mm/yyyy"; prm.cell(i, 9, f"=MONTH(B{i})")
N = 4 + len(rows); b.tabel(prm, "Permintaan", f"A4:I{N}"); prm.freeze_panes = "A5"
P = lambda k: f"Permintaan!${k}$5:${k}${N}"

b.judul(tgt, 4, ["Bulan", "Target", "Terjual", "Capaian", "Hilang: rak kosong", "Hilang: harga", "Dilayani dari stok"])
for m in range(1, 12):
    r = 4 + m; tgt.cell(r, 1, date(2026, m, 1)).number_format = "mmm yyyy"; b.isi(tgt, f"B{r}", TARGET_BULAN, "#,##0")
    b.baris(tgt, r, [f'=SUMIFS({P("F")},{P("I")},MONTH(A{r}),{P("G")},"Terkirim*")', f"=C{r}/B{r}", f'=SUMIFS({P("F")},{P("I")},MONTH(A{r}),{P("G")},"Beli di tempat lain")',
             f'=SUMIFS({P("F")},{P("I")},MONTH(A{r}),{P("G")},"Gugur karena harga")', f'=COUNTIFS({P("I")},MONTH(A{r}),{P("G")},"Terkirim dari stok")/COUNTIFS({P("I")},MONTH(A{r}))'], {3: "#,##0", 4: "0.0%", 5: "#,##0", 6: "#,##0", 7: "0.0%"}, 3)
b.baris(tgt, 16, ["Jumlah"] + [f"=SUM({k}5:{k}15)" if k != "D" else "=C16/B16" for k in "BCDEF"] + [f'=COUNTIFS({P("G")},"Terkirim dari stok")/COUNTA({P("G")})'], {2: "#,##0", 3: "#,##0", 4: "0.0%", 5: "#,##0", 6: "#,##0", 7: "0.0%"})
for x in tgt[16]: x.font = Font(bold=True)
g = BarChart(); g.type = "col"; g.title = "Terjual dan target per bulan (juta rupiah)"; g.height, g.width = 8.5, 20
g.add_data(Reference(tgt, min_col=3, min_row=4, max_row=15), titles_from_data=True); g.set_categories(Reference(tgt, min_col=1, min_row=5, max_row=15))
g.series[0].graphicalProperties.solidFill = "2F6F8F"; g.gapWidth = 45; g.title.overlay = False
ln = LineChart(); ln.add_data(Reference(tgt, min_col=2, min_row=4, max_row=15), titles_from_data=True); ln.series[0].graphicalProperties.line.solidFill = "A8432F"; ln.series[0].smooth = False; g += ln
g.x_axis.delete = g.y_axis.delete = False; g.x_axis.number_format = "mmm"; g.legend.position = "b"; tgt.add_chart(g, "I4")

stk["A3"] = "Biaya simpan per tahun"; b.isi(stk, "D3", BIAYA_SIMPAN, "0%"); stk["F3"] = "Pengetat modal"; b.isi(stk, "H3", round(H["lam"], 2), "0.00")
stk["J3"] = "Peluang batal: henti / biasa"; b.isi(stk, "M3", HILANG_HENTI, "0%"); b.isi(stk, "N3", HILANG_BIASA, "0%")
b.judul(stk, 5, ["Kode", "Kelompok", "Harga", "Modal", "Kirim (hari)", "Unit berhenti?", "Pakai / hari", "Simpangan", "Kelas", "Rugi bila kosong", "Biaya tahan", "z", "Pesan ulang", "Isi sampai", "Pesan (lama)", "Isi (lama)", "Beda modal"])
bar = q("select * from barang order by kode")
for i, r in enumerate(bar, 6):
    b.baris(stk, i, [r[0], r[1], r[2], r[3], r[4], "Ya" if r[5] else "Tidak", r[6], r[7], r[8], f'=(C{i}-D{i})*IF(F{i}="Ya",$M$3,$N$3)', f"=D{i}*$D$3*E{i}/365*$H$3",
        f"=MIN(2.4,MAX(-0.6,_xlfn.NORM.S.INV(J{i}/(J{i}+K{i}))))", f"=ROUNDUP(MAX(0,G{i}*E{i}+L{i}*H{i}*SQRT(E{i}))-0.000000001,0)", f'=M{i}+MAX(1,ROUNDUP(G{i}*IF(I{i}="A",{HARI_SIKLUS["A"]},IF(I{i}="B",{HARI_SIKLUS["B"]},{HARI_SIKLUS["C"]}))-0.000000001,0))',
        r[9], r[10], f"=((M{i}+N{i})-(O{i}+P{i}))/2*D{i}"], {3: "#,##0.00", 4: "#,##0.00", 7: "0.00", 8: "0.00", 10: "0.00", 11: "0.00", 12: "0.00", 17: "#,##0.0"})
S = 5 + len(bar); stk.freeze_panes = "C6"; stk.auto_filter.ref = f"A5:Q{S}"
stk.conditional_formatting.add(f"Q6:Q{S}", CellIsRule(operator="greaterThan", formula=["0"], fill=hijau)); stk.conditional_formatting.add(f"Q6:Q{S}", CellIsRule(operator="lessThan", formula=["0"], fill=merah))

for r, (a, v, f) in enumerate([("Harga satuan (juta)", 7.5, "#,##0.00"), ("Modal satuan (juta)", 5.4, "#,##0.00"), ("Jumlah", 40, "0"), ("Diskon yang diminta", .08, "0.0%"), ("Tempo pembayaran (hari)", 60, "0"), ("Biaya dana per tahun", .11, "0.0%"), ("Laba terendah yang boleh disetujui di site", .16, "0.0%")], 5):
    pen.cell(r, 1, a); b.isi(pen, f"B{r}", v, f)
for r, (a, f, n) in enumerate([("Nilai penawaran setelah diskon", "=B5*(1-B8)*B7", "#,##0.0"), ("Biaya menunggu pembayaran", "=B12*B10*B9/365", "#,##0.0"), ("Laba kotor bersih", "=B12-B6*B7-B13", "#,##0.0"), ("Laba dari nilai penawaran", "=B14/B12", "0.0%"),
        ("Diskon terbesar yang masih boleh", "=MAX(0,1-B6/(B5*(1-B11-B10*B9/365)))", "0.0%"), ("Harga terendah per satuan", "=B6/(1-B11-B10*B9/365)", "#,##0.00"), ("Tambahan jumlah untuk menutup diskon", "=(B5-B6)/(B5*(1-B8)-B6)-1", "0%"), ("Keputusan", '=IF(B15>=B11,"Boleh disetujui di site","Tawar balik atau minta persetujuan")', "@")], 12):
    b.baris(pen, r, [a, f], {2: n})
pen["A19"].font = pen["B19"].font = Font(bold=True)
pen["D4"] = "Yang ditawarkan sebelum menurunkan harga"; pen["D4"].font = Font(bold=True)
for r, t in enumerate(["1. Pembayaran 14 hari: menghemat biaya dana", "2. Kirim bertahap sesuai jadwal servis", "3. Barang titipan di gudang pelanggan untuk unit yang berhenti", "4. Harga tetap 6 bulan dengan jumlah minimum", "5. Pelatihan pemeriksaan keausan bagi mekanik"], 5): pen.cell(r, 4, t)
pen["D11"] = "Tempo turun ke 14 hari, laba menjadi"; pen["E11"] = "=(B12-B6*B7-B12*B10*14/365)/B12"; pen["E11"].number_format = "0.0%"

b.judul(pel, 5, ["Nomor", "Pelanggan", "Kebutuhan", "Nilai", "Tahap", "Peluang", "Perkiraan tutup", "Kontak terakhir", "Tertimbang", "Hari diam", "Langkah berikutnya"]); pel["A3"] = "Tanggal laporan"; b.isi(pel, "C3", date(2026, 11, 30), "dd/mm/yyyy")
opp = q("select * from peluang order by nilai_juta * peluang desc")
for i, r in enumerate(opp, 6): b.baris(pel, i, [*r, f"=D{i}*F{i}", f"=$C$3-H{i}", f'=IF(J{i}>14,"Hubungi minggu ini",IF(F{i}>=0.7,"Kunci jadwal pesanan",IF(F{i}>=0.45,"Bahas penawaran","Gali kebutuhan")))'], {4: "#,##0", 6: "0%", 7: "dd/mm/yyyy", 8: "dd/mm/yyyy", 9: "#,##0", 10: "0"})
O = 5 + len(opp); b.baris(pel, O + 1, ["Jumlah", "", "", f"=SUM(D6:D{O})", "", "", "", "", f"=SUM(I6:I{O})", f'=COUNTIF(J6:J{O},">14")', "kontak lebih dari 14 hari"], {4: "#,##0", 9: "#,##0"})
pel.conditional_formatting.add(f"J6:J{O}", CellIsRule(operator="greaterThan", formula=["14"], fill=merah)); pel.freeze_panes = "A6"

plg["A3"] = "Biaya suku cadang per unit per jam (juta)"; b.isi(plg, "E3", BELANJA_PER_JAM, "0.000"); plg["G3"] = "Kunjungan per bulan"; b.isi(plg, "I3", 40, "0")
b.judul(plg, 5, ["Kode", "Nama", "Usaha", "Unit", "Jam / unit / bulan", "Perkiraan belanja", "Terjual / bulan", "Porsi kita", "Belum masuk", "Jarak (jam)", "Bobot", "Kunjungan / bulan"])
for i, r in enumerate(q("select kode, nama, usaha, unit, jam_per_unit_bulan, jarak_jam from pelanggan order by kode"), 6):
    b.baris(plg, i, [*r[:5], f"=D{i}*E{i}*$E$3", f'=SUMIFS({P("F")},{P("D")},A{i},{P("G")},"Terkirim*")/(329/30.4)', f"=G{i}/F{i}", f"=F{i}-G{i}", float(r[5]), f"=I{i}/(2+J{i})", f"=ROUND($I$3*K{i}/SUM($K$6:$K$13),0)"], {6: "#,##0", 7: "#,##0", 8: "0%", 9: "#,##0", 10: "0.0", 11: "#,##0", 12: "0"})
b.baris(plg, 14, ["Jumlah", "", "", "=SUM(D6:D13)", "", "=SUM(F6:F13)", "=SUM(G6:G13)", "=G14/F14", "=SUM(I6:I13)", "", "", "=SUM(L6:L13)"], {6: "#,##0", 7: "#,##0", 8: "0%", 9: "#,##0"})

b.judul(kel, 5, ["Nomor", "Tanggal", "Pelanggan", "Sebab", "Selesai (hari)", "Batas (hari)", "Tepat?"])
kr = q("select * from keluhan order by nomor")
for i, r in enumerate(kr, 6): b.baris(kel, i, [*r, f'=IF(E{i}<=F{i},"Ya","Tidak")'], {2: "dd/mm/yyyy"})
K = 5 + len(kr); b.judul(kel, 5, ["Sebab", "Jumlah", "Rata-rata hari", "Tepat batas"], 9)
for i, (s,) in enumerate(q("select sebab from ringkas_keluhan order by jumlah desc"), 6): b.baris(kel, i, [s, f"=COUNTIF($D$6:$D${K},I{i})", f"=AVERAGEIF($D$6:$D${K},I{i},$E$6:$E${K})", f'=COUNTIFS($D$6:$D${K},I{i},$G$6:$G${K},"Ya")/J{i}'], {11: "0.0", 12: "0%"}, 9)
kel.conditional_formatting.add(f"G6:G{K}", CellIsRule(operator="equal", formula=['"Tidak"'], fill=merah))

for i, (a, f, n) in enumerate([("Terjual Januari sampai November", "=Target!C16", "#,##0"), ("Capaian terhadap target", "=Target!D16", "0.0%"), ("Hilang karena rak kosong", "=Target!E16", "#,##0"), ("Hilang karena harga", "=Target!F16", "#,##0"), ("Permintaan yang dilayani langsung dari stok", "=Target!G16", "0.0%"),
        ("Peluang terbuka, nilai tertimbang", f"=Peluang!I{O+1}", "#,##0"), ("Belanja pelanggan yang belum masuk per bulan", "=Pelanggan!I14", "#,##0"), ("Keluhan selesai tepat batas", f'=COUNTIF(Keluhan!G6:G{K},"Ya")/COUNTA(Keluhan!G6:G{K})', "0.0%")], 4): b.baris(ring, i, [a, f], {2: n})
ring["A14"] = f"Uji pilihan pada permintaan yang sama, 29 Juni sampai 29 November 2026, rata-rata {ULANGAN} kali simulasi"; ring["A14"].font = Font(bold=True)
b.judul(ring, 15, ["Pilihan", "Penjualan", "Laba kotor", "Beda laba", "Dilayani dari stok", "Rata-rata nilai stok"])
for i, (n, v) in enumerate(H["pilihan"].items(), 16): b.baris(ring, i, [n, round(v["jual"][0], 1), round(v["laba"][0], 1), f"=C{i}/$C$16-1", round(v["isi"][0], 4), round(v["stok"][0], 1)], {2: "#,##0", 3: "#,##0", 4: "+0.0%;-0.0%;0.0%", 5: "0.0%", 6: "#,##0"})
ring["A21"] = "Tabel pilihan berasal dari python/simulasi.py. Angka lain di buku ini dihitung dengan rumus."; ring["A21"].font = Font(size=10, color="55616D")

b.judul(per, 4, ["Angka", "Excel", "SQL", "Selisih", "Cocok"])
s1 = lambda s: float(q(s)[0][0]); T = "Terkirim%"
cek = [("Terjual", "=Target!C16", s1(f"select sum(nilai_juta) from permintaan where hasil like '{T}'")), ("Hilang karena rak kosong", "=Target!E16", s1("select nilai from hasil where hasil='Beli di tempat lain'")), ("Hilang karena harga", "=Target!F16", s1("select nilai from hasil where hasil='Gugur karena harga'")),
       ("Bagian dilayani dari stok", "=Target!G16", s1("select avg(case when hasil='Terkirim dari stok' then 1.0 else 0 end) from permintaan")), ("Nilai peluang", f"=Peluang!D{O+1}", s1("select nilai from ringkas_peluang")), ("Nilai peluang tertimbang", f"=Peluang!I{O+1}", s1("select tertimbang from ringkas_peluang")),
       ("Peluang yang diam lebih dari 14 hari", f"=Peluang!J{O+1}", s1("select dingin from ringkas_peluang")), ("Perkiraan belanja pelanggan per bulan", "=Pelanggan!F14", s1("select sum(potensi_bulan) from porsi")), ("Penjualan per bulan", "=Pelanggan!G14", s1("select sum(jual_bulan) from porsi")),
       ("Batas pesan ulang usulan, jumlah semua barang", f"=SUM(Stok!M6:M{S})", s1("select sum(pesan_usulan) from barang")), ("Isi sampai usulan, jumlah semua barang", f"=SUM(Stok!N6:N{S})", s1("select sum(isi_usulan) from barang")), ("Keluhan", f"=COUNTA(Keluhan!A6:A{K})", s1("select count(*) from keluhan"))]
for i, (a, f, v) in enumerate(cek, 5): b.baris(per, i, [a, f, v, f"=ROUND(B{i}-C{i},4)", f'=IF(ABS(D{i})<0.001,"Ya","Tidak")'], {2: "#,##0.00", 3: "#,##0.00", 4: "0.0000"})
wb.properties.title = "Buku kerja penjualan dan stok suku cadang site"; wb.properties.creator = "Les' Aullian Achmad Argito"
wb.save(ROOT / "files" / "buku-kerja-site.xlsx"); print("rumus", sum(isinstance(x.value, str) and x.value.startswith("=") for w in wb for r in w for x in r))
