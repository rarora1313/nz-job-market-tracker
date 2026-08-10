"""Prepare MBIE Jobs Online data for the dashboard.

Inputs (data/raw/):
  - jol-monthly-unadjusted.csv     : job-ad indexes (May 2007 = 100), monthly, by
    region, industry, occupation group and skill level
  - jol-detailed-occupational.csv  : annual % change in ads for ~350 detailed
    ANZSCO occupations, quarterly

Outputs:
  - data/processed/*.csv  : tidy series
  - docs/data.js          : dataset consumed by the GitHub Pages dashboard
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DOCS = ROOT / "docs"

REGIONS = ["Auckland", "Wellington", "Canterbury",
           "North Island Other", "South Island Other"]
INDUSTRIES = ["Business services", "Construction", "Education", "Health care",
              "Hospitality", "IT", "Manufacturing", "Primary", "Sales", "Other"]
OCC_GROUPS = ["Managers", "Professionals", "Technicians and Trades Workers",
              "Community and Personal Service Workers",
              "Clerical and Administrative Workers", "Sales Workers",
              "Machinery Operators and Drivers", "Labourers"]


def load_monthly() -> pd.DataFrame:
    df = pd.read_csv(RAW / "jol-monthly-unadjusted.csv")
    df = df.dropna(subset=["ACTUAL_DATE"])
    df["month"] = pd.to_datetime(df["ACTUAL_DATE"], format="%d/%m/%Y")
    return df.sort_values("month").reset_index(drop=True)


def series_block(df: pd.DataFrame, cols: list[str]) -> dict:
    return {
        "months": df["month"].dt.strftime("%Y-%m").tolist(),
        "series": {c: [round(v, 1) for v in df[c]] for c in cols},
    }


def yoy(df: pd.DataFrame, col: str) -> float:
    """% change of the latest month vs the same month a year earlier."""
    return round((df[col].iloc[-1] / df[col].iloc[-13] - 1) * 100, 1)


def occupations_latest() -> tuple[str, list[dict]]:
    occ = pd.read_csv(RAW / "jol-detailed-occupational.csv")
    occ["date"] = pd.to_datetime(occ["ACTUAL_DATE"], format="%d/%m/%Y")
    latest = occ["date"].max()
    cur = occ[occ["date"] == latest].dropna(subset=["ANNUAL_PERCENTAGE_CHANGE"])
    cur = cur.sort_values("ANNUAL_PERCENTAGE_CHANGE", ascending=False)
    top = pd.concat([cur.head(10), cur.tail(10)])
    records = [{"occupation": r["ANZSCO_TITLE"],
                "change": round(r["ANNUAL_PERCENTAGE_CHANGE"], 1)}
               for _, r in top.iterrows()]
    return latest.strftime("%B %Y"), records


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(exist_ok=True)

    df = load_monthly()
    tidy_cols = ["month", "TOTALS"] + REGIONS + INDUSTRIES + OCC_GROUPS
    df[tidy_cols].to_csv(PROCESSED / "jobs_online_monthly_tidy.csv", index=False)

    latest_month = df["month"].iloc[-1]
    total_now = df["TOTALS"].iloc[-1]

    # IT boom-and-bust framed against the post-2019 hiring boom, not the 2008 peak
    recent = df[df["month"] >= "2019-01-01"]
    it_peak_idx = recent["IT"].idxmax()
    it_peak_month = df.loc[it_peak_idx, "month"]
    it_from_peak = round(
        (df["IT"].iloc[-1] / recent["IT"].max() - 1) * 100, 1)

    region_yoy = {r: yoy(df, r) for r in REGIONS}
    best_region = max(region_yoy, key=region_yoy.get)
    occ_month, occ_records = occupations_latest()

    kpis = {
        "latest_month": latest_month.strftime("%B %Y"),
        "total_index": round(total_now, 1),
        "total_yoy_pct": yoy(df, "TOTALS"),
        "it_index": round(df["IT"].iloc[-1], 1),
        "it_yoy_pct": yoy(df, "IT"),
        "it_from_peak_pct": it_from_peak,
        "it_peak_month": it_peak_month.strftime("%b %Y"),
        "best_region": best_region,
        "best_region_yoy_pct": region_yoy[best_region],
        "professionals_yoy_pct": yoy(df, "Professionals"),
        "occ_quarter": occ_month,
    }

    data = {
        "generated": pd.Timestamp.now().strftime("%Y-%m-%d"),
        "kpis": kpis,
        "regions": series_block(df, ["TOTALS"] + REGIONS),
        "industries": series_block(df, ["TOTALS"] + INDUSTRIES),
        "occ_groups": series_block(df, OCC_GROUPS),
        "occupations": occ_records,
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (DOCS / "data.js").write_text(f"const DATA = {payload};", encoding="utf-8")

    print(f"docs/data.js written ({len(payload) / 1024:.0f} KB)")
    print(json.dumps(kpis, indent=2))
    print("\nTop 5 growing occupations:", [r["occupation"] for r in occ_records[:5]])
    print("Top 5 shrinking occupations:", [r["occupation"] for r in occ_records[-5:]])


if __name__ == "__main__":
    main()
