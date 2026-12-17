# Japan Trade Intelligence — completion audit

**Audit date:** 17 December 2026

**Archive period:** January 1988–December 2020  
**Overall result:** the 16 December baseline run passed. A separated Japan Customs overview refresh also passed on 17 December without running WCO/UN Comtrade reference stages; it rebuilds only the historical overview with code-only product snapshots and does not rebuild or clear a release package for publication. The full pipeline remains blocked pending documented reference-data rights.

## Delivered project

- [Project landing page](index.html)
- [Historical trade overview](japan_trade_overview_1988_2020.html)
- [Semiconductor dashboard](semiconductor_trade_dashboard_2017_2020.html)
- [Semiconductor findings](66_semiconductor_findings_report.md)
- [Isolation Forest model card](70_trade_anomaly_model_card.md)
- [Data contract and interpretation rules](69_trade_overview_data_contract_draft.md)
- [One-command pipeline runner](../scripts/70_run_full_project.py)
- Shareable visual release, produced at the end of the full pipeline
- Pages-ready site build and GitHub Actions deployment workflow with main-branch path filters and manual dispatch

The historical dashboard covers 33 years and includes annual exports, imports and balance; partner rankings and geographic coverage; seasonality; concentration; selected-year HS6 snapshots; a two-year comparison with an all-partner CSV export; a deterministic comparison brief; retrospective anomaly signals; and an optional evidence-bounded AI copilot.

## Script execution

The table below records the previous complete run on 16 December; the `.bak` files in `scripts/` are archival copies and were not run. An attempted full rebuild on 17 December was stopped after scripts `00–21` passed and script `22` began processing local WCO and UN Comtrade reference files. A separate restricted-data-free overview refresh was subsequently added and completed; its run summary is in [the execution report](71_project_execution_report.md).

| Scripts | 16 December baseline | Notes |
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
10. **Deployment preparation.** Script `72` also creates a root-indexed Pages artifact. The GitHub Actions workflow deploys on matching changes to `main` and remains manually dispatchable. Its path filters include the root README and requirements, reports, scripts `64`, `67`, `68`, `69`, `70`, `72`, and `scripts/templates/**` plus `scripts/vendor/**`.

## Review items and interpretation limits

- The HS concordance audit flags **425 source relationship labels** that differ from degrees calculated from the listed code pairs (`n:n` in the source versus `1:n` or `n:1` in the derived check). These remain explicit review findings; they were not silently relabeled or used to allocate trade values.
- The archive ends in December 2020. The dashboards describe historical nominal values and should not be used as current-market data or interpreted as inflation-adjusted.
- HS classifications change over time. The dashboard shows vintage-specific product snapshots and does not claim a single comparable HS6 series across 1988–2020.
- The Isolation Forest has no labeled outcomes and is not a predictive model. Its scores are retrospective and archive-relative.
- The AI copilot is optional. The health check ran without an API key, and no external model request was sent. Setting a valid key and submitting a question is needed to exercise live model responses; it may incur API charges.
- Country boundaries use Natural Earth’s default de facto depiction and are for analytical overview, not legal boundary interpretation.

## Runtime and dependencies

The audited environment used Python 3.14.3 with DuckDB 2.0.1, pandas 3.1.2, Polars 2.2.0, NumPy 2.5.5, PyArrow 26.0.1, SciPy 1.18.1, scikit-learn 1.10.0, Plotly 7.2.0, OpenPyXL 3.1.5 and python-calamine 0.10.0. Versions are pinned in `requirements.txt`.

## Follow-up audit — 17 December 2026

The public historical release remains static. The follow-up changes improve accessibility, source transparency, and documented model review; they do not enable public AI hosting or refresh the historical archive.

### Accessibility and release checks

- Added skip links with focusable main landmarks, visible keyboard focus, and text-color adjustments to the landing page and historical overview.
- Added document language/title/landmarks, a named chart group, a chart description, and expandable HTML data tables to the semiconductor dashboard. Long country labels are shortened only in chart axes; tables retain full country names and values.
- A browser text-color scan found no visible text contrast failures on the refreshed overview or semiconductor page. The packaging check independently validates the selected text-theme foreground/background pairs and checks language, main/h1, focusable skip targets, duplicate IDs, accessible form controls, and named buttons. These are targeted smoke checks, not a full WCAG certification.
- Keyboard checks confirmed that skip links move focus to main content, the year slider reaches 1988 and 2020 with Home/End, and the balance toggle responds to Enter.
- The overview comparison download was inspected without saving a file: the CSV had the expected 15-column header and 477 rows for the 1988–2020 comparison (four annual measures and 473 partner-direction changes).
- Page-level horizontal overflow was absent at 320px and 390px CSS viewports for both dashboards. The semiconductor report's expandable table exposed 75 country/HS6 rows with a caption and column-scoped headers.
- A follow-up browser check changed the overview year slider from 2020 to 1988 and confirmed the selected-year totals updated; changing the comparison year from 2020 to 2019 updated the comparison values and evidence summary. Opening the dashboard as a local file had attempted `file:///D:/api/status`; the overview now checks copilot status only on loopback HTTP. Reloading the file produced no new failed requests or console errors, and the copilot submit button remained disabled.
- No full assistive-technology session or cross-browser matrix was run; those remain release checks before claiming broad accessibility/browser coverage.

### Model sensitivity

The model card now includes reproducible in-sample sensitivity probes. At thresholds 1%, 2%, and 5%, the Isolation Forest flags 4, 8, and 20 of 384 months. Across seeds 0, 17, 42, and 99, the default eight-month set overlaps by 6, 8, 8, and 7 months. Leave-one-feature-out runs retain 5/8 without export growth, 6/8 without import growth, 7/8 without balance share, and 5/8 without balance-share change. These are ranking-stability checks only; no labeled-event or predictive validation is available.

### Provenance, licensing, and operational limits

- The data contract now links the Japan Customs data-download, methodology, FAQ, and content-use pages, and Natural Earth's public-domain terms. Japan Customs states that Public Data License 1.0 applies unless otherwise indicated.
- The raw folder contains only the ignored CSV and SQLite archive, with no acquisition manifest or download log. Their current SHA-256 hashes are recorded in the data contract; the source query/table, retrieval date, and revision identifier remain unknown. File modification times were not used as provenance.
- WCO's official copyright notice prohibits reproduction or modification without prior written authorization, with limited permission for non-commercial quotation with attribution. No workbook-specific license or written authorization was found; the source workbooks are excluded from the visual release.
- UN Comtrade's license agreement and data-use policy restrict redistribution/publication without permission. The local HS code-list CSVs are not included in the visual release; confirm permission before any release starts reproducing their contents.
- The full runner now blocks before scripts `20–66` unless `TRADE_REFERENCE_DATA_AUTHORIZED=1` is set after verifying that written permission covers local processing and intended outputs. This guard does not itself grant permission; replacement suitably licensed references are an alternative.
- The runner also has a `--customs-overview-only` mode that reruns scripts `00–19`, then builds anomaly signals and the historical overview. It skips WCO/UN Comtrade stages and release packaging; product rankings show HS codes without classification descriptions. This path refreshes the overview for internal review but does not refresh or authorize the full release package.
- Script `25` is updated to mark relationship-label discrepancies as unresolved, but the output was not regenerated in the follow-up run. No valid exceptions or corrections were confirmed in the prior review.
- No root-level code license was added. The repository does not assert an open-source or public-domain grant; a maintainer must make that separate licensing decision.
- The overview map exposes its unmatched code list and coverage note. Two partners are explicitly mapped to their own distinct geometries—“The West Bank and Gaza Strip” to Palestine and “Pitcairn (UK)” to Pitcairn Islands. The remaining 18 codes stay unmapped after individual review rather than being combined with sovereign states or partial geometries. Coverage is displayed to three decimal places: at the default 2020 view, mapped values account for 99.971% of exports and 99.997% of imports; across 1988–2020, annual coverage ranges from 99.670% to 99.979% for exports and 99.750% to 99.999% for imports.
- The AI copilot remains local-only. This workspace has no configured public hosting account, service secrets, allowed production origin, or spend controls. The loopback server must not be exposed directly; a public deployment remains blocked on those operational prerequisites.
- A fresh no-key smoke test started script `69` on an ephemeral loopback port: `/api/status` returned `ready=false`, the landing page returned HTTP 200, and no model request was made. The shared browser tab on port `8765` is only a stale page; its status request gets connection refused because no service is running there now.
- The 1988–2020 cutoff remains the declared scope, not a data-freshness defect.
- The follow-up rebuild did not reach package creation. The existing ZIP and Pages build therefore remain stale for the source changes, and no push, merge, or deployment should happen until rights are cleared and a fresh release passes validation.
- The separated overview refresh passed scripts `00–19`, `68`, and `67`, plus the no-key loopback server health check. It validated 113,607,322 CSV/SQLite records and the existing Parquet warehouse; the ZIP and Pages site were intentionally not rebuilt.

### Audience and narrative focus

The primary reader is a trade analyst or business reader interested in export/import/balance trends, partner and product mix, unusual historical months, and selected two-year comparisons. The proposed next narrative should guide readers through the 1988 baseline, 2000s expansion, 2008–09 movement, 2011–14 balance shift, and the archive endpoint in 2020. These are descriptive waypoints, not causal explanations; story-mode implementation is a later design phase. A shareable URL that preserves the selected year and comparison pair is a candidate signature interaction; it is deferred rather than added to this release.

### Separated Japan Customs overview refresh — 17 December 2026

- Added `scripts/70_run_full_project.py --customs-overview-only`: scripts `00–19` rebuild the Japan Customs aggregates; scripts `68` and `67` rebuild anomaly signals and the historical overview. This excludes scripts `20–66` and does not create a ZIP or Pages package.
- All 22 selected script steps and the loopback no-key health check passed. CSV and SQLite each reconciled to 113,607,322 records for 198801–202012; the existing Parquet warehouse passed validation.
- The refreshed overview omits HS classification descriptions and shows the source HS6 codes only. It reuses the saved Japan Customs partner-code lookup dated 16 December 2026; the mode does not fetch a new lookup.
- Browser checks at 320px, 390px, and 1280px found no horizontal overflow. The page labels code-only product snapshots accurately, leaves the local copilot disabled on file URLs, and raised no new console errors or failed requests.
- The execution report now lists only dashboards produced by its selected run; a focused check covered overview-only and overview-plus-semiconductor cases. Pylance syntax checks, Python compilation, and `git diff --check` passed.
- This is a refreshed overview for review, not a fully validated distributable release. `dist/` remains stale, the semiconductor dashboard was not rebuilt, and the full runner's reference-rights preflight remains in force.
