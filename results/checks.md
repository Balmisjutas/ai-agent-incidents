# Notes on counting agent incidents with AIM

Event-level pull: 5309 events, 2026-01 to 2026-09. Monthly history: data/monthly.csv. Aggregates only.

## 1. The word form

AIM's keyword search matches the exact word. Number of incidents and
hazards that each search returns, January to September of each year.
The words "agent" and "agents" alone also match human agents, so the
explicit forms are the safer ones.

| Keyword in AIM's search | 2024 | 2025 | 2026 |
|---|---|---|---|
| agent | 5 | 11 | 103 |
| agents | 7 | 23 | 210 |
| AI agent | 1 | 7 | 70 |
| AI agents | 2 | 13 | 174 |
| agentic | 0 | 6 | 33 |
| AI agent, AI agents or agentic (one OR query) | 3 | 20 | 245 |
| All incidents and hazards | 2069 | 3115 | 5324 |
| Share of the OR query | 0.1% | 0.6% | 4.6% |

The count rises from 2025 to 2026 under every word form. The level for one
period changes two to three times with the word form. The 2024 and 2025
counts are small, so no exact growth factor is given.

## 2. Topic tags

AIM also has a search by topic tag ("concept", 11692 tags). A tag catches
all word forms. These are all the tags with "agent" in the name, and two
established topics for comparison.

| Tag | Count in AIM's tag list (`doc_count`) |
|---|---|
| Deepfake | 2661 |
| Chatbot | 2190 |
| Biological agent | 26 |
| Autonomous agent | 10 |
| Agent | 8 |
| Intelligent agent | 7 |
| Multi-agent system | 6 |
| Talent agent | 6 |
| Real estate agent | 4 |
| Sleeper agent | 4 |
| Software agent | 4 |
| Foreign Agents Registration Act | 3 |
| Special agent | 3 |

There is no tag for AI agents or agentic AI, and the nearest tags are almost empty.

## 3. Events and incidents

AIM links some events to an AI Incident Database (AIID) incident. When
several AIM events link to the same AIID incident, they are pieces of one
incident. The AIM methodology page explains why this happens (articles
that arrive more than four days later can become a separate event).

| Measure | Value |
|---|---|
| Events in the pull | 5309 |
| Events linked to an AIID incident | 261 |
| Distinct AIID incidents | 190 |
| Incidents split over more than one event | 47 |
| Distinct events in these split incidents | 135 |
| Independent groups (incidents that share an event are merged) | 35 |
| Largest number of events for one incident | 26 |
| Split incidents whose pieces differ on incident vs hazard | 2 of 47 |
| Split incidents whose pieces do not have the exact same set of harm types | 37 of 47 |
| Split incidents whose pieces differ on autonomy level | 12 of 38 |

Harm types are a set of several labels, so "not the exact same set" is a
strict test. Only events that AIM links to the AIID can be grouped this way.
These are 4.9% of the events and probably the best-known cases, so
the numbers above are counts, not an estimate of the rate for all events.

## 4. Published figures, computed again

Figures from the OECD trends paper (February 2026, data from January 2022
to September 2025), computed again from the public series.

| Figure | In the paper | From the public API today |
|---|---|---|
| Incidents and hazards per month, 2022 | 92 | 92 |
| Share of all AI news, 2022 | 3.2% | 3.2% |
| Share of all AI news, January to September 2025 | around 2.5% | 2.5% |
| Incidents and hazards per month, January to September 2025 | 324 | 346 |

Three figures are the same. The 2025 monthly count is higher today. A
possible reason, not proven: AIM adds events to past months over time.

## Context: incidents and AI news volume

The OECD already reports that incidents rose while their share of all AI
news declined (Trends paper, 2026, Figure 1.1). The same ratio with the
public series, up to the last full month:

| Year | Incidents and hazards | AI news events | Per 100 AI news events |
|---|---|---|---|
| 2020 | 900 | 32549 | 2.77 |
| 2021 | 1396 | 37527 | 3.72 |
| 2022 | 1107 | 34109 | 3.25 |
| 2023 | 2023 | 70875 | 2.85 |
| 2024 | 2710 | 121655 | 2.23 |
| 2025 | 4571 | 176801 | 2.59 |
| 2026 | 5324 | 202104 | 2.63 |
