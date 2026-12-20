# Automotive Market Intelligence | AI-Powered VAHAN Analytics

**An end-to-end automotive analytics project combining Python ETL, PostgreSQL, Power BI and a conversational AI assistant.**

Built by **Aditya Kumar Mishra**.

## Overview

Automotive registration data can answer important business questions about manufacturer performance, fuel adoption, market share and growth. Traditional dashboards are useful for established reporting needs, but ad hoc questions often require an analyst to create a new visual or write SQL.

This project combines a Power BI dashboard for visual exploration with a Streamlit-based market assistant for conversational analysis. Common questions are processed locally using deterministic SQL templates. More complex questions are routed to Gemini for SQL generation, with database validation before execution.

## Project Demonstration

Watch the complete video walkthrough covering
data engineering, Power BI dashboards, conversation
memory, hybrid AI query execution and SQL security.

[Watch the project on LinkedIn](https://lnkd.in/p/gnDXkbFh)

## Project highlights

| Metric | Result |
|---|---:|
| Dataset period | Jan 2023 – Nov 2026 |
| Cleaned source rows | 7,209 |
| Fact table rows | 7,536 |
| Registration volume represented | 80,962,497 |
| Difference after ETL reconciliation | 0 |
| SQL security test cases passed | 14 / 14 |
| Selected local-query response times | Under 1 second in observed tests |

These are results recorded during project development. Registration volume is an aggregated measure, not the number of individual database rows. Response times vary by question, hardware, database and API availability. The security test result covers the tested cases only; it is not a guarantee against every possible attack.

## Architecture

![System architecture](screenshots/architecture.png)

The data pipeline creates one analytical source for both the Power BI dashboard and the AI assistant.

1. Cleaned annual VAHAN workbooks are validated and transformed using Python and pandas.
2. PostgreSQL stores registration volumes in a star-schema model.
3. Power BI connects to the analytical database for dashboard reporting.
4. The Streamlit assistant normalizes user questions, tracks conversation context and chooses a local SQL template when possible.
5. Unsupported questions can fall back to Gemini-generated SQL. SQL validation and read-only execution controls protect the query path.
6. Results are returned as tables, charts and downloadable CSV files, with a local or AI-generated narrative where available.

## Data engineering

- Consolidated annual registration workbooks into a consistent monthly dataset.
- Validated original manufacturer names and mappings to 17 major/known manufacturer groups, with remaining makes grouped into an other category.
- Retained five fuel categories: CNG, EV, PETROL, ETHANOL(E100) and FLEX-FUEL(ETHANOL).
- Unpivoted fuel columns into a normalized fact table and excluded source TOTAL from the fuel dimension to prevent double counting.
- Validated nonnegative whole-number counts, duplicate grain, missing foreign keys and registration-volume reconciliation.
- Implemented transactional PostgreSQL upserts for repeatable loading of the same snapshot.

The ETL notebook starts from previously cleaned annual files; it does not automate the original VAHAN website extraction or reconstruct all upstream mapping decisions.

### Data model

| Table | Purpose |
|---|---|
| fact_registrations | Registration volume at month × original manufacturer × fuel grain |
| dim_date | Calendar dates, years, months and quarters |
| dim_maker | Original manufacturer and mapped make |
| dim_fuel | Normalized fuel labels |

The fact table references each dimension through its respective foreign key. Reporting uses the mapped manufacturer field; original names are retained for traceability.

## Power BI dashboard

The dashboard supports registration analysis by manufacturer, period and fuel category, with measures for totals, prior-year registrations and year-over-year growth. An AI assistant button opens the separately running local Streamlit application.

![Power BI market overview](screenshots/market_overview.png)

## AI Market Assistant

![Conversational market assistant](screenshots/ai_assistant.png)

### Hybrid query engine

- **Local execution:** recognized business questions use application-owned SQL templates and parameterized database queries, avoiding unnecessary API calls.
- **Gemini fallback:** more complex questions use the model to generate SQL against the known database schema.
- **Natural language processing:** supports alternate phrasing, selected spelling corrections, grammar variation and manufacturer/fuel matching; ambiguous inputs may require clarification.
- **Conversational context:** follow-up questions can retain relevant manufacturer, year and fuel filters.
- **Caching and performance monitoring:** reduces repeated work and reports response time, API call count and execution mode.
- **Result presentation:** tables, automatically selected visualizations, CSV downloads and database-grounded explanations.
- **Graceful degradation:** when AI narrative generation is unavailable, query results can still be displayed.

  <img width="1572" height="727" alt="Screenshot 2026-12-17 211959" src="https://github.com/user-attachments/assets/73dfa135-c879-4ef0-b639-29a8ac603907" />


### Example business questions

- Which are the top five manufacturers in 2026?
- Show monthly EV registrations in 2025.
- Compare HERO and HONDA growth in 2026.
- What is the EV market share of a manufacturer?
- Which manufacturers had more than 100,000 EV registrations in 2025?
- When was E100 first recorded in the dataset?
- What about 2025? (as a follow-up to a supported question)

The assistant interprets launch-style questions as the first recorded registration within the available dataset, not an official launch date. Complex or unsupported questions may require the API or rephrasing.


![Automatic visualization](screenshots/ai_visualization.png)

## Security and validation

The AI query path applies multiple controls:

- SQLGlot parsing and single-SELECT enforcement.
- Allowlisted tables, schemas and supported SQL functions.
- Blocking of destructive commands and unauthorized operations.
- Read-only PostgreSQL transactions, query timeout and result-row limit.
- Separate database credentials for ETL and the AI application's read-only account.
- Local template execution reserved for application-owned, parameterized SQL.
- Private environment configuration; real API keys and database passwords must never be committed.

The development security suite recorded 14/14 passing tests, including valid aggregation and joins, prohibited write operations, multiple statements, unauthorized tables/schemas/functions and SELECT INTO.

![SQL security test results](screenshots/security_testing.png)

## Performance

![Local query performance](screenshots/performance_monitoring.png)

Early API-dependent requests typically took several seconds or longer, with occasional large latency spikes. Moving frequent analytical patterns into a local query engine reduced selected query times to under one second in development tests. Fallback requests still depend on Gemini availability and latency.

## Technology stack

| Layer | Tools |
|---|---|
| Data preparation | Python, pandas, Jupyter, Excel |
| Database | PostgreSQL, SQLAlchemy, psycopg2 |
| Business intelligence | Power BI Desktop, DAX |
| AI & natural language | Gemini API, Python NLP and query routing |
| SQL safety | SQLGlot, read-only PostgreSQL role and transaction controls |
| Application | Streamlit, Plotly |
| Configuration | python-dotenv |
| Version control | Git, GitHub |

## Repository layout

```text
automotive-market-intelligence/
├── ai_assistant/
│   ├── app.py
│   ├── ai_assistant.py
│   ├── ai_database.py
│   ├── query_engine.py
│   ├── nlp_engine.py
│   └── sql.env.example
├── database/
│   └── schema.sql
├── etl/
│   └── vahan_etl_pipeline.ipynb
├── screenshots/
│   ├── architecture.png
│   ├── market_overview.png
│   ├── ai_assistant.png
│   ├── conversation_memory.png
│   ├── ai_visualization.png
│   ├── performance_monitoring.png
│   └── security_testing.png
├── requirements.txt
├── .gitignore
└── README.md
```

Additional tests and report files may be included in the repository. The source workbooks and real environment files are local inputs, not intended to be published by default.

## Run locally

Prerequisites: Python 3.11, PostgreSQL, Power BI Desktop (for viewing/editing the report) and Jupyter or VS Code with notebook support. A Gemini API key is required for model-assisted questions if the application is configured to use Gemini.

### 1. Install Python dependencies

From the repository root in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Prepare the database

Create a PostgreSQL database named `automotive_analytics` (or choose your own database name). Run `database/schema.sql` in that database with a schema-owner account using pgAdmin or psql.

Place the four cleaned annual workbooks in a local `data/raw/` directory, using the notebook's configured file names. Run `etl/vahan_etl_pipeline.ipynb` to validate and transform the dataset. Use its private ETL environment configuration and explicitly enable loading only for the intended database. The revised notebook starts in validation-only mode.

Create a separate least-privilege login for the assistant with SELECT access to the four analytical tables and no write or administrative access. Do not use the ETL owner account from the AI application.

### 3. Configure the assistant

Copy the example configuration:

```powershell
Copy-Item ai_assistant/sql.env.example ai_assistant/sql.env
```

Fill in the actual values locally, following the key names in the supplied template. Example placeholder settings:

```dotenv
AI_DB_HOST=localhost
AI_DB_PORT=5432
AI_DB_NAME=automotive_analytics
AI_DB_USER=your_read_only_user
AI_DB_PASSWORD=your_password
GEMINI_API_KEY=your_api_key
```

Keep this file out of Git. The ETL notebook uses a separate `etl/sql.env` with writer-account configuration under the `DB_*` keys.

### 4. Launch Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run ai_assistant/app.py
```

Open the local URL shown in the terminal (normally http://localhost:8501). Ask a supported analytical question. Gemini availability, quota and billing depend on your own API project and configuration.

### 5. Open Power BI

Open the PBIX in Power BI Desktop and update the PostgreSQL data-source connection and credentials to your local database. Start Streamlit before using the report's AI assistant navigation button. The button links to a separate application; chat is not embedded within the report.

## Limitations and responsible use

- VAHAN records registrations, not official launch dates or necessarily retail sales.
- This project analyzes the supplied snapshot, not a live national feed. The 2026 data ends in November; comparable year-over-year analysis should use January–November for both years when comparing 2026 to 2025.
- Grouped manufacturers cannot be ranked individually using the mapped label alone.
- Market share and growth depend on the defined denominator, period and filters.
- The AI system can misinterpret ambiguous questions or generate an incorrect query. Validate consequential results against SQL and the dashboard.
- The exported schema and cleaned source files are needed to reproduce the full analytical database.
- The implementation is a local portfolio application, not a hosted production service or an officially endorsed VAHAN tool.

## Data attribution

Source: VAHAN registration data, India Ministry of Road Transport and Highways. The dataset was cleaned and prepared for this independent portfolio project. Any redistribution of source data or report files must comply with applicable data-source terms and permissions.

## Author

**Aditya Kumar Mishra**  
Data Analytics | Business Intelligence | Data Engineering | Python | SQL | Power BI

This project demonstrates a practical integration of data preparation, relational modeling, dashboard development and AI-assisted business analysis.
