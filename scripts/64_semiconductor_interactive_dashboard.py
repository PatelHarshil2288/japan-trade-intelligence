import html
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "aggregated"

HEATMAP_FILE = DATA / "63_semiconductor_hs6_heatmap_data.csv"
RANKING_FILE = DATA / "63_semiconductor_country_net_change_ranking.csv"

OUTPUT = ROOT / "reports" / "semiconductor_trade_dashboard_2017_2020.html"

HS6_LABELS = {
    "854231": "854231 - Processors/controllers",
    "854232": "854232 - Memories",
    "854239": "854239 - Other electronic integrated circuits",
}


def compact_country_label(name):
    return name if len(name) <= 14 else f"{name[:13].rstrip()}…"


def load_data():
    heatmap = pd.read_csv(HEATMAP_FILE, dtype={"hs6": str})
    ranking = pd.read_csv(RANKING_FILE)

    required_heatmap = {
        "country_name",
        "trade_direction",
        "hs6",
        "change_trillion_yen",
        "total_change_trillion_yen",
    }

    required_ranking = {
        "country_name",
        "trade_direction",
        "total_change_trillion_yen",
    }

    missing_heatmap = required_heatmap - set(heatmap.columns)
    missing_ranking = required_ranking - set(ranking.columns)

    if missing_heatmap:
        raise ValueError(f"Missing heatmap columns: {sorted(missing_heatmap)}")

    if missing_ranking:
        raise ValueError(f"Missing ranking columns: {sorted(missing_ranking)}")

    return heatmap, ranking

def add_heatmap(fig, heatmap, direction, row, col):
    subset = heatmap[heatmap["trade_direction"] == direction].copy()

    country_totals = (
        subset.groupby("country_name")["total_change_trillion_yen"]
        .first()
    )

    selected_countries = (
        country_totals.abs()
        .sort_values(ascending=False)
        .head(25)
        .index
        .tolist()
    )

    subset = subset[subset["country_name"].isin(selected_countries)]

    pivot = subset.pivot(
        index="country_name",
        columns="hs6",
        values="change_trillion_yen",
    )

    hs6_order = ["854231", "854232", "854239"]
    pivot = pivot.reindex(columns=hs6_order)

    pivot = pivot.loc[
        pivot.abs().max(axis=1).sort_values(ascending=True).index
    ]

    fig.add_trace(
        go.Heatmap(
            z=pivot.values,
            x=[HS6_LABELS[code] for code in pivot.columns],
            y=pivot.index.tolist(),
            colorscale="RdBu",
            zmid=0,
            colorbar=dict(title="Change<br>(trillion yen)"),
            hovertemplate=(
                "Country: %{y}<br>"
                "HS6: %{x}<br>"
                "Change: %{z:.4f} trillion yen"
                "<extra></extra>"
            ),
        ),
        row=row,
        col=col,
    )
    return pivot.index.tolist()

def add_net_change_bars(fig, ranking, direction, row, col):
    subset = ranking[ranking["trade_direction"] == direction].copy()

    positive = subset[subset["total_change_trillion_yen"] > 0].nlargest(
        10, "total_change_trillion_yen"
    )

    negative = subset[subset["total_change_trillion_yen"] < 0].nsmallest(
        10, "total_change_trillion_yen"
    )

    selected = pd.concat([positive, negative], ignore_index=True)
    selected = selected.sort_values("total_change_trillion_yen")

    fig.add_trace(
        go.Bar(
            x=selected["total_change_trillion_yen"],
            y=selected["country_name"],
            orientation="h",
            hovertemplate=(
                "Country: %{y}<br>"
                "Net change: %{x:.4f} trillion yen"
                "<extra></extra>"
            ),
            name=direction,
        ),
        row=row,
        col=col,
    )
    return selected["country_name"].tolist()


def accessible_data_table(frame, caption):
    table = frame.to_html(index=False, border=0, classes="data-table", float_format=lambda value: f"{value:.4f}")
    table = table.replace("<table ", f'<table aria-label="{html.escape(caption, quote=True)}" ', 1)
    table = table.replace("<thead>", f"<caption>{html.escape(caption)}</caption><thead>", 1)
    return table.replace("<th>", '<th scope="col">')


def heatmap_table(heatmap, direction):
    subset = heatmap[heatmap["trade_direction"] == direction].copy()
    country_totals = subset.groupby("country_name")["total_change_trillion_yen"].first()
    selected = country_totals.abs().nlargest(25).index.tolist()
    table = subset[subset["country_name"].isin(selected)][
        ["country_name", "hs6", "change_trillion_yen"]
    ].copy()
    table["hs6"] = table["hs6"].map(HS6_LABELS)
    table = table.sort_values(["country_name", "hs6"])
    return table.rename(
        columns={
            "country_name": "Country",
            "hs6": "HS6 category",
            "change_trillion_yen": "Change (trillion yen)",
        }
    )


def ranking_table(ranking, direction):
    subset = ranking[ranking["trade_direction"] == direction].copy()
    positive = subset[subset["total_change_trillion_yen"] > 0].nlargest(
        10, "total_change_trillion_yen"
    )
    negative = subset[subset["total_change_trillion_yen"] < 0].nsmallest(
        10, "total_change_trillion_yen"
    )
    table = pd.concat([positive, negative], ignore_index=True).sort_values(
        "total_change_trillion_yen"
    )
    table = table[["country_name", "total_change_trillion_yen"]].rename(
        columns={
            "country_name": "Country",
            "total_change_trillion_yen": "Net change (trillion yen)",
        }
    )
    return table


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    heatmap, ranking = load_data()

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[
            "Exports - HS6 change by country",
            "Imports - HS6 change by country",
            "Exports - largest country net changes",
            "Imports - largest country net changes",
        ],
        specs=[
            [{"type": "heatmap"}, {"type": "heatmap"}],
            [{"type": "bar"}, {"type": "bar"}],
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.12,
    )

    export_heatmap_countries = add_heatmap(fig, heatmap, "Export", 1, 1)
    import_heatmap_countries = add_heatmap(fig, heatmap, "Import", 1, 2)

    export_ranking_countries = add_net_change_bars(fig, ranking, "Export", 2, 1)
    import_ranking_countries = add_net_change_bars(fig, ranking, "Import", 2, 2)

    fig.update_layout(
        title={
            "text": (
                "Japan Semiconductor Trade Intelligence"
                "<br><sup>2017 to 2020 | HS6 854231, 854232, 854239"
                " | Value changes in trillion yen</sup>"
            ),
            "x": 0.5,
        },
        height=1500,
        autosize=True,
        template="plotly_white",
        showlegend=False,
        margin=dict(l=140, r=80, t=120, b=80),
    )

    fig.update_xaxes(title_text="HS6 category", row=1, col=1)
    fig.update_xaxes(title_text="HS6 category", row=1, col=2)
    fig.update_xaxes(title_text="Net change (trillion yen)", row=2, col=1)
    fig.update_xaxes(title_text="Net change (trillion yen)", row=2, col=2)

    for row, col, names in (
        (1, 1, export_heatmap_countries),
        (1, 2, import_heatmap_countries),
        (2, 1, export_ranking_countries),
        (2, 2, import_ranking_countries),
    ):
        fig.update_yaxes(
            title_text="Country",
            tickmode="array",
            tickvals=names,
            ticktext=[compact_country_label(name) for name in names],
            tickfont={"size": 9},
            row=row,
            col=col,
        )

    graph_html = fig.to_html(
        include_plotlyjs=True,
        full_html=False,
        config={"responsive": True, "displaylogo": False},
        div_id="semiconductor-charts",
        post_script=(
            "const graph = document.getElementById('{plot_id}');"
            "const labelChart = () => {"
            "const svg = graph.querySelector('svg.main-svg');"
            "if (svg) {"
            "svg.setAttribute('role', 'img');"
            "svg.setAttribute('aria-label', 'Four charts compare export and import changes by country and HS6 category and show the largest country net changes.');"
            "svg.setAttribute('aria-describedby', 'visualization-description');"
            "}"
            "};"
            "graph.on('plotly_afterplot', labelChart);"
            "labelChart();"
        ),
    )
    graph_html = graph_html.replace(
        'class="plotly-graph-div"',
        'class="plotly-graph-div" role="group" aria-labelledby="visualization-heading" aria-describedby="visualization-description"',
        1,
    )

    export_change = heatmap.loc[
        heatmap["trade_direction"] == "Export", "change_trillion_yen"
    ].sum()
    import_change = heatmap.loc[
        heatmap["trade_direction"] == "Import", "change_trillion_yen"
    ].sum()
    balance_change = export_change - import_change
    html_document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="A descriptive comparison of Japan's trade in three selected semiconductor HS6 categories between 2017 and 2020.">
  <title>Japan Semiconductor Trade Intelligence · 2017–2020</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; color: #17242d; background: #f2efe8; }}
    * {{ box-sizing: border-box; }}
    body {{ max-width: 1440px; margin: 0 auto; padding: 24px clamp(16px, 4vw, 56px); line-height: 1.55; }}
    .skip-link {{ position: absolute; top: 8px; left: 8px; transform: translateY(-160%); padding: 9px 12px; background: #101d2a; color: #fff; }}
    .skip-link:focus {{ transform: translateY(0); }}
    :focus-visible {{ outline: 3px solid #315f79; outline-offset: 3px; }}
    a {{ color: #315f79; }}
    main {{ background: #fbfaf6; padding: clamp(18px, 3vw, 36px); }}
    h1, h2, h3 {{ line-height: 1.2; }}
    .lede, .note {{ color: #4f5c64; }}
    .summary {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 22px 0; }}
    .summary article {{ padding: 16px; border: 1px solid #c9c6be; }}
    .summary strong {{ display: block; font-size: 1.3rem; }}
    figure {{ margin: 24px 0; }}
    #semiconductor-charts {{ width: 100%; min-width: 0; }}
    .table-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }}
    .table-wrap {{ max-width: 100%; overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: .9rem; }}
    caption {{ padding: 8px; text-align: left; font-weight: 700; }}
    th, td {{ padding: 7px 9px; border-bottom: 1px solid #c9c6be; text-align: left; }}
    th {{ background: #e8e5de; }}
    details {{ margin: 12px 0; }}
    summary {{ width: fit-content; cursor: pointer; font-weight: 650; }}
    footer {{ margin-top: 24px; padding-top: 14px; border-top: 1px solid #c9c6be; }}
    @media (max-width: 760px) {{ .summary, .table-grid {{ grid-template-columns: 1fr; }} }}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{
        scroll-behavior: auto !important;
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
      }}
    }}
  </style>
</head>
<body>
  <a class="skip-link" href="#project-main">Skip to semiconductor analysis</a>
  <main id="project-main" tabindex="-1">
    <header>
      <p><a href="./index.html">Japan Trade Intelligence home</a> · <a href="./japan_trade_overview_1988_2020.html">Historical overview</a></p>
      <h1>Japan semiconductor trade · 2017 to 2020</h1>
      <p class="lede">A descriptive comparison of HS6 854231 (processors/controllers), 854232 (memories), and 854239 (other integrated circuits). It is a selected-category case study, not a complete account of semiconductor trade or a continuous trend.</p>
      <p class="note">Values are nominal yen. Country and product changes are arithmetic comparisons; they do not establish causes or forecasts. HS6 classification and scope are limited to the three listed codes.</p>
    </header>
    <section aria-labelledby="summary-heading">
      <h2 id="summary-heading">Selected-category change</h2>
      <div class="summary">
        <article><span>Exports · 2017 to 2020</span><strong>{export_change:+.6f} trillion yen</strong></article>
        <article><span>Imports · 2017 to 2020</span><strong>{import_change:+.6f} trillion yen</strong></article>
        <article><span>Trade balance change</span><strong>{balance_change:+.6f} trillion yen</strong></article>
      </div>
    </section>
    <figure aria-labelledby="visualization-heading">
      <h2 id="visualization-heading">Country and HS6 contributions</h2>
      <p id="visualization-description">Four interactive charts show country-by-HS6 changes for exports and imports and the largest country net changes by direction. Hover or focus chart marks for exact values; equivalent ranked data are available in the expandable tables below.</p>
      {graph_html}
      <figcaption class="note">Positive values indicate increases between 2017 and 2020; negative values indicate decreases. Each chart is limited to the selected HS6 categories.</figcaption>
    </figure>
    <section aria-labelledby="data-heading">
      <h2 id="data-heading">Accessible chart data</h2>
      <p>These tables provide text and tabular alternatives to the visual rankings. Heatmap tables list the 25 countries with the largest absolute net changes for each direction; bar tables list the 10 largest increases and decreases.</p>
      <div class="table-grid">
        <section aria-labelledby="export-table-heading">
          <h3 id="export-table-heading">Export HS6 changes</h3>
          <details><summary>Open export country and HS6 values</summary><div class="table-wrap">{accessible_data_table(heatmap_table(heatmap, "Export"), "Export changes by country and HS6 category")}</div></details>
          <details><summary>Open export country net changes</summary><div class="table-wrap">{accessible_data_table(ranking_table(ranking, "Export"), "Largest export country net changes")}</div></details>
        </section>
        <section aria-labelledby="import-table-heading">
          <h3 id="import-table-heading">Import HS6 changes</h3>
          <details><summary>Open import country and HS6 values</summary><div class="table-wrap">{accessible_data_table(heatmap_table(heatmap, "Import"), "Import changes by country and HS6 category")}</div></details>
          <details><summary>Open import country net changes</summary><div class="table-wrap">{accessible_data_table(ranking_table(ranking, "Import"), "Largest import country net changes")}</div></details>
        </section>
      </div>
    </section>
    <footer>
      <p>Source: Japan Customs trade statistics. See the <a href="https://www.customs.go.jp/toukei/sankou/howto/gaiyou_e.htm">official methodology</a> and <a href="https://www.customs.go.jp/copyright_e.htm">content-use notice</a>. Japan Customs applies Public Data License 1.0 unless a different right is indicated. The project data contract records the archive provenance gaps and interpretation rules.</p>
      <p><a href="./69_trade_overview_data_contract_draft.md">Data contract and source notes</a> · <a href="./66_semiconductor_findings_report.md">Semiconductor findings and QA</a> · <a href="./70_trade_anomaly_model_card.md">Anomaly model card</a></p>
    </footer>
  </main>
</body>
</html>
"""
    OUTPUT.write_text(html_document, encoding="utf-8")

    print("PHASE 64 COMPLETE")
    print(f"Dashboard: {OUTPUT}")
    print(f"Heatmap input rows: {len(heatmap):,}")
    print(f"Ranking input rows: {len(ranking):,}")
    print(f"Dashboard size: {OUTPUT.stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
