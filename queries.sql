-- Query 1: Aggregation — average value and number of teams in each top-50 category.
SELECT c.category_name,
       COUNT(*) AS teams_in_top_50,
       ROUND(AVG(s.stat_value), 4) AS average_stat_value,
       ROUND(MIN(s.stat_value), 4) AS minimum_value,
       ROUND(MAX(s.stat_value), 4) AS maximum_value
FROM team_statistics AS s
JOIN stat_categories AS c ON c.category_id = s.category_id
GROUP BY c.category_id, c.category_name
ORDER BY c.category_name;

-- Query 2: CTE — teams that appear in at least two of the five top-50 lists.
WITH team_coverage AS (
    SELECT t.team_name,
           COUNT(*) AS categories_appeared_in,
           GROUP_CONCAT(c.category_name, ', ') AS categories
    FROM teams AS t
    JOIN team_statistics AS s ON s.team_id = t.team_id
    JOIN stat_categories AS c ON c.category_id = s.category_id
    GROUP BY t.team_id, t.team_name
)
SELECT team_name, categories_appeared_in, categories
FROM team_coverage
WHERE categories_appeared_in >= 2
ORDER BY categories_appeared_in DESC, team_name;
