from pathlib import Path
import pandas as pd
import yfinance as yf

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)


def _french_monthly(fname):
    """Parse a Ken French CSV: header notes, then a monthly block (YYYYMM rows), then an annual block."""
    lines = (DATA / fname).read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(","))   # first header row
    header = [h.strip() for h in lines[start].split(",")]
    rows = []
    for l in lines[start + 1:]:
        parts = [p.strip() for p in l.split(",")]
        if len(parts[0]) != 6 or not parts[0].isdigit():
            break
        rows.append(parts)
    df = pd.DataFrame(rows, columns=["date"] + header[1:]).set_index("date").astype(float) / 100
    df.index = pd.to_datetime(df.index, format="%Y%m") + pd.offsets.MonthEnd(0)
    return df


def french_factors() -> pd.DataFrame:
    ff = _french_monthly("F-F_Research_Data_5_Factors_2x3.csv")
    mom = _french_monthly("F-F_Momentum_Factor.csv")
    mom.columns = ["MOM"]
    return ff.join(mom, how="inner")


def monthly_prices(tickers, start="1999-01-01", refresh=False) -> pd.DataFrame:
    path = DATA / f"monthly_{'_'.join(sorted(tickers))}.csv"
    if refresh or not path.exists():
        px = yf.download(list(tickers), start=start, auto_adjust=True, progress=False, interval="1d")["Close"]
        px.resample("ME").last().to_csv(path)
    return pd.read_csv(path, index_col=0, parse_dates=True)[list(tickers)]
