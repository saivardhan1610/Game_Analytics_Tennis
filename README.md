# Game Analytics: Unlocking Tennis Data with SportRadar API

A complete end-to-end tennis analytics project that extracts data from the SportRadar Tennis API, parses nested JSON into a normalized MySQL schema, loads data with transaction-safe UPSERTs, and presents insights through a modern Streamlit dashboard.

## Project Overview

This project analyzes SportRadar tennis data across three required feeds:

- Competitions: tournament hierarchy, category, type, and gender.
- Complexes: sports complexes and their venues.
- Doubles Competitor Rankings: ranked doubles competitors, country, movement, and points.

Official API references:

- SportRadar Tennis Competitions: https://developer.sportradar.com/tennis/reference/competitions
- SportRadar Tennis Complexes OpenAPI: https://api.sportradar.com/tennis/trial/v3/openapi/swagger/index.html
- SportRadar Doubles Competitor Rankings: https://developer.sportradar.com/tennis/reference/doubles-competitor-rankings

## Objectives

- Extract API data using `requests`, retries, timeouts, rate-limit handling, and logging.
- Store raw API JSON responses in `data/`.
- Normalize nested JSON into relational tables.
- Build a production-style MySQL schema with keys, indexes, constraints, and foreign keys.
- Populate all tables through SQLAlchemy with UPSERTs and transactions.
- Provide optimized assignment SQL queries.
- Build a polished Streamlit dashboard with filters, KPI cards, charts, search, and leaderboards.

## Technology Stack

- Python 3.12+
- MySQL 8+
- SQLAlchemy
- Pandas
- Requests
- Streamlit
- Plotly
- Altair
- Matplotlib
- python-dotenv
- Logging

## Folder Structure

```text
Game_Analytics_Tennis/
├── data/
│   ├── competitions.json
│   ├── complexes.json
│   └── rankings.json
├── database/
│   ├── schema.sql
│   ├── insert_data.py
│   └── db_connection.py
├── api/
│   ├── fetch_competitions.py
│   ├── fetch_complexes.py
│   └── fetch_rankings.py
├── analysis/
│   └── queries.sql
├── streamlit_app/
│   ├── app.py
│   ├── dashboard.py
│   ├── competitor.py
│   ├── leaderboard.py
│   └── country_analysis.py
├── utils/
│   ├── helpers.py
│   └── logger.py
├── screenshots/
├── requirements.txt
├── README.md
├── .env.example
└── main.py
```

## Installation

```bash
cd "C:\Users\SAI VARDHAN\OneDrive\Desktop\end to end game analytics\Game_Analytics_Tennis"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## API Setup

Create a `.env` file from `.env.example`:

```bash
copy .env.example .env
```

Fill in your SportRadar API key:

```env
API_KEY=your_sportradar_api_key
SPORTRADAR_ACCESS_LEVEL=trial
SPORTRADAR_LANGUAGE_CODE=en
SPORTRADAR_FORMAT=json
SPORTRADAR_AUTH_MODE=query
```

The project supports `SPORTRADAR_AUTH_MODE=query` for `api_key` query parameter authentication and `SPORTRADAR_AUTH_MODE=header` for `x-api-key` header authentication.

## Database Setup

Install and start MySQL 8+, then set these values in `.env`:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=game_analytics_tennis
```

The pipeline reads `database/schema.sql`, replaces `{DB_NAME}` with your configured database name, creates the database, and creates all tables.

## Running the Project

Run the full extraction and load pipeline:

```bash
python main.py
```

Use existing JSON files without calling the API:

```bash
python main.py --skip-fetch
```

Skip schema creation when tables already exist:

```bash
python main.py --skip-schema
```

Launch the Streamlit dashboard:

```bash
streamlit run streamlit_app/app.py
```

## Streamlit Features

- Homepage KPI dashboard: total competitors, countries, competitions, venues, highest points, and best rank.
- Competitor search: name search, country filter, rank range, points range, movement segmentation.
- Competitor details: profile card with country, code, rank, movement, points, and endpoint availability note for competitions played.
- Country analysis: top countries, average points, competitors per country, world map, treemap, sunburst, Altair and Matplotlib charts.
- Leaderboards: top 10 competitors, highest points, fastest improving competitors, stable competitors, histograms, and rank scatter plots.

## SQL Query Library

`analysis/queries.sql` includes assignment-ready queries for:

- Competitions with categories.
- Competition counts by category.
- Doubles competitions.
- ITF Men competitions.
- Parent and sub-competitions.
- Competition type distribution.
- Top-level competitions.
- Venues with complexes.
- Venue counts by complex.
- Venues by country.
- Venue timezones.
- Complexes with multiple venues.
- Country-wise venues.
- Venues for a specific complex.
- Competitor rankings.
- Top 5 competitors.
- Stable rankings.
- Country-wise total points.
- Competitors per country.
- Highest scoring competitors.

Before running the SQL file manually in MySQL, replace `{DB_NAME}` with your configured database name.

## Logging

Logs are written to:

```text
logs/game_analytics.log
```

The logger records API calls, HTTP status codes, execution time, database inserts, warnings, errors, and rollback events.

## Error Handling

The project handles:

- Missing API key or database credentials.
- API timeouts.
- Connection failures.
- HTTP errors and rate limits.
- Invalid JSON responses.
- Missing fields in API payloads.
- Duplicate records through UPSERT.
- Database failures with transaction rollback.
- Streamlit startup before the database has been loaded.

## Screenshots

Add final dashboard captures in `screenshots/` after running the app:

- `screenshots/dashboard.png`
- `screenshots/competitor_search.png`
- `screenshots/country_analysis.png`
- `screenshots/leaderboards.png`

## Future Improvements

- Add historical ranking snapshots for time-series movement analysis.
- Add season and match summary feeds for true competitor-to-competition participation counts.
- Add automated tests with mocked SportRadar responses.
- Add Docker Compose for MySQL and Streamlit deployment.
- Add CI checks for formatting, imports, and SQL validation.

## License

This project is prepared for educational assignment submission. Confirm SportRadar data usage rights against your API subscription terms before publishing populated datasets.

## Final Checklist

- [x] API Extraction
- [x] JSON Parsing
- [x] Database Design
- [x] Data Population
- [x] SQL Queries
- [x] Streamlit Dashboard
- [x] Competitor Search
- [x] Leaderboards
- [x] Country Analysis
- [x] Documentation
- [x] GitHub Ready
- [x] Error Handling
- [x] Logging
- [x] Modular Code
- [x] Professional UI
- [x] README
- [x] Requirements.txt
- [x] SQL Scripts
- [x] Fully Runnable Project
