# Japan Trade Intelligence

An end-to-end data engineering and visualization project for Japan’s merchandise trade archive, January 1988 through December 2020. It turns 113.6 million customs records into quality-checked aggregates, interactive dashboards, a semiconductor case study, and a documented retrospective machine-learning review.

[Open dashboard](https://patelharshil2288.github.io/japan-trade-intelligence/reports/japan_trade_overview_1988_2020.html) · [Data contract](reports/69_trade_overview_data_contract_draft.md) · [Proposed roadmap](#proposed-roadmap)

## Start here

Open the project landing page: **[reports/index.html](reports/index.html)**.

The historical overview is also published on [GitHub Pages](https://patelharshil2288.github.io/japan-trade-intelligence/reports/japan_trade_overview_1988_2020.html). The published site is a static archive experience; the optional AI copilot is local-only and is not hosted for public visitors.

It links to both interactive dashboards:

- **[Historical overview · 1988–2020](reports/japan_trade_overview_1988_2020.html)** — annual exports/imports/balance, partners and map, seasonality, concentration, product snapshots, arbitrary two-year comparisons, CSV export, evidence brief, anomaly signals, and optional AI copilot.
- **[Semiconductor drilldown · 2017–2020](reports/semiconductor_trade_dashboard_2017_2020.html)** — country and HS6 contributions for three integrated-circuit categories.

Supporting reports: [semiconductor findings](reports/66_semiconductor_findings_report.md), [model card](reports/70_trade_anomaly_model_card.md), [data contract and source provenance](reports/69_trade_overview_data_contract_draft.md), and [full completion audit](reports/71_project_completion_audit.md).

## Intended reader

The primary audience is a trade analyst or business reader who wants to understand how Japan's exports, imports, and balance changed; which partners and products mattered; which historical months were unusual; and how two selected years compare. The dashboard is descriptive: changes in the archive do not establish why they happened.

## Archive and measures

The project treats the archive as Japan Customs trade statistics. The [data contract](reports/69_trade_overview_data_contract_draft.md) links the official data and methodology pages, explains reuse terms and transformation rules, and records the source-package metadata that is still missing. The current local CSV and SQLite checksums are recorded there, but the original upstream query, retrieval date, and revision remain unknown. The source inputs are excluded from Git and the release bundle.

| Measure | Value |
|---|---:|
| Coverage | 1988–2020 · 33 years |
| Source trade records | 113,607,322 |
| Partner codes | 242 |
| Export records | 69,088,368 |
| Import records | 44,518,954 |
| Cumulative source `Value` sum | 3,681,820,443,472 JPY-thousands = ¥3.682 quadrillion |

The cumulative sum spans 33 years; it is not an annual trade figure. Source `Value` is in JPY 1,000 and rounded down. Dashboard values are nominal and shown in trillion yen. Exports use FOB values; imports use CIF values. Export partner means final destination and import partner means country of origin. Quantity can be zero while a shipment’s value is recorded, so zero-quantity rows are retained.

## Architecture and analyses

The numbered scripts in `scripts/` form a reproducible workflow:

1. Inspect and reconcile the CSV, SQLite and Parquet archive.
2. Profile the dataset and check missing values, invalid codes, duplicate records and quantity fields.
3. Build yearly, monthly, partner, product and HS revision analyses.
4. Audit HS concordance references and maintain explicit cross-vintage limitations when the reference-data rights permit it.
5. Analyze a scoped semiconductor subset and reconcile country/product changes across phases.
6. Score retrospective monthly anomaly candidates with an Isolation Forest, then build both dashboards.

Raw and processed data are intentionally excluded from Git; they are ignored by `.gitignore`. The analysis scripts resolve paths relative to the repository, so the checkout does not need to live at `D:\Japan_Trade_Intelligence`.

## Install and run

Use Python 3.14 (the audited environment) and install the pinned project dependencies into a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The full workflow includes scripts `20–66`, which process or depend on WCO and UN Comtrade classification references. Their local-use and redistribution permissions have not been confirmed. The runner blocks before starting if those rights are undocumented. Only after written permission covers local processing and the intended outputs, set the opt-in below in the same PowerShell session:

```powershell
$env:TRADE_REFERENCE_DATA_AUTHORIZED = "1"
```

This setting does not grant permission; do not set it until the terms or written authorization have been verified. Otherwise, obtain replacement reference data with suitable terms before running those stages.

Run the complete pipeline, including the source checks, semiconductor QA, both dashboard builds, and a local server health check:

```powershell
.\.venv\Scripts\python.exe scripts\70_run_full_project.py
```

With that rights check satisfied, the runner executes scripts `00–66`, then `68` before `67` because the dashboard uses the anomaly output, and then packages the finished release with `72`. It starts script `69` briefly with no API key for a loopback health check and sends no model request. Per-script logs go to `logs/project_runs/`; the run summary is written to `reports/71_project_execution_report.md`. The large CSV/SQLite integrity scan and Parquet quality checks can take several minutes.

To rebuild only the compact, shareable package with the finished dashboards, supporting reports, and optional local copilot server:

```powershell
.\.venv\Scripts\python.exe scripts\72_package_visual_release.py
```

The package is written to `dist/japan_trade_intelligence_release.zip`; the Pages-ready site is written to `dist/japan_trade_intelligence_pages/`. Both omit the raw archive, local databases and per-script logs; the full analysis still requires the source data described above.

To publish through GitHub Pages, set **Settings → Pages → Source** to **GitHub Actions**. After that, pushes to `main` that change a dashboard report, the release builder, or the optional copilot server deploy automatically. You can also run **Deploy Japan Trade Intelligence** manually from the repository’s Actions tab. A local build alone does not publish anything.

To rebuild just the historical overview and model outputs:

```powershell
.\.venv\Scripts\python.exe scripts\68_trade_anomaly_detection.py
.\.venv\Scripts\python.exe scripts\67_build_japan_trade_overview.py
```

To refresh the historical overview without running the WCO/UN Comtrade reference stages:

```powershell
.\.venv\Scripts\python.exe scripts\70_run_full_project.py --customs-overview-only
```

This mode reruns scripts `00–19`, then rebuilds the anomaly signals and overview with HS6 codes but without classification descriptions. It does not rebuild the semiconductor dashboard or release package, and is not by itself a publishable release.

The warehouse builder validates an existing Parquet file without overwriting it. It converts the raw CSV only if the Parquet output is absent.

## Optional AI copilot

The historical dashboard works without an API key; the copilot stays disabled on GitHub Pages. It is local-only; do not expose this development server directly to the public internet. Public hosting requires a managed backend, server-side secret storage, a strict site-origin allowlist, service-side request limits, and spending controls. None is configured in this repository.

To try the copilot locally, enter the key securely in PowerShell and start the loopback server:

```powershell
$secureApiKey = Read-Host "OpenAI API key" -AsSecureString
$env:OPENAI_API_KEY = (New-Object System.Net.NetworkCredential('', $secureApiKey)).Password
# Optional: the server defaults to gpt-6-luna.
python scripts\69_trade_insight_server.py
```

Open `http://127.0.0.1:8765/`. A model request is made only after a user submits a question. The server keeps the key out of the browser, sends selected aggregates rather than raw records or map geometry, validates structured source labels, and sets Responses API `store` to `false`. API usage may incur charges; account-level abuse monitoring or retention controls may still apply.

## Interpretation and limits

- The archive is historical and ends in December 2020. It is not current-market data.
- Values are nominal, not inflation-adjusted. Trade changes do not identify causes.
- The overview’s product snapshots use their year’s HS vintage. It does not treat raw HS6 codes as a single comparable series across all 33 years.
- The Isolation Forest scored 384 retrospective monthly observations and flags the top 2% as review candidates. It has no labeled outcomes; scores are not probabilities, forecasts or causal findings.
- A concordance audit retains 425 source relationship-label discrepancies for review. They are reported rather than silently relabeled or used to allocate trade values.
- The overview map uses Natural Earth 1:50m Admin-0 boundaries and discloses unmatched partner codes. Its default boundary depiction is de facto, not a legal boundary reference.
- The semiconductor case study covers HS6 854231, 854232 and 854239 only, comparing 2017 with 2020. Its country and product changes are descriptive, not causal.

## Stack

Python · DuckDB · pandas · Polars · PyArrow · scikit-learn Isolation Forest · Plotly · Delta Lake/Databricks source workflow · standalone HTML/SVG dashboards · Natural Earth geography.

GitHub: [PatelHarshil2288/japan-trade-intelligence](https://github.com/PatelHarshil2288/japan-trade-intelligence).

## Proposed roadmap

These steps are proposals, not completed functionality:

1. **Close provenance gaps:** recover the original query, retrieval date,
   revision and source-package details where possible; verify reference-data
   processing and redistribution rights before rerunning restricted stages.
2. **Strengthen reconciliation:** automate aggregate, unit and dashboard
   checks against documented source totals; add fixtures for missing partner
   codes and cross-vintage HS mappings.
3. **Make uncertainty navigable:** surface data coverage, unmatched map
   partners and classification-vintage caveats next to affected charts;
   preserve descriptive rather than causal language.
4. **Extend analysis carefully:** assess newer customs data as a separately
   sourced release and validate comparable definitions before joining years.
   Benchmark anomaly candidates against simple rules and review them with
   analysts; do not treat scores as probabilities.
5. **Harden optional services:** before any public copilot deployment, design
   authentication, origin restrictions, request limits, secret management,
   privacy and cost controls; the current local server is not public hosting.

Research: [UN Comtrade classification conversion](https://uncomtrade.org/docs/data-conversion/) and [GitHub repository practices](https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories).
