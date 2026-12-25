"""Membuat permintaan setahun, lalu menjalankan stok harian dengan aturan yang berbeda pada permintaan yang sama."""
from datetime import timedelta
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from statistics import NormalDist
import csv, json, os
import numpy as np
from asumsi import *

ROOT = Path(__file__).resolve().parents[1]; D = ROOT / "data"
rng = np.random.default_rng(BENIH)


def buat_barang():
    out = []
    for gi, (g, (n, h1, h2, m, d1, d2, k1, k2, ph)) in enumerate(KELOMPOK.items()):
        for i in range(n):
            harga = float(np.exp(rng.uniform(np.log(h1), np.log(h2))))
            laju = float(np.exp(rng.uniform(np.log(d1), np.log(d2))))
            if harga > (h1 * h2) ** .5: laju *= .7
            out.append(dict(kode=f"{'HFGKLV'[gi]}{i+1:02d}", kelompok=g, harga=round(harga, 2), modal=round(harga * (1 - m + rng.uniform(-.03, .03)), 3),
                            laju=laju, kirim=int(rng.integers(k1, k2 + 1)), henti=int(rng.random() < ph)))
    return out


def buat_permintaan(barang):
    bobot = np.array([v[2] * v[3] * v[4] for v in PELANGGAN.values()]); bobot = bobot / bobot.sum()
    kode = list(PELANGGAN); baris = []
    for hari in range(HARI):
        libur = (hari % 7) == 6
        musim = 1 + .12 * np.sin(2 * np.pi * (hari - 60) / 365)
        for j, b in enumerate(barang):
            for _ in range(rng.poisson(b["laju"] / 6.3 / 1.55 * musim * (.3 if libur else 1))):
                baris.append((hari, j, kode[rng.choice(len(kode), p=bobot)], 1 + int(rng.geometric(.62) - 1)))
    return baris


def kelas_abc(barang, pakai):
    nilai = np.array([b["harga"] for b in barang]) * pakai
    urut = np.argsort(-nilai); kum = np.cumsum(nilai[urut]) / nilai.sum()
    k = [""] * len(barang)
    for u, c in zip(urut, kum): k[u] = "A" if c <= .75 else "B" if c <= .93 else "C"
    return k


def hitung_pakai(barang, permintaan):
    """Pemakaian harian per barang, hanya dari permintaan sebelum HARI_UJI. Permintaan yang tidak terpenuhi ikut dihitung."""
    n = len(barang); harian = np.zeros((HARI_UJI, n))
    for h, j, _, q in permintaan:
        if h < HARI_UJI: harian[h, j] += q
    rata, sim = harian.mean(0), harian.std(0, ddof=1)
    return rata, sim, kelas_abc(barang, rata)


naik = lambda x: int(np.ceil(x - 1e-9))


def aturan_sekarang(barang, rata):
    return [(naik(r * SEKARANG_PESAN), naik(r * SEKARANG_ISI)) for r in rata]


def aturan_usulan(barang, rata, sim, abc, lam):
    """Cadangan per barang. lam = seberapa mahal modal stok dihargai; makin besar, stok makin tipis."""
    out = []
    for j, b in enumerate(barang):
        rugi = (b["harga"] - b["modal"]) * (HILANG_HENTI if b["henti"] else HILANG_BIASA)
        simpan = b["modal"] * BIAYA_SIMPAN * b["kirim"] / 365 * lam
        z = min(2.4, max(-.6, NormalDist().inv_cdf(rugi / (rugi + simpan))))
        s = max(0, rata[j] * b["kirim"] + z * sim[j] * b["kirim"] ** .5)
        out.append((naik(s), naik(s) + max(1, naik(rata[j] * HARI_SIKLUS[abc[j]]))))
    return out


def satu(arg):
    barang, permintaan, skr, pol, benih, d, hh = arg
    return jalankan(barang, permintaan, skr, pol, benih, d, hh)[0]


def jalankan(barang, permintaan, pol_awal, pol_uji, benih, diskon=0.0, hilang_harga=HILANG_HARGA, catat=False):
    """Stok harian. Urutan hari: barang datang, pembeli dilayani, pesanan ulang dibuat."""
    r = np.random.default_rng(benih); n = len(barang)
    ada = np.array([p[1] for p in pol_awal], float); jalan = [[] for _ in range(n)]; tunggu = [[] for _ in range(n)]
    per_hari = {}
    for b in permintaan: per_hari.setdefault(b[0], []).append(b)
    acak = {id(b): r.random(3) for b in permintaan}
    log, kosong = [], np.zeros((HARI, n), bool); nilai = np.zeros(HARI)
    u = dict(jual=0., laba=0., minta=0, penuh=0, hilang_stok=0., hilang_harga=0.)
    for h in range(HARI):
        pol = pol_awal if h < HARI_UJI else pol_uji; uji = h >= HARI_UJI
        for j in range(n):
            datang = sum(q for t, q in jalan[j] if t == h); ada[j] += datang; jalan[j] = [x for x in jalan[j] if x[0] > h]
            while tunggu[j] and ada[j] >= tunggu[j][0][1]:
                th, q, i = tunggu[j].pop(0); ada[j] -= q
                hj = barang[j]["harga"] * (1 - (diskon if uji else 0))
                if uji: u["jual"] += q * hj; u["laba"] += q * (hj - barang[j]["modal"])
                if catat: log[i][5] = "Terkirim terlambat"; log[i][6] = h - th
        kosong[h] = ada <= 0
        for b in per_hari.get(h, []):
            _, j, p, q = b; a = acak[id(b)]; d = diskon if uji else 0; hj = barang[j]["harga"] * (1 - d); nil = q * barang[j]["harga"]
            if uji: u["minta"] += 1
            if a[0] < (hilang_harga if uji else HILANG_HARGA):
                hasil = "Gugur karena harga"; u["hilang_harga"] += nil * uji
            elif ada[j] >= q and not tunggu[j]:
                ada[j] -= q; hasil = "Terkirim dari stok"
                if uji: u["jual"] += q * hj; u["laba"] += q * (hj - barang[j]["modal"]); u["penuh"] += 1
            elif a[1] < (HILANG_HENTI if barang[j]["henti"] else HILANG_BIASA):
                hasil = "Beli di tempat lain"; u["hilang_stok"] += nil * uji
            else:
                hasil = "Menunggu"; tunggu[j].append((h, q, len(log)))
            log.append([h, j, p, q, round(nil, 3), hasil, 0 if hasil == "Terkirim dari stok" else ""])
        for j in range(n):
            posisi = ada[j] + sum(q for _, q in jalan[j]) - sum(q for _, q, _ in tunggu[j]); s, S = pol[j]
            if posisi <= s:
                lt = max(3, int(round(barang[j]["kirim"] * r.uniform(.8, 1.35)))); jalan[j].append((h + lt, S - posisi))
        nilai[h] = float((ada * [b["modal"] for b in barang]).sum())
    u["stok"] = float(nilai[HARI_UJI + 30:].mean()); u["isi"] = u["penuh"] / u["minta"]
    u["kosong"] = float(kosong[HARI_UJI:].mean())
    return u, log, kosong, nilai


if __name__ == "__main__":
    barang = buat_barang(); permintaan = buat_permintaan(barang)
    rata, sim, abc = hitung_pakai(barang, permintaan); skr = aturan_sekarang(barang, rata)
    rangkum = lambda xs: {k: [float(np.mean([x[k] for x in xs])), float(np.percentile([x[k] for x in xs], 5)), float(np.percentile([x[k] for x in xs], 95))] for k in xs[0]}
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 1))) as ex:
        uji = lambda pol, d, hh, n: rangkum(list(ex.map(satu, [(barang, permintaan, skr, pol, 1000 + i, d, hh) for i in range(n)], chunksize=2)))
        dasar = uji(skr, 0, HILANG_HARGA, ULANGAN)
        # cari lam supaya nilai stok sama dengan sekarang, lalu +25% dan +50%
        kurva = []
        for lam in (1, 2, 4, 7, 11, 16, 24, 36, 55):
            r = uji(aturan_usulan(barang, rata, sim, abc, lam), 0, HILANG_HARGA, 8); kurva.append((lam, r["stok"][0], r["laba"][0], r["jual"][0], r["isi"][0]))
            print("lam", lam, [round(v, 3) for v in kurva[-1][1:]])
        lam_sama = float(np.exp(np.interp(-dasar["stok"][0], [-k[1] for k in kurva], [np.log(k[0]) for k in kurva])))
        usul = aturan_usulan(barang, rata, sim, abc, lam_sama)
        ring = {"Tetap seperti sekarang": dasar, "Diskon tambahan 5%": uji(skr, DISKON_TAMBAHAN, HILANG_HARGA_DISKON, ULANGAN),
                "Stok diatur ulang": uji(usul, 0, HILANG_HARGA, ULANGAN), "Keduanya": uji(usul, DISKON_TAMBAHAN, HILANG_HARGA_DISKON, ULANGAN)}
    for nama, r in ring.items():
        print(f"{nama:26s} jual {r['jual'][0]:7.0f} laba {r['laba'][0]:6.0f} [{r['laba'][1]:.0f}-{r['laba'][2]:.0f}] isi {r['isi'][0]:.3f} stok {r['stok'][0]:6.0f} kosong {r['kosong'][0]:.3f} hilang stok {r['hilang_stok'][0]:5.0f} harga {r['hilang_harga'][0]:5.0f}")
    u, log, kosong, nilai = jalankan(barang, permintaan, skr, skr, 1000, catat=True)
    D.mkdir(exist_ok=True)
    tgl = lambda h: (MULAI + timedelta(days=int(h))).isoformat()
    with open(D / "permintaan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["nomor", "tanggal", "kode", "pelanggan", "jumlah", "nilai_juta", "hasil", "tunggu_hari"])
        for i, (h, j, p, q, nil, hs, t) in enumerate(log, 1): w.writerow([i, tgl(h), barang[j]["kode"], p, q, nil, hs, t])
    with open(D / "barang.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kode", "kelompok", "harga_juta", "modal_juta", "waktu_kirim_hari", "menghentikan_unit", "pakai_per_hari", "simpangan_harian", "kelas", "pesan_sekarang", "isi_sekarang", "pesan_usulan", "isi_usulan"])
        for j, b in enumerate(barang): w.writerow([b["kode"], b["kelompok"], b["harga"], b["modal"], b["kirim"], b["henti"], round(rata[j], 4), round(sim[j], 4), abc[j], *skr[j], *usul[j]])
    with open(D / "pelanggan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["kode", "nama", "usaha", "unit", "jam_per_unit_bulan", "jarak_jam"])
        for k, v in PELANGGAN.items(): w.writerow([k, v[0], v[1], v[2], v[3], v[5]])
    mg = [[int(kosong[w * 7:(w + 1) * 7, j].sum()) for w in range(HARI // 7)] for j in range(len(barang))]
    json.dump(dict(pilihan=ring, kurva=kurva, lam=lam_sama, kosong_mingguan=mg, nilai_stok=[round(x) for x in nilai[::7]]), open(D / "hasil.json", "w"))
    from collections import Counter
    c = Counter(); v = Counter()
    for r in log: c[r[5]] += 1; v[r[5]] += r[4]
    print(len(log), c, {k: round(x) for k, x in v.items()}, "terkirim/bln", round(sum(x for k, x in v.items() if "Terkirim" in k) / (HARI / 30.4)))
    print("rak kosong (barang-hari)", round(kosong.mean(), 3), "henti", round(kosong[:, [j for j, b in enumerate(barang) if b['henti']]].mean(), 3), sum(b['henti'] for b in barang), Counter(abc))
