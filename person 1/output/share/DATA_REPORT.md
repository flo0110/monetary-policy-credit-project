# Person 1 — Data and event selection

Generated from downloaded observations; see metadata.json for retrieval time and hashes.

## Actual sample

The requested sample is 2010-01-01 through 2026-12-09.
The available event sample contains **142 FOMC communication dates** from
2010-01-27 through 2026-10-28. ETF data cover
2010-01-04 through 2026-12-09 (4260 common sessions).
**132 classified events** have complete outcomes at all five horizons.
Requested dates do not establish source completeness. Later meetings absent from the workbook are not silently added.

## Sources and selection

Use the SF Fed USMPD **Monetary Events** sheet, combining statement and press conference
when held; otherwise the statement window applies. The workbook README defines that combined
window as 10 minutes before the statement to 60 minutes after the press conference begins.
Minutes are excluded. Unscheduled events are retained and identified by source_unscheduled.
USMPD UST2Y changes are in **percentage points** and SP500 returns in **percent**.
The source workbook README was inspected during preparation. Historical prices come from
Yahoo Finance via yfinance with distribution and split adjustments enabled.

## Shock counts (descriptive, not strategy results)

| shock_type | events | eligible_5d | mean_yield_change | mean_equity_change |
| --- | --- | --- | --- | --- |
| monetary_accommodation | 52 | 52 | -0.0468779 | 0.583142 |
| monetary_tightening | 31 | 31 | 0.0588468 | -0.633056 |
| negative_information | 25 | 25 | -0.040054 | -0.695049 |
| positive_information | 24 | 24 | 0.0200021 | 0.300323 |
| unclassified | 10 | 0 | -0.00121 | 0.0693912 |

These labels use only the signs of the two event-window inputs. Exact zero or missing
input gives unclassified and signal 0. They are proxies inspired by the rates/equities
identification argument, not a replication of Jarociński and Karadi's structural decomposition.
No positive credit return or delayed market reaction is established by these counts.

## Timing and returns

Each event is aligned to the next common HYG/IEI session's adjusted open. Holding horizon h
ends at the close of session h, with the entry session counted as 1. This avoids using an
announcement-window move as a tradable forward return. Outcomes unavailable by the data cutoff
remain missing. Use eligible_5d for a fixed classified sample across horizons. Adjusted prices
provide a distribution-adjusted return proxy; they do not measure bid/ask fills, financing or
transaction costs. Overlapping event positions require a portfolio rule in Person 4's backtest.

## Controls and scope

FRED VIXCLS, DGS2, DGS5, DGS10 and DFF are backward matched within seven calendar days,
lagged two common ETF sessions, then sampled on the last session before the event. Observation
dates are exported for auditing. This is a conservative release-timing proxy using currently
available historical data; it is not verified real-time vintage data.
UNRATE requires monthly release/vintage alignment and is omitted. ICE HY_OAS is omitted
because FRED's series has restricted redistribution and only three years of history from April 2026.
These omissions are explicit deviations from the proposed optional control list. Historical
HYG/IEI interest-rate durations remain Person 4's task; no present-day duration is backfilled.

## Quality checks

| check | status | detail |
| --- | --- | --- |
| Unique event dates | PASS | 142 events |
| Unique sorted market dates | PASS | 4260 common sessions |
| Positive complete ETF prices | PASS | Both ETFs required on each retained session |
| Entry follows announcement | PASS | No announcement-day returns included |
| Controls precede announcement | PASS | Two-session lag applied before pre-event sampling |
| 1-session exit dates | PASS | 142 observed windows |
| HYG 1-session return arithmetic | PASS | Recomputed from exported source prices |
| IEI 1-session return arithmetic | PASS | Recomputed from exported source prices |
| 2-session exit dates | PASS | 142 observed windows |
| HYG 2-session return arithmetic | PASS | Recomputed from exported source prices |
| IEI 2-session return arithmetic | PASS | Recomputed from exported source prices |
| 3-session exit dates | PASS | 142 observed windows |
| HYG 3-session return arithmetic | PASS | Recomputed from exported source prices |
| IEI 3-session return arithmetic | PASS | Recomputed from exported source prices |
| 4-session exit dates | PASS | 142 observed windows |
| HYG 4-session return arithmetic | PASS | Recomputed from exported source prices |
| IEI 4-session return arithmetic | PASS | Recomputed from exported source prices |
| 5-session exit dates | PASS | 142 observed windows |
| HYG 5-session return arithmetic | PASS | Recomputed from exported source prices |
| IEI 5-session return arithmetic | PASS | Recomputed from exported source prices |
| Pre-event controls complete | PASS | {"VIX_lag2": 0, "DGS2_lag2": 0, "DGS5_lag2": 0, "DGS10_lag2": 0, "DFF_lag2": 0} |
| Requested event cutoff covered | WARN | Source ends 2026-10-28; requested cutoff 2026-12-09. No events invented after source coverage. |
| All events classified | WARN | 10 unclassified; excluded only from common classified analysis sample |
| All five-session windows complete | PASS | 142 observed five-session windows; 132 also classified |

## Reproducibility and handoff

The accompanying CSV files, data dictionary, metadata and SHA256SUMS.txt define this snapshot.
See docs/PERSON_2_START_HERE.md for the economic framework, hypotheses and writing checklist;
docs/SOURCES.md contains source links. Persons 3–5 can use event_panel.csv directly.
The actual professor rubric/proposal PDF was not present: this handoff follows the pasted
group plan and should be checked against the original assignment before submission.
