"""Build a self-contained historical Japan trade overview from Gold aggregates."""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AGGREGATES = ROOT / "data" / "processed" / "aggregated"
TEMPLATE = ROOT / "scripts" / "templates" / "japan_trade_overview.html"
OUTPUT = ROOT / "reports" / "japan_trade_overview_1988_2020.html"
SOURCE_TO_TRILLION_YEN = 1_000_000_000  # source Value is in JPY 1,000


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def optional_float(value: str | None) -> float | None:
    if value is None or value.strip() == "":
        return None
    return float(value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--without-reference-descriptions",
        action="store_true",
        help="Build product snapshots from customs codes without classification descriptions.",
    )
    args = parser.parse_args()

    annual_source = read_csv(AGGREGATES / "11_annual_trade_intelligence.csv")
    annual = []
    for row in annual_source:
        annual.append(
            {
                "year": int(row["year"]),
                "exports": float(row["full_export_value"]) / SOURCE_TO_TRILLION_YEN,
                "imports": float(row["full_import_value"]) / SOURCE_TO_TRILLION_YEN,
                "balance": float(row["full_trade_balance"]) / SOURCE_TO_TRILLION_YEN,
                "exportGrowth": optional_float(row["export_yoy_growth_pct"]),
                "importGrowth": optional_float(row["import_yoy_growth_pct"]),
                "totalGrowth": optional_float(row["total_trade_yoy_growth_pct"]),
            }
        )

    country_names = {
        row["country_code"]: row["country_name"]
        for row in read_csv(AGGREGATES / "57_japan_customs_country_code_reference.csv")
    }

    def normalize_place_name(value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]+", "", normalized)

    geo_source = json.loads(
        (ROOT / "data" / "reference" / "geo" / "ne_50m_admin_0_countries.geojson")
        .read_text(encoding="utf-8")
    )
    map_features = []
    map_name_to_iso = {}
    for feature in geo_source["features"]:
        props = feature["properties"]
        iso3 = props.get("ADM0_A3") or props.get("ISO_A3_EH")
        admin_name = props.get("ADMIN") or props.get("NAME")
        if not iso3 or iso3 == "-99" or not admin_name:
            continue
        map_features.append(
            {
                "type": "Feature",
                "id": iso3,
                "properties": {"iso3": iso3, "name": admin_name},
                "geometry": feature["geometry"],
            }
        )
        for key in ["ADMIN", "NAME", "NAME_LONG", "NAME_EN", "NAME_ALT", "ABBREV", "FORMAL_EN"]:
            name = props.get(key)
            if isinstance(name, str) and name.strip():
                map_name_to_iso[normalize_place_name(name)] = iso3

    country_aliases = {
        "Republic of Korea": "South Korea",
        "People's Republic of China": "China",
        "Viet Nam": "Vietnam",
        "Czech Republic": "Czechia",
        "Russian Federation": "Russia",
        "The Gambia": "Gambia",
        "Rep. of Cote d'Ivoire": "Ivory Coast",
        "Republic of Congo": "Republic of the Congo",
        "Democratic Republic of Congo": "Democratic Republic of the Congo",
        "Kyrgyz": "Kyrgyzstan",
        "Marshall": "Marshall Islands",
        "Micronesia": "Federated States of Micronesia",
        "St.Christopher and Nevis": "Saint Kitts and Nevis",
        "St.Vincent": "Saint Vincent and the Grenadines",
        "St.Lucia": "Saint Lucia",
        "British Anguilla": "Anguilla",
        "US Virgin Islands": "United States Virgin Islands",
        "Cook": "Cook Islands",
        "West Sahara": "Western Sahara",
        "British indian Ocean Territories": "Indian Ocean Territories",
        "The West Bank and Gaza Strip": "Palestine",
        "Pitcairn (UK)": "Pitcairn Islands",
    }
    aliases = {
        normalize_place_name(source): normalize_place_name(target)
        for source, target in country_aliases.items()
    }
    partner_iso = {}
    for code, name in country_names.items():
        normalized = normalize_place_name(name)
        bare_name = re.sub(r"\s*\([^)]*\)\s*$", "", name).strip()
        target = aliases.get(normalized, normalize_place_name(bare_name))
        if target in map_name_to_iso:
            partner_iso[code] = map_name_to_iso[target]

    country_rows: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in read_csv(AGGREGATES / "13_country_trade_annual.csv"):
        country_rows[int(row["year"])].append(row)

    partner_highlights = {}
    for year, rows in country_rows.items():
        exports = sorted(rows, key=lambda row: float(row["export_value"]), reverse=True)[:8]
        imports = sorted(rows, key=lambda row: float(row["import_value"]), reverse=True)[:8]

        def partner_row(row: dict[str, str], field: str) -> dict[str, str | float]:
            code = row["country_code"]
            return {
                "code": code,
                "name": country_names.get(code, f"Unmapped code {code}"),
                "value": float(row[field]) / SOURCE_TO_TRILLION_YEN,
            }

        partner_highlights[str(year)] = {
            "exports": [partner_row(row, "export_value") for row in exports],
            "imports": [partner_row(row, "import_value") for row in imports],
        }

    partner_annual = {}
    for year, rows in country_rows.items():
        partner_annual[str(year)] = [
            {
                "code": row["country_code"],
                "name": country_names.get(
                    row["country_code"], f"Unmapped code {row['country_code']}"
                ),
                "exports": float(row["export_value"]) / SOURCE_TO_TRILLION_YEN,
                "imports": float(row["import_value"]) / SOURCE_TO_TRILLION_YEN,
            }
            for row in rows
        ]

    annual_by_year = {row["year"]: row for row in annual}
    partner_movers = {}
    for year in sorted(country_rows):
        previous_year = year - 1
        if previous_year not in country_rows or year not in annual_by_year:
            continue
        previous = {row["country_code"]: row for row in country_rows[previous_year]}
        current = {row["country_code"]: row for row in country_rows[year]}
        movements = {}
        for direction, field, annual_field in [
            ("exports", "export_value", "exports"),
            ("imports", "import_value", "imports"),
        ]:
            previous_total = annual_by_year[previous_year][annual_field]
            current_total = annual_by_year[year][annual_field]
            deltas = []
            for code in set(previous) | set(current):
                previous_value = float(previous.get(code, {}).get(field, 0))
                current_value = float(current.get(code, {}).get(field, 0))
                change = (current_value - previous_value) / SOURCE_TO_TRILLION_YEN
                if change == 0:
                    continue
                previous_share = (previous_value / SOURCE_TO_TRILLION_YEN) / previous_total * 100 if previous_total else 0
                current_share = (current_value / SOURCE_TO_TRILLION_YEN) / current_total * 100 if current_total else 0
                deltas.append(
                    {
                        "code": code,
                        "name": country_names.get(code, f"Unmapped code {code}"),
                        "change": change,
                        "shareChangePp": current_share - previous_share,
                    }
                )
            gainers = sorted((row for row in deltas if row["change"] > 0), key=lambda row: row["change"], reverse=True)[:5]
            decliners = sorted((row for row in deltas if row["change"] < 0), key=lambda row: row["change"])[:5]
            movements[direction] = {"gainers": gainers, "decliners": decliners}
        partner_movers[str(year)] = {"previousYear": previous_year, **movements}

    map_values = {}
    for year, rows in country_rows.items():
        mapped = {"exports": defaultdict(float), "imports": defaultdict(float)}
        mapped_codes = {"exports": set(), "imports": set()}
        for row in rows:
            code = row["country_code"]
            iso3 = partner_iso.get(code)
            if not iso3:
                continue
            for direction in ("exports", "imports"):
                value = float(row[f"{direction[:-1]}_value"]) / SOURCE_TO_TRILLION_YEN
                mapped[direction][iso3] += value
                if value > 0:
                    mapped_codes[direction].add(code)
        annual_row = annual_by_year[year]
        export_coverage = sum(mapped["exports"].values()) / annual_row["exports"] * 100 if annual_row["exports"] else 0
        import_coverage = sum(mapped["imports"].values()) / annual_row["imports"] * 100 if annual_row["imports"] else 0
        map_values[str(year)] = {
            "exports": dict(mapped["exports"]),
            "imports": dict(mapped["imports"]),
            "exportCoveragePct": export_coverage,
            "importCoveragePct": import_coverage,
            "mappedPartnerCodes": {direction: len(codes) for direction, codes in mapped_codes.items()},
        }

    seasonality = [
        {
            "month": int(row["month"]),
            "exports": float(row["avg_monthly_export_value"])
            / SOURCE_TO_TRILLION_YEN,
            "imports": float(row["avg_monthly_import_value"])
            / SOURCE_TO_TRILLION_YEN,
        }
        for row in read_csv(AGGREGATES / "12_monthly_seasonality.csv")
    ]

    concentration = {
        int(row["year"]): {
            "year": int(row["year"]),
            "partnerCount": int(row["partner_count"]),
            "top2Total": float(row["top2_total_trade_share_pct"]),
            "top5Total": float(row["top5_total_trade_share_pct"]),
            "top5Exports": float(row["top5_export_share_pct"]),
            "top5Imports": float(row["top5_import_share_pct"]),
        }
        for row in read_csv(AGGREGATES / "14_annual_partner_concentration.csv")
    }
    hhi = {
        int(row["year"]): {
            "year": int(row["year"]),
            "total": float(row["total_trade_hhi"]),
            "exports": float(row["export_hhi"]),
            "imports": float(row["import_hhi"]),
        }
        for row in read_csv(AGGREGATES / "13_country_concentration_hhi.csv")
    }

    anomaly_rows = read_csv(AGGREGATES / "68_monthly_trade_anomaly_signals.csv")
    anomalies = []
    for row in anomaly_rows:
        anomalies.append(
            {
                "ym": int(row["ym"]),
                "year": int(row["year"]),
                "month": int(row["month"]),
                "scorePercentile": float(row["anomaly_percentile"]),
                "isOutlier": row["is_outlier"].lower() == "true",
                "driver": row["driver"],
                "driverValue": float(row["driver_value"]),
                "driverBaseline": float(row["driver_baseline"]),
                "driverRobustZ": float(row["driver_robust_z"]),
                "exportYoY": float(row["export_yoy_pct"]),
                "importYoY": float(row["import_yoy_pct"]),
                "balanceShare": float(row["balance_share_pct"]),
                "balanceShareChange": float(row["balance_share_change_pp"]),
            }
        )
    anomaly_events = sorted(
        (row for row in anomalies if row["isOutlier"]),
        key=lambda row: row["scorePercentile"],
        reverse=True,
    )

    # HS editions change over time. Show a selected-year snapshot with labels
    # from that year's edition; do not imply a single comparable HS6 history.
    hs_editions = [1992, 1996, 2002, 2007, 2012, 2017]
    descriptions = {}
    if not args.without_reference_descriptions:
        descriptions = {
            (int(row["hs_edition"]), row["hs6_code"]): row["description"]
            for row in read_csv(AGGREGATES / "22_hs_classification_codes.csv")
        }
    product_rows: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in read_csv(AGGREGATES / "17_hs6_trade_annual.csv"):
        product_rows[int(row["year"])].append(row)

    product_snapshots = {}
    for year, rows in product_rows.items():
        edition = max((edition for edition in hs_editions if edition <= year), default=None)
        total_exports = sum(float(row["export_value"]) for row in rows)
        total_imports = sum(float(row["import_value"]) for row in rows)

        def top_products(field: str, denominator: float) -> list[dict[str, str | float]]:
            selected = sorted(rows, key=lambda row: float(row[field]), reverse=True)[:8]
            items = []
            for row in selected:
                code = row["hs6_code"]
                description = (
                    descriptions.get((edition, code), "") if edition is not None else ""
                )
                items.append(
                    {
                        "code": code,
                        "description": description,
                        "value": float(row[field]) / SOURCE_TO_TRILLION_YEN,
                        "share": float(row[field]) / denominator * 100 if denominator else 0,
                    }
                )
            return items

        product_snapshots[str(year)] = {
            "edition": f"HS {edition}" if edition is not None else "Pre-1992 code vintage",
            "descriptionsAvailable": edition is not None and not args.without_reference_descriptions,
            "exports": top_products("export_value", total_exports),
            "imports": top_products("import_value", total_imports),
        }

    data = {
        "annual": annual,
        "partners": partner_highlights,
        "partnerAnnual": partner_annual,
        "partnerMovers": partner_movers,
        "mapFeatures": map_features,
        "mapValues": map_values,
        "unmappedPartnerCodeCount": len(country_names) - len(partner_iso),
        "unmappedPartnerCodes": [
            {"code": code, "name": name}
            for code, name in sorted(country_names.items())
            if code not in partner_iso
        ],
        "partnerCodeCount": len(country_names),
        "seasonality": seasonality,
        "concentration": concentration,
        "hhi": hhi,
        "products": product_snapshots,
        "anomalies": anomalies,
        "anomalyEvents": anomaly_events,
        "sourceUnit": "JPY 1,000",
        "latestYear": max(row["year"] for row in annual),
    }

    html = (
        TEMPLATE.read_text(encoding="utf-8")
        .replace(
            "/*__TRADE_OVERVIEW_DATA__*/",
            json.dumps(data, ensure_ascii=False, separators=(",", ":")),
        )
        .replace(
            "/*__D3_ARRAY__*/",
            (ROOT / "scripts" / "vendor" / "d3-array-3.2.4.min.js").read_text(encoding="utf-8"),
        )
        .replace(
            "/*__D3_GEO__*/",
            (ROOT / "scripts" / "vendor" / "d3-geo-3.1.1.min.js").read_text(encoding="utf-8"),
        )
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Created {OUTPUT}")
    print(f"Annual observations: {len(annual)}")
    print(f"Partner snapshots: {len(partner_highlights)} years")


if __name__ == "__main__":
    main()
