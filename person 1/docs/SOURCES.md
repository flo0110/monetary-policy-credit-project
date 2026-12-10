# Sources and citation notes

Checked while preparing the handoff on December 9, 2026 (ET). Retrieval timestamps and
download hashes are recorded in `output/share/metadata.json`.

| Source | Use in this project | Link |
| --- | --- | --- |
| SF Fed U.S. Monetary Policy Event-Study Database | Announcement-window UST2Y/SP500 changes; meeting flags and window definitions | https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/ |
| Acosta, Ajello, Bauer, Loria and Miranda-Agrippino, Financial Market Effects of FOMC Communication: Evidence from a New Event-Study Database | Database construction and choice of combined statement/press-conference window | https://doi.org/10.24148/wp2025-30 |
| Jarociński and Karadi (2020), Deconstructing Monetary Policy Surprises—The Role of Information Shocks, AEJ: Macroeconomics 12(2), 1–43 | Rates/equities comovement and the policy/information distinction | https://doi.org/10.1257/mac.20180090 |
| Yahoo Finance HYG | Adjusted HYG historical open and close via yfinance | https://finance.yahoo.com/quote/HYG/history/ |
| Yahoo Finance IEI | Adjusted IEI historical open and close via yfinance | https://finance.yahoo.com/quote/IEI/history/ |
| FRED VIXCLS | Daily VIX index; source Cboe | https://fred.stlouisfed.org/series/VIXCLS |
| FRED DGS2 / DGS5 / DGS10 | Daily Treasury constant-maturity yield levels | https://fred.stlouisfed.org/series/DGS2 ; https://fred.stlouisfed.org/series/DGS5 ; https://fred.stlouisfed.org/series/DGS10 |
| FRED DFF | Effective federal funds rate | https://fred.stlouisfed.org/series/DFF |
| FRED BAMLH0A0HYM2 | Scope decision only: excluded from baseline | https://fred.stlouisfed.org/series/BAMLH0A0HYM2 |

The SF Fed workbook README gives yield changes in percentage points and stock returns
in percent. The working paper was originally issued in 2025; its current landing page
lists an August 27, 2026 revision and a suggested citation year of 2026. Use the year
corresponding to the version actually cited consistently in the final bibliography.

The four-way sign classification in this repo is a project proxy. Jarociński and Karadi
use a structural vector autoregression, so their paper should not be cited as though
it validates this exact classifier or delayed high-yield ETF returns.

The FRED ICE series notes state a three-year observation limit beginning April 2026
and require prior permission to redistribute. Its omission is deliberate. Raw source
downloads are excluded from Git. Keep this class handoff private and observe each
provider's terms; repository visibility alone does not grant data rights.
