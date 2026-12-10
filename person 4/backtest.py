from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
if not (ROOT.parent/'person 1').exists(): ROOT = ROOT/'person 4'
OUT = ROOT/'output'; FIG = ROOT/'figures'
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
DATA = ROOT.parent/'person 1/output/share'
m = pd.read_csv(DATA/'market_data.csv', parse_dates=['date']).set_index('date').sort_index()
e = pd.read_csv(DATA/'event_panel.csv', parse_dates=['event_date','entry_date'])
e = e[e.eligible_5d.astype(str).str.lower().isin(['true','1'])].copy()
f = pd.read_csv(ROOT.parent/'person 3/output/oos_leg_forecasts.csv', parse_dates=['event_date'])
# Multivariate yield sensitivity: control for equity-risk proxy (daily VIX changes).
x = pd.DataFrame({'dy':m.DGS5.diff()/100,'dv':m.VIX.diff(),'h':m.HYG_return,'i':m.IEI_return}).dropna()
rows=[]
for a in e.itertuples():
    z=x.loc[x.index<a.event_date].tail(252)
    if len(z)>=120:
        X=np.column_stack([np.ones(len(z)),z.dy,z.dv]); b=np.linalg.lstsq(X,z[['h','i']],rcond=None)[0]
        dh,di=-b[1]; raw=dh/di if di>0 else np.nan
    else: dh=di=raw=np.nan
    k=float(np.clip(raw,0,1.5)) if np.isfinite(raw) else 0.67
    rows.append([a.event_date,len(z),dh,di,raw,k,not np.isfinite(raw)])
hedge=pd.DataFrame(rows,columns=['event_date','n_obs','HYG_sensitivity','IEI_sensitivity','raw_ratio','hedge_ratio','fallback'])
hedge.to_csv(OUT/'hedge_ratios.csv',index=False)
e=e.merge(hedge,on='event_date'); e=e[e.event_date.dt.year>=2023].copy()
assert len(e)==30
trades=[]; metrics=[]; curves=[]
calendar=m.loc['2023-01-01':e[[f'exit_date_{j}d' for j in range(1,6)]].apply(pd.to_datetime).max().max()].index
for h in range(1,6):
    a=e.copy(); a['exit_date']=pd.to_datetime(a[f'exit_date_{h}d']); a=a.sort_values('entry_date')
    # Skip later overlapping events, independent of signal and returns.
    keep=[]; last=pd.Timestamp.min
    for r in a.itertuples():
        if r.entry_date>last: keep.append(r.Index); last=r.exit_date
    a=a.loc[keep].copy()
    prices={(r.entry_date,r.exit_date):m.loc[r.entry_date:r.exit_date] for r in a.itertuples()}
    for model in ['four_groups','continuous_shocks','mean']:
        q=f[(f.horizon==h)&(f.model==model)].set_index('event_date')
        a[model+'_h']=a.event_date.map(q.forecast_HYG_bp); a[model+'_i']=a.event_date.map(q.forecast_IEI_bp)
    for hedge_mode in ['rolling','unhedged','fixed']:
        k=a.hedge_ratio if hedge_mode=='rolling' else pd.Series(0 if hedge_mode=='unhedged' else .67,index=a.index)
        signals={'always_long':np.ones(len(a)),'rate_only':-np.sign(a.yield_change),'equity_only':np.sign(a.equity_change),'four_group_rule':a.signal}
        for model in ['four_groups','continuous_shocks','mean']:
            signals[model]=np.sign(a[model+'_h']-k*a[model+'_i'])
        for model in ['four_groups','continuous_shocks','mean']:
            signals[model+'_cost_aware']=signals[model]
        for strategy,s0 in signals.items():
            s=s0
            assert np.isfinite(s).all()
            for cost in [0,5,10,20]:
                s=s0.copy()
                model=strategy.removesuffix('_cost_aware')
                forecast=(a[model+'_h']-k*a[model+'_i'])/(1+k) if model in ['four_groups','continuous_shocks','mean'] else pd.Series(np.nan,index=a.index)
                if strategy.endswith('_cost_aware'):
                    s=np.sign(forecast).where(forecast.abs()>2*cost,0)
                # Gross exposure normalized to one dollar; fixed shares during each trade.
                w=s/(1+k); v=-w*k
                daily=pd.Series(0.,index=calendar)
                for j,r in a.iterrows():
                    p=prices[(r.entry_date,r.exit_date)]; wh=float(np.asarray(w)[a.index.get_loc(j)]); wi=float(np.asarray(v)[a.index.get_loc(j)])
                    ph=p.HYG_price/p.HYG_open.iloc[0]; pi=p.IEI_price/p.IEI_open.iloc[0]
                    gross=wh*(ph-1)+wi*(pi-1); fee=cost/10000
                    wealth=1+gross-fee*(abs(wh)+abs(wi)); wealth.iloc[-1]-=fee*(abs(wh)*ph.iloc[-1]+abs(wi)*pi.iloc[-1])
                    dr=wealth.pct_change(); dr.iloc[0]=wealth.iloc[0]-1; daily.loc[p.index]=dr
                    trades.append([h,hedge_mode,strategy,cost,r.event_date,r.entry_date,r.exit_date,r.shock_type,float(k.loc[j]),wh,wi,gross.iloc[-1],wealth.iloc[-1]-1,float(forecast.loc[j]),2*cost,wh!=0])
                eq=(1+daily).cumprod(); dd=eq/eq.cummax().clip(lower=1)-1; sd=daily.std(); n=len(daily)
                subset=trades[-len(a):]; net=np.array([t[12] for t in subset if t[15]]); metrics.append([h,hedge_mode,strategy,cost,len(a),eq.iloc[-1]-1,eq.iloc[-1]**(252/n)-1,sd*np.sqrt(252),daily.mean()/sd*np.sqrt(252) if sd else np.nan,dd.min(),(net>0).mean() if len(net) else np.nan,net.mean() if len(net) else np.nan,len(net),len(net)/len(a)])
                if h==5 and hedge_mode=='rolling' and cost==5: curves.append(eq.rename(strategy))
T=pd.DataFrame(trades,columns=['horizon','hedge','strategy','cost_bp','event_date','entry_date','exit_date','shock_type','k','HYG_weight','IEI_weight','gross_return','net_return','forecast_bp','threshold_bp','executed']); T.to_csv(OUT/'trades.csv',index=False)
S=pd.DataFrame(metrics,columns=['horizon','hedge','strategy','cost_bp','n_events','total_return','annual_return','annual_vol','sharpe','max_drawdown','win_rate','mean_trade','n_trades','trade_rate']); S.to_csv(OUT/'performance_summary.csv',index=False)
S.query("hedge=='rolling' and horizon==5").to_csv(OUT/'cost_sensitivity.csv',index=False)
C=pd.concat(curves,axis=1); C.to_csv(OUT/'equity_curves.csv'); C.plot(figsize=(10,5)); plt.ylabel('Wealth (initial = 1)'); plt.tight_layout(); plt.savefig(FIG/'cumulative_returns.png',dpi=150); plt.close()
(C/C.cummax().clip(lower=1)-1).plot(figsize=(10,5)); plt.ylabel('Drawdown'); plt.tight_layout(); plt.savefig(FIG/'drawdowns.png',dpi=150); plt.close()
hedge.set_index('event_date').hedge_ratio.plot(figsize=(10,4)); plt.ylabel('Hedge ratio'); plt.tight_layout(); plt.savefig(FIG/'hedge_ratios.png',dpi=150); plt.close()
S.query("hedge=='rolling' and cost_bp==5").pivot(index='horizon',columns='strategy',values='sharpe').plot(marker='o',figsize=(10,5)); plt.ylabel('Annualized Sharpe'); plt.tight_layout(); plt.savefig(FIG/'holding_period_comparison.png',dpi=150); plt.close()
print(S.query("hedge=='rolling' and horizon==5 and cost_bp==5").to_string(index=False))
q=S.query("hedge=='rolling' and horizon==5 and cost_bp==5").set_index('strategy')
models=['four_groups','continuous_shocks','mean']
comparison=pd.DataFrame({'Original':[q.loc[x,'total_return']*100 for x in models],'Cost-aware':[q.loc[x+'_cost_aware','total_return']*100 for x in models]},index=models)
comparison.plot.bar(rot=0,figsize=(8,4)); plt.ylabel('Cumulative return (%)'); plt.axhline(0,color='black',linewidth=.7); plt.tight_layout(); plt.savefig(FIG/'cost_aware_comparison.png',dpi=150); plt.close()
