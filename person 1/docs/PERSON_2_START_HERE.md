# Person 2 — start here

Your role is **economic mechanism, literature review and testable hypotheses**. You can
start writing from this file immediately. You do not need to install Python or wait for
the backtest. Read [the actual data report](../output/share/DATA_REPORT.md) for sample
dates, event counts and limitations; do not copy the requested 2010–2026 range as though
every meeting through December were in the workbook.

## What Person 1 has supplied

- `output/share/events.csv`: dated announcements, UST2Y and SP500 announcement changes,
  four sign labels, proposed direction and original meeting flags.
- `output/share/shock_summary.csv` and `event_counts_by_year.csv`: group counts and
  available sample composition. These are descriptive facts, not investment performance.
- `output/share/DATA_REPORT.md`: a draft Data and Event Selection section generated
  from the actual snapshot, with checks and timing conventions.
- `output/share/data_dictionary.csv`, `metadata.json` and `SHA256SUMS.txt`: definitions,
  source links, versions and reproducibility details.
- `output/share/market_data.csv` and `event_panel.csv`: inputs ready for Persons 3–5.

## Research question and interpretation

**Do falling Treasury yields associated with monetary accommodation predict different
subsequent corporate-credit returns from falling yields associated with negative information?**

A policy announcement can change both the expected interest-rate path and investors'
views of the economic outlook. The same sign of a yield change can therefore arise
through different channels. Jarociński and Karadi (2020) motivate using the joint
announcement-window movement in rates and equities to distinguish these effects.
Their paper estimates a structural model; our sign sorting of a two-year Treasury
change and S&P 500 return is a simpler descriptive proxy. Do not call these labels
identified structural shocks or claim to replicate their estimator.

## Agreed definitions and proposed hypotheses

| Event-window UST2Y | Event-window SP500 | Label in CSV | Proposed credit hypothesis | Proposed position |
| --- | --- | --- | --- | --- |
| Negative | Positive | monetary_accommodation | Lower financing costs may reduce refinancing/default pressure and compress credit spreads | Long HYG, short duration-matched IEI |
| Negative | Negative | negative_information | Weaker growth/cash-flow expectations may raise default compensation and widen spreads | Short HYG, long duration-matched IEI |
| Positive | Positive | positive_information | Stronger growth expectations may support cash flows and reduce default compensation | Long HYG, short duration-matched IEI |
| Positive | Negative | monetary_tightening | Higher financing costs may pressure cash flows and increase required credit compensation | Short HYG, long duration-matched IEI |

Exact zeros and missing inputs are `unclassified`, with signal 0. These hypotheses are
conditional predictions, not statements that the data already confirm. In fact, because
the proposed direction follows the equity sign, the empirical team should compare it
with an equity-sign-only rule and a rate-sign-only rule. The four-way economic story
does not by itself demonstrate incremental predictive power.

## Economic channel to develop in the paper

Use bond valuation as the organizing argument: a corporate bond's value depends on
expected promised payments, expected default/recovery losses, the Treasury discount
curve and compensation for bearing credit and liquidity risks. A fall in Treasury
yields can raise a bond's value through discounting even while deteriorating growth
raises expected default losses and required spreads. Thus an unhedged HYG return can
combine offsetting interest-rate and credit effects.

For accommodation, discuss how lower funding costs and improved refinancing access
could support debt service and reduce near-term default pressure. For negative
information, discuss weaker revenues, lower expected cash flows and reduced recovery
values. Distinguish **expected credit losses** from the **risk premium** investors
demand for uncertainty about those losses. Liquidity, risk appetite and ETF pricing
can also affect HYG; it is not a direct measurement of default probabilities.

Person 4 will seek to isolate credit exposure with
`hedged_return = HYG_return - h * IEI_return`, where
`h = HYG_interest_rate_duration / IEI_interest_rate_duration` per dollar of HYG.
This is approximate first-order protection against parallel Treasury curve shifts.
Residual curve, convexity, optionality, liquidity and hedge-estimation risks remain.
The repo intentionally does not invent historical duration observations.

## Why a delayed response is a hypothesis

The sign label is observed during the announcement window, while the proposed trade
begins at the next common ETF session's open. Most adjustment may have already happened
before entry. Potential explanations for further adjustment include costly interpretation
of mixed central-bank news, constrained balance sheets or delayed portfolio rebalancing;
they need evidence and citations. Do not present them as established features of this sample.

Ask Person 3 to test whether subsequent **duration-hedged** credit returns differ across
groups over one through five sessions, and whether the four-way sorting adds information
beyond rate changes, the equity sign and pre-event controls. The horizon convention is
entry-day close for 1d, fifth session close for 5d, not five full close-to-close returns.
The event-window SP500 change is a classifier, not a pre-event control.

Evidence against the thesis includes negligible after-entry returns, confidence intervals
covering zero, no accommodation-versus-negative-information difference, loss of effects
out of sample, or returns absorbed by costs and residual rate exposure. Unequal group sizes,
small event counts and multiple horizons also limit inference. Positive strategy returns
are not required by the pasted assignment plan.

## What to write and hand back

1. **Motivation and Background**: state the research question, why high-yield corporate
   credit is relevant, and what the rates/equity distinction contributes.
2. **Literature Review**: explain the identification argument in Jarociński–Karadi;
   use Acosta et al. for the event database and combined communication windows.
   Read the papers before expanding claims beyond the source summaries here.
3. **Economic Mechanism and Asset-Pricing Channel**: develop cash-flow, default-loss,
   risk-premium and Treasury-discounting channels with the four conditional hypotheses.
4. **Falsifiable Predictions**: include the delayed-response concern and what would
   reject the investment thesis. Leave performance claims for the empirical team.

Write in [report/02_economic_framework.md](../report/02_economic_framework.md) using the
GitHub pencil button, or copy the outline into the repository’s `person 2` folder for your own contribution.
Commit the edits and send the group the commit link. Aim for the
approximately three report pages allocated in the group plan. Cite the sources listed
in [SOURCES.md](SOURCES.md); the available material did not include the original rubric,
proposal or professor's feedback, so verify those documents with the group.

## Timing and data limitations to preserve

Daily controls use a two-session lag plus pre-event sampling; these are not verified
historical vintages. No UNRATE or HY_OAS baseline series is supplied: the former needs
release-date alignment, and the latter has history and redistribution constraints.
Do not describe either as a regression control already included. No hedge ratio, fitted
regression, significance claim or backtest result has been supplied by Person 1.
