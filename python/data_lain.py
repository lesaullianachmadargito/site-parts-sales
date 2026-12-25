"""Peluang penjualan yang masih terbuka dan catatan keluhan. Semua fiktif."""
from datetime import date, timedelta
from pathlib import Path
import csv
import numpy as np
from asumsi import PELANGGAN, BENIH
D = Path(__file__).resolve().parents[1] / "data"; r = np.random.default_rng(BENIH + 1)
HARI_INI = date(2026, 11, 30)
TAHAP = [("Kunjungan awal", .10), ("Kebutuhan disepakati", .25), ("Penawaran dikirim", .45), ("Negosiasi", .70), ("Menunggu pesanan resmi", .90)]
ISI = [("Kontrak suku cadang 6 bulan", 420, 1350), ("Paket servis berkala", 90, 380), ("Remanufaktur komponen", 140, 620), ("Selang hidrolik di lokasi", 45, 210), ("Paket pelat aus vessel", 120, 540), ("Menara lampu", 160, 480)]
bobot = np.array([1.2, 1.1, 1.9, 1, .8, .9, .7, .6]); bobot /= bobot.sum()
with open(D / "peluang.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["nomor", "pelanggan", "kebutuhan", "nilai_juta", "tahap", "peluang", "perkiraan_tutup", "kontak_terakhir"])
    for i in range(1, 35):
        k = ISI[r.integers(len(ISI))]; t = TAHAP[r.choice(5, p=[.2, .24, .26, .19, .11])]
        w.writerow([f"PL-{i:02d}", list(PELANGGAN)[r.choice(8, p=bobot)], k[0], int(round(r.uniform(k[1], k[2]) / 5) * 5), t[0], t[1],
                    (HARI_INI + timedelta(days=int(r.integers(8, 88)))).isoformat(), (HARI_INI - timedelta(days=int(r.gamma(2, 7)) + 1)).isoformat()])
SEBAB = [("Barang terlambat datang", .36, 4.2), ("Barang tidak sesuai pesanan", .17, 3.1), ("Penawaran lama dijawab", .21, 2.4), ("Garansi komponen", .14, 7.5), ("Tagihan tidak cocok", .12, 3.6)]
with open(D / "keluhan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["nomor", "tanggal", "pelanggan", "sebab", "hari_selesai", "batas_hari"])
    h = sorted(int(x) for x in r.integers(0, 329, 74))
    for i, d in enumerate(h, 1):
        s = SEBAB[r.choice(5, p=[x[1] for x in SEBAB])]
        w.writerow([f"KL-{i:02d}", (date(2026, 1, 5) + timedelta(days=d)).isoformat(), list(PELANGGAN)[r.choice(8, p=bobot)], s[0], max(1, int(round(r.gamma(3, s[2] / 3)))), 7 if s[0] == "Garansi komponen" else 3])
