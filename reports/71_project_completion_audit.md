# Japan Trade Intelligence — completion audit

**Audit date:** 16 December 2026

**Archive period:** January 1988–December 2020  
**Overall result:** complete; all numbered analysis and build scripts passed after the repairs below.

## Delivered project

- [Project landing page](index.html)
- [Historical trade overview](japan_trade_overview_1988_2020.html)
- [Semiconductor dashboard](semiconductor_trade_dashboard_2017_2020.html)
- [Semiconductor findings](66_semiconductor_findings_report.md)
- [Isolation Forest model card](70_trade_anomaly_model_card.md)
- [Data contract and interpretation rules](69_trade_overview_data_contract_draft.md)
- [One-command pipeline runner](../scripts/70_run_full_project.py)
- Shareable visual release, produced at the end of the full pipeline
- Pages-ready site build and manually triggered deployment workflow

The historical dashboard covers 33 years and includes annual exports, imports and balance; partner rankings and geographic coverage; seasonality; concentration; selected-year HS6 snapshots; a two-year comparison with an all-partner CSV export; a deterministic comparison brief; retrospective anomaly signals; and an optional evidence-bounded AI copilot.

## Script execution

All numbered analysis and build scripts from `00` through `68` were executed in dependency order. Script `69` was started separately for a local health check. The table summarizes the final execution state; the `.bak` files in `scripts/` are archival copies and were not run.

| Scripts | Final result | Notes |
|---|---|---|
| `00–04` | PASS | Environment, source inspection, record checks and existing Parquet validation |
| `05–19` | PASS | Data quality, quantity, annual, monthly, country, partner and product analyses |
| `20–24` | PASS | HS reference inspection, concordance construction and corrected mapping diagnostics |
| `25–28` | PASS | Classification schema, relationship-label review and anomaly summaries |
| `29–51` | PASS | HS mapping investigations, manual review queue and scope reports |
| `52–66` | PASS | Semiconductor analyses, dashboard, cross-phase QA and findings report |
| `67–68` | PASS | Historical overview build and anomaly model build |
| `69` | PASS | Loopback dashboard and status routes returned successfully with no API key; no model request was made |
| `72` | PASS | Release links, ZIP integrity, bundled no-key server health check, and Pages-ready site build |

The full repeatable run is available with:

```powershell
.\.venv\Scripts\python.exe scripts\70_run_full_project.py
```

It writes per-script logs to `logs/project_runs/` and a fresh execution report to `reports/71_project_execution_report.md`. It runs the anomaly build before the overview build and stops at the first failed step.

## Data validation results

- Source CSV and SQLite both contain **113,607,322** records for `198801–202012`.
- Direction counts reconcile: **69,088,368 exports** and **44,518,954 imports**.
- Sum of source `Value` is **3,681,820,443,472 JPY-thousands**, or **¥3.682 quadrillion** after conversion. This is a cumulative 33-year sum, not an annual figure.
- The raw CSV and SQLite aggregates match for record counts, dates, trade directions, quantities, values and null counts.
- The existing Parquet warehouse passed its row count, date range, export/import counts and total-value checks; script `04` validated it without overwriting it.
- Data quality checks found zero invalid months or trade-direction codes, zero negative quantity/value records, zero invalid HS9 codes and zero duplicate excess. Zero-quantity records remain in the source and are not discarded.
- Semiconductor cross-phase QA passed all eight checks. Reconciliation differences were zero or floating-point noise below the defined tolerance.
- The Isolation Forest scored **384 months** and marked **8 review candidates** at the configured 2% cut. These are retrospective review ranks, not probabilities or forecasts.
- Country enrichment mapped every partner code used in the semiconductor partner-change files. The overview map separately discloses country codes without a geographic match.
- `compileall` passed for the complete `scripts/` tree, and the local links in both dashboards and the landing page resolve to existing files.
- Browser review at **320px** and **390px** CSS viewport widths found no page-level horizontal overflow. The year slider, linked metrics, trend-mode switch, year comparison and map selection all updated correctly; the interaction pass raised no JavaScript exceptions.
- The visual release archive passed 14 local document-link checks, ZIP integrity, and bundled no-key server health. The Pages-ready build passed 20 local document-link checks and served its landing page and dashboard over loopback. Neither check made a model request.

## Repairs made during the audit

1. **Missing environment dependencies.** Added a pinned `requirements.txt`, installed the project environment in `.venv`, and included `python-calamine` for legacy `.xls` workbooks. The environment check now passes under Python 3.14.3.
2. **Non-repeatable warehouse build.** Script `04` previously failed whenever its validated Parquet output already existed. It now validates an existing warehouse and leaves it intact; it builds one only when absent.
3. **Concordance diagnostic row explosion.** Script `22` joined forward and reverse mapping degrees on edition pair alone, creating a cartesian expansion and a 3.86 GB CSV. The join now includes the corresponding HS code on each side and validates the many-to-one relationships. The corrected diagnostics file is about 3.1 MB and has the expected relationship-level rows.
4. **Classification field mismatch.** Script `25` expected a `code` field while the generated reference uses `hs6_code`. It now renames the field before joining descriptions.
5. **Duplicate transition-context columns.** Script `27` merged both transition directions separately, creating suffixed columns and a missing `other_edition` error. It now builds a single direction-aware context table before joining.
6. **Fixed machine-specific paths.** Numbered scripts `01–66` now resolve paths from their own repository location rather than requiring `D:\Japan_Trade_Intelligence`.
7. **Reproducibility and presentation.** Added a project-wide runner, repository dependency manifest, this completion audit, and a standalone landing page linking both dashboards and their methods.
8. **Spreadsheet compatibility notices.** Scripts `20`, `21`, and `36` now select the Excel engine explicitly by workbook format; this also fixed `BadZipFile` messages caused by reading legacy `.xls` files with OpenPyXL. Script `47` no longer uses deprecated in-place `drop`. All four scripts were rerun and passed without warnings or errors.
9. **Single-command handoff.** Script `70` now runs the complete pipeline through script `72`, which builds and validates the shareable ZIP after both dashboards are generated.
10. **Deployment preparation.** Script `72` also creates a root-indexed Pages artifact. The repository includes a manual GitHub Actions workflow; publishing still requires selecting GitHub Actions as the Pages source and triggering that workflow.

## Review items and interpretation limits

- The HS concordance audit flags **425 source relationship labels** that differ from degrees calculated from the listed code pairs (`n:n` in the source versus `1:n` or `n:1` in the derived check). These remain explicit review findings; they were not silently relabeled or used to allocate trade values.
- The archive ends in December 2020. The dashboards describe historical nominal values and should not be used as current-market data or interpreted as inflation-adjusted.
- HS classifications change over time. The dashboard shows vintage-specific product snapshots and does not claim a single comparable HS6 series across 1988–2020.
- The Isolation Forest has no labeled outcomes and is not a predictive model. Its scores are retrospective and archive-relative.
- The AI copilot is optional. The health check ran without an API key, and no external model request was sent. Setting a valid key and submitting a question is needed to exercise live model responses; it may incur API charges.
- Country boundaries use Natural Earth’s default de facto depiction and are for analytical overview, not legal boundary interpretation.

## Runtime and dependencies

The audited environment used Python 3.14.3 with DuckDB 2.0.1, pandas 3.1.2, Polars 2.2.0, NumPy 2.5.5, PyArrow 26.0.1, SciPy 1.18.1, scikit-learn 1.10.0, Plotly 7.2.0, OpenPyXL 3.1.5 and python-calamine 0.10.0. Versions are pinned in `requirements.txt`.
