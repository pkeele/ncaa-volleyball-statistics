# NCAA Division I Women's Volleyball Statistics Explorer

This project compares the 2026 NCAA Division I women's volleyball top-50 lists for kills per set, assists per set, blocks per set, digs per set, and hitting percentage.

## Folder layout
- `RAW/`: original downloaded CSV files. Do not edit these files.
- `migrations/`: ordered SQL/Python migrations.
- `rebuild.py`: deletes and rebuilds `project.db` from the raw files.
- `queries.sql`: required aggregation and CTE queries.
- `app.py`: three-feature Streamlit app.

## Run on Mac
Open Terminal, change into this folder, then run:

```bash
python3 -m pip install -r requirements.txt
python3 rebuild.py
streamlit run app.py
```


## Using the app
- Category Rankings: Select a statistical category to view the top-50 teams and a chart of the top 10.
- Compare Teams: Select up to 10 teams to compare their available statistics.
- Category Overlap: Choose a minimum number of categories to find teams appearing in multiple top-50 lists.

## Database design
- `teams`: one row per distinct team (129 expected).
- `stat_categories`: five statistical categories.
- `team_statistics`: one row per team/category observation (250 expected).
- `raw_import`: imported values copied from the five original CSVs for auditability (255 rows before cleaning; 250 after repeated headings are removed).

Migration 003 converts dash ranks to SQL NULL, removes the five repeated header rows from the staging copy, and creates the normalized records. The original CSVs in `RAW/` are never changed. Migration 004 adds a foreign-key link from each normalized statistic back to its raw imported row (schema v2).

## Research question
How do NCAA Division I women's volleyball teams compare across kills per set, assists per set, blocks per set, digs per set, and hitting percentage, and which teams appear in multiple top-50 categories?

## Interpretation caution
The combined set is not a random sample of all Division I teams: it contains the top 50 teams in each category. Blank values in the wide combined spreadsheet mean a team did not appear in that category's top 50; they do not mean the team's actual statistic was zero.
