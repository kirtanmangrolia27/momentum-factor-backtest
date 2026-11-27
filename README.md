# Momentum Strategy Backtester with Fama-French Factor Attribution

A monthly backtesting engine (no look-ahead, turnover-based trading costs) that tests two classic momentum strategies on ETFs. It then checks whether they produce real alpha with a Fama-French 5-factor + momentum regression.

## Why it matters
Momentum is one of the most studied return anomalies, and many quant and multi-asset funds trade some version of it. The question an allocator asks is whether a strategy adds anything beyond cheap factor exposure. This project answers that the way a quant researcher would: an honest backtest net of costs, then factor attribution with robust (Newey-West) standard errors.

## Strategies
1. **Sector rotation (cross-sectional momentum):** each month, hold the top 3 of the 9 original SPDR sector ETFs ranked by 12-1 month return.
2. **Trend following (time-series momentum):** go long or short 8 asset-class ETFs (SPY, EFA, EEM, TLT, IEF, GLD, DBC, VNQ) based on the sign of their 12-month excess return. Each position is sized to a 10% volatility target.

Benchmarks: SPY, equal-weight sectors, and 60/40 SPY/IEF.

## Key results (Mar 2007 – Nov 2026, net of 10bp per unit of turnover, run on 2026-11-27)
| | CAGR | Vol | Sharpe | Sortino | Max drawdown | Monthly turnover |
|---|---|---|---|---|---|---|
| Sector momentum (top 3) | 9.9% | 15.4% | 0.60 | 0.80 | −41.4% | 42% |
| Equal-weight 9 sectors | 10.1% | 15.2% | 0.61 | 0.82 | −49.2% | 3% |
| SPY | 10.6% | 15.4% | 0.64 | 0.87 | −50.8% | 0% |
| Trend following (8 assets) | 2.9% | 5.8% | 0.26 | 0.40 | −16.0% | 22% |
| 60/40 SPY/IEF | 7.9% | 9.5% | 0.69 | 0.92 | −29.5% | 2% |

- **Neither strategy beat SPY on a risk-adjusted basis, and neither has significant alpha after factors.** Sector momentum: alpha −0.9%/yr (t = −0.61), market beta 0.95, momentum loading 0.27 (t = 6.09), R² 0.84. Trend following: alpha +1.0%/yr (t = 0.74), momentum loading 0.16 (t = 5.10), R² 0.20. Their returns are explained by known factors.
- **Where they earn their keep is drawdowns.** Sector momentum cut the maximum drawdown from −51% to −41%. Trend following made **+15.4% in 2008** while SPY lost 36.8%, and +5.9% in 2022 while 60/40 lost 16.7%. Its correlation to SPY is −0.10, so it works as a diversifier rather than a return engine.

![Growth of $1, net of costs](output/equity_curves.png)

## Methodology
- **Data:** daily adjusted prices from Yahoo Finance via `yfinance`, resampled to month-end. Factor returns come from the [Kenneth French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) (5 factors 2x3 and momentum).
- **No look-ahead:** weights are set using data up to month-end t and earn returns in month t+1. A test enforces this.
- **Costs:** 10bp × turnover (the sum of absolute weight changes) each rebalance.
- **Metrics:** CAGR, annualized vol, Sharpe, Sortino, maximum drawdown, Calmar ratio, turnover, and returns in crisis periods.
- **Attribution:** OLS of monthly excess returns on Mkt-RF, SMB, HML, RMW, CMA and MOM, with Newey-West (HAC) t-statistics.

## Project structure
```
run.py             runs both strategies and benchmarks, factor regressions, outputs
bt/engine.py       backtest engine, metrics, regression
bt/data.py         price and factor download and cache
tests/test_bt.py   6 tests (no look-ahead, turnover, costs, drawdown, weights, regression)
output/            backtest_results.xlsx and equity_curves.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py     # writes output/backtest_results.xlsx and output/equity_curves.png
pytest -q         # 6 tests
```

## Tech stack
Python 3.11+, pandas, NumPy, statsmodels (OLS with HAC errors), yfinance, matplotlib, openpyxl.

## Limitations and next steps
- ETF histories start around 2006, so the sample covers one full cycle plus 2020–2022. The last month is partial (prices through 2026-11-19).
- Costs are a flat 10bp, with no market impact or borrowing cost for shorts.
- Next steps: stock-level momentum with a crash-protection overlay (volatility scaling), and a longer history using futures data for trend following.
