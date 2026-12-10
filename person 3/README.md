# Person 3 — Event study and regression analysis (Yujie Zhu)

Run from the repository root or this folder. Only Person 3 files are added; Person 1's frozen data are read and hash-verified, never regenerated.

## Reproduce

Python 3.10+:
```bash
cd "person 3"
python -m pip install -r requirements.txt
python analysis.py
```

Alternatively open `03_event_study_regression.ipynb` in Jupyter/VS Code and Run All. The notebook is self-contained (same code as analysis.py); it expects `../person 1/output/share/`. Its cells have been executed sequentially in one Python namespace and outputs embedded, then independently validated with statsmodels. The execution host prevented Jupyter kernel socket startup, but all five code cells completed without errors using the Python interpreter. The underlying code does not need statsmodels or notebook dependencies; the independent validation did.

## Deliverables

- `03_event_study_regression.ipynb`: reproducible analysis, tables, charts, saved outputs.
- `analysis.py`: equivalent runnable script.
- `03_empirical_analysis.md`: report-ready prose, tables and a figure reference.
- `figures/`: event paths, within-rate contrasts, holdout RMSE.
- `output/event_study_results.csv`: group count, mean, median, SD, positive percentage, t CI and p-value versus zero.
- `output/event_contrasts.csv`: Welch contrasts and Holm-adjusted p-values across five horizons.
- `output/regression_results.csv`: coefficients, HC3 errors, p-values and intervals.
- `output/model_fit.csv`: R², adjusted R², joint Wald tests and Holm adjustments.
- `output/oos_model_comparison.csv`: fixed chronological holdout RMSE, MAE, direction accuracy and OOS R² vs training mean.
- `output/oos_predictions.csv`: long-format model/target/horizon forecasts, actual returns, dates and deterministic signal directions; forecasts and actual_bp in bp, HYG/IEI legs in decimals.
- `output/oos_leg_forecasts.csv`: separate forecasts of HYG and IEI (bp), obtained by linearity of OLS; use these to combine with a separately supplied ex-ante hedge ratio.
- `output/oos_sign_rules.csv`: hit rates for the simple sign rules, distinct from fitted model predictions.
- `output/overlap_sensitivity.csv`: effect of dropping the later overlapping five-session event.

## Person 4 handoff

Dates and entry/exit rules match Person 1. Full-sample OLS/means are descriptive only. For the 2023–2026 holdout, train observations end before 2023; forecasts are fixed-split, not re-estimated with test returns. The proposal's deterministic direction equals the equity sign; test against the rate-sign rule and a no-signal benchmark. A fitted four-group forecast can differ from the deterministic rule. Do not select an optimal horizon/model using holdout performance and then call that holdout untouched.

For historical duration ratio k available at trade entry, compute realized return `HYG_fwd_decimal - k*IEI_fwd_decimal` and forecast `forecast_HYG_bp - k*forecast_IEI_bp` for the matching event/horizon/model. None of our fixed weights (0, 0.5, 1) is an estimated historical duration ratio. Person 4 controls actual durations, transaction costs, position exposure and overlap policy. The forecast combination uses separately modeled legs with identical predictor designs; it is not the same as fitting an event-varying-duration target directly.

## Limitations

Sample: 132 classified events, 2010-01-27 – 2026-10-28, 102 train / 30 test. The last FOMC meetings beyond source availability were not invented. Pre-event controls are conservatively lagged but not vintage-verified; no unavailable spreads or employment values are imputed. Sign proxies are not structurally identified shocks. Individual confidence intervals are pointwise; Holm correction is by outcome/contrast across horizons, not all choices in the project. The overlapping later event is removed as a sensitivity, not by changing the primary sample. No trading performance or profitability is claimed here.

Source snapshot: 2054b08cd55d6492501213029bd3bd1c638dac3e, Person 1 output checksums verified.
