"""Notes on counting agent incidents with AIM data. No labelling, no LLM.

1. Word form: how many events does AIM's keyword search return for each
   form of the word ("AI agent", "AI agents", "agentic")?
2. Topic tags: is there an AIM topic tag for AI agents?
3. Events and incidents: AIM can split one incident into several events.
   How many such cases can we see?
4. Published figures: do the figures of the OECD trends paper come out
   again from the public series?

Reads data/monthly.csv and data/agent_concepts.csv (history.py) and the local
raw pulls in data/raw/ (pull.py). Writes results/checks.md.

Usage: python src/checks.py
"""

import calendar
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results" / "checks.md"

def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


def load_events():
    """One dict per event, labels and links only."""
    events = {}
    for f in sorted(RAW.glob("*.json")):
        for ev in json.loads(f.read_text())["incidents"]:
            if ev["id"] in events:
                continue
            props = ev.get("properties") or {}
            events[ev["id"]] = {
                "month": ev["date"][:7],
                "label": "incident" if "AI incident" in (props.get("harm_levels") or []) else "hazard",
                "harms": frozenset(props.get("harm_types") or []),
                "autonomy": props.get("autonomy_level") or "",
                "aiid": [str(i) for i in (ev.get("aiid_ids") or [])],
            }
    return events


FORMS = [
    ("agent", "aim_search_agent"),
    ("agents", "aim_search_agents"),
    ("AI agent", "aim_search_AI_agent"),
    ("AI agents", "aim_search_AI_agents"),
    ("agentic", "aim_search_agentic"),
    ("AI agent, AI agents or agentic (one OR query)", "aim_search_any_explicit"),
]
# the trends paper covers January 2022 to September 2025
PAPER_2025 = [f"2025-{m:02d}" for m in range(1, 10)]


def total(monthly, months, col):
    return sum(int(monthly[m][col]) for m in months if m in monthly)


def check_wordforms(monthly, last_month, lines):
    # same months in each year, up to the last month of the event-level pull
    years = ["2024", "2025", last_month[:4]]
    periods = {y: [f"{y}-{m:02d}" for m in range(1, int(last_month[5:]) + 1)] for y in years}
    lines += [
        "## 1. The word form",
        "",
        "AIM's keyword search matches the exact word. Number of incidents and",
        f"hazards that each search returns, January to {calendar.month_name[int(last_month[5:])]} of each year.",
        "The words \"agent\" and \"agents\" alone also match human agents, so the",
        "explicit forms are the safer ones.",
        "",
        "| Keyword in AIM's search | " + " | ".join(years) + " |",
        "|---|" + "---|" * len(years),
    ]
    for label, col in FORMS:
        lines.append(f"| {label} | " + " | ".join(str(total(monthly, periods[y], col)) for y in years) + " |")
    alls = {y: total(monthly, periods[y], "incidents_and_hazards") for y in years}
    lines.append("| All incidents and hazards | " + " | ".join(str(alls[y]) for y in years) + " |")
    lines.append(
        "| Share of the OR query | "
        + " | ".join(pct(total(monthly, periods[y], "aim_search_any_explicit"), alls[y]) for y in years)
        + " |"
    )
    lines += [
        "",
        "The count rises from 2025 to 2026 under every word form. The level for one",
        "period changes two to three times with the word form. The 2024 and 2025",
        "counts are small, so no exact growth factor is given.",
        "",
    ]


def check_tags(lines):
    rows = list(csv.DictReader((ROOT / "data" / "agent_concepts.csv").open()))
    lines += [
        "## 2. Topic tags",
        "",
        f"AIM also has a search by topic tag (\"concept\", {rows[0]['all_concepts']} tags). A tag catches",
        "all word forms. These are all the tags with \"agent\" in the name, and two",
        "established topics for comparison.",
        "",
        "| Tag | Count in AIM's tag list (`doc_count`) |",
        "|---|---|",
    ]
    lines += [f"| {r['concept']} | {r['tagged_documents']} |" for r in rows]
    lines += ["", "There is no tag for AI agents or agentic AI, and the nearest tags are almost empty.", ""]


def check_fragments(events, lines):
    by_incident = defaultdict(list)
    for eid, e in events.items():
        for i in e["aiid"]:
            by_incident[i].append(eid)
    linked = {eid for ids in by_incident.values() for eid in ids}
    split = {i: ids for i, ids in by_incident.items() if len(ids) > 1}
    split_events = {eid for ids in split.values() for eid in ids}

    # incidents that share an event belong to one group (round-up articles)
    parent = {i: i for i in split}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for i, ids in split.items():
        for eid in ids:
            if eid in owner:
                parent[find(i)] = find(owner[eid])
            else:
                owner[eid] = i
    groups = len({find(i) for i in split})

    diff_label = sum(len({events[e]["label"] for e in ids}) > 1 for ids in split.values())
    diff_harm = sum(len({events[e]["harms"] for e in ids}) > 1 for ids in split.values())
    with_auto = [[events[e]["autonomy"] for e in ids if events[e]["autonomy"]] for ids in split.values()]
    with_auto = [a for a in with_auto if len(a) > 1]
    diff_auto = sum(len(set(a)) > 1 for a in with_auto)

    lines += [
        "## 3. Events and incidents",
        "",
        "AIM links some events to an AI Incident Database (AIID) incident. When",
        "several AIM events link to the same AIID incident, they are pieces of one",
        "incident. The AIM methodology page explains why this happens (articles",
        "that arrive more than four days later can become a separate event).",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| Events in the pull | {len(events)} |",
        f"| Events linked to an AIID incident | {len(linked)} |",
        f"| Distinct AIID incidents | {len(by_incident)} |",
        f"| Incidents split over more than one event | {len(split)} |",
        f"| Distinct events in these split incidents | {len(split_events)} |",
        f"| Independent groups (incidents that share an event are merged) | {groups} |",
        f"| Largest number of events for one incident | {max(len(v) for v in by_incident.values())} |",
        f"| Split incidents whose pieces differ on incident vs hazard | {diff_label} of {len(split)} |",
        f"| Split incidents whose pieces do not have the exact same set of harm types | {diff_harm} of {len(split)} |",
        f"| Split incidents whose pieces differ on autonomy level | {diff_auto} of {len(with_auto)} |",
        "",
        "Harm types are a set of several labels, so \"not the exact same set\" is a",
        "strict test. Only events that AIM links to the AIID can be grouped this way.",
        f"These are {pct(len(linked), len(events))} of the events and probably the best-known cases, so",
        "the numbers above are counts, not an estimate of the rate for all events.",
        "",
    ]


def check_replication(monthly, lines):
    y22 = [m for m in monthly if m.startswith("2022")]
    rows = [
        ("Incidents and hazards per month, 2022", "92",
         f"{total(monthly, y22, 'incidents_and_hazards') / 12:.0f}"),
        ("Share of all AI news, 2022", "3.2%",
         pct(total(monthly, y22, "incidents_and_hazards"), total(monthly, y22, "ai_news_events"))),
        ("Share of all AI news, January to September 2025", "around 2.5%",
         pct(total(monthly, PAPER_2025, "incidents_and_hazards"), total(monthly, PAPER_2025, "ai_news_events"))),
        ("Incidents and hazards per month, January to September 2025", "324",
         f"{total(monthly, PAPER_2025, 'incidents_and_hazards') / 9:.0f}"),
    ]
    lines += [
        "## 4. Published figures, computed again",
        "",
        "Figures from the OECD trends paper (February 2026, data from January 2022",
        "to September 2025), computed again from the public series.",
        "",
        "| Figure | In the paper | From the public API today |",
        "|---|---|---|",
    ]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    lines += [
        "",
        "Three figures are the same. The 2025 monthly count is higher today. A",
        "possible reason, not proven: AIM adds events to past months over time.",
        "",
    ]


def context(monthly, lines):
    years = defaultdict(lambda: [0, 0])
    for m, row in monthly.items():
        if row["ai_news_events"]:
            years[m[:4]][0] += int(row["incidents_and_hazards"])
            years[m[:4]][1] += int(row["ai_news_events"])
    lines += [
        "## Context: incidents and AI news volume",
        "",
        "The OECD already reports that incidents rose while their share of all AI",
        "news declined (Trends paper, 2026, Figure 1.1). The same ratio with the",
        "public series, up to the last full month:",
        "",
        "| Year | Incidents and hazards | AI news events | Per 100 AI news events |",
        "|---|---|---|---|",
    ]
    for y in sorted(years):
        a, b = years[y]
        lines.append(f"| {y} | {a} | {b} | {100 * a / b:.2f} |")
    lines.append("")


def main() -> None:
    events = load_events()
    monthly = {r["month"]: r for r in csv.DictReader((ROOT / "data" / "monthly.csv").open())}
    months = sorted(e["month"] for e in events.values())
    lines = [
        "# Notes on counting agent incidents with AIM",
        "",
        f"Event-level pull: {len(events)} events, {months[0]} to {months[-1]}. "
        "Monthly history: data/monthly.csv. Aggregates only.",
        "",
    ]
    check_wordforms(monthly, months[-1], lines)
    check_tags(lines)
    check_fragments(events, lines)
    check_replication(monthly, lines)
    context(monthly, lines)
    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
