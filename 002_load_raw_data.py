"""Load the five original NCAA CSV files into a raw staging table without editing them."""
import csv, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "project.db"
RAW = ROOT / "RAW"

# category: (filename, metric_1 header, metric_2 header, metric_3 header, value header)
SOURCES = {
    "Kills per Set": ("NCAA Kills per Set.csv", "KILLS", None, None, "PER SET"),
    "Assists per Set": ("NCAA Assist per Set.csv", "ASSISTS", None, None, "PER SET"),
    "Blocks per Set": ("NCAA Blocks per Set.csv", "BLOCK SOLOS", "BLOCK ASSISTS", None, "PER SET"),
    "Digs per Set": ("NCAA Digs per Set.csv", "DIGS", None, None, "PER SET"),
    "Hitting Percentage": ("NCAA Hitting Percentage.csv", "KILLS", "ERRORS", "TOTAL ATTACKS", "PCT."),
}

with sqlite3.connect(DB) as con:
    rows = []
    for category, (filename, m1, m2, m3, value_col) in SOURCES.items():
        path = RAW / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing raw file: {path}")
        with path.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row_number, row in enumerate(reader, start=2):
                rows.append((
                    category, filename, row_number,
                    row.get("RANK"), row.get("TEAM"), row.get("S"),
                    row.get(m1) if m1 else None,
                    row.get(m2) if m2 else None,
                    row.get(m3) if m3 else None,
                    row.get(value_col), json.dumps(row, ensure_ascii=False)
                ))
    con.executemany("""INSERT INTO raw_import
        (category_name, source_file, source_row_number, raw_rank, raw_team, raw_sets,
         metric_1, metric_2, metric_3, raw_value, raw_row_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", rows)
    print(f"002_load_raw_data.py: loaded {len(rows)} raw rows into raw_import")
