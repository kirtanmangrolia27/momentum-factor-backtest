# Momentum & factor attribution – study guide

**Momentum:** assets that went up over the past 3–12 months tend to keep going up for a while. Two kinds:
- *Cross-sectional:* rank assets against each other and buy the winners (sector rotation here). Uses 12-1: skip the latest month because one-month returns tend to reverse.
- *Time-series (trend):* look at each asset on its own, long if its own trend is up and short if down. Works across asset classes and tends to pay off in long crises (2008, 2022).

**Backtest hygiene (what interviewers probe)**
- *Look-ahead bias:* weights chosen at month-end t only earn month t+1's return (there's a test for this).
- *Survivorship bias:* avoided by using ETFs that existed for the whole sample instead of today's index members.
- *Costs:* turnover × 10bp. Sector momentum trades ~42% of the book per month.
- *Overfitting:* standard parameters (12-1, top 3, 10% vol) were used, not tuned to the data.

**Fama-French factors:** Mkt-RF (market), SMB (small minus big), HML (value), RMW (profitability), CMA (conservative investment), MOM (momentum). Regress the strategy's excess return on them. **Alpha** = the intercept, i.e. return not explained by factor exposure. Newey-West standard errors correct for autocorrelation.

**Performance stats:** Sharpe = excess return / vol. Sortino uses only downside vol. Max drawdown = worst peak-to-trough fall. Calmar = CAGR / |max DD|.

**Talking points**
- The headline result is "no significant alpha", and saying that is a strength: it shows I test strategies rather than sell them.
- Sector momentum is basically beta plus a momentum tilt, which you can buy cheaply.
- Trend following's value is crisis protection (+15% in 2008) and negative correlation to equities.

**Likely questions**
- *Why might momentum work?* Under-reaction to news, herding, slow-moving capital.
- *When does momentum crash?* Sharp market rebounds after a fall (2009), when beaten-down losers rally.
- *Sharpe 0.6 vs 0.64, is that different?* Not meaningfully over 20 years; the standard error on a Sharpe ratio is about √(1/years) ≈ 0.22.
