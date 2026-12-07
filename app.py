import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.analytics import compute_regime_metrics, fetch_macro_data

st.set_page_config(
    page_title="Macro Gold & USD Regime Terminal",
    page_icon="🪙",
    layout="wide",
)

st.title("🪙 Macro Gold (XAU) & USD Volatility Regime Terminal")
st.caption("Quantitative cross-asset tracker for Gold Futures, DXY, and US 10Y Yields")

# Sidebar controls
with st.sidebar:
    st.header("Parameters")
    period = st.selectbox("Lookback Period", ["6mo", "1y", "2y", "5y"], index=2)
    window = st.slider("Rolling Window (Trading Days)", min_value=10, max_value=63, value=21)
    st.markdown("---")
    st.markdown("**Regime Logic**")
    st.markdown(
        "- **High-Vol Stress:** > 1.25× median vol\n"
        "- **Low-Vol Compression:** < 0.85× median vol"
    )


@st.cache_data(ttl=900)
def load_data(p: str, w: int):
    raw = fetch_macro_data(period=p)
    return compute_regime_metrics(raw, window=w)


df = load_data(period, window)
latest = df.iloc[-1]
prev = df.iloc[-2]

# Top KPI strip
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Gold (GC=F)", f"${latest['Gold']:,.2f}", f"{(latest['Gold']/prev['Gold'] - 1)*100:+.2f}%")
c2.metric("DXY Index", f"{latest['DXY']:.2f}", f"{(latest['DXY']/prev['DXY'] - 1)*100:+.2f}%")
c3.metric("US 10Y Yield", f"{latest['US10Y']:.2f}%", f"{latest['US10Y_Diff']:+.2f} bps")
c4.metric(f"{window}D Gold Vol", f"{latest['Gold_Vol']:.1f}%", latest["Regime"])
c5.metric(f"{window}D Gold/DXY Corr", f"{latest['Corr_Gold_DXY']:.2f}")

# Multi-panel Plotly chart with dual y-axis on Row 1
fig = make_subplots(
    rows=3,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.07,
    row_heights=[0.45, 0.28, 0.27],
    specs=[
        [{"secondary_y": True}],
        [{"secondary_y": False}],
        [{"secondary_y": False}],
    ],
    subplot_titles=(
        "Gold Price ($) vs. DXY Index (Dual Axis)",
        f"Annualized Realized Volatility ({window}D Rolling %)",
        f"Rolling Cross-Asset Correlation ({window}D)",
    ),
)

# Row 1: Gold (Left Axis) & DXY (Right Axis)
fig.add_trace(
    go.Scatter(x=df.index, y=df["Gold"], name="Gold ($)", line=dict(color="#F59E0B", width=2.2)),
    row=1,
    col=1,
    secondary_y=False,
)
fig.add_trace(
    go.Scatter(x=df.index, y=df["DXY"], name="DXY", line=dict(color="#38BDF8", width=1.6, dash="dot")),
    row=1,
    col=1,
    secondary_y=True,
)
fig.update_yaxes(title_text="Gold ($)", secondary_y=False, row=1, col=1)
fig.update_yaxes(title_text="DXY", secondary_y=True, row=1, col=1)

# Row 2: Volatility
fig.add_trace(
    go.Scatter(x=df.index, y=df["Gold_Vol"], name="Gold Vol %", line=dict(color="#F97316", width=1.8)),
    row=2,
    col=1,
)
fig.add_trace(
    go.Scatter(x=df.index, y=df["DXY_Vol"], name="DXY Vol %", line=dict(color="#94A3B8", width=1.2)),
    row=2,
    col=1,
)
fig.update_yaxes(title_text="Ann. Vol (%)", row=2, col=1)

# Row 3: Correlations
fig.add_trace(
    go.Scatter(x=df.index, y=df["Corr_Gold_DXY"], name="Corr(Gold, DXY)", line=dict(color="#EF4444", width=1.6)),
    row=3,
    col=1,
)
fig.add_trace(
    go.Scatter(x=df.index, y=df["Corr_Gold_US10Y"], name="Corr(Gold, US10Y)", line=dict(color="#10B981", width=1.4)),
    row=3,
    col=1,
)
fig.add_hline(y=0, line_dash="dash", line_color="gray", row=3, col=1)
fig.update_yaxes(title_text="Correlation", row=3, col=1)

fig.update_layout(height=780, template="plotly_dark", hovermode="x unified", margin=dict(t=40, b=20))
st.plotly_chart(fig, width="stretch")

with st.expander("Inspect Latest Quantitative Dataset"):
    st.dataframe(
        df.tail(30).style.format(
            "{:.2f}",
            subset=["Gold", "DXY", "US10Y", "Gold_Vol", "Corr_Gold_DXY", "Gold_Drawdown"],
        ),
        width="stretch",
    )