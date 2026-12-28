import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Historical Backtest", page_icon="🔬", layout="wide")
st.title("🔬 Historical Regime Backtest")
st.caption("Historical indicator/regime reconstruction. This is not a portfolio return backtest and does not model execution, fees, dividends or slippage.")

ASSET_CONFIG = {
    "BBCA.JK": {"label": "BBCA", "macro": ["^TNX"], "mode": "inverse", "benchmark": "^JKSE", "kind": "standard"},
    "ADRO.JK": {"label": "ADRO", "macro": ["IDR=X"], "mode": "direct", "benchmark": "^JKSE", "kind": "standard"},
    "PACK.JK": {"label": "PACK", "macro": ["IDR=X"], "mode": "direct", "benchmark": "^JKSE", "kind": "standard"},
    "FORU.JK": {"label": "FORU", "macro": ["IDR=X"], "mode": "direct", "benchmark": "^JKSE", "kind": "transitional"},
    "DOOH.JK": {"label": "DOOH", "macro": ["^TNX"], "mode": "inverse", "benchmark": "^JKSE", "kind": "transitional"},
    "BTC-USD": {"label": "Bitcoin", "macro": ["DX-Y.NYB"], "mode": "inverse", "benchmark": "^GSPC", "kind": "standard"},
    "GC=F": {"label": "Gold", "macro": ["DX-Y.NYB", "^TNX"], "mode": "inverse", "benchmark": None, "kind": "gold"},
}
PERIODS = {"1Y": "1y", "2Y": "2y", "3Y": "3y", "5Y": "5y", "Max": "max"}

with st.expander("How to interpret this simulation"):
    st.markdown("""
    - **Standard assets:** 200-day trend (30), macro overlay (25), relative strength (20), 50-day trend (10), MACD (10), RSI (5).
    - **Gold:** 200-day trend (30), DXY (25), US 10-year yield (20), 50-day trend (10), MACD (10), RSI (5).
    - **Transitional assets:** macro (25), OBV (20), relative strength (20), 50-day trend (15), MACD (15), RSI (5).
    - Regimes: **Bull ≥70**, **Neutral 31–69**, **Bear ≤30**. Missing data is not silently treated as a negative signal.
    - Yahoo Finance data can be revised, delayed or incomplete. Compare results with the live asset matrix; this page is a historical indicator reconstruction.
    """)

c1, c2 = st.columns(2)
with c1:
    ticker = st.selectbox("Asset", list(ASSET_CONFIG), format_func=lambda x: ASSET_CONFIG[x]["label"])
with c2:
    timeframe = st.selectbox("Lookback", list(PERIODS), index=2)
config = ASSET_CONFIG[ticker]

if st.button("▶ Run simulation", type="primary"):
    tickers = list(dict.fromkeys([ticker] + config["macro"] + ([config["benchmark"]] if config["benchmark"] else [])))
    with st.spinner(f"Downloading {timeframe} history for {config['label']}..."):
        try:
            raw = yf.download(tickers, period=PERIODS[timeframe], auto_adjust=True, progress=False, threads=True)
            if raw.empty or "Close" not in raw:
                st.error("Yahoo Finance returned no usable Close-price data.")
                st.stop()
            close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]].rename(columns={"Close": ticker})
            volume = raw["Volume"] if isinstance(raw.columns, pd.MultiIndex) and "Volume" in raw.columns.levels[0] else pd.DataFrame(index=close.index)
            if ticker not in close:
                st.error(f"No price history returned for {ticker}.")
                st.stop()
            df = pd.DataFrame({"Close": close[ticker]})
            df["Volume"] = volume[ticker] if ticker in volume else 0.0
            df = df.dropna(subset=["Close"]).sort_index()
            if len(df) < 60:
                st.error("Insufficient price history for this lookback.")
                st.stop()

            df["SMA50"] = df["Close"].rolling(50, min_periods=50).mean()
            df["SMA200"] = df["Close"].rolling(200, min_periods=200).mean()
            delta = df["Close"].diff()
            gain = delta.clip(lower=0).rolling(14).mean()
            loss = (-delta.clip(upper=0)).rolling(14).mean()
            rs = gain / loss.replace(0, np.nan)
            df["RSI"] = 100 - 100 / (1 + rs)
            df.loc[(loss == 0) & (gain > 0), "RSI"] = 100
            df.loc[(loss == 0) & (gain == 0), "RSI"] = 50
            ema_fast = df["Close"].ewm(span=13, adjust=False).mean()
            ema_slow = df["Close"].ewm(span=21, adjust=False).mean()
            df["MACD"] = ema_fast - ema_slow
            df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
            direction = np.sign(df["Close"].diff()).fillna(0)
            df["OBV"] = (direction * df["Volume"].fillna(0)).cumsum()
            df["OBV20"] = df["OBV"].rolling(20).mean()

            def series(symbol):
                if isinstance(raw.columns, pd.MultiIndex) and symbol in raw["Close"].columns:
                    return raw["Close"][symbol].dropna().sort_index()
                return pd.Series(dtype=float)

            macro = {symbol: series(symbol) for symbol in config["macro"]}
            benchmark = series(config["benchmark"]) if config["benchmark"] else pd.Series(dtype=float)
            score = pd.Series(np.nan, index=df.index, dtype=float)
            for dt in df.index:
                cur = df.loc[dt]
                parts = []
                def add_if_ready(condition, weight):
                    if condition is not None and pd.notna(condition):
                        parts.append(weight if bool(condition) else 0)
                if config["kind"] == "transitional":
                    m = macro[config["macro"][0]].loc[:dt]
                    add_if_ready(len(m) >= 50 and (m.iloc[-1] > m.rolling(50).mean().iloc[-1] if config["mode"] == "direct" else m.iloc[-1] < m.rolling(50).mean().iloc[-1]), 25)
                    add_if_ready(pd.notna(cur["OBV20"]) and cur["OBV"] > cur["OBV20"], 20)
                    b = benchmark.loc[:dt]
                    if len(b) >= 20 and df.index.get_loc(dt) >= 19:
                        own = df.loc[:dt, "Close"].iloc[-1] / df.loc[:dt, "Close"].iloc[-20] - 1
                        add_if_ready(own > b.iloc[-1] / b.iloc[-20] - 1, 20)
                    add_if_ready(pd.notna(cur["SMA50"]) and cur["Close"] > cur["SMA50"], 15)
                    add_if_ready(pd.notna(cur["Signal"]) and cur["MACD"] > cur["Signal"], 15)
                    add_if_ready(pd.notna(cur["RSI"]) and cur["RSI"] < 40 and cur["Close"] > cur["SMA50"], 5)
                else:
                    add_if_ready(pd.notna(cur["SMA200"]) and cur["Close"] > cur["SMA200"], 30)
                    if config["kind"] == "gold":
                        for symbol, weight in [(config["macro"][0], 25), (config["macro"][1], 20)]:
                            m = macro[symbol].loc[:dt]
                            add_if_ready(len(m) >= 50 and m.iloc[-1] < m.rolling(50).mean().iloc[-1], weight)
                    else:
                        m = macro[config["macro"][0]].loc[:dt]
                        add_if_ready(len(m) >= 50 and (m.iloc[-1] > m.rolling(50).mean().iloc[-1] if config["mode"] == "direct" else m.iloc[-1] < m.rolling(50).mean().iloc[-1]), 25)
                    if config["benchmark"]:
                        b = benchmark.loc[:dt]
                        if len(b) >= 20 and df.index.get_loc(dt) >= 19:
                            own = df.loc[:dt, "Close"].iloc[-1] / df.loc[:dt, "Close"].iloc[-20] - 1
                            add_if_ready(own > b.iloc[-1] / b.iloc[-20] - 1, 20)
                    add_if_ready(pd.notna(cur["SMA50"]) and cur["Close"] > cur["SMA50"], 10)
                    add_if_ready(pd.notna(cur["Signal"]) and cur["MACD"] > cur["Signal"], 10)
                    add_if_ready(pd.notna(cur["RSI"]) and cur["RSI"] < 40 and cur["Close"] > cur["SMA200"], 5)
                if parts:
                    score.loc[dt] = sum(parts)

            df["Score"] = score
            df["Regime"] = np.select([df["Score"] >= 70, df["Score"] <= 30], ["Bull", "Bear"], default="Neutral")
            df.loc[df["Score"].isna(), "Regime"] = "Insufficient data"
            valid = df[df["Score"].notna()].copy()
            if valid.empty:
                st.error("The selected history does not contain enough aligned data to calculate a score.")
                st.stop()
            previous = valid["Regime"].shift(1)
            shifts = valid[valid["Regime"].ne(previous)].copy()
            st.caption(f"Model: {config['kind'].title()} | Macro: {', '.join(config['macro'])} ({config['mode']}) | Benchmark: {config['benchmark'] or 'None'} | Scored observations: {len(valid):,}")
            m1, m2, m3 = st.columns(3)
            m1.metric("Latest score", f"{valid['Score'].iloc[-1]:.0f}/100")
            m2.metric("Latest regime", valid["Regime"].iloc[-1])
            m3.metric("Last scored date", valid.index[-1].strftime("%d %b %Y"))
            tab1, tab2 = st.tabs(["Regime transitions", "Price and score"])
            with tab1:
                show = shifts[["Close", "Score", "Regime"]].copy()
                show.index = show.index.strftime("%Y-%m-%d")
                st.dataframe(show, use_container_width=True)
                st.download_button("Download transition history (.csv)", show.to_csv().encode("utf-8"), f"{ticker.replace('.', '_')}_regime_shifts.csv", "text/csv")
            with tab2:
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=valid.index, y=valid["Close"], name="Adjusted close", line=dict(color="#9AA4B2")))
                for regime, color in [("Bull", "#2ECC71"), ("Neutral", "#BDC3C7"), ("Bear", "#E74C3C")]:
                    part = valid[valid["Regime"] == regime]
                    fig.add_trace(go.Scatter(x=part.index, y=part["Close"], mode="markers", name=regime, marker=dict(color=color, size=5)))
                fig.update_layout(template="plotly_dark", height=500, title=f"{config['label']} historical regime")
                st.plotly_chart(fig, use_container_width=True)
                score_fig = go.Figure(go.Scatter(x=valid.index, y=valid["Score"], name="Conviction score"))
                score_fig.add_hline(y=70, line_dash="dash")
                score_fig.add_hline(y=30, line_dash="dash")
                score_fig.update_layout(template="plotly_dark", height=280, yaxis=dict(range=[0, 100]))
                st.plotly_chart(score_fig, use_container_width=True)
        except Exception as exc:
            st.error(f"Simulation failed: {exc}")
            st.exception(exc)
else:
    st.info("Choose an asset and lookback, then run the simulation. The asset-specific macro overlay and benchmark are selected automatically.")
