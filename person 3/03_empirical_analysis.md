## 3. Event Study and Regression Analysis

### 3.1 Empirical methodology

We examine whether the joint announcement-window response of Treasury yields and equities distinguishes subsequent corporate credit returns more effectively than rate changes alone. We use 132 classified FOMC announcements from January 27, 2010, through October 28, 2026, excluding ten unclassified events.

Returns run from the next common HYG/IEI session's adjusted open through the close of holding session h (1–5 sessions), excluding announcement-day moves. We analyze unhedged HYG and R(h) = R_HYG(h) − R_IEI(h), in basis points per dollar of HYG exposure. This equal-dollar Treasury-relative proxy is not duration-neutral; historical duration ratios are unavailable. A 0.5×IEI weight provides sensitivity. Returns exclude financing and costs.

### 3.2 Event-study results

Monetary accommodation produces higher mean returns than negative information at every horizon, consistent with the hypothesis that the economic interpretation of falling yields matters. At three sessions the difference is 46.25 bp: accommodation averages −5.90 bp, versus −52.15 bp following negative information. The Welch test yields p = 0.069, 95% CI [−3.73, 96.24] bp, and Holm-adjusted p = 0.343 across five horizons. The five-session difference is 19.48 bp (p = 0.714). Thus, the advantage is suggestive rather than statistically reliable.

**Table 1. Average cumulative HYG − IEI returns (basis points)**

| Announcement proxy | N | 1 session | 2 sessions | 3 sessions | 4 sessions | 5 sessions |
|---|---:|---:|---:|---:|---:|---:|
| Monetary accommodation | 52 | −8.56 | −11.08 | −5.90 | −9.98 | −12.17 |
| Negative information | 25 | −23.61 | −30.70 | −52.15 | −31.23 | −31.66 |
| Positive information | 24 | −16.23 | −20.80 | −12.42 | −3.38 | −6.59 |
| Monetary tightening | 31 | −5.50 | −9.98 | −17.96 | −8.42 | −2.42 |

![Figure 1. Cumulative HYG and Treasury-relative returns by shock group; shaded regions are pointwise 95% confidence intervals.](figures/event_paths.png)

Positive-information returns do not consistently exceed tightening returns (five-session difference −4.16 bp, p = 0.870). All four five-session group means are negative for both unhedged and relative returns, and negative information exhibits high dispersion (255 bp standard deviation). No within-rate-direction contrast is significant at 5% for any weight or horizon.

### 3.3 Regression evidence

For each horizon we estimate an OLS benchmark using the rate-change sign or magnitude, an equity-sign benchmark, and a saturated four-group regression:

R(h) = α + β₁ I(Δy > 0) + β₂ I(ΔS > 0) + β₃ I(Δy > 0) I(ΔS > 0) + γ′X + ε.

Negative information is the reference group. β₂ represents accommodation minus negative information, holding the direction of the yield move fixed. The interaction permits different equity effects by rate direction. Optional controls X are lagged VIX, two-year Treasury yield and 10y–2y slope. HC3 robust standard errors and joint Wald F-tests assess incremental classification information beyond rate or equity sign (conditional on controls when included).

For the equal-dollar proxy, the four-group model's adjusted R² is −0.004 at one session and −0.018 at five sessions. At five sessions the joint incremental tests versus rate sign and equity sign yield p-values of 0.924 and 0.843, respectively. The controlled model raises one-session in-sample adjusted R² to 0.140, but the additional shock-group terms remain insignificant conditional on rate sign and controls (p = 0.735). At five sessions its adjusted R² is −0.035. Continuous rates-and-equities regressions attain five-session adjusted R² of 0.162, but not credible holdout performance. These associations are not causal estimates of structural shocks.

### 3.4 Out-of-sample performance and implications

Models fit 102 events from 2010–2022 whose five-session outcomes were realized before 2023, then forecast 30 events from 2023–2026 without refitting. Table 2 compares holdout RMSE for the equal-dollar proxy.

**Table 2. Chronological holdout RMSE (basis points; lower is better)**

| Model | 1 session | 5 sessions |
|---|---:|---:|
| Historical training mean | 33.65 | 62.68 |
| Rate sign | 33.56 | 64.13 |
| Rate magnitude | 33.66 | 102.59 |
| Equity sign | 33.88 | 63.55 |
| Continuous rates and equities | 32.67 | 95.38 |
| Four shock groups | 34.19 | 66.67 |
| Controls only | 40.51 | 90.34 |
| Four groups + controls | 41.79 | 101.03 |

The four-group model underperforms the historical mean at all five horizons and does not beat equity sign at either endpoint. Five-session directional accuracy is 63.3%, identical to the historical mean. Continuous shocks modestly improve one-session RMSE but underperform at five sessions. Crucially, the proposal's deterministic long/short direction equals the equity-sign rule, so the economic interpretation alone cannot generate a distinct position.

Conclusions remain cautious under HYG alone and the 0.5×IEI proxy. Dropping the later overlapping event (March 19, 2020) leaves 131 events and yields a five-session accommodation contrast of 48.14 bp (HC3 p = 0.306). Small samples, non-vintage controls, sign-based identification, pre-entry price adjustment and uncertain hedge weights limit inference. The strategy remains an exploratory hypothesis requiring a separately sourced duration hedge and cost-aware backtest, not a demonstrated trading edge.

*Source for Tables 1–2 and Figure 1: authors' calculations using Person 1's frozen event panel, repository snapshot 2054b08cd55d6492501213029bd3bd1c638dac3e. The complete results, uncertainty estimates and alternative outcomes are in the Part 3 output folder.*
