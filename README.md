# Momentum Strategy Backtester with Fama-French Factor Attribution

A monthly backtesting engine (no look-ahead, turnover-based trading costs) used to test two classic momentum strategies on ETFs, then check whether they produce real alpha with a Fama-French 5-factor + momentum regression (Ken French data library, Newey-West t-stats).

1. **Sector rotation:** each month hold the top 3 of the 9 original SPDR sector ETFs ranked by 12-1 month momentum.
2. **Trend following (time-series momentum):** long or short 8 asset-class ETFs (US/intl/EM equity, long and intermediate Treasuries, gold, commodities, REITs) by the sign of their 12-month excess return, each sized to a 10% vol target.

Benchmarks: SPY, equal-weight sectors, 60/40.

```bash
pip install -r requirements.txt
python run.py     # writes output/backtest_results.xlsx and output/equity_curves.png
pytest -q         # 6 tests (no look-ahead, turnover, costs, drawdown, weights, regression)
```

## Results (Mar 2007 – Nov 2026, net of 10bp per unit turnover)
| | CAGR | Vol | Sharpe | Max DD |
|---|---|---|---|---|
| Sector momentum | 9.9% | 15.4% | 0.60 | −41% |
| Equal-weight sectors | 10.1% | 15.2% | 0.61 | −49% |
| SPY | 10.6% | 15.4% | 0.64 | −51% |
| Trend following | 2.9% | 5.8% | 0.26 | −16% |
| 60/40 | 7.9% | 9.5% | 0.69 | −30% |

**What I found (honestly):**
- Neither strategy beat SPY on a risk-adjusted basis over this period, and neither has statistically significant alpha after factors (sector momentum α −0.9%/yr, t = −0.6; trend α +1.0%/yr, t = 0.7). Their returns are explained by known factors: sector momentum is mostly market beta (0.95) plus momentum (0.27, t = 6.1).
- Where they earn their keep is drawdowns. Sector momentum cut the max drawdown from −51% to −41%. Trend following made +15.4% in 2008 while SPY lost 36.8%, gained 5.9% in 2022 while 60/40 lost 16.7%, and has −0.10 correlation to SPY, which makes it a diversifier rather than a return engine.
- The last month is partial (data through 2026-11-19).
