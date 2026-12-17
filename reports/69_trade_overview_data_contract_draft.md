# Japan Trade Overview — data contract draft

Status: historical release baseline; raw-archive provenance and third-party reference rights remain unresolved.

## Source provenance and reuse

| Asset | Publisher / source | Processing and coverage | Reuse status |
|---|---|---|---|
| Customs records | Japan Ministry of Finance, Japan Customs, [Trade Statistics data download](https://www.customs.go.jp/toukei/info/tsdl_e.htm) and [trade-statistics search](https://www.customs.go.jp/toukei/srch/indexe.htm) | Local inputs are `data/raw/custom_1988_2020.csv` and `custom_1988_2020.db`; the project validates the two representations and aggregates records for 1988–2020. The original source query/table, retrieval date, and revision identifier could not be recovered. Current-file SHA-256 values are recorded below. | Japan Customs states that Public Data License 1.0 applies to its website content unless otherwise indicated. Whether the exact downloaded files and their specific content are covered has not been confirmed; provide attribution to Japan Customs / Ministry of Finance Japan. See the [official use notice](https://www.customs.go.jp/copyright_e.htm). |
| Country/partner codes | Japan Customs country-code reference, retained as a processed project input | Used for partner labels and joined to map geometry only through normalized names and explicit aliases. Eighteen of 235 partner codes in the map coverage denominator have no geometry match; those codes remain outside the map and are disclosed. | The source reference follows its publisher's terms; confirm rights before republishing the raw reference file. |
| Country boundaries | [Natural Earth 1:50m Admin-0 countries](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-countries-2/) | Embedded in the generated overview map; de facto boundaries are used for descriptive coverage only. | Natural Earth states its vector and raster map data are [public domain](https://www.naturalearthdata.com/about/terms-of-use/). |
| WCO concordance references | World Customs Organization (WCO) conversion/correlation tables and related references held locally | Used by scripts `20–51` for HS mapping audits; no cross-vintage value allocation is made. The project records 425 source relationship-label discrepancies as unresolved review findings. | WCO's [copyright notice](https://www.wcoomd.org/en/copyright.aspx) prohibits reproduction or modification without prior written authorization; it permits non-commercial quotation/illustration with source attribution. No workbook-specific license or written authorization was found. Do not process or redistribute these references or outputs reproducing their contents until rights are confirmed. |
| UN Comtrade classification references | United Nations Statistics Division / UN Comtrade HS classification code-list CSVs held locally | Used by scripts `20–51` to inspect and profile HS classification-code lists; no UN Comtrade trade-value data are used as Japan trade totals. | The [UN Comtrade license agreement](https://comtrade.un.org/en/license-agreement) prohibits copying, downloading, redistribution, publication, or commercial exploitation of material without prior written UN permission, subject to applicable law. Its [data-use policy](https://uncomtrade.org/docs/policy-on-comtrade-data-use/) says data are for internal use and may not be re-disseminated without UNSD permission. No separate license or written permission for the local code-list files was found. Do not process or redistribute these references or outputs reproducing their contents until rights are confirmed. |

### Acquisition record and integrity

The raw CSV and SQLite archive are excluded from Git. The raw folder contains these two files but no acquisition manifest, download log, or saved query. The official data-download and search pages are linked above; the exact table/query parameters, retrieval date, and source revision identifier for this extract could not be recovered. Local filesystem timestamps are not treated as source retrieval dates. The hashes identify the current local bytes only; they do not prove source provenance or that a future download is identical.

| Local input | Size (bytes) | SHA-256 |
|---|---:|---|
| `data/raw/custom_1988_2020.csv` | 4,544,707,885 | `BEAB7A03F34B437F74155EB6F2CF38B675F76EC950834CEF2C3AF2982BCC01C2` |
| `data/raw/custom_1988_2020.db` | 5,600,620,544 | `CE28396E568D4953732C58B87A11CFB48C93FE275AC04AAF3126B2E29046C872` |

The Japan Customs archive checks and trade-aggregate/dashboard path use these raw files, but reacquiring an identical archive is not yet reproducible from repository instructions alone. The full numbered workflow also processes or depends on WCO and UN Comtrade reference material; it is not cleared for rerun or redistribution until applicable written permissions are confirmed or those references are replaced with suitably licensed sources. The full-project runner blocks before scripts `20–66` unless `TRADE_REFERENCE_DATA_AUTHORIZED=1` is set after that rights review.

No root-level `LICENSE` file is declared. This release adds no license for project-authored code or documentation and makes no open-source or public-domain grant; the repository maintainer must choose and approve a code license separately. Third-party data terms do not license project-authored code or automatically grant rights to input files.

## Scope

- Dataset period: January 1988 through December 2020.
- Source profile: 113,607,322 rows; 242 partner codes; 163 customs-office codes; 18,818 HS9 codes.
- First release is a historical overview. Label the latest available period as December 2020. Do not present it as current trade data.
- Keep the semiconductor analysis as a scoped drilldown: HS6 854231, 854232, and 854239, direct HS2017 classification, 2017–2020.

## Measures and definitions

- Source `Value` is in JPY 1,000, rounded down. Convert to yen by multiplying by 1,000; show overview charts in trillion yen by dividing source values by 1,000,000,000.
- `exp_imp = 1` means export; `exp_imp = 2` means import.
- Trade balance = exports minus imports, in nominal yen as reported.
- Growth = change against the same period one year earlier. Show unavailable growth as unavailable, not 0%.
- Export values use FOB; import values use CIF. Country means final destination for exports and country of origin for imports.
- `Custom` means the customs office used to report the declaration. It is not a port-of-loading or port-of-unloading field.
- `Value` is nominal. Do not call it inflation-adjusted or real yen without adding and documenting a deflator.

## Product comparison rules

- Keep raw HS9 code, source HS edition, and normalized product identifier as separate fields.
- The first overview can show all-trade totals and partner views without requiring product concordance.
- The selected-year product snapshot uses the matching HS vintage (1992, 1996, 2002, 2007, 2012, or 2017). For 1988–1991, the repository lacks a matching description reference, so show codes without inferred descriptions.
- Current HS6 snapshot aggregates exclude special customs codes `000000019`, `000000099`, and `000000190`; product shares use the remaining HS6 total for that year and direction as their denominator.
- For product trends across HS revisions, use only documented, defensible concordances. Do not split a value across one-to-many or many-to-many code relationships without a declared allocation method.
- Until a comparable historical product series is approved, label product views by their covered HS edition and years. The current semiconductor results are not a full 1988–2020 series.

## Quality and interaction rules

- The stored base profile reports zero nulls, and the saved integrity checks report zero duplicate excess and invalid month codes.
- About 78.2 million records have `Q1 = 0`; Japan Customs notes that quantity can be zero when a shipment is below the reporting unit even when its value is recorded. Do not drop these records automatically.
- Treat country/partner and customs values as codes until joined to an explicit reference table. Unmapped codes remain visible as “Unmapped code <n>” in detail, not silently discarded.
- Display the selected time period, trade direction, unit, and data-through date near the charts.
- Make charts and AI summaries descriptive. Do not claim causes from trade-value changes alone.

## HS concordance label review

The row-level discrepancy output (`data/processed/aggregated/25_relationship_label_mismatches.csv`) contains 425 source `n:n` labels that do not match the relation inferred from the listed code-pair degrees: 315 rows calculate as `1:n`, and 110 as `n:1`. The per-transition counts are:

| Source transition | `1:n` calculated | `n:1` calculated | Total |
|---|---:|---:|---:|
| HS 1996 → HS 1992 | 97 | 0 | 97 |
| HS 2002 → HS 1996 | 59 | 0 | 59 |
| HS 2007 → HS 2002 | 128 | 0 | 128 |
| HS 2012 → HS 2007 | 31 | 110 | 141 |
| **Total** | **315** | **110** | **425** |

Disposition: all 425 remain unresolved. No rows have been confirmed as valid source exceptions or approved for correction because the source's relationship-label conventions and notes have not been reconciled against every row. The row-level output includes a `review_status` and `review_note` for every mismatch. The calculated degree labels are diagnostic comparisons, not replacement source labels. Do not silently relabel, allocate trade values, or infer cross-vintage comparability from these rows.

## Anomaly signal rules

- The historical model scores 384 monthly observations from 1989–2020, using year-over-year export/import growth and trade-balance share features.
- The Isolation Forest ranks the full archive retrospectively and flags the top 2% for review. Its percentile is not a probability or a forward-looking alert.
- The driver shown for an observation is its largest robust deviation from the archive median. It is evidence to inspect, not a causal explanation.
- Monetary inputs are nominal; report the selected month and comparison period with each signal.
- The selected-year evidence brief may combine annual totals, the largest partner-value changes, and the year's highest-ranked anomaly candidate. Narrative text is assembled from fixed rules; do not present it as a generative-AI response or causal explanation.

## Generative AI copilot rules

- The copilot receives only the selected year's annual totals, partner rankings and movements, concentration, product snapshot, anomaly flags, and selected mapped-country values, plus compact aggregate and top partner-shift evidence for the selected comparison pair. Do not send raw trade records, the full partner-by-year table, or map geometry.
- Keep the OpenAI API key on the local server, bind the server to loopback, and make no model request until the user submits a question.
- Use a developer instruction that limits answers to the supplied evidence, treats evidence strings as data rather than instructions, returns structured evidence labels, and declines unsupported causal/current-market questions. Constrain labels to sources actually supplied for that request and validate them on the server before display.
- Set Responses API `store` to `false`. This disables saved response state; explain that account-level abuse monitoring or retention controls may still apply.
- The language model is an explanatory interface, not a replacement for the deterministic aggregates or the separately documented Isolation Forest model.

## Partner concentration rules

- Concentration is computed over the partner codes in the annual country aggregate, with exports and imports ranked separately.
- Top-five share means the sum of the five largest partner shares for that direction and year.
- HHI is the sum of squared partner shares multiplied by 10,000. Show it as a concentration measure only; do not attach a risk grade or unsupported threshold.
- Year-over-year partner movements are value differences against the prior year. Share changes are percentage-point differences using each year's direction total; these are arithmetic contributions, not causal explanations.
- The interactive two-year comparison may use any two archive years. Compare nominal annual exports, imports, total trade, and balance, plus partner-code value and share changes. Its brief is assembled from fixed arithmetic rules; do not call changes causes. Its CSV export contains the four annual measures and every changed partner code for both directions in the selected pair. Omit HS product comparisons unless a defensible cross-vintage concordance is added.

## Geographic partner map rules

- Use Natural Earth 1:50m Admin-0 country boundaries. Join country partner codes only through the repository's country-code reference, normalized country-name matches, and explicit aliases.
- Natural Earth's default boundary depiction is de facto. The map is for analytical overview, not a legal boundary reference.
- The explicit aliases “The West Bank and Gaza Strip” → “Palestine” and “Pitcairn (UK)” → “Pitcairn Islands” target separate Natural Earth geometries. Their trade remains associated with the original partner code and is not combined with another country's values.
- Review of remaining unmatched codes:

| Code | Partner label | Map decision |
|---:|---|---|
| 216 | Azores (Portugal) | No separate Natural Earth feature; mapping to Portugal would combine a regional code with the country total. |
| 219 | Gibraltar (UK) | No distinct feature in the bundled map; do not merge it into the United Kingdom. |
| 326 | Netherlands Antilles | Historical composite with multiple successor territories; no single current geometry. |
| 327 | French West Indies | Collective territory label without one matching geometry. |
| 405 | French Guiana | No separate bundled geometry; mapping to France would combine the territory with the national polygon. |
| 414 | Falkland Islands and Dependencies (UK) | Natural Earth has a Falkland Islands feature, but the partner label includes dependencies; this would be a partial match. |
| 415 | British Antarctic Territory | Natural Earth's Antarctica polygon does not represent this territorial claim as a separate unit. |
| 502 | Ceuta and Melilla (Spain) | No separate bundled features; do not merge the enclaves into Spain's polygon. |
| 523 | Canary Islands (Spain) | No separate bundled feature; do not map the regional code to Spain's polygon. |
| 529 | Central Africa | Ambiguous regional label, not a single country geometry. |
| 537 | St. Helena Island and Dependencies (UK) | Composite label without one matching bundled geometry. |
| 548 | Reunion (France) | No separate bundled geometry; mapping to France would combine the territory with the national polygon. |
| 605 | Other Australian Territories | Aggregate category without one geographic geometry. |
| 608 | Tokelau Islands (NZ) | No separate bundled geometry; mapping to New Zealand would combine distinct partners. |
| 622 | American Oceania | Aggregate regional category without one geographic geometry. |
| 701 | For Order | Customs/statistical category, not a geographic partner. |
| 702 | Unknown | Unknown partner code; no defensible geometry. |
| 703 | Bonded Manufacturing Warehouse/Integrated Hozei Area | Customs area/category, not a foreign geographic partner. |

These codes remain disclosed and unmapped. Do not silently map them to a sovereign parent, substitute, or partial geometry.
- Partner codes without a suitable geometry stay out of the map and are disclosed in the selected-year coverage note.
- Report mapped exports/imports as a share of the full annual direction total, to three decimal places so near-100% coverage does not display as complete. In the current archive, annual mapped-value coverage ranges from 99.670% to 99.979% for exports and 99.750% to 99.999% for imports (1988–2020); the 2020 figures are 99.971% and 99.997%, respectively. Use a labeled logarithmic scale; unshaded means no mapped value, not zero trade globally.
- Keep country values, year, trade direction, and nominal JPY unit available in map tooltips/details. This is a country partner map, not a map of customs offices, ports, or routes.

## Known limitations and next decisions

- The current dataset ends in 2020. A current-market experience requires a refreshed source dataset and a repeatable update process.
- The repository's README reports an unqualified aggregate total. Keep that cumulative figure off the overview; prefer year-specific exports, imports, balance, and growth with explicit units.
- Before adding a “real yen” switch, select an official price index, base year, and transformation method.
- A geographic customs view would need separate office-name and coordinate coverage. Customs-office totals are not port totals.

## Sources checked

- Japan Customs, [About Trade Statistics of Japan](https://www.customs.go.jp/toukei/sankou/howto/gaiyou_e.htm): value unit, rounding, FOB/CIF basis, and partner-country definitions.
- Japan Customs, [FAQ](https://www.customs.go.jp/toukei/sankou/howto/faq.htm): customs-office interpretation, zero quantities, revisions, and currency conversion.
- Repository profile: `data/processed/aggregated/01_dataset_overview.csv`.
- Repository column profile: `data/processed/aggregated/02_column_profile.csv`.
- Repository quality report: `data/processed/aggregated/06_data_quality_report.csv`.
- Repository country-code reference: `data/processed/aggregated/57_japan_customs_country_code_reference.csv`.
- Repository HS concordance diagnostics and semiconductor scope reports.
