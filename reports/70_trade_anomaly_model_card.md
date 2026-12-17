# Monthly trade anomaly model card

## Purpose

Flag months whose combination of year-over-year trade movements and trade-balance behavior is unusual within the archived series. This is a retrospective review queue, not a forecast or causal explanation.

## Data and features

- Source: `data/processed/aggregated/12_monthly_trade_analysis.csv`; all-record monthly exports, imports, and balance.
- Observations scored: 384 (same-month year-over-year features available from 1989 through 2020).
- Features: export growth, import growth, balance share of monthly trade, and year-over-year change in balance share.
- Source values are JPY 1,000; output value measures are converted to trillion yen. All monetary values remain nominal.

## Model and review threshold

- scikit-learn version: `1.10.0`.
- Model: scikit-learn Isolation Forest, 300 trees, `random_state=42`, contamination=2%.
- Input features are centered and scaled with `RobustScaler` before fitting.
- The model labels the highest-scoring 2% of the full historical sample as review candidates. Scores are relative to this archive and can change if the period or threshold changes.
- The displayed driver is the feature with the largest absolute median/MAD robust z-score for that month. It is a descriptive clue, not a causal attribution.

## Sensitivity checks

These checks measure in-sample ranking stability only; there are no labeled events for predictive validation.

- Changing the contamination threshold to 1%, 2%, and 5% flags 4 of 384 at 1%, 8 of 384 at 2%, 20 of 384 at 5%. The threshold changes the review-list size; it does not add outcome labels.
- Re-fitting with random seeds 0, 17, 42, and 99 retains 6/8, 8/8, 8/8, 7/8 of the default top-ranked months, respectively.
- Dropping one feature at a time retains these counts from the default top-ranked set:
  - Without `export_yoy_pct`: 5/8.
  - Without `import_yoy_pct`: 6/8.
  - Without `balance_share_pct`: 7/8.
  - Without `balance_share_change_pp`: 5/8.

## Highest-ranked review candidates

| Month | Score percentile | Largest feature deviation | Current value | Full-period median |
|---|---:|---|---:|---:|
| 2009-01 | 100.0 | export growth vs same month a year earlier | -45.7% | +4.4% |
| 2010-01 | 99.7 | export growth vs same month a year earlier | +40.9% | +4.4% |
| 2009-02 | 99.5 | export growth vs same month a year earlier | -49.4% | +4.4% |
| 2009-03 | 99.2 | export growth vs same month a year earlier | -45.5% | +4.4% |
| 2015-01 | 99.0 | change in balance share vs same month a year earlier | +12.4 percentage points | -0.6 percentage points |
| 2010-03 | 98.7 | export growth vs same month a year earlier | +43.4% | +4.4% |
| 2010-02 | 98.4 | export growth vs same month a year earlier | +45.3% | +4.4% |
| 2009-05 | 98.2 | export growth vs same month a year earlier | -40.9% | +4.4% |

## Limitations

- There are no labeled historical anomaly outcomes, so this model is unsupervised and has not been evaluated as a classifier.
- The full 1989–2020 sample is used to rank historical outliers; the scores are not prospective alerts.
- Trade values are nominal; exchange rates, inflation, revisions, reporting rules, and classification changes may affect the series.
- Human review is needed before describing an event or assigning a cause.

Output: `data/processed/aggregated/68_monthly_trade_anomaly_signals.csv`.
