"""Backtest two momentum strategies on ETFs with costs, then attribute returns to Fama-French factors.
python run.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from bt.data import french_factors, monthly_prices
from bt import engine as E

COST = 10.0   # bps per unit of turnover
ff = french_factors()
rf = ff["RF"]

# ---------- Strategy 1: sector rotation (cross-sectional 12-1 momentum, top 3 of 9 SPDR sectors) ----------
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
spx = monthly_prices(SECTORS + ["SPY"])
srets = spx.pct_change()
w_sec = E.cross_sectional_momentum(spx[SECTORS])
sec = E.run(w_sec, srets[SECTORS], COST)
ew = E.run(pd.DataFrame(1 / 9, index=spx.index, columns=SECTORS), srets[SECTORS], COST)

# ---------- Strategy 2: multi-asset time-series momentum (trend following, 10% vol target per asset) ----------
ASSETS = ["SPY", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "VNQ"]
apx = monthly_prices(ASSETS)
apx = apx.loc[apx.dropna().index[0]:]
arets = apx.pct_change()
w_ts = E.time_series_momentum(apx, rf)
ts = E.run(w_ts, arets, COST)
sixty40 = E.run(pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=apx.index), arets[["SPY", "IEF"]], COST)

start = max(sec.index[13], ts.index[13])          # first month every strategy has a full signal
series = {"Sector momentum (top 3)": sec["net"], "Equal-weight 9 sectors": ew["net"], "SPY": srets["SPY"],
          "Trend following (8 assets)": ts["net"], "60/40 SPY/IEF": sixty40["net"]}
series = {k: v.loc[start:] for k, v in series.items()}
perf = pd.DataFrame({k: E.stats(v, rf) for k, v in series.items()}).T
perf["Avg monthly turnover"] = [sec["turnover"].loc[start:].mean(), ew["turnover"].loc[start:].mean(), 0,
                                ts["turnover"].loc[start:].mean(), sixty40["turnover"].loc[start:].mean()]
print(f"Backtest {start.date()} to {spx.index[-1].date()}, net of {COST:.0f}bp per unit turnover\n")
print(perf[["CAGR", "Volatility", "Sharpe", "Sortino", "Max drawdown", "Calmar", "Avg monthly turnover"]].round(3).to_string())
print(f"\nCorrelation of trend following with SPY: {series['Trend following (8 assets)'].corr(series['SPY']):.2f}")
crisis = {"2008 (GFC)": ("2008-01", "2008-12"), "2020 Feb-Mar (COVID)": ("2020-02", "2020-03"), "2022 (rates)": ("2022-01", "2022-12")}
cr = pd.DataFrame({k: {n: (1 + s.loc[a:b]).prod() - 1 for n, s in series.items()} for k, (a, b) in crisis.items()})
print("\nCrisis-period returns\n" + cr.round(3).to_string())

regs = {}
for name in ["Sector momentum (top 3)", "Trend following (8 assets)"]:
    tab, r2 = E.factor_regression(series[name], ff)
    regs[name] = (tab, r2)
    print(f"\nFama-French 5 + momentum regression: {name} (R² {r2:.2f}, Newey-West t-stats)\n" + tab.round(3).to_string())

with pd.ExcelWriter("output/backtest_results.xlsx", engine="openpyxl") as xw:
    perf.to_excel(xw, sheet_name="Performance"); cr.to_excel(xw, sheet_name="Crisis returns")
    for name, (tab, r2) in regs.items():
        tab.assign(R2=r2).to_excel(xw, sheet_name=("FF " + name)[:31])
    pd.DataFrame(series).to_excel(xw, sheet_name="Monthly returns")
    w_sec.loc[start:].to_excel(xw, sheet_name="Sector weights"); w_ts.loc[start:].to_excel(xw, sheet_name="Trend weights")

fig, ax = plt.subplots(figsize=(9, 4.5))
for k, v in series.items():
    ax.plot((1 + v).cumprod(), lw=1.2 if "momentum" in k.lower() or "Trend" in k else 0.8, label=k)
ax.set_yscale("log"); ax.set_title("Growth of $1 (net of costs, log scale)"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("output/equity_curves.png", dpi=150)
print("\nWrote output/backtest_results.xlsx and output/equity_curves.png")
