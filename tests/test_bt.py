import numpy as np
import pandas as pd
from bt import engine as E

IDX = pd.date_range("2010-01-31", periods=60, freq="ME")


def test_no_lookahead():
    rets = pd.DataFrame({"A": np.r_[np.zeros(59), 0.5]}, index=IDX)
    w = pd.DataFrame({"A": np.r_[np.zeros(59), 1.0]}, index=IDX)   # decide to buy only at the last month-end
    assert E.run(w, rets, 0)["gross"].sum() == 0                   # can't earn the return it just saw


def test_turnover_buy_and_hold_and_flip():
    rets = pd.DataFrame({"A": 0.01, "B": -0.01}, index=IDX)
    r = E.run(pd.DataFrame({"A": 1.0, "B": 0.0}, index=IDX), rets, 0)
    assert abs(r["turnover"].iloc[0] - 1) < 1e-12 and r["turnover"].iloc[1:].abs().max() < 1e-12
    flip = pd.DataFrame({"A": np.tile([1.0, 0.0], 30), "B": np.tile([0.0, 1.0], 30)}, index=IDX)
    assert abs(E.run(flip, rets, 0)["turnover"].iloc[1:].mean() - 2) < 1e-12


def test_costs_reduce_returns():
    rets = pd.DataFrame({"A": 0.01, "B": 0.0}, index=IDX)
    flip = pd.DataFrame({"A": np.tile([1.0, 0.0], 30), "B": np.tile([0.0, 1.0], 30)}, index=IDX)
    assert E.run(flip, rets, 10)["net"].sum() < E.run(flip, rets, 0)["net"].sum()


def test_max_drawdown():
    r = pd.Series([0.1, -0.5, 0.2], index=IDX[:3])
    assert abs(E.stats(r, pd.Series(0.0, index=r.index))["Max drawdown"] + 0.5) < 1e-12


def test_cross_sectional_weights_sum_to_one():
    rng = np.random.default_rng(0)
    px = pd.DataFrame(np.exp(np.cumsum(rng.normal(0, 0.05, (60, 6)), axis=0)), index=IDX, columns=list("ABCDEF"))
    w = E.cross_sectional_momentum(px, top=2).iloc[13:]
    assert np.allclose(w.sum(axis=1), 1) and ((w > 0).sum(axis=1) == 2).all()


def test_factor_regression_recovers_betas():
    rng = np.random.default_rng(1)
    idx = pd.date_range("1990-01-31", periods=400, freq="ME")
    ff = pd.DataFrame(rng.normal(0, 0.04, (400, 6)), index=idx, columns=["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"])
    ff["RF"] = 0.002
    r = ff["RF"] + 0.001 + 1.2 * ff["Mkt-RF"] + 0.5 * ff["MOM"] + rng.normal(0, 0.005, 400)
    tab, r2 = E.factor_regression(r, ff)
    assert abs(tab.loc["Mkt-RF", "coef"] - 1.2) < 0.03 and abs(tab.loc["MOM", "coef"] - 0.5) < 0.03
    assert abs(tab.loc["Alpha (annualized)", "coef"] - 0.012) < 0.01
