import numpy as np
import pandas as pd
import yfinance as yf


TICKERS = {
    "Gold": "GC=F",
    "DXY": "DX-Y.NYB",
    "US10Y": "^TNX",
}


def fetch_macro_data(period: str = "2y", interval: str = "1d") -> pd.DataFrame:
    """Download and align Close prices for Gold, DXY, and US 10Y Yields."""
    raw = yf.download(
        list(TICKERS.values()),
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False,
    )["Close"]

    inv_map = {v: k for k, v in TICKERS.items()}
    df = raw.rename(columns=inv_map).dropna(how="all").ffill().dropna()
    return df


def compute_regime_metrics(df: pd.DataFrame, window: int = 21) -> pd.DataFrame:
    """Calculate log returns, annualized realized vol, rolling correlation, and drawdown."""
    out = df.copy()

    # Daily log returns
    out["Gold_Ret"] = np.log(out["Gold"] / out["Gold"].shift(1))
    out["DXY_Ret"] = np.log(out["DXY"] / out["DXY"].shift(1))
    out["US10Y_Diff"] = out["US10Y"].diff()

    # Annualized realized volatility (252 trading days)
    out["Gold_Vol"] = out["Gold_Ret"].rolling(window).std() * np.sqrt(252) * 100
    out["DXY_Vol"] = out["DXY_Ret"].rolling(window).std() * np.sqrt(252) * 100

    # Rolling correlation: Gold vs DXY & Gold vs US10Y
    out["Corr_Gold_DXY"] = out["Gold_Ret"].rolling(window).corr(out["DXY_Ret"])
    out["Corr_Gold_US10Y"] = out["Gold_Ret"].rolling(window).corr(out["US10Y_Diff"])

    # Gold cumulative drawdown (%)
    rolling_peak = out["Gold"].cummax()
    out["Gold_Drawdown"] = ((out["Gold"] - rolling_peak) / rolling_peak) * 100

    # Volatility regime classification
    vol_median = out["Gold_Vol"].median()
    out["Regime"] = np.where(
        out["Gold_Vol"] > vol_median * 1.25,
        "High-Vol Stress",
        np.where(out["Gold_Vol"] < vol_median * 0.85, "Low-Vol Compression", "Normal"),
    )
    return out.dropna()