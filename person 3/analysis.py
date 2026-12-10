# %% [markdown]
# # Part 3 — Event study and predictive regressions
# Yujie Zhu | MSCF 46-975 | Frozen Person 1 data, commit 2054b08cd55d6492501213029bd3bd1c638dac3e.
# This notebook uses the next common ETF session's adjusted open to the hth session's adjusted close, not announcement-day returns.
# Historical duration ratios are not supplied. HYG minus 1×IEI is an equal-dollar Treasury-relative proxy, **not duration-neutral**; HYG and HYG minus 0.5×IEI are sensitivity outcomes.
# %%
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

ROOT = Path.cwd()
if (ROOT / 'person 1').is_dir():
    ROOT = ROOT / 'person 3'
SHARE = ROOT.parent / 'person 1' / 'output' / 'share'
OUT, FIG = ROOT / 'output', ROOT / 'figures'
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
for line in (SHARE / 'SHA256SUMS.txt').read_text().splitlines():
    digest, filename = line.split(maxsplit=1)
    assert hashlib.sha256((SHARE / filename.strip()).read_bytes()).hexdigest() == digest
p = pd.read_csv(SHARE / 'event_panel.csv', parse_dates=['event_date','entry_date','control_asof_date']+[f'exit_date_{h}d' for h in range(1,6)])
d = p.loc[p.eligible_5d].sort_values('event_date').copy().reset_index(drop=True)
assert d.event_date.is_unique and (d.entry_date > d.event_date).all()
assert (d.control_asof_date < d.event_date).all()
assert d[['yield_change','equity_change','VIX_lag2','DGS2_lag2','DGS10_lag2','DFF_lag2']].notna().all().all()
groups = ['monetary_accommodation','negative_information','positive_information','monetary_tightening']
labels = dict(zip(groups,['Accommodation','Negative information','Positive information','Tightening']))
assert set(d.shock_type)==set(groups)
d['yield_bp']=100*d.yield_change
d['rate_up']=(d.yield_change>0).astype(int)
d['equity_up']=(d.equity_change>0).astype(int)
d['interaction']=d.rate_up*d.equity_up
d['curve_slope']=d.DGS10_lag2-d.DGS2_lag2
assert (d.signal == 2*d.equity_up-1).all()
targets={'HYG':0.,'relative_05':.5,'relative_10':1.}
for name, hedge in targets.items():
    for h in range(1,6):
        d[f'{name}_{h}d']=10000*(d[f'HYG_fwd_{h}d']-hedge*d[f'IEI_fwd_{h}d'])
print(f'{len(p)} total events; {len(d)} classified, complete events; {d.event_date.min().date()} to {d.event_date.max().date()}')
print(d.shock_type.value_counts().to_string())
# %% [markdown]
# ## 1 — Event-study results
# Returns below are basis points per dollar of HYG exposure, before costs. A horizon is a cumulative holding-period return. The same 132 classified events are used at every horizon. Group means have pointwise t confidence intervals; Welch contrasts compare accommodation with negative information (both falling yields) and positive information with tightening (both rising yields). Holm adjusts the five horizon tests separately for each contrast and outcome.
# %%
def holm(pvals):
    pvals=np.asarray(pvals,float); idx=np.argsort(pvals)
    out=np.empty(len(idx)); out[idx]=np.minimum(1,np.maximum.accumulate(pvals[idx]*(len(idx)-np.arange(len(idx)))))
    return out
rows=[]; contrasts=[]
for t in targets:
    for h in range(1,6):
        col=f'{t}_{h}d'
        for g in groups:
            y=d.loc[d.shock_type==g,col]; n=len(y); se=y.std(ddof=1)/np.sqrt(n)
            q=stats.t.ppf(.975,n-1)
            rows.append(dict(target=t,horizon=h,shock_type=g,n=n,mean_bp=y.mean(),median_bp=y.median(),sd_bp=y.std(ddof=1),positive_pct=100*(y>0).mean(),ci_low_bp=y.mean()-q*se,ci_high_bp=y.mean()+q*se,p_zero=2*stats.t.sf(abs(y.mean()/se),n-1)))
        for a,b in [(groups[0],groups[1]),(groups[2],groups[3])]:
            x,y=[d.loc[d.shock_type==g,col] for g in [a,b]]
            vx,vy=x.var(ddof=1)/len(x),y.var(ddof=1)/len(y)
            se=np.sqrt(vx+vy); df=(vx+vy)**2/(vx**2/(len(x)-1)+vy**2/(len(y)-1)); diff=x.mean()-y.mean(); q=stats.t.ppf(.975,df)
            contrasts.append(dict(target=t,horizon=h,contrast=f'{a} minus {b}',difference_bp=diff,ci_low_bp=diff-q*se,ci_high_bp=diff+q*se,p_value=2*stats.t.sf(abs(diff/se),df)))
event=pd.DataFrame(rows); contrast=pd.DataFrame(contrasts)
contrast['p_holm_5h']=contrast.groupby(['target','contrast']).p_value.transform(holm)
event.to_csv(OUT/'event_study_results.csv',index=False); contrast.to_csv(OUT/'event_contrasts.csv',index=False)
print(event.query("target=='relative_10'").pivot(index='shock_type',columns='horizon',values='mean_bp').round(2).to_string())
print(contrast.query("target=='relative_10'").round(4).to_string(index=False))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
colors=['#00796b','#b42318','#2457a7','#b56716']
fig,axes=plt.subplots(1,2,figsize=(11,4.6),sharey=False)
for ax,t,title in zip(axes,['HYG','relative_10'],['Unhedged HYG','HYG − 1×IEI (relative proxy)']):
    for g,c in zip(groups,colors):
        s=event.query('target==@t and shock_type==@g').sort_values('horizon')
        ax.plot([0]+s.horizon.tolist(),[0]+s.mean_bp.tolist(),marker='o',color=c,label=labels[g])
        ax.fill_between(s.horizon,s.ci_low_bp,s.ci_high_bp,color=c,alpha=.10)
    ax.axhline(0,color='gray',lw=.8); ax.set(title=title,xlabel='Holding sessions',ylabel='Mean cumulative return (bp)',xticks=range(6))
axes[0].legend(fontsize=8,loc='best'); fig.suptitle('Post-announcement credit returns by shock proxy\nPointwise 95% confidence bands; common sample N=132')
fig.tight_layout(); fig.savefig(FIG/'event_paths.png',dpi=180,bbox_inches='tight'); plt.show()
# %% [markdown]
# ## 2 — Regression models
# OLS with HC3 heteroskedasticity-robust inference. Negative information (rates down/equities down) is the reference for the saturated 2×2 model. The equity-up coefficient tests accommodation minus negative information. The rate-up coefficient tests tightening minus negative information; the interaction permits the equity effect to vary with rate direction. Controls are lagged VIX, 2-year Treasury level and 10y−2y slope; no unavailable credit-spread or unemployment series is imputed. Rate/equity magnitudes are also compared as a continuous benchmark. In-sample fit is descriptive; no causal identification is claimed.
# %%
models={
    'mean':[],
    'rate_sign':['rate_up'],
    'rate_magnitude':['yield_bp'],
    'equity_sign':['equity_up'],
    'continuous_shocks':['yield_bp','equity_change'],
    'four_groups':['rate_up','equity_up','interaction'],
    'controls_only':['VIX_lag2','DGS2_lag2','curve_slope'],
    'four_groups_controls':['rate_up','equity_up','interaction','VIX_lag2','DGS2_lag2','curve_slope'],
}
def design(frame,features):
    return np.column_stack([np.ones(len(frame)),frame[features].to_numpy(float)])
def ols(frame,col,features):
    X=design(frame,features); y=frame[col].to_numpy(float); n,k=X.shape
    assert np.linalg.matrix_rank(X)==k and n>k
    b=np.linalg.lstsq(X,y,rcond=None)[0]; u=y-X@b
    bread=np.linalg.inv(X.T@X); leverage=np.einsum('ij,jk,ik->i',X,bread,X)
    v=bread@(X.T@((u/(1-leverage))[:,None]**2*X))@bread
    se=np.sqrt(np.diag(v)); q=stats.t.ppf(.975,n-k)
    r2=1-u@u/np.sum((y-y.mean())**2)
    return b,v,se,q,r2,1-(1-r2)*(n-1)/(n-k),n-k
def joint_test(b,v,features,terms,df):
    idx=[1+features.index(term) for term in terms]; sub=b[idx]; cov=v[np.ix_(idx,idx)]
    f=float(sub@np.linalg.solve(cov,sub)/len(idx))
    return float(stats.f.sf(f,len(idx),df))
coefs=[]; fits=[]
for t in targets:
    for h in range(1,6):
        col=f'{t}_{h}d'
        for m,features in models.items():
            b,v,se,q,r2,adj,df=ols(d,col,features)
            fits.append(dict(target=t,horizon=h,model=m,n=len(d),r2=r2,adjusted_r2=adj,
              incremental_vs_rate_sign_p=joint_test(b,v,features,['equity_up','interaction'],df) if m.startswith('four_groups') else np.nan,
              incremental_vs_equity_sign_p=joint_test(b,v,features,['rate_up','interaction'],df) if m.startswith('four_groups') else np.nan))
            for i,term in enumerate(['intercept']+features):
                coefs.append(dict(target=t,horizon=h,model=m,term=term,coef_bp=b[i],se_hc3=se[i],ci_low_bp=b[i]-q*se[i],ci_high_bp=b[i]+q*se[i],p_value=2*stats.t.sf(abs(b[i]/se[i]),df)))
fit=pd.DataFrame(fits); coef=pd.DataFrame(coefs)
for col in ['incremental_vs_rate_sign_p','incremental_vs_equity_sign_p']:
    fit[col+'_holm5']=fit.groupby(['target','model'])[col].transform(lambda x: holm(x) if x.notna().all() else x)
fit.to_csv(OUT/'model_fit.csv',index=False); coef.to_csv(OUT/'regression_results.csv',index=False)
print(fit.query("target=='relative_10' and horizon in [1,5]").round(4).to_string(index=False))
# Check exact relationship between saturated group contrasts and event means.
for h in range(1,6):
    b=coef.query("target=='relative_10' and model=='four_groups' and horizon==@h and term=='equity_up'").coef_bp.iloc[0]
    c=contrast.query("target=='relative_10' and horizon==@h").difference_bp.iloc[0]
    assert np.isclose(b,c)
fig,ax=plt.subplots(figsize=(8,4.7))
s=contrast.query("target=='relative_10'")
for i,(name,sub) in enumerate(s.groupby('contrast',sort=False)):
    x=sub.horizon+(i-.5)*.15
    ax.errorbar(x,sub.difference_bp,yerr=[sub.difference_bp-sub.ci_low_bp,sub.ci_high_bp-sub.difference_bp],fmt='o-',capsize=3,label=['Accommodation − negative information','Positive information − tightening'][i],color=[colors[0],colors[2]][i])
ax.axhline(0,color='gray',lw=.8); ax.set(xlabel='Holding sessions',ylabel='Mean difference (bp)',xticks=range(1,6),title='Within-rate-direction contrasts: HYG − 1×IEI')
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG/'shock_contrasts.png',dpi=180,bbox_inches='tight'); plt.show()
# %% [markdown]
# ## 3 — Chronological holdout, 2023–2026
# All listed models and horizons are evaluated on the same holdout; no model or horizon is selected using its results. Training events must have realized their 5-session exit before 2023-01-01; testing starts with 2023 announcements. No full-sample coefficient, target realization or test-period scaling is used in predictions. This is a retrospective fixed-split pseudo-out-of-sample test (not a live prospective test); the holdout is small and not used to optimize a trading rule. Outputs include separate HYG and IEI realized legs so Person 4 can apply their own hedge. Directional accuracy is the fraction of exact sign matches, with zero predictions counted as misses unless actual returns are zero.
# %%
cut=pd.Timestamp('2023-01-01')
train=d.loc[(d.event_date<cut)&(d.exit_date_5d<cut)]
test=d.loc[d.event_date>=cut]
assert train.exit_date_5d.max()<test.entry_date.min()
print(f'Train: {len(train)} events; test: {len(test)} events.')
preds=[]; metrics=[]
for t in targets:
    for h in range(1,6):
        col=f'{t}_{h}d'; actual=test[col].to_numpy()
        for m,features in models.items():
            b,*_=ols(train,col,features); yhat=design(test,features)@b
            baseline=train[col].mean()
            metrics.append(dict(target=t,horizon=h,model=m,n_train=len(train),n_test=len(test),rmse_bp=np.sqrt(np.mean((actual-yhat)**2)),mae_bp=np.mean(abs(actual-yhat)),directional_accuracy=np.mean(np.sign(actual)==np.sign(yhat)),oos_r2_vs_train_mean=1-np.sum((actual-yhat)**2)/np.sum((actual-baseline)**2)))
            for (_,r),pr in zip(test.iterrows(),yhat):
                preds.append(dict(event_date=r.event_date.date(),entry_date=r.entry_date.date(),exit_date=r[f'exit_date_{h}d'].date(),shock_type=r.shock_type,horizon=h,target=t,model=m,forecast_bp=pr,forecast_direction=int(np.sign(pr)),actual_bp=r[col],HYG_fwd_decimal=r[f'HYG_fwd_{h}d'],IEI_fwd_decimal=r[f'IEI_fwd_{h}d'],rate_sign_rule=-int(np.sign(r.yield_change)),equity_sign_rule=int(np.sign(r.equity_change))))
metrics=pd.DataFrame(metrics); preds=pd.DataFrame(preds)
metrics.to_csv(OUT/'oos_model_comparison.csv',index=False); preds.to_csv(OUT/'oos_predictions.csv',index=False)
# For any separately sourced pre-trade hedge ratio k, forecast HYG - k*IEI
# using forecasts of each leg from the same fixed-split OLS design.
keys=['event_date','entry_date','exit_date','shock_type','horizon','model']
legs=preds.pivot(index=keys,columns='target',values='forecast_bp').reset_index()
legs['forecast_HYG_bp']=legs['HYG']
legs['forecast_IEI_bp']=legs['HYG']-legs['relative_10']
assert np.allclose(legs['relative_05'],legs.forecast_HYG_bp-.5*legs.forecast_IEI_bp)
legs[keys+['forecast_HYG_bp','forecast_IEI_bp']].to_csv(OUT/'oos_leg_forecasts.csv',index=False)
rule_rows=[]
for t in targets:
    for h in range(1,6):
        for name,sign in [('rate_only',1-2*test.rate_up),('equity_only',2*test.equity_up-1),('proposed_four_group_direction',test.signal)]:
            rule_rows.append(dict(target=t,horizon=h,rule=name,n=len(test),directional_accuracy=(np.sign(test[f'{t}_{h}d'])==sign).mean()))
pd.DataFrame(rule_rows).to_csv(OUT/'oos_sign_rules.csv',index=False)
print(metrics.query("target=='relative_10' and horizon in [1,5]").round(4).to_string(index=False))
fig,ax=plt.subplots(figsize=(9,4.6))
for m in ['mean','rate_magnitude','equity_sign','four_groups','four_groups_controls']:
    s=metrics.query("target=='relative_10' and model==@m")
    ax.plot(s.horizon,s.rmse_bp,marker='o',label=m.replace('_',' '))
ax.set(xlabel='Holding sessions',ylabel='Holdout RMSE (bp; lower is better)',xticks=range(1,6),title='Chronological holdout (2023–2026, 30 events)')
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(FIG/'oos_rmse.png',dpi=180,bbox_inches='tight'); plt.show()
# %% [markdown]
# ## 4 — Overlap check and handoff
# One five-session interval overlaps another. Repeat the main group-model and contrast without later overlapping events (keeping the earliest interval); no portfolio overlap rule or transaction costs are assumed here. Report sensitivity, not a new tuned result.
# %%
keep=[]; last=pd.Timestamp.min
for i,r in d.iterrows():
    if r.entry_date>last:
        keep.append(i); last=r.exit_date_5d
nonover=d.loc[keep]
print('Excluded overlapping dates:',d.loc[~d.index.isin(keep),'event_date'].dt.date.tolist())
sens=[]
for t in targets:
    for h in range(1,6):
        for label,frame in [('full',d),('nonoverlap',nonover)]:
            b,v,se,q,r2,adj,df=ols(frame,f'{t}_{h}d',models['four_groups'])
            sens.append(dict(target=t,horizon=h,sample=label,n=len(frame),accommodation_minus_negative_info_bp=b[2],hc3_p=2*stats.t.sf(abs(b[2]/se[2]),df),adjusted_r2=adj))
pd.DataFrame(sens).to_csv(OUT/'overlap_sensitivity.csv',index=False)
print(pd.DataFrame(sens).query("target=='relative_10' and horizon in [1,5]").round(4).to_string(index=False))
print('Saved outputs and figures. These proxy forecasts are not duration-neutral trading returns.')
