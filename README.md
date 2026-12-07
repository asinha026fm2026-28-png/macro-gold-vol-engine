# 🪙 Macro Gold (XAU) & USD Volatility Regime Terminal

A quantitative cross-asset analytics dashboard tracking **Gold Futures (`GC=F`)**, the **US Dollar Index (`DX-Y.NYB`)**, and **US 10-Year Treasury Yields (`^TNX`)**.

## Key Features
- **Realized Volatility Regimes:** Classifies market conditions into *Low-Vol Compression*, *Normal*, and *High-Vol Stress* using rolling annualized standard deviation of log returns.
- **Cross-Asset Rolling Correlations:** Tracks time-varying sensitivity between Gold, DXY, and US 10Y Treasury yield changes.
- **Drawdown & Stress Analytics:** Monitors peak-to-trough gold drawdowns alongside daily return metrics.

## Quickstart
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py