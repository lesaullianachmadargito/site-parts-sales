from pathlib import Path
import os, duckdb
ROOT = Path(__file__).resolve().parents[1]; os.chdir(ROOT)
def buka():
    c = duckdb.connect(); c.execute((ROOT / "sql" / "angka.sql").read_text(encoding="utf-8")); return c
if __name__ == "__main__":
    c = buka()
    for t in ("hasil", "bulanan", "kelompok", "porsi", "ringkas_peluang", "ringkas_keluhan"): c.sql(f"select * from {t}").show(max_width=170)
