# Japan Trade Overview — data contract draft

Status: proposed for the first historical overview using the repository's current data.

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
- Do not silently combine ambiguous special territories with a sovereign state. Partner codes without a geometry match stay out of the map and are disclosed in the selected-year coverage note.
- Report mapped exports/imports as a share of the full annual direction total. Use a labeled logarithmic scale; unshaded means no mapped value, not zero trade globally.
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
