# Counting AI agent incidents with AIM: notes for people who read the numbers

Result so far: events that mention AI agents (one OR query over "AI agent", "AI agents", "agentic") went from 0.6% to 4.6% of all AIM incidents and hazards, January to September 2025 vs. 2026; 3 of 4 figures from an OECD paper come out again from the public API.

**Status: work in progress (started October 2026).**

This project uses public data from the OECD AI Incidents and Hazards Monitor
(AIM). It asks a practical question: if I want to count incidents that involve
AI agents with AIM today, what do I need to know to read the number well?

**This project is not affiliated with, or endorsed by, the OECD.** It is not a
critique of AIM. These are short notes from a user of the public data. Each
note can be checked in about one minute, and I try to say what I do not know.

## Why this question

- An OECD.AI blog post of 25 September 2026 notes that AIM "shows increasing
  rates of incidents involving agentic AI".
- I wanted to see this rise in the public data, and to understand how such a
  count is built. I do not know how the OECD builds its own agent series, so
  nothing here is a statement about OECD publications.

No labelling and no language model is used: only AIM's own search, labels and
links.

## Four notes

Full tables are in `results/checks.md`. Event-level data: January to September
2026 (5,309 events). Monthly history: January 2020 to September 2026.

### 1. The rise is there under every word form, but the level is not the same
AIM's keyword search matches the exact word, so "AI agent" and "AI agents" are
two different searches.

| Keyword in AIM's search, January to September | 2025 | 2026 |
|---|---|---|
| AI agent | 7 | 70 |
| AI agents | 13 | 174 |
| agentic | 6 | 33 |
| Any of the three (one OR query) | 20 | 245 |
| Share of all incidents and hazards (OR query) | 0.6% | 4.6% |

So the rise that the blog notes is clear with every word form. The level for
2026 goes from 70 to 245 depending on what is typed. The 2025 counts are
small, so I do not give an exact growth factor. The words "agent" and "agents"
alone also match human agents (immigration agents, talent agents), so I do not
use them.

A simple habit that follows: search all the word forms in one OR query.

### 2. There is no topic tag for AI agents yet
AIM also has a search by topic tag ("concept"). A tag catches all word forms.
Established topics have one (Chatbot, Deepfake). For AI agents the nearest
tags are almost empty (Autonomous agent 10, Intelligent agent 7, Software
agent 4), and there is no "AI agent" or "Agentic AI" tag. This is why agent
incidents can only be counted by keyword for now. A tag for agentic AI would
remove the word-form problem.

### 3. Events are not incidents
AIM links some events to an AI Incident Database incident. 47 of these
incidents appear as 135 AIM events (35 independent groups; one incident alone
has 26 events). This is a known property: the AIM methodology page says that
articles arriving more than four days after an event "are likely to be
misclassified as a separate event", and Mengesha et al. (2026) describe it.
The numbers here are a first count on 2026 data. Only 4.9% of events have such
a link, and they are probably the best-known cases, so this is a count, not an
estimate of the rate for all events.

### 4. The published figures come out again from the public data
The AIM code is not public, as far as I could find, so the public API is the
way to check a number. Figures from the OECD paper *Trends in AI incidents and
hazards reported by the media* (February 2026, data to September 2025):

| Figure | In the paper | From the public API on 2 October 2026 |
|---|---|---|
| Incidents and hazards per month, 2022 | 92 | 92 |
| Share of all AI news, 2022 | 3.2% | 3.2% |
| Share of all AI news, January to September 2025 | around 2.5% | 2.5% |
| Incidents and hazards per month, January to September 2025 | 324 | 346 |

Three of the four figures are the same. The last one is 7% higher today. A
possible reason, not proven: AIM adds events to past months over time
(September 2026 went from 679 to 694 events in one day). For the same reason
the latest month should be read as not complete.

## Limits

- These notes show how a count moves. They do not say which events are really
  about AI agents. That needs a checked sample, which I have not done.
- I do not know how the OECD builds its own agent series. It may not use the
  keyword search at all.
- The topic tags may come from the news data provider and not from AIM itself.
- AIM gives the volume of all AI news, but not of news about AI agents. So I
  cannot say if agent incidents grow faster than agent news.
- Titles and summaries in AIM are in English, also for events reported in
  other languages. The keyword searches are English only.
- The API is public but not documented, and AIM is updated over time. Numbers
  are from pulls on 1 and 2 October 2026.

## Related work

- Mengesha et al. (2026, arXiv:2604.21412) compare the AI Incident Database and
  AIM, and state that AIM's four-day window fragments single incidents across
  entries. Note 3 is a first count of this on 2026 data.
- Pustozerova et al. (2026, arXiv:2609.24515) plot a series of agentic
  incidents from AIM.
- Kumar et al. (2026, arXiv:2609.11030), the Agent Incident Registry, hand-code
  487 agent incidents.
- Perez (2026, arXiv:2609.22882) codes AI Incident Database records with two
  language models and reports their agreement.

## Done so far

- [x] `src/pull.py`: event-level pull, day by day, cached locally.
- [x] `src/history.py`: monthly history, AIM keyword search for each word form, topic tags.
- [x] `src/build_table.py`: derived fields only, in `data/events.csv`.
- [x] `src/checks.py`: the four notes, in `results/checks.md`.
- [x] `src/descriptives.py`: general numbers, in `results/descriptives.md`.
- [ ] Charts for notes 1 and 3.
- [ ] Extend the event-level pull to 2025.
- [ ] Severity is a separate, later project: https://github.com/Balmisjutas/ai-incident-severity.

## Reproduce

Python 3.10 or newer, no extra packages.

```
python src/pull.py 2026-01-01 2026-09-30
python src/history.py
python src/build_table.py
python src/checks.py
python src/descriptives.py
```

## Data and licence

- Raw pulls stay local (`data/raw/` is not in git) because they contain AIM
  titles and summaries. This repository publishes only event IDs, dates,
  derived fields and totals. To see an event, open it on the AIM website.
- Data source: OECD AI Incidents and Hazards Monitor, https://oecd.ai/en/incidents,
  used under the OECD terms and conditions. OECD papers quoted here are CC BY 4.0.
- Code: MIT licence.

## Author

Felipe Alvarez, M2 student in AI (CNAM Paris).
