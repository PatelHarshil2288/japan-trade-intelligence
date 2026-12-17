"""Score unusual monthly Japan trade movements with an unsupervised ML model."""

from __future__ import annotations

import csv
import statistics
from bisect import bisect_right
from pathlib import Path

import sklearn
from numpy.typing import ArrayLike
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler


ROOT = Path(__file__).resolve().parents[1]
AGGREGATES = ROOT / "data" / "processed" / "aggregated"
MONTHLY_INPUT = AGGREGATES / "12_monthly_trade_analysis.csv"
OUTPUT = AGGREGATES / "68_monthly_trade_anomaly_signals.csv"
MODEL_CARD = ROOT / "reports" / "70_trade_anomaly_model_card.md"
SOURCE_TO_TRILLION_YEN = 1_000_000_000  # source Value is in JPY 1,000
CONTAMINATION = 0.02

FEATURE_LABELS = {
    "export_yoy_pct": "export growth vs same month a year earlier",
    "import_yoy_pct": "import growth vs same month a year earlier",
    "balance_share_pct": "trade balance as a share of monthly trade",
    "balance_share_change_pp": "change in balance share vs same month a year earlier",
}


def read_months() -> list[dict[str, float | int]]:
    with MONTHLY_INPUT.open("r", encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return [
        {
            "ym": int(row["ym"]),
            "year": int(row["year"]),
            "month": int(row["month"]),
            "exports": float(row["full_export_value"]),
            "imports": float(row["full_import_value"]),
            "balance": float(row["full_trade_balance"]),
        }
        for row in rows
    ]


def robust_z(value: float, values: list[float]) -> tuple[float, float]:
    median = statistics.median(values)
    mad = statistics.median(abs(item - median) for item in values)
    scale = 1.4826 * mad
    if scale == 0:
        return 0.0, median
    return (value - median) / scale, median


def format_feature(key: str, value: float) -> str:
    if key == "balance_share_change_pp":
        return f"{value:+.1f} percentage points"
    return f"{value:+.1f}%"


def fit_model(
    scaled: ArrayLike,
    random_state: int,
    contamination: float = CONTAMINATION,
    n_jobs: int = -1,
) -> IsolationForest:
    model = IsolationForest(
        n_estimators=300,
        max_samples="auto",
        contamination=contamination,
        random_state=random_state,
        n_jobs=n_jobs,
    )
    model.fit(scaled)
    return model


def top_indices(scores: list[float], count: int) -> set[int]:
    return set(sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:count])


def run_sensitivity_checks(
    matrix: list[list[float]],
    scaled: ArrayLike,
    baseline_scores: list[float],
    baseline_count: int,
    feature_names: list[str],
) -> tuple[list[tuple[int, int, int]], list[tuple[str, int, int]]]:
    baseline_top = top_indices(baseline_scores, baseline_count)
    seed_results = []
    for seed in (0, 17, 42, 99):
        scores = [
            -float(value)
            for value in fit_model(scaled, seed, n_jobs=1).score_samples(scaled)
        ]
        overlap = len(baseline_top & top_indices(scores, baseline_count))
        seed_results.append((seed, len(top_indices(scores, baseline_count)), overlap))

    feature_results = []
    for excluded_index, feature_name in enumerate(feature_names):
        reduced = [
            [value for index, value in enumerate(row) if index != excluded_index]
            for row in matrix
        ]
        scaled_reduced = RobustScaler().fit_transform(reduced)
        scores = [
            -float(value)
            for value in fit_model(scaled_reduced, 42, n_jobs=1).score_samples(scaled_reduced)
        ]
        overlap = len(baseline_top & top_indices(scores, baseline_count))
        feature_results.append((feature_name, baseline_count, overlap))

    return seed_results, feature_results


def main() -> None:
    months = read_months()
    lookup = {(row["year"], row["month"]): row for row in months}
    observations = []
    feature_names = list(FEATURE_LABELS)

    for row in months:
        previous = lookup.get((row["year"] - 1, row["month"]))
        if previous is None:
            continue

        total = row["exports"] + row["imports"]
        previous_total = previous["exports"] + previous["imports"]
        balance_share = 100 * row["balance"] / total if total else 0.0
        previous_balance_share = (
            100 * previous["balance"] / previous_total if previous_total else 0.0
        )
        observations.append(
            {
                **row,
                "export_yoy_pct": 100 * (row["exports"] / previous["exports"] - 1),
                "import_yoy_pct": 100 * (row["imports"] / previous["imports"] - 1),
                "balance_share_pct": balance_share,
                "balance_share_change_pp": balance_share - previous_balance_share,
            }
        )

    if len(observations) < 24:
        raise ValueError("Need at least 24 year-over-year monthly observations.")

    matrix = [[float(row[name]) for name in feature_names] for row in observations]
    scaled = RobustScaler().fit_transform(matrix)
    model = fit_model(scaled, 42)
    scores = [-float(value) for value in model.score_samples(scaled)]
    labels = model.predict(scaled)
    ordered_scores = sorted(scores)
    flagged_count = sum(label == -1 for label in labels)
    seed_results, feature_results = run_sensitivity_checks(
        matrix,
        scaled,
        scores,
        flagged_count,
        feature_names,
    )
    threshold_results = []
    for threshold in (0.01, 0.02, 0.05):
        threshold_model = fit_model(scaled, 42, threshold, n_jobs=1)
        threshold_results.append(
            (threshold, sum(label == -1 for label in threshold_model.predict(scaled)))
        )

    for index, row in enumerate(observations):
        deviations = {
            name: robust_z(float(row[name]), [float(item[name]) for item in observations])
            for name in feature_names
        }
        driver = max(deviations, key=lambda key: abs(deviations[key][0]))
        driver_z, driver_baseline = deviations[driver]
        score = scores[index]
        row.update(
            {
                "anomaly_score": score,
                "anomaly_percentile": 100 * bisect_right(ordered_scores, score) / len(scores),
                "is_outlier": labels[index] == -1,
                "driver": driver,
                "driver_baseline": driver_baseline,
                "driver_robust_z": driver_z,
            }
        )

    outlier_rows = sorted(
        (row for row in observations if row["is_outlier"]),
        key=lambda row: float(row["anomaly_score"]),
        reverse=True,
    )

    fields = [
        "ym",
        "year",
        "month",
        "exports_trillion_yen",
        "imports_trillion_yen",
        "balance_trillion_yen",
        "export_yoy_pct",
        "import_yoy_pct",
        "balance_share_pct",
        "balance_share_change_pp",
        "anomaly_score",
        "anomaly_percentile",
        "is_outlier",
        "driver",
        "driver_value",
        "driver_baseline",
        "driver_robust_z",
    ]

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields)
        writer.writeheader()
        for row in observations:
            writer.writerow(
                {
                    "ym": row["ym"],
                    "year": row["year"],
                    "month": row["month"],
                    "exports_trillion_yen": row["exports"] / SOURCE_TO_TRILLION_YEN,
                    "imports_trillion_yen": row["imports"] / SOURCE_TO_TRILLION_YEN,
                    "balance_trillion_yen": row["balance"] / SOURCE_TO_TRILLION_YEN,
                    "export_yoy_pct": row["export_yoy_pct"],
                    "import_yoy_pct": row["import_yoy_pct"],
                    "balance_share_pct": row["balance_share_pct"],
                    "balance_share_change_pp": row["balance_share_change_pp"],
                    "anomaly_score": row["anomaly_score"],
                    "anomaly_percentile": row["anomaly_percentile"],
                    "is_outlier": row["is_outlier"],
                    "driver": row["driver"],
                    "driver_value": row[row["driver"]],
                    "driver_baseline": row["driver_baseline"],
                    "driver_robust_z": row["driver_robust_z"],
                }
            )

    lines = [
        "# Monthly trade anomaly model card",
        "",
        "## Purpose",
        "",
        "Flag months whose combination of year-over-year trade movements and trade-balance behavior is unusual within the archived series. This is a retrospective review queue, not a forecast or causal explanation.",
        "",
        "## Data and features",
        "",
        f"- Source: `{MONTHLY_INPUT.relative_to(ROOT).as_posix()}`; all-record monthly exports, imports, and balance.",
        f"- Observations scored: {len(observations)} (same-month year-over-year features available from 1989 through 2020).",
        "- Features: export growth, import growth, balance share of monthly trade, and year-over-year change in balance share.",
        "- Source values are JPY 1,000; output value measures are converted to trillion yen. All monetary values remain nominal.",
        "",
        "## Model and review threshold",
        "",
        f"- scikit-learn version: `{sklearn.__version__}`.",
        f"- Model: scikit-learn Isolation Forest, 300 trees, `random_state=42`, contamination={CONTAMINATION:.0%}.",
        "- Input features are centered and scaled with `RobustScaler` before fitting.",
        "- The model labels the highest-scoring 2% of the full historical sample as review candidates. Scores are relative to this archive and can change if the period or threshold changes.",
        "- The displayed driver is the feature with the largest absolute median/MAD robust z-score for that month. It is a descriptive clue, not a causal attribution.",
        "",
        "## Sensitivity checks",
        "",
        "These checks measure in-sample ranking stability only; there are no labeled events for predictive validation.",
        "",
        f"- Changing the contamination threshold to 1%, 2%, and 5% flags {', '.join(f'{count} of {len(observations)} at {threshold:.0%}' for threshold, count in threshold_results)}. The threshold changes the review-list size; it does not add outcome labels.",
        f"- Re-fitting with random seeds 0, 17, 42, and 99 retains {', '.join(f'{overlap}/{flagged_count}' for _seed, _count, overlap in seed_results)} of the default top-ranked months, respectively.",
        "- Dropping one feature at a time retains these counts from the default top-ranked set:",
    ]
    for feature_name, count, overlap in feature_results:
        lines.append(f"  - Without `{feature_name}`: {overlap}/{count}.")
    lines.extend(
        [
        "",
        "## Highest-ranked review candidates",
        "",
        "| Month | Score percentile | Largest feature deviation | Current value | Full-period median |",
        "|---|---:|---|---:|---:|",
        ]
    )
    for row in outlier_rows[:10]:
        month_text = f"{int(row['year'])}-{int(row['month']):02d}"
        driver = str(row["driver"])
        lines.append(
            f"| {month_text} | {float(row['anomaly_percentile']):.1f} | "
            f"{FEATURE_LABELS[driver]} | {format_feature(driver, float(row[driver]))} | "
            f"{format_feature(driver, float(row['driver_baseline']))} |"
        )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- There are no labeled historical anomaly outcomes, so this model is unsupervised and has not been evaluated as a classifier.",
            "- The full 1989–2020 sample is used to rank historical outliers; the scores are not prospective alerts.",
            "- Trade values are nominal; exchange rates, inflation, revisions, reporting rules, and classification changes may affect the series.",
            "- Human review is needed before describing an event or assigning a cause.",
            "",
            f"Output: `{OUTPUT.relative_to(ROOT).as_posix()}`.",
        ]
    )
    MODEL_CARD.parent.mkdir(parents=True, exist_ok=True)
    MODEL_CARD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Created {OUTPUT}")
    print(f"Created {MODEL_CARD}")
    print(f"Scored observations: {len(observations)}")
    print(f"Flagged review candidates: {len(outlier_rows)}")


if __name__ == "__main__":
    main()
