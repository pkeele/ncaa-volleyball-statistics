"""Clean staging data and populate the normalized teams, categories, and statistics tables."""
import json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "project.db"

def number(value, integer=False):
    if value is None or str(value).strip() in ("", "-", "N/A", "NA", "Unknown"):
        return None
    x = float(str(value).strip().replace(",", ""))
    return int(x) if integer else x

units = {
    "Kills per Set": "kills per set",
    "Assists per Set": "assists per set",
    "Blocks per Set": "blocks per set",
    "Digs per Set": "digs per set",
    "Hitting Percentage": "hitting percentage",
}

with sqlite3.connect(DB) as con:
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("BEGIN")
    before = con.execute("SELECT COUNT(*) FROM raw_import").fetchone()[0]
    dash_before = con.execute("SELECT COUNT(*) FROM raw_import WHERE TRIM(COALESCE(raw_rank,''))='-'").fetchone()[0]
    # Convert non-numeric rank placeholders to SQL NULL within the cleaning transaction.
    con.execute("UPDATE raw_import SET raw_rank = NULL WHERE TRIM(COALESCE(raw_rank,'')) = '-' ")
    # Remove repeated header rows from the staged copy; the files in RAW remain unchanged.
    con.execute("DELETE FROM raw_import WHERE UPPER(TRIM(COALESCE(raw_team,''))) = 'TEAM'")
    after = con.execute("SELECT COUNT(*) FROM raw_import").fetchone()[0]

    for category, unit in units.items():
        con.execute("INSERT INTO stat_categories(category_name, unit) VALUES (?, ?)", (category, unit))

    clean_rows = con.execute("""SELECT raw_import_id, category_name, raw_rank, raw_team, raw_sets,
                                      metric_1, metric_2, metric_3, raw_value
                               FROM raw_import ORDER BY raw_import_id""").fetchall()
    for raw_id, category, rank, team, sets, m1, m2, m3, value in clean_rows:
        team = (team or "").strip()
        if not team:
            continue
        con.execute("INSERT OR IGNORE INTO teams(team_name) VALUES (?)", (team,))
        team_id = con.execute("SELECT team_id FROM teams WHERE team_name = ?", (team,)).fetchone()[0]
        category_id = con.execute("SELECT category_id FROM stat_categories WHERE category_name = ?", (category,)).fetchone()[0]
        con.execute("""INSERT INTO team_statistics
            (team_id, category_id, rank, sets_played, metric_1, metric_2, metric_3, stat_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (team_id, category_id, number(rank, True), number(sets, True),
             number(m1), number(m2), number(m3), number(value)))
    stats = con.execute("SELECT COUNT(*) FROM team_statistics").fetchone()[0]
    teams = con.execute("SELECT COUNT(*) FROM teams").fetchone()[0]
    categories = con.execute("SELECT COUNT(*) FROM stat_categories").fetchone()[0]
    con.commit()
    print(f"003_clean_and_normalize.py: raw_import rows before={before}, after={after}; removed {before-after} repeated headers")
    print(f"003_clean_and_normalize.py: converted {dash_before} dash ranks to NULL")
    print(f"003_clean_and_normalize.py: created {teams} teams, {categories} categories, {stats} team-statistic rows")
