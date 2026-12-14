# Japan Trade Intelligence

**A large-scale data engineering and analytics project analyzing Japan's international trade from 1988 to 2020.**

Japan Trade Intelligence transforms more than **113 million trade records** into a structured Bronze–Silver–Gold data platform using Databricks, Apache Spark, and Delta Lake. The project includes data quality validation, analytical aggregation, and an interactive dashboard for exploring long-term trade patterns.

## Project Overview

| Metric | Value |
|---|---:|
| Historical coverage | 1988–2020 |
| Years covered | 33 |
| Trade records | 113,607,322 |
| Countries / country codes | 242 |
| Total recorded trade value | 3.68 trillion |
| Source format | Parquet |
| Processing platform | Databricks |

## Architecture

```text
Source Parquet Dataset
        |
        v
Databricks Volume
        |
        v
Bronze Layer
Raw trade records stored as Delta
        |
        v
Silver Layer
Validated records + data quality flags
        |
        v
Gold Layer
Yearly / Country / HS9 aggregates
        |
        v
Interactive Databricks Dashboard
```

### Medallion Architecture

**Bronze — Raw ingestion**

- Ingested the source Parquet dataset into Delta Lake.
- Partitioned the Bronze table by year.
- Validated the ingested record count against the source.

**Silver — Data quality and validation**

- Preserved the original trade records.
- Added quality flags for quantity fields.
- Identified records with zero quantities without automatically dropping them.
- Checked year and month consistency, missing values, and field formats.

**Gold — Analytical data marts**

Created aggregated tables for:

- Yearly trade trends
- Country-level trade analysis
- HS9 commodity-level trade analysis

Each aggregation includes trade value and quantity measures, grouped by trade direction where applicable.

## Data Quality and Reconciliation

The project includes validation checks for:

- Null and missing values
- Invalid year-month values
- Year-month consistency
- HS9 code length
- Negative quantity and value records
- Zero-quantity records
- Bronze and Silver row-count consistency
- Gold aggregation reconciliation

### Reconciliation Results

| Validation | Result |
|---|---:|
| Silver record count | 113,607,322 |
| Gold yearly aggregated record count | 113,607,322 |
| Silver total trade value | 3,681,820,443,472 |
| Gold total trade value | 3,681,820,443,472 |

The Silver and Gold totals reconcile exactly.

Zero-quantity records were retained and flagged for analysis rather than removed without investigation.

## Databricks Tables

Catalog: `workspace`

Schema: `japan_trade_intelligence`

| Layer | Table |
|---|---|
| Bronze | `bronze_japan_trade` |
| Silver | `silver_japan_trade` |
| Gold | `gold_yearly_trade` |
| Gold | `gold_country_trade` |
| Gold | `gold_hs9_trade` |

## Dashboard

The published Databricks dashboard provides:

- Japan's yearly trade value trend
- Top trading countries
- Top HS9 commodity codes
- Total recorded trade value
- Total trade records
- Years covered
- Latest year in the dataset

Dashboard title: **Japan Trade Intelligence | 1988–2020**

## Historical overview dashboard (local prototype)

The repository also builds a responsive historical overview from the existing Gold aggregates:

- Output: `reports/japan_trade_overview_1988_2020.html`
- Annual exports, imports, balance, partner snapshots, monthly seasonality, and a selected-year HS6 snapshot.
- Partner dependence over time using top-five shares and HHI, with export and import measures kept separate.
- An interactive country map for export destinations and import origins, with logarithmic shading and mapped-value coverage disclosure for unmatched partner codes.
- Largest year-over-year partner increases and decreases in exports or imports, shown as value and share changes.
- A two-year comparison across any archive years, with nominal exports, imports, total trade, balance, and partner-code value/share shifts. Product categories are omitted because HS vintages change across the period.
- An Isolation Forest highlights unusual monthly movements for retrospective review. It is not a forecast or a causal explanation.
- A selected-year evidence brief combines annual totals, partner movements, and the Isolation Forest review signal. Its text uses fixed rules and data values; it does not claim to be a generative-AI answer.
- An optional local AI copilot answers questions from selected-year evidence and the chosen two-year comparison summary using the OpenAI Responses API. It is disabled until an API key is set and a user submits a question.
- Historical product snapshots are labeled by HS vintage. The dashboard does not treat raw HS6 codes as one comparable 1988–2020 series.
- The archive ends in December 2020; the overview is not current-market data.

To regenerate the overview and its anomaly signals:

```powershell
python -m pip install -r requirements-ml.txt
python scripts/68_trade_anomaly_detection.py
python scripts/67_build_japan_trade_overview.py
```

The model details and limitations are in `reports/70_trade_anomaly_model_card.md`. The evidence brief uses fixed rules, while the optional copilot uses a language model and returns structured source labels that the server validates against evidence supplied for the request before the dashboard links them to sections. The copilot sends selected-year aggregates and a compact summary of the selected comparison pair rather than raw trade records, keeps the API key on the local server, and sets Responses API `store` to `false`; API use may incur charges and account retention policies still apply. Country boundaries come from Natural Earth 1:50m Admin-0 data; local d3-array and d3-geo copies and their license notices are kept in `scripts/vendor/`.

To run the copilot locally after building the dashboard, enter the API key securely in PowerShell and start the local server:

```powershell
$secureApiKey = Read-Host "OpenAI API key" -AsSecureString
$env:OPENAI_API_KEY = (New-Object System.Net.NetworkCredential('', $secureApiKey)).Password
# Optional: the default model is gpt-6-luna.
# $env:OPENAI_MODEL = "gpt-6.2-sol"
python scripts/69_trade_insight_server.py
```

Open `http://127.0.0.1:8765/`. The service binds to loopback only and the dashboard sends a request only after the user submits a question. No OpenAI request is made during the HTML build.

## Technology Stack

- Databricks Free Edition
- Apache Spark / PySpark
- Delta Lake
- SQL
- Parquet
- Bronze–Silver–Gold Medallion Architecture
- Databricks Dashboards
- scikit-learn Isolation Forest for retrospective anomaly detection
- Optional OpenAI Responses API for evidence-bounded, server-side question answering
- Responsive standalone HTML overview generated from curated aggregates
- Git and GitHub

## Repository

GitHub: https://github.com/PatelHarshil2288/japan-trade-intelligence

## Project Goals

This project demonstrates practical data engineering skills in:

- Large-scale data ingestion
- Distributed data processing
- Lakehouse architecture
- Data quality engineering
- Delta table creation and partitioning
- Analytical data modeling
- Aggregation and reconciliation
- Dashboard development
- Applied unsupervised machine learning with documented model limits

## Notes

The dataset covers historical trade data through 2020. Trade-direction codes (`exp_imp`) are retained as source codes and should be interpreted using the dataset's official documentation.
