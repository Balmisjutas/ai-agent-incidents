"""Pull monthly series for the whole AIM history, in a few calls.

The same public endpoint that the AIM website uses returns, for any query,
monthly counts of matching events since 2020, and the count of all AI news
events per month since 2014 (`ai_event_counts`). We ask it for:
- all incidents and hazards,
- the events that match a keyword in AIM's own search, for several word forms
  ("agent", "agents", "AI agent", "AI agents", "agentic"),
- the events that match any of the three explicit forms (one OR query).

It also saves the AIM topic tags ("concepts") whose name contains "agent",
with two established topics for comparison (data/agent_concepts.csv).

Only monthly totals and tag counts are saved. No titles or text.

Usage: python src/history.py
"""

import csv
import datetime as dt
import json
import time
import urllib.request
from pathlib import Path

API = "https://incidents-server.oecdai.org/api/v1/incidents/fetch-incidents"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "monthly.csv"
OUT_CONCEPTS = ROOT / "data" / "agent_concepts.csv"
CONCEPTS_API = "https://incidents-server.oecdai.org/api/v1/incidents/get-concepts"

KEYWORDS = ["agent", "agents", "AI agent", "AI agents", "agentic"]
# the forms that can only mean AI agents ("agent" alone also catches human agents)
EXPLICIT = ["AI agent", "AI agents", "agentic"]
COMPARE = ["Chatbot", "Deepfake"]


def fetch(search_terms: list) -> dict:
    body = {
        "search_terms": search_terms,
        "and_condition": False,
        "from_date": "1900-01-01",
        "to_date": dt.date.today().isoformat(),
        "properties_config": {
            "principles": [], "industries": [], "harm_types": [],
            "harm_levels": [], "harmed_entities": [], "business_functions": [],
            "ai_tasks": [], "autonomy_levels": [], "languages": [],
        },
        "order_by": "date",
        "num_results": 1,  # we only want the monthly series, not the events
        "countries": [],
        "format": "JSON",
    }
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Origin": "https://oecd.ai"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


def monthly(data: dict) -> dict:
    # first series is the raw monthly count, the second is a moving average
    return {p["name"]: int(p["value"]) for p in data["incidents_time_series"][0]["series"]}


def save_concepts() -> None:
    req = urllib.request.Request(CONCEPTS_API, headers={"Origin": "https://oecd.ai"})
    with urllib.request.urlopen(req, timeout=90) as r:
        concepts = json.load(r)
    keep = [c for c in concepts if "agent" in c["key"].lower() or c["key"] in COMPARE]
    with OUT_CONCEPTS.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["concept", "tagged_documents", "all_concepts"])
        for c in sorted(keep, key=lambda c: -c["doc_count"]):
            w.writerow([c["key"], c["doc_count"], len(concepts)])
    print(f"{len(keep)} of {len(concepts)} concepts written to {OUT_CONCEPTS}")


def main() -> None:
    everything = fetch([])
    total = monthly(everything)
    news = {m: v["event_count"] for m, v in everything["ai_event_counts"].items()}
    by_kw = {}
    for kw in KEYWORDS:
        time.sleep(1)  # be gentle with a public server
        by_kw[kw] = monthly(fetch([{"type": "KEYWORD", "value": kw}]))
    time.sleep(1)
    any_explicit = monthly(fetch([{"type": "KEYWORD", "value": kw} for kw in EXPLICIT]))

    this_month = dt.date.today().strftime("%Y-%m")  # the current month is not complete
    months = sorted(m for m in total if m < this_month)
    with OUT.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "incidents_and_hazards", "ai_news_events"]
                   + [f"aim_search_{kw.replace(' ', '_')}" for kw in KEYWORDS]
                   + ["aim_search_any_explicit"])
        for m in months:
            w.writerow([m, total[m], news.get(m, "")] + [by_kw[kw].get(m, 0) for kw in KEYWORDS]
                       + [any_explicit.get(m, 0)])
    print(f"{len(months)} months written to {OUT} (pulled {dt.date.today().isoformat()})")
    time.sleep(1)
    save_concepts()


if __name__ == "__main__":
    main()
