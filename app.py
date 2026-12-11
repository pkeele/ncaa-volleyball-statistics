import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "project.db"
st.set_page_config(page_title="NCAA Volleyball Statistics Explorer", layout="wide")
st.title("NCAA Division I Women's Volleyball Statistics Explorer")
st.caption("2026 season · Top 50 teams in five NCAA statistical categories")

if not DB.exists():
    st.error("project.db was not found. Run `python rebuild.py` first.")
    st.stop()

def query(sql, params=()):
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query(sql, con, params=params)

categories = query("SELECT category_name FROM stat_categories ORDER BY category_name")['category_name'].tolist()
teams = query("SELECT team_name FROM teams ORDER BY team_name")['team_name'].tolist()
page = st.sidebar.radio("Explore", ["Category Rankings", "Compare Teams", "Category Overlap"])

if page == "Category Rankings":
    st.header("Category rankings")
    category = st.selectbox("Choose a statistic", categories)
    data = query("""SELECT t.team_name AS Team, s.rank AS Rank, s.sets_played AS Sets,
                          s.stat_value AS Value, c.unit AS Unit
                   FROM team_statistics s
                   JOIN teams t ON t.team_id=s.team_id
                   JOIN stat_categories c ON c.category_id=s.category_id
                   WHERE c.category_name=?
                   ORDER BY s.rank IS NULL, s.rank, t.team_name""", (category,))
    st.write(f"{len(data)} teams in this top-50 list")
    st.dataframe(data, use_container_width=True, hide_index=True)
    chart_data = data.dropna(subset=["Value"]).head(10).set_index("Team")["Value"]
    st.subheader("Top 10 teams")
    st.bar_chart(chart_data)

elif page == "Compare Teams":
    st.header("Compare selected teams")
    selected = st.multiselect("Choose teams (up to 10)", teams, default=teams[:2], max_selections=10)
    if selected:
        placeholders = ",".join(["?"] * len(selected))
        sql = f"""SELECT t.team_name AS Team, c.category_name AS Category,
                         s.rank AS Rank, s.stat_value AS Value, c.unit AS Unit
                  FROM team_statistics s
                  JOIN teams t ON t.team_id=s.team_id
                  JOIN stat_categories c ON c.category_id=s.category_id
                  WHERE t.team_name IN ({placeholders})
                  ORDER BY t.team_name, c.category_name"""
        st.dataframe(query(sql, tuple(selected)), use_container_width=True, hide_index=True)
    else:
        st.info("Choose at least one team to compare.")

else:
    st.header("Category overlap")
    minimum = st.slider("Minimum number of top-50 categories a team must appear in", 2, 5, 2)
    data = query("""WITH coverage AS (
                     SELECT t.team_name AS Team, COUNT(*) AS Categories,
                            GROUP_CONCAT(c.category_name, ', ') AS Appears_in
                     FROM teams t
                     JOIN team_statistics s ON s.team_id=t.team_id
                     JOIN stat_categories c ON c.category_id=s.category_id
                     GROUP BY t.team_id, t.team_name
                   )
                   SELECT Team, Categories, Appears_in
                   FROM coverage WHERE Categories >= ?
                   ORDER BY Categories DESC, Team""", (minimum,))
    st.write(f"{len(data)} teams appear in at least {minimum} categories.")
    st.dataframe(data, use_container_width=True, hide_index=True)

st.sidebar.caption("All user-selected values are passed as SQL parameters.")
