#!/usr/bin/env python3
"""Analyze a local Google Search Console query export without uploading private data.

Accepts GSC 'Queries.csv' with Query, Clicks, Impressions, CTR, Position.
No network access, credentials or customer information required.
"""
import argparse
import csv
from pathlib import Path
import re
import sys

GROUPS = {
    "probate / inherited": ("probate", "inherited", "executor", "estate", "heirs"),
    "seller / listing": ("sell", "seller", "listing agent", "home valuation", "realtor to list"),
    "buyer": ("buy", "buyer", "homes for sale", "purchase"),
    "houston locations": ("houston", "woodlands", "spring tx", "conroe", "katy", "cypress", "sugar land",
                          "tomball", "kingwood", "pearland", "magnolia", "montgomery"),
    "agent recommendations": ("realtor", "real estate agent", "real estate broker", "recommend an agent")
}
BRAND = re.compile(r"\b(david\s+polnick|dave\s+polnick|key\s+change)\b", re.I)

def number(v):
    return float(str(v).replace(",", "").replace("%", "").strip() or "0")

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if not rows.fieldnames:
            raise ValueError("Empty CSV export")
        headers = {h.strip().casefold(): h for h in rows.fieldnames}
        if "query" not in headers and "top queries" in headers:
            headers["query"] = headers["top queries"]
        required = ("query", "clicks", "impressions", "position")
        missing = [k for k in required if k not in headers]
        if missing:
            raise ValueError("Missing GSC columns: " + ", ".join(missing))
        output = []
        for row in rows:
            query = row[headers["query"]].strip()
            if not query:
                continue
            clicks = number(row[headers["clicks"]])
            impressions = number(row[headers["impressions"]])
            position = number(row[headers["position"]])
            output.append({"query": query, "clicks": clicks,
                           "impressions": impressions, "position": position,
                           "brand": bool(BRAND.search(query))})
        return output

def aggregate(rows):
    impressions = sum(x["impressions"] for x in rows)
    clicks = sum(x["clicks"] for x in rows)
    return {"queries": len(rows), "clicks": round(clicks),
            "impressions": round(impressions),
            "ctr": clicks / impressions if impressions else 0,
            "average_position": sum(x["position"] * x["impressions"] for x in rows) / impressions if impressions else 0}

def report_text(rows):
    lines = ["# Houston SEO search-query baseline", "",
             "Source: owner-supplied Google Search Console CSV export. This is Google Search performance, **not AI recommendation share**.", ""]
    overall = aggregate(rows)
    lines += [f'- Queries in export: **{overall["queries"]}**',
              f'- Clicks: **{overall["clicks"]:,}**',
              f'- Impressions: **{overall["impressions"]:,}**',
              f'- CTR: **{overall["ctr"]:.2%}**',
              f'- Impression-weighted average position: **{overall["average_position"]:.1f}**', "",
              "## Brand / non-brand", "",
              "| Segment | Clicks | Impressions | CTR | Avg. position |",
              "|---|---:|---:|---:|---:|"]
    for label, filtered in [("Branded", [x for x in rows if x["brand"]]),
                            ("Non-branded", [x for x in rows if not x["brand"]])]:
        a = aggregate(filtered)
        lines.append(f'| {label} | {a["clicks"]:,} | {a["impressions"]:,} | {a["ctr"]:.2%} | {a["average_position"]:.1f} |')
    lines += ["", "## Query themes", "",
              "Themes overlap; totals must not be added together.", "",
              "| Theme | Queries | Clicks | Impressions |",
              "|---|---:|---:|---:|"]
    for label, keywords in GROUPS.items():
        filtered = [x for x in rows if any(k in x["query"].lower() for k in keywords)]
        a = aggregate(filtered)
        lines.append(f'| {label} | {a["queries"]} | {a["clicks"]:,} | {a["impressions"]:,} |')
    candidates = sorted([x for x in rows if not x["brand"] and x["impressions"] >= 10],
                        key=lambda x: (-x["impressions"], x["position"]))[:25]
    lines += ["", "## Non-branded query opportunities (10+ impressions)", "",
              "| Query | Clicks | Impressions | Avg. position |",
              "|---|---:|---:|---:|"]
    for x in candidates:
        safe = x["query"].replace("|", "/").replace("\n", " ")
        lines.append(f'| {safe} | {x["clicks"]:,.0f} | {x["impressions"]:,.0f} | {x["position"]:.1f} |')
    if not candidates:
        lines.append("| No qualifying queries in supplied export | — | — | — |")
    lines += ["", "## Interpretation", "",
              "- Compare equivalent date ranges and query filters when trending performance.",
              "- Search Console exports may exclude anonymized queries and are not a complete account of searches.",
              "- Google organic impressions and clicks do not measure ChatGPT referrals or how often an assistant recommends an agent.",
              "- Analyze conversions in GA4 or CRM separately; do not treat a click as a lead.", ""]
    return "\n".join(lines)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv_file", type=Path, help="Local Search Console Queries.csv export")
    p.add_argument("--output", type=Path, default=Path("reports/search-console-baseline.md"))
    args = p.parse_args()
    rows = read_rows(args.csv_file)
    if not rows:
        raise ValueError("No queries in CSV")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report_text(rows), encoding="utf-8")
    print(f"Wrote local report: {args.output}. No data uploaded.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
