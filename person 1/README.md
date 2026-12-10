# Monetary policy and information shocks in corporate credit

**Person 1 data package for the five-person final project.** This private class repository
contains the downloaded, classified event data, HYG/IEI return panel, quality checks and
an editable writing handoff. No regression or trading-performance results are claimed.

## Person 2: begin without running code

1. Read [PERSON_2_START_HERE.md](docs/PERSON_2_START_HERE.md) for your scope, the four
   hypotheses, economic channels and falsifiable predictions.
2. Read [DATA_REPORT.md](output/share/DATA_REPORT.md) for **actual** sample dates, event
   counts, timing conventions and missing-data limitations.
3. Use [SOURCES.md](docs/SOURCES.md) for the literature and data citations.
4. Edit [02_economic_framework.md](report/02_economic_framework.md) with GitHub's pencil
   button and commit your changes. You must accept the collaborator invitation first.

The source workbook inspected for this handoff was last updated October 30, 2026.
The requested cutoff is December 9, 2026, but later announcements absent from the source
are not invented. Read the generated report for exact usable counts.

## Included deliverables

| File in `output/share/` | Purpose |
| --- | --- |
| `events.csv` | FOMC dates, UST2Y/SP500 changes, sign classification and source flags |
| `market_data.csv` | Common ETF session prices/returns, daily and lagged FRED controls |
| `event_panel.csv` | Next-session entry, 1–5-session outcomes, pre-event controls, eligibility |
| `shock_summary.csv` | Counts by group, complete-window counts, mean announcement changes |
| `event_counts_by_year.csv` | Year-by-year sample composition |
| `descriptive_statistics.csv` | Counts, means, dispersion and quantiles of observed data |
| `data_dictionary.csv` | Every column in the three main datasets, with units and meaning |
| `quality_checks.csv` | Alignment, arithmetic, uniqueness, missing-data and coverage checks |
| `metadata.json` | Actual coverage, retrieval time, source URLs, packages and raw-file hashes |
| `SHA256SUMS.txt` | Frozen output-file integrity checks |
| `DATA_REPORT.md` | Person 1's draft Data and Event Selection section |

Person 3 can load `event_panel.csv` for analysis. Person 4 uses both the market data and
panel and must supply historical duration assumptions and overlap/cost rules. Person 5
can use the panel, source flags and yearly counts for robustness work.

## Reproduce the data

Run the commands below from the `person 1` folder (`cd "person 1"` from the repository root).

Python 3.10+ with internet access is required. The committed CSV snapshot is ready to
use; rerunning retrieves a new snapshot and can change historical adjusted prices.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_data.py
python -m unittest discover -s tests -v
```

Or open [01_data_preparation.ipynb](01_data_preparation.ipynb). If the automatic workbook
download fails, obtain **Data for USMPD** from the [official SF Fed page](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/),
save it as `USMPD.xlsx`, and run `python prepare_data.py --workbook USMPD.xlsx`.
`--start`, `--end` and `--output` support explicitly agreed changes. Downloads use requests
with a system-curl fallback on networks where the first method times out.
For local reproduction from already downloaded raw files, use `python prepare_data.py --offline`.
Raw files are intentionally not committed; a fresh clone can inspect the frozen shared
outputs immediately or regenerate raw inputs with the normal online command.
`requirements-lock.txt` records the tested environment; `requirements.txt` gives the
portable minimum dependencies. The hashes and metadata identify the committed snapshot.

## Methodology contract

- Baseline: Monetary Events sheet; 2010-01-01 through 2026-12-09 requested. No minutes.
  Unscheduled events retained. Four sign groups are **proxies**, not structural shocks.
  Exact zero or missing input is unclassified, signal 0.
- `yield_change`: UST2Y in **percentage points**; `equity_change`: SP500 in **percent**.
  ETF returns are **decimals**. Workbook README units were verified.
- Entry: next common ETF session's adjusted open. Exit: close of holding session h,
  counting the entry session as 1. No announcement-day move is counted. Missing future
  outcomes remain missing; `eligible_5d` gives a common classified 1–5-session sample.
- FRED VIXCLS, DGS2, DGS5, DGS10 and DFF are backward matched within seven calendar
  days, lagged two common ETF sessions and sampled on the last session before the event.
  Exported observation dates allow auditing. These are conservative timing proxies,
  **not verified vintage data**. Raw daily levels are descriptive, not pre-event predictors.
- UNRATE omitted pending release/vintage alignment. ICE HY_OAS omitted due to history
  and redistribution restrictions; see the [FRED notes](https://fred.stlouisfed.org/series/BAMLH0A0HYM2).
  No historical duration or hedge ratio is fabricated.
- Adjusted ETF prices reflect distributions and splits but do not represent executable
  historical bid/ask fills. The hypothetical credit direction follows the equity sign;
  empirical work should compare it with an equity-sign-only benchmark.

## Collaborating

This repository is private. A link alone does not grant access: accept the GitHub
collaborator invitation using your account. Once accepted, you can edit the report in
the browser or clone the repository and push changes. Coordinate before replacing the
frozen dataset; cite the commit SHA and metadata in the final paper.

Raw vendor downloads stay under ignored `output/raw_local/`; credentials, environment
files and local virtual environments are excluded. Keep the data in the private class
workspace and follow provider terms. Code and cited sources can be shared separately
if wider raw-data redistribution is not permitted.

The original assignment PDF, proposal and professor feedback were not in this folder.
This handoff follows the pasted five-person plan; check the final paper against the
original rubric. Person 2's editable outline is a starting point for their contribution.
