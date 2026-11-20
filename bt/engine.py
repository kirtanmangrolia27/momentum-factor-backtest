"""Monthly backtest engine: signals -> lagged weights -> returns net of trading costs -> performance stats."""
import numpy as np
import pandas as pd
import statsmodels.api as sm


def run(weights: pd.DataFrame, rets: pd.DataFrame, cost_bps=10.0) -> pd.DataFrame:
    """weights.loc[t] is decided with data up to month-end t and earns rets.loc[t+1] (no look-ahead).
    Turnover at each rebalance = sum |new target - last month's holdings after they drifted with prices|."""
    W, R = weights.fillna(0).values, rets.fillna(0).values
    n = len(W)
    gross, turnover = np.zeros(n), np.zeros(n)
    held = np.zeros(W.shape[1])                       # weights held going into month t
    for t in range(n):
        gross[t] = held @ R[t]
        drifted = held * (1 + R[t]) / (1 + gross[t]) if abs(1 + gross[t]) > 1e-12 else held
        turnover[t] = np.abs(W[t] - drifted).sum()
        held = W[t]
    cost = np.r_[0, turnover[:-1]] * cost_bps / 1e4   # trade at end of t, cost hits month t+1's return
    return pd.DataFrame({"gross": gross, "net": gross - cost, "turnover": turnover}, index=weights.index)


def stats(r: pd.Series, rf: pd.Series) -> dict:
    r = r.dropna(); rf = rf.reindex(r.index).fillna(0)
    ex = r - rf
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    yrs = len(r) / 12
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    down = ex[ex < 0].std() * np.sqrt(12)
    return {"CAGR": cagr, "Volatility": r.std() * np.sqrt(12), "Sharpe": ex.mean() / ex.std() * np.sqrt(12),
            "Sortino": ex.mean() * 12 / down if down > 0 else np.nan, "Max drawdown": dd.min(),
            "Calmar": cagr / abs(dd.min()) if dd.min() < 0 else np.nan, "Hit rate": (r > 0).mean(),
            "Best month": r.max(), "Worst month": r.min(), "Months": len(r)}


def factor_regression(r: pd.Series, ff: pd.DataFrame, factors=("Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM")):
    """Regress excess returns on Fama-French 5 + momentum; Newey-West (HAC, 6 lags) standard errors."""
    d = pd.concat([r.rename("r"), ff], axis=1, join="inner").dropna()
    y = d["r"] - d["RF"]
    X = sm.add_constant(d[list(factors)])
    m = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    out = pd.DataFrame({"coef": m.params, "t-stat": m.tvalues, "p-value": m.pvalues})
    out.loc["const", "coef"] *= 12          # annualized alpha
    out = out.rename(index={"const": "Alpha (annualized)"})
    return out, m.rsquared


def cross_sectional_momentum(px: pd.DataFrame, lookback=12, skip=1, top=3) -> pd.DataFrame:
    """12-1 momentum: rank on return from t-12 to t-1 (skip the most recent month, which tends to reverse)."""
    mom = px.shift(skip) / px.shift(lookback) - 1
    rank = mom.rank(axis=1, ascending=False)
    w = (rank <= top).astype(float)
    w = w.div(w.sum(axis=1), axis=0)
    return w.where(mom.notna().sum(axis=1) >= top, 0).fillna(0)


def time_series_momentum(px: pd.DataFrame, rf_monthly: pd.Series, lookback=12, vol_target=0.10, vol_window=12, max_lev=2.0):
    """Moskowitz-Ooi-Pedersen style trend following: long assets with positive 12m excess return, short negative,
    each scaled to a 10% annualized vol target, then averaged across assets."""
    rets = px.pct_change()
    rf_cum = (1 + rf_monthly.reindex(px.index).fillna(0)).rolling(lookback).apply(np.prod, raw=True) - 1
    excess_12m = px / px.shift(lookback) - 1 - rf_cum.values[:, None]
    sign = np.sign(excess_12m)
    vol = rets.rolling(vol_window).std() * np.sqrt(12)
    w = (sign * (vol_target / vol)).clip(-max_lev, max_lev)
    n = w.notna().sum(axis=1).replace(0, np.nan)
    return w.div(n, axis=0).fillna(0)
