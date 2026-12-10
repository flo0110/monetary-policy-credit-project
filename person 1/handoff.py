"""Build readable, auditable Person 1 deliverables from actual observations."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


def table(frame):
    def fmt(value):
        if pd.isna(value):
            return 'NA'
        if isinstance(value, (float, np.floating)):
            return f'{value:.6g}'
        return str(value)
    rows = ['| ' + ' | '.join(map(str, frame.columns)) + ' |',
            '| ' + ' | '.join(['---'] * len(frame.columns)) + ' |']
    rows += ['| ' + ' | '.join(fmt(v) for v in row) + ' |'
             for row in frame.itertuples(index=False, name=None)]
    return '\n'.join(rows)


def definition(column):
    exact = {
        'event_date': ('date', 'FOMC communication calendar date in Eastern Time.'),
        'date': ('date', 'Common HYG/IEI trading-session date.'),
        'yield_change': ('percentage points', 'USMPD UST2Y change over the Monetary Events window. Multiply by 100 for basis points.'),
        'equity_change': ('percent', 'USMPD SP500 return over the same event window. Divide by 100 for decimal.'),
        'shock_type': ('category', 'Sign-based proxy; see PERSON_2_START_HERE.md. Zero/missing input is unclassified.'),
        'signal': ('integer', '+1 proposed long credit, -1 proposed short credit, 0 unclassified. Hypothesis, not an estimated result.'),
        'entry_date': ('date', 'First common ETF trading session strictly after event_date.'),
        'control_asof_date': ('date', 'Last common ETF trading session strictly before event_date; controls sampled here after lagging.'),
        'eligible_5d': ('boolean', 'Classified event with observed HYG and IEI five-session outcomes.'),
        'VIX': ('index points', 'FRED VIXCLS daily level, backward matched within seven calendar days.'),
        'DGS2': ('percent per annum', 'FRED two-year constant-maturity Treasury yield.'),
        'DGS5': ('percent per annum', 'FRED five-year constant-maturity Treasury yield.'),
        'DGS10': ('percent per annum', 'FRED ten-year constant-maturity Treasury yield.'),
        'DFF': ('percent per annum', 'FRED effective federal funds rate.'),
        'source_datetime': ('Eastern Time timestamp', 'Original USMPD event timestamp; not an execution price timestamp.'),
        'source_sep': ('0/1', 'USMPD Summary of Economic Projections indicator.'),
        'source_unscheduled': ('0/1', 'USMPD unscheduled meeting/conference-call indicator.'),
        'source_pc': ('0/1', 'USMPD Chair press-conference indicator.'),
    }
    if column in exact:
        return exact[column]
    if '_observation_date_lag2' in column:
        return ('date', 'Underlying FRED observation date for the lagged value; not a verified release timestamp.')
    if column.endswith('_lag2'):
        return ('same as ' + column[:-5], 'Daily control lagged two common ETF sessions; conservative timing proxy, not vintage data.')
    if column.startswith('exit_date_'):
        return ('date', 'Close of holding session h, counting entry session as session 1.')
    if '_fwd_' in column:
        return ('decimal', 'Adjusted close at exit / adjusted entry open - 1; not a close-to-close event return.')
    if column.endswith('_entry_open'):
        return ('adjusted USD/share', 'Distribution/split-adjusted open on entry_date; synthetic adjusted price, not a historical order fill.')
    if column.endswith('_open') or column.endswith('_price'):
        return ('adjusted USD/share', 'Yahoo auto_adjust=True open or close; distributions and splits reflected in adjustment factors.')
    if column.endswith('_return'):
        return ('decimal', 'Simple adjusted close-to-close daily return. First session has no prior return.')
    return ('source units', 'Auxiliary source metadata; inspect the original workbook before using.')


def build_handoff(events, market, panel, counts, meta, shared, raw):
    checks = []
    def check(name, passed, detail, warning=False):
        checks.append({'check': name, 'status': 'PASS' if passed else ('WARN' if warning else 'FAIL'), 'detail': detail})
    check('Unique event dates', not events.event_date.duplicated().any(), f'{len(events)} events')
    check('Unique sorted market dates', market.index.is_unique and market.index.is_monotonic_increasing, f'{len(market)} common sessions')
    check('Positive complete ETF prices', bool((market[['HYG_open','HYG_price','IEI_open','IEI_price']]>0).all().all()), 'Both ETFs required on each retained session')
    check('Entry follows announcement', bool((panel.entry_date.dropna()>panel.loc[panel.entry_date.notna(),'event_date']).all()), 'No announcement-day returns included')
    check('Controls precede announcement', bool((panel.control_asof_date.dropna()<panel.loc[panel.control_asof_date.notna(),'event_date']).all()), 'Two-session lag applied before pre-event sampling')
    for h in range(1, 6):
        observed=panel[f'exit_date_{h}d'].notna()
        check(f'{h}-session exit dates', bool((panel.loc[observed,f'exit_date_{h}d']>=panel.loc[observed,'entry_date']).all()), f'{int(observed.sum())} observed windows')
        for ticker in ['HYG','IEI']:
            expected = market[f'{ticker}_price'].reindex(panel.loc[observed,f'exit_date_{h}d']).to_numpy()/panel.loc[observed,f'{ticker}_entry_open'].to_numpy()-1
            check(f'{ticker} {h}-session return arithmetic', bool(np.allclose(expected,panel.loc[observed,f'{ticker}_fwd_{h}d'],equal_nan=False)), 'Recomputed from exported source prices')
    missing = panel[[c for c in panel if c in [n+'_lag2' for n in ['VIX','DGS2','DGS5','DGS10','DFF']]]].isna().sum()
    check('Pre-event controls complete', int(missing.sum())==0, json.dumps({c:int(v) for c,v in missing.items()}), warning=True)
    check('Requested event cutoff covered', events.event_date.max()>=pd.Timestamp(meta['sample_requested'][1]), f"Source ends {meta['event_range'][1]}; requested cutoff {meta['sample_requested'][1]}. No events invented after source coverage.", warning=True)
    check('All events classified', bool((events.signal!=0).all()), f'{int((events.signal==0).sum())} unclassified; excluded only from common classified analysis sample', warning=True)
    complete=panel[['HYG_fwd_5d','IEI_fwd_5d']].notna().all(axis=1)
    check('All five-session windows complete', bool(complete.all()), f'{int(complete.sum())} observed five-session windows; {int(panel.eligible_5d.sum())} also classified', warning=True)
    checks = pd.DataFrame(checks)
    checks.to_csv(shared/'quality_checks.csv', index=False)
    if (checks.status=='FAIL').any():
        raise ValueError('Data quality checks failed; inspect quality_checks.csv before sharing.')

    stats = pd.concat({
        'announcement_changes': events[['yield_change','equity_change']].describe().T,
        'daily_market': market.select_dtypes(include='number').describe().T,
        'event_outcomes': panel[[c for c in panel if '_fwd_' in c]].describe().T,
    }, names=['dataset','variable']).reset_index()
    stats.to_csv(shared/'descriptive_statistics.csv', index=False)
    yearly = pd.crosstab(events.event_date.dt.year, events.shock_type)
    yearly.index.name='year'
    yearly.to_csv(shared/'event_counts_by_year.csv')
    dictionaries = []
    for filename, frame in [('events.csv',events),('market_data.csv',market.reset_index()),('event_panel.csv',panel)]:
        for col in frame:
            units, meaning = definition(col)
            dictionaries.append({'file':filename,'column':col,'dtype':str(frame[col].dtype),'units':units,'definition':meaning})
    pd.DataFrame(dictionaries).to_csv(shared/'data_dictionary.csv',index=False)
    meta['raw_file_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in raw.iterdir() if p.is_file()}
    meta['quality_status']='PASS with warnings' if (checks.status=='WARN').any() else 'PASS'
    (shared/'metadata.json').write_text(json.dumps(meta,indent=2))

    report = f'''# Person 1 — Data and event selection

Generated from downloaded observations; see metadata.json for retrieval time and hashes.

## Actual sample

The requested sample is {meta['sample_requested'][0]} through {meta['sample_requested'][1]}.
The available event sample contains **{len(events)} FOMC communication dates** from
{meta['event_range'][0]} through {meta['event_range'][1]}. ETF data cover
{meta['market_range'][0]} through {meta['market_range'][1]} ({len(market)} common sessions).
**{int(panel.eligible_5d.sum())} classified events** have complete outcomes at all five horizons.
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

{table(counts)}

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

{table(checks)}

## Reproducibility and handoff

The accompanying CSV files, data dictionary, metadata and SHA256SUMS.txt define this snapshot.
See docs/PERSON_2_START_HERE.md for the economic framework, hypotheses and writing checklist;
docs/SOURCES.md contains source links. Persons 3–5 can use event_panel.csv directly.
The actual professor rubric/proposal PDF was not present: this handoff follows the pasted
group plan and should be checked against the original assignment before submission.
'''
    (shared/'DATA_REPORT.md').write_text(report)
    paths=sorted(p for p in shared.iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
    (shared/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in paths))


if __name__=='__main__':
    folder=Path(__file__).resolve().parent/'output'/'share'
    build_handoff(pd.read_csv(folder/'events.csv',parse_dates=['event_date']),
                  pd.read_csv(folder/'market_data.csv',index_col='date',parse_dates=['date']),
                  pd.read_csv(folder/'event_panel.csv',parse_dates=['event_date','entry_date','control_asof_date']+[f'exit_date_{h}d' for h in range(1,6)]),
                  pd.read_csv(folder/'shock_summary.csv'),json.loads((folder/'metadata.json').read_text()),folder,folder.parent/'raw_local')
