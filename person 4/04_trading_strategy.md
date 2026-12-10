# 4. Trading Strategy and Duration Hedging

## 4.1 Signal construction and implementation

We evaluate whether the announcement-window joint response of Treasury yields and equities predicts tradable corporate credit returns after the announcement. The strategy takes a long HYG position following monetary accommodation or positive information shocks and a short position following monetary tightening or negative information shocks. The opposite position in IEI reduces Treasury-rate exposure. As Person 3 establishes, the deterministic four-category direction is identical to the equity-sign rule; consequently it cannot demonstrate incremental information from the four-way classification by itself.

We compare this rule with an always-long benchmark, a rate-only rule (long when yields decline), and fitted signals based on the four-group, continuous-shock and historical-mean forecasts from Person 3. The fitted direction is the sign of the predicted HYG return minus the hedge ratio times the predicted IEI return. The forecasts were estimated on 2010–2022 events and evaluated on the fixed 2023–2026 holdout. The analysis uses 30 eligible holdout events and does not refit these forecasts on realized holdout outcomes. Entry is the next common trading session's adjusted open and exit is the close of the first through fifth session, counting the entry session. If windows overlap, the later event is skipped independently of its signal. Five days is an illustrative reference horizon, not a statistically established optimum.

### Cost-aware trade selection

The original directional rules require a position at every eligible announcement. We extend the fitted four-group, continuous-shock and historical-mean strategies by allowing a zero position. With leg forecasts expressed in basis points, the predicted gross return per unit of portfolio gross exposure is

$$\hat r_{t,h}=\frac{\widehat R_{\mathrm{HYG},t,h}-k_t\widehat R_{\mathrm{IEI},t,h}}{1+k_t}.$$

For a per-side cost of $c$ basis points, we set $s=\operatorname{sign}(\hat r)$ if $|\hat r|>2c$ and zero otherwise. The threshold approximates round-trip cost on unit initial gross exposure; actual exit costs use realized exit notionals. At 5 bp per side the hurdle is 10 bp. No additional threshold is fitted to holdout outcomes. Flat events incur no trading costs and remain in the performance calendar. Win rates and mean trade returns are conditional on execution.

## 4.2 Interest-rate hedge

Historical fund-reported durations are unavailable in the supplied dataset. We therefore estimate an empirical rate-sensitivity proxy from up to 252 daily observations strictly before each announcement, using at least 120 observations. For each ETF j, the regression is

$$r_{j,t}=\alpha_j-D_j\Delta y_{5,t}+\gamma_j\Delta VIX_t+\epsilon_{j,t}$$

where the five-year Treasury yield change is expressed in decimal units. VIX changes proxy for contemporaneous risk sentiment, reducing (but not eliminating) confounding from credit spread movements. The estimated hedge ratio is $k=D_{\mathrm{HYG}}/D_{\mathrm{IEI}}$, clipped to [0, 1.5], with an illustrative 0.67 fallback if unavailable or the IEI sensitivity is nonpositive. The holdout requires no fallback; the mean ratio is 0.623 and the range is 0.313–0.956. This is a statistical hedge, not a verified effective duration or key-rate duration hedge. Daily Treasury observations are historical rather than vintage-verified.

For direction s in {-1, 0, 1}, the initial weights are $w_{\mathrm{HYG}}=s/(1+k)$ and $w_{\mathrm{IEI}}=-sk/(1+k)$. This fixes initial gross exposure at one unit of capital for nonzero signals. The weights satisfy the estimated first-order rate neutrality condition. Positions use fixed shares within each holding window, with no daily rebalancing. We compare the rolling hedge with an unhedged HYG position and a constant 0.67 hedge. Because gross exposure is normalized, hedging also reduces HYG notional; lower volatility cannot be attributed entirely to duration neutrality.

## 4.3 Backtesting and transaction costs

Daily marked-to-market wealth is calculated from adjusted ETF prices relative to entry prices, with entry and exit costs charged on absolute traded notionals. We compound daily portfolio returns, assuming zero cash return when flat, and annualize using 252 sessions. Sharpe is calculated relative to zero, including inactive sessions; maximum drawdown is measured from daily wealth including initial capital. Costs of 0, 5, 10 and 20 bp per side are scenarios, not observed execution costs. The adjusted price series is a total-return proxy; financing, borrow fees, cash interest, margin constraints and execution slippage beyond the assumed costs are omitted.

### Five-session holdout, rolling hedge, 5 bp per side

| Strategy | Cumulative return | Annualized Sharpe | Maximum drawdown | Win rate |
|---|---:|---:|---:|---:|
| Always long | -2.58% | -0.53 | -3.38% | 33.3% |
| Rate-only | -2.15% | -0.44 | -3.48% | 43.3% |
| Equity-only / four-group rule | -3.65% | -0.75 | -3.92% | 33.3% |
| Fitted four-group | -3.36% | -0.70 | -3.95% | 43.3% |
| Continuous shocks | -4.47% | -0.95 | -5.05% | 30.0% |
| Historical mean forecast | -3.36% | -0.70 | -3.95% | 43.3% |

![Cumulative returns](figures/cumulative_returns.png)

All reference strategies lose money after costs. The fitted four-group signal does not outperform the historical-mean forecast, and the deterministic rule underperforms the rate-only benchmark. The rolling-hedged deterministic strategy loses 0.71% even before costs; at 5, 10 and 20 bp per side, cumulative returns decline to -3.65%, -6.50% and -11.96%. Thus trading frictions exacerbate an already weak gross signal rather than being the sole cause of failure.

### Cost-aware results

| Forecast | Original return | Filtered return | Executed / eligible | Filtered Sharpe | Filtered win rate |
|---|---:|---:|---:|---:|---:|
| Four groups | -3.36% | -1.40% | 5 / 30 | -0.48 | 20.0% |
| Continuous shocks | -4.47% | -4.48% | 19 / 30 | -1.10 | 21.1% |
| Historical mean | -3.36% | -1.99% | 8 / 30 | -0.70 | 25.0% |

The four-group filter reduces trading frequency by 83.3% and improves cumulative return by 1.96 percentage points, but only one of five executed trades is profitable. The continuous-shock filter does not improve cumulative return, suggesting that larger forecast magnitudes do not reliably identify profitable opportunities. The historical-mean filter also reduces losses, so lower trading frequency alone is not evidence of incremental shock-classification alpha. At 20 bp per side the four-group filter executes no trades and returns zero; this is cash preservation rather than alpha. The four-group filter remains negative at every tested horizon at 5 bp per side. These are retrospective extensions on an already inspected holdout, not fresh independent validation.

![Cost-aware comparison](figures/cost_aware_comparison.png)

## 4.4 Hedge and horizon sensitivity

At five days and 5 bp per side, the rolling-hedged rule has annualized volatility of 1.28%, compared with 2.19% unhedged. Its cumulative loss is smaller (-3.65% versus -4.63%) and maximum drawdown falls in magnitude (3.92% versus 5.24%), but Sharpe deteriorates from -0.55 to -0.75. A fixed 0.67 hedge gives a similar cumulative loss of 3.73%. These results indicate lower portfolio volatility, not proof of a superior risk-adjusted strategy or exact rate neutrality.

![Hedge ratios](figures/hedge_ratios.png)

The rolling-hedged deterministic rule has negative net cumulative returns at every horizon from one to five sessions at 5 bp per side. Horizon comparisons are descriptive holdout sensitivity checks, not a basis for claiming an optimized out-of-sample strategy. The small number of events limits inference, and we do not claim statistically significant differences in trading performance. The next-day entry convention may miss immediate announcement repricing, while credit spread exposure and Treasury-curve shape risk remain even after hedging.

![Holding period comparison](figures/holding_period_comparison.png)

Overall, the proposed trading rule does not establish a deployable post-announcement alpha in this holdout. The economic distinction between policy and information shocks may still be useful for understanding announcement-window pricing, but it does not translate into robust delayed returns in this implementation. Further research should use independently validated duration histories, executable intraday quotes, realistic financing and borrow costs, and a fresh validation sample before deployment.

## 4.5 Conclusion

Cost-aware selection reduces losses for the four-group and historical-mean forecasts but does not establish profitability. The results do not support a profitable post-announcement trading strategy in the tested sample. Duration hedging reduces observed volatility and drawdown, but does not improve Sharpe. The evidence is consistent with Section 3: distinguishing policy shocks from information shocks is economically informative, but does not establish incremental out-of-sample trading alpha.
