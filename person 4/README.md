# Person 4 — Trading strategy and duration hedging

```bash
cd "person 4"
python -m pip install -r requirements.txt
python backtest.py
```

Alternatively open `04_trading_strategy.ipynb` in VS Code and Run All. The script was executed successfully against the supplied ZIP. The notebook calls the same script and displays its saved results; notebook execution itself was not tested.

Outputs: hedge ratios, trade ledger, performance summary, cost sensitivity, daily equity curves, four PNG figures, and report-ready Markdown. Returns are decimals, costs are basis points per side. Five days and 5 bp are illustrative reference settings, not selected by maximizing holdout performance.

## Cost-aware extension

Three additional strategies apply a strict absolute forecast hurdle of twice the per-side cost, after gross-exposure normalization. The trade ledger includes forecast_bp, threshold_bp and executed; the summary includes n_trades and trade_rate. Flat events have zero returns and no costs. The original seven strategies are retained. This extension was evaluated retrospectively on the existing holdout; it is not independent validation.
