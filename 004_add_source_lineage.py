"""Schema v2: add a foreign-key link from each cleaned statistic to its raw source row."""
import sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "project.db"
with sqlite3.connect(DB) as con:
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("ALTER TABLE team_statistics ADD COLUMN raw_import_id INTEGER REFERENCES raw_import(raw_import_id)")
    con.execute("""UPDATE team_statistics
                   SET raw_import_id = (
                     SELECT r.raw_import_id
                     FROM raw_import r
                     JOIN teams t ON t.team_name = r.raw_team
                     JOIN stat_categories c ON c.category_name = r.category_name
                     WHERE t.team_id = team_statistics.team_id
                       AND c.category_id = team_statistics.category_id
                     LIMIT 1
                   )""")
    missing = con.execute("SELECT COUNT(*) FROM team_statistics WHERE raw_import_id IS NULL").fetchone()[0]
    if missing:
        raise RuntimeError(f"Could not link {missing} cleaned rows to raw source rows")
    print(f"004_add_source_lineage.py: added raw_import_id; linked {con.execute('SELECT COUNT(*) FROM team_statistics').fetchone()[0]} rows")
