PRAGMA foreign_keys = ON;

CREATE TABLE raw_import (
    raw_import_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL,
    source_file TEXT NOT NULL,
    source_row_number INTEGER NOT NULL,
    raw_rank TEXT,
    raw_team TEXT,
    raw_sets TEXT,
    metric_1 TEXT,
    metric_2 TEXT,
    metric_3 TEXT,
    raw_value TEXT,
    raw_row_json TEXT NOT NULL
);

CREATE TABLE teams (
    team_id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_name TEXT NOT NULL UNIQUE
);

CREATE TABLE stat_categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    unit TEXT NOT NULL
);

CREATE TABLE team_statistics (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    rank INTEGER,
    sets_played INTEGER,
    metric_1 REAL,
    metric_2 REAL,
    metric_3 REAL,
    stat_value REAL NOT NULL,
    FOREIGN KEY (team_id) REFERENCES teams(team_id),
    FOREIGN KEY (category_id) REFERENCES stat_categories(category_id),
    UNIQUE(team_id, category_id)
);
