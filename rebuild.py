"""Delete and rebuild project.db by running migrations in numeric order."""
import sqlite3, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DB = ROOT / "project.db"
MIGRATIONS = ROOT / "migrations"
if DB.exists():
    DB.unlink()
con = sqlite3.connect(DB)
con.executescript((MIGRATIONS / "001_create_tables.sql").read_text(encoding="utf-8"))
con.close()
print("Ran 001_create_tables.sql: created schema v1")
for name in ["002_load_raw_data.py", "003_clean_and_normalize.py", "004_add_source_lineage.py"]:
    print(f"Running {name}...")
    subprocess.run([sys.executable, str(MIGRATIONS / name)], cwd=ROOT, check=True)
with sqlite3.connect(DB) as con:
    for table in ["raw_import", "teams", "stat_categories", "team_statistics"]:
        print(f"Final row count — {table}: {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]}")
    print("Foreign key check:", con.execute("PRAGMA foreign_key_check").fetchall())
print("Database rebuild complete.")
