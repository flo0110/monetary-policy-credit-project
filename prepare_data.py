"""FOMC credit project — download, classify, align and export. Python 3.10+."""
from pathlib import Path
import argparse, json, hashlib, re, warnings, subprocess
from urllib.parse import urlencode
import numpy as np
import pandas as pd
import requests
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent
START = '2010-01-01'
END = '2026-12-09'  # inclusive; change only with agreement
USMPD = 'https://www.frbsf.org/wp-content/uploads/USMPD.xlsx'
FRED = {'VIXCLS':'VIX','DGS2':'DGS2','DGS5':'DGS5','DGS10':'DGS10','DFF':'DFF'}

def normalize(s):
    return re.sub(r'[^a-z0-9]', '', str(s).lower())

def download(url, path, params=None):
    try:
        r = requests.get(url, params=params, timeout=15, headers={'User-Agent':'Mozilla/5.0'})
        r.raise_for_status(); content=r.content
    except requests.RequestException:
        # Some institutional networks time out with requests but support system curl.
        full_url=url+('?' + urlencode(params) if params else '')
        result=subprocess.run(['curl','-fsSL','--max-time','45',full_url],capture_output=True,check=True)
        content=result.stdout
    if not content:
        raise ValueError('Empty download: '+url)
    path.write_bytes(content)

def read_events(path, sheet, start, end):
    # Locate the real header even if the workbook contains explanatory rows.
    book = pd.ExcelFile(path)
    names = {normalize(s):s for s in book.sheet_names}
    if normalize(sheet) not in names:
        raise ValueError(f'Sheet {sheet} not found. Available: {book.sheet_names}')
    raw = pd.read_excel(book, sheet_name=names[normalize(sheet)], header=None)
    header = next((i for i,row in raw.head(30).iterrows() if {'ust2y','sp500'}.issubset({normalize(v) for v in row})), None)
    if header is None: raise ValueError('Cannot locate UST2Y and SP500 header; inspect workbook.')
    df = pd.read_excel(book, sheet_name=names[normalize(sheet)], header=header)
    cols = {normalize(c):c for c in df.columns}
    datecol = next((cols[x] for x in ['date','eventdate','fomcdate','meetingdate','announcementdate'] if x in cols), None)
    if datecol is None: raise ValueError(f'No recognized date column. Columns: {list(df.columns)}')
    d = df[datecol]
    # Support datetime cells, date strings, Excel serials and YYYYMMDD numbers.
    if pd.api.types.is_numeric_dtype(d):
        med = d.dropna().median()
        dates = pd.to_datetime(d.astype('Int64').astype(str), format='%Y%m%d', errors='coerce') if med>19000101 else pd.to_datetime(d, unit='D', origin='1899-12-30', errors='coerce')
    else: dates = pd.to_datetime(d, errors='coerce')
    out = pd.DataFrame({'event_date':dates.dt.normalize(), 'yield_change':pd.to_numeric(df[cols['ust2y']],errors='coerce'), 'equity_change':pd.to_numeric(df[cols['sp500']],errors='coerce')})
    # Keep auxiliary timing/metadata without treating them as predictors.
    for c in df.columns:
        if c in (datecol,cols['ust2y'],cols['sp500']): continue
        k=normalize(c)
        if k == 'pc' or any(x in k for x in ['time','schedul','unschedul','press','sep','window','start','end']):
            out['source_'+k] = df[c]
    out = out.loc[out.event_date.between(start,end)].sort_values('event_date').reset_index(drop=True)
    if out.empty: raise ValueError('No dated FOMC events in requested range.')
    if out.event_date.duplicated().any(): raise ValueError('Duplicate event dates: inspect before choosing one event per date.')
    return classify(out)

def classify(df):
    df=df.copy(); y=df.yield_change; s=df.equity_change
    df['shock_type']=np.select([(y<0)&(s>0),(y<0)&(s<0),(y>0)&(s>0),(y>0)&(s<0)],['monetary_accommodation','negative_information','positive_information','monetary_tightening'],default='unclassified')
    df['signal']=df.shock_type.map({'monetary_accommodation':1,'negative_information':-1,'positive_information':1,'monetary_tightening':-1}).fillna(0).astype(int)
    return df

def etf_prices(start,end,raw,offline=False):
    if not offline:
        import yfinance as yf
        yf.set_tz_cache_location(str(raw/'yfinance_cache'))
    frames=[]
    for ticker in ['HYG','IEI']:
        d=pd.read_csv(raw/f'{ticker}_adjusted.csv',index_col='date',parse_dates=['date']) if offline else yf.download(ticker,start=start,end=(pd.Timestamp(end)+pd.Timedelta(days=1)).date().isoformat(),auto_adjust=True,progress=False,threads=False)
        if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
        if d.empty or not {'Open','Close'}.issubset(d.columns): raise RuntimeError(f'No prices for {ticker}; retry or check Yahoo Finance.')
        d.index=pd.to_datetime(d.index).tz_localize(None).normalize(); d.index.name='date'
        d=d.loc[(d.index>=pd.Timestamp(start)) & (d.index<=pd.Timestamp(end))]
        if not offline:
            d.to_csv(raw/f'{ticker}_adjusted.csv')
        frames.append(d[['Open','Close']].rename(columns={'Open':ticker+'_open','Close':ticker+'_price'}))
    market=pd.concat(frames,axis=1,join='inner').sort_index().dropna()
    if market.empty or market.index.duplicated().any() or (market<=0).any().any(): raise ValueError('Invalid common ETF trading calendar/prices.')
    for t in ['HYG','IEI']: market[t+'_return']=market[t+'_price'].pct_change(fill_method=None)
    return market

def fred(series,start,end,raw,offline=False):
    path=raw/f'{series}.csv'
    if not offline:
        download('https://fred.stlouisfed.org/graph/fredgraph.csv',path,{'id':series,'cosd':start,'coed':end})
    d=pd.read_csv(path); idx=pd.to_datetime(d.iloc[:,0],errors='raise'); values=pd.to_numeric(d[series],errors='coerce')
    return pd.Series(values.to_numpy(),index=idx,name=series).dropna().sort_index()

def attach_controls(market,start,end,raw,offline=False):
    market=market.copy()
    # Backward as-of on calendar observations; no weekend forward returns.
    # Lag controls by two common ETF trading sessions as conservative publication proxy.
    for series,name in FRED.items():
        try:
            s=fred(series,start,end,raw,offline=offline)
            if s.empty: raise ValueError('Empty FRED series')
            market[name]=s.reindex(market.index,method='ffill',tolerance=pd.Timedelta(days=7))
            market[name+'_lag2']=market[name].shift(2)
            observed=pd.Series(s.index,index=s.index)
            market[name+'_observation_date_lag2']=observed.reindex(market.index,method='ffill',tolerance=pd.Timedelta(days=7)).shift(2)
        except Exception as e:
            warnings.warn(f'Optional control {series} failed: {e}'); market[name]=np.nan; market[name+'_lag2']=np.nan
            market[name+'_observation_date_lag2']=pd.NaT
    return market

def align(events,market):
    rows=[]; dates=market.index
    controls=[c for c in market.columns if c.endswith('_lag2')]
    for _,event in events.iterrows():
        row=event.to_dict(); t=pd.Timestamp(event.event_date)
        # Always enter the first common trading session strictly AFTER event calendar date.
        j=int(dates.searchsorted(t,side='right'))
        row['entry_date']=dates[j] if j<len(dates) else pd.NaT
        prior=int(dates.searchsorted(t,side='left'))-1
        row['control_asof_date']=dates[prior] if prior>=0 else pd.NaT
        for c in controls: row[c]=market.iloc[prior][c] if prior>=0 else np.nan
        for ticker in ['HYG','IEI']:
            p=market.iloc[j][ticker+'_open'] if j<len(dates) else np.nan
            row[ticker+'_entry_open']=p
            for h in range(1,6):
                k=j+h-1
                row[f'{ticker}_fwd_{h}d']=market.iloc[k][ticker+'_price']/p-1 if k<len(dates) and pd.notna(p) else np.nan
                row[f'exit_date_{h}d']=dates[k] if k<len(dates) else pd.NaT
        row['eligible_5d']=bool(row['signal']!=0 and pd.notna(row['HYG_fwd_5d']) and pd.notna(row['IEI_fwd_5d']))
        rows.append(row)
    return pd.DataFrame(rows)

def run(start=START,end=END,workbook=None,output=None,offline=False):
    if pd.Timestamp(start)>pd.Timestamp(end):
        raise ValueError('Start date must precede end date.')
    output=Path(output or ROOT/'output'); raw=output/'raw_local'; shared=output/'share'; raw.mkdir(parents=True,exist_ok=True); shared.mkdir(exist_ok=True)
    if workbook is None:
        workbook=raw/'USMPD.xlsx'
        if not workbook.exists():
            if offline: raise FileNotFoundError('Offline mode needs a cached USMPD workbook.')
            download(USMPD,workbook)
    workbook=Path(workbook)
    events=read_events(workbook,'Monetary Events',start,end)
    market=etf_prices(start,end,raw,offline=offline); market=attach_controls(market,start,end,raw,offline=offline)
    panel=align(events,market)
    counts=panel.groupby('shock_type').agg(events=('event_date','size'),eligible_5d=('eligible_5d','sum'),mean_yield_change=('yield_change','mean'),mean_equity_change=('equity_change','mean')).reset_index()
    events.to_csv(shared/'events.csv',index=False); market.to_csv(shared/'market_data.csv'); panel.to_csv(shared/'event_panel.csv',index=False); counts.to_csv(shared/'shock_summary.csv',index=False)
    meta={'sample_requested':[start,end],'event_range':[str(events.event_date.min().date()),str(events.event_date.max().date())],'market_range':[str(market.index.min().date()),str(market.index.max().date())],'n_events':len(events),'n_eligible_5d':int(panel.eligible_5d.sum()),'n_market_days':len(market),'workbook_sha256':hashlib.sha256(workbook.read_bytes()).hexdigest(),'retrieved_or_processed_utc':pd.Timestamp.now(tz='UTC').isoformat(),'control_missing_counts':{c:int(market[c].isna().sum()) for c in market if c in FRED.values() or c.endswith('_lag2')},'entry_rule':'next common trading session adjusted open; h-day exit at hth session adjusted close','source_sheet':'Monetary Events','hedge_ratio':'not supplied; historical duration research belongs to Person 4'}
    meta.update({'used_cached_raw_files':offline,
                 'raw_file_modified_utc':{p.name:pd.Timestamp(p.stat().st_mtime,unit='s',tz='UTC').isoformat() for p in raw.iterdir() if p.is_file()},
                 'yield_change_units':'percentage points; multiply by 100 for basis points',
                 'equity_change_units':'percent; divide by 100 for decimal returns',
                 'forward_return_units':'decimal',
                 'source_urls':{'USMPD':USMPD,'ETFs':'https://finance.yahoo.com/',**{s:'https://fred.stlouisfed.org/series/'+s for s in FRED}},
                 'package_versions':{p:version(p) for p in ['pandas','numpy','openpyxl','requests','yfinance']},
                 'panel_missing_controls':{c:int(panel[c].isna().sum()) for c in panel if c in [n+'_lag2' for n in FRED.values()]},
                 'omitted_variables':{'UNRATE':'Monthly observation dates are not release dates; requires vintage/release alignment.',
                                      'HY_OAS':'ICE/FRED redistribution restrictions and three-year history limit; obtain separately with permission.',
                                      'hedge_ratio':'Historical durations must be sourced by Person 4.'}})
    (shared/'metadata.json').write_text(json.dumps(meta,indent=2))
    from handoff import build_handoff
    build_handoff(events,market,panel,counts,meta,shared,raw)
    print(json.dumps(meta,indent=2)); print(counts.to_string(index=False)); print('Outputs:',shared)
    return events,market,panel,counts

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--workbook'); p.add_argument('--start',default=START); p.add_argument('--end',default=END); p.add_argument('--output'); p.add_argument('--offline',action='store_true'); a=p.parse_args(); run(a.start,a.end,a.workbook,a.output,offline=a.offline)
