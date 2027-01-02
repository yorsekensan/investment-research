import plotly.graph_objects as go
import streamlit as st

from analytics.halving_backtest import HALVINGS, build_signal_history, summarize_signals
from analytics.portfolio_simulation import run_portfolio_simulation
from data_providers.coinmetrics_price_history import (
    SOURCE, HistoricalPriceError, fetch_btc_price_history,
)

st.title("Halving Cycle & Strategy Validation")
st.caption(
    "Historical BTC research lab: signal outcome diagnostics plus cost-aware portfolio simulations. "
    "All results are historical simulations, not forecasts or live trading instructions."
)
st.info(
    "Price source: Coin Metrics Community PriceUSD (daily USD reference close). "
    "The Technical page separately uses Binance BTCUSDT candles (USDT-quoted exchange prices); "
    "the two price bases are not interchangeable and exact signal parity is not claimed. "
    "Execution is approximated at the next available daily close after a signal. "
    "This is not exchange OHLCV and cannot model intraday fills."
)

@st.cache_data(ttl=21600, show_spinner=False)
def load_history():
    return fetch_btc_price_history()

try:
    with st.spinner("Loading and validating long-history BTC daily prices..."):
        prices, retrieved_at = load_history()
    history = build_signal_history(prices)
    first, last = history["time"].min(), history["time"].max()
    st.caption(
        f"Source: {SOURCE} · Retrieved: {retrieved_at:%Y-%m-%d %H:%M UTC} · "
        f"Coverage: {first:%Y-%m-%d} to {last:%Y-%m-%d} · "
        f"{len(history):,} valid daily observations"
    )

    st.header("Portfolio simulation")
    st.write(
        "Compare three transparent baselines over the same eligible history: "
        "lump-sum Buy & Hold, monthly DCA, and a long/cash strategy driven by the terminal's "
        "BUY / WAIT / REDUCE signals."
    )
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        initial_capital = st.number_input("Initial capital (USD)", min_value=100.0, max_value=10000000.0,
                                          value=10000.0, step=1000.0)
    with c2:
        monthly_contribution = st.number_input("Monthly DCA (USD)", min_value=0.0, max_value=1000000.0,
                                               value=100.0, step=25.0)
    with c3:
        fee_bps = st.number_input("Fee per side (bps)", min_value=0.0, max_value=500.0,
                                  value=10.0, step=1.0)
    with c4:
        slippage_bps = st.number_input("Slippage per side (bps)", min_value=0.0, max_value=500.0,
                                       value=10.0, step=1.0)

    curve, simulation_summary, assumptions = run_portfolio_simulation(
        history,
        initial_capital=float(initial_capital),
        monthly_contribution=float(monthly_contribution),
        fee_bps=float(fee_bps),
        slippage_bps=float(slippage_bps),
    )
    st.caption(
        f"Simulation window: {assumptions['start']:%Y-%m-%d} to {assumptions['end']:%Y-%m-%d} · "
        f"{assumptions['observations']:,} observations · "
        f"Combined estimated trading cost: {assumptions['combined_cost_bps_per_side']:.1f} bps per side"
    )
    display = simulation_summary.copy()
    percent_cols = ["total_return_pct", "cagr_pct", "max_drawdown_pct",
                    "annualized_volatility_pct", "time_in_btc_pct", "money_weighted_irr_pct"]
    money_cols = ["ending_value_usd", "estimated_cost_usd", "total_contributed_usd"]
    for column in percent_cols:
        display[column] = display[column].map(lambda value: "—" if value != value else f"{value:,.2f}%")
    for column in money_cols:
        display[column] = display[column].map(lambda value: f"${value:,.2f}")
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.caption(
        "DCA starts with zero initial capital and invests only the selected monthly contributions; "
        "the Initial capital input applies to Buy & Hold and Signal Strategy, not DCA. "
        "DCA is evaluated using money-weighted IRR (XIRR) because it has external monthly cash flows; "
        "CAGR and simple total return are intentionally omitted for DCA. Sharpe assumes a 0% risk-free rate. "
        "Time in BTC is the percentage of observations with any BTC units held, not a capital-weighted exposure measure."
    )

    figure = go.Figure()
    for strategy in ("Buy & Hold", "Monthly DCA", "Signal Strategy"):
        figure.add_trace(go.Scatter(x=curve["time"], y=curve[strategy], mode="lines", name=strategy))
    figure.update_layout(height=470, yaxis_title="Portfolio value (USD)", xaxis_title="UTC date",
                         legend_orientation="h")
    st.plotly_chart(figure, use_container_width=True)

    with st.expander("Simulation assumptions and limitations", expanded=False):
        st.markdown("""
- **Buy & Hold:** invest the initial capital at the first eligible daily close and hold BTC.
- **Monthly DCA:** contribute the selected USD amount on the first available observation of each calendar month and buy BTC.
- **Signal Strategy:** start in cash; BUY moves fully into BTC, REDUCE moves fully to cash, and WAIT preserves the previous position.
- **No look-ahead:** a signal calculated from completed close t is executed at the next available daily close, never at the signal close.
- **Costs:** fee and slippage are configurable and charged on each buy/sell notional. Defaults are illustrative assumptions, not verified exchange tariffs.
- **Price data:** Coin Metrics PriceUSD is a daily USD reference close, not exchange OHLCV. The Technical page uses Binance Spot BTCUSDT, a USDT-quoted exchange market. Provider, quote currency and close construction differ, so indicator values/signals can diverge; do not treat the two series as interchangeable. Execution price is therefore a close-based approximation.
- **Risk metrics:** Sharpe uses a 0% risk-free assumption; volatility and drawdown use daily marked-to-market portfolio values.
- **DCA:** money-weighted XIRR accounts for monthly contributions. It is not directly comparable to lump-sum CAGR without considering cash-flow timing.
- **Not included:** taxes, custody costs, funding, market impact, intraday execution, partial fills, deposits for the signal strategy, or point-in-time ETF/macro/on-chain/mining histories.
- **Interpretation:** this is a first baseline simulation, not proof of future profitability. Strategy parameters are not optimized on the test period.
""")
    st.divider()
    st.header("Halving-cycle signal diagnostics")
    cycle_summary = summarize_signals(history)
    st.dataframe(cycle_summary, use_container_width=True, hide_index=True)
    st.caption(
        "Positive BUY outcome means BTC was higher after the stated horizon. "
        "For REDUCE, negative forward return is the desired downside-avoidance outcome. "
        "Sample counts are shown to prevent over-reading small samples."
    )

    st.subheader("Cycle phase breakdown (including pre-halving year)")
    phase_summary = summarize_signals(
        history[history["halving_cycle"] != "Outside halving study"], "cycle_phase"
    )
    st.dataframe(phase_summary, use_container_width=True, hide_index=True)

    st.subheader("BTC price and historical signals")
    price_figure = go.Figure()
    price_figure.add_trace(go.Scatter(x=history["time"], y=history["close"],
                                      name="BTC PriceUSD", mode="lines"))
    buys = history[history["action"] == "BUY"]
    reduces = history[history["action"] == "REDUCE"]
    price_figure.add_trace(go.Scatter(x=buys["time"], y=buys["close"], name="BUY",
                                      mode="markers", marker=dict(symbol="triangle-up", size=8)))
    price_figure.add_trace(go.Scatter(x=reduces["time"], y=reduces["close"], name="REDUCE",
                                      mode="markers", marker=dict(symbol="triangle-down", size=8)))
    for label, date in HALVINGS:
        price_figure.add_vline(x=date, line_dash="dash", opacity=0.45,
                               annotation_text=label, annotation_position="top")
    price_figure.update_layout(height=520, yaxis_type="log", xaxis_title="UTC date",
                               yaxis_title="USD (log scale)", legend_orientation="h")
    st.plotly_chart(price_figure, use_container_width=True)

    with st.expander("Signal methodology", expanded=False):
        st.markdown("""
- **Regime:** Bull when close > MA200 and MA50 > MA200; Bear when close < MA200 and MA50 < MA200; otherwise Neutral.
- **BUY:** Bull regime + EMA13 > EMA21 + Stoch RSI %K crosses up through 20.
- **REDUCE:** Bear regime + EMA13 < EMA21 + Stoch RSI %K crosses down through 80. This is a research label, not a sell instruction.
- **Indicators:** close-based MA50/200, EMA13/21 and Stoch RSI(5,5,3,3), using only data available at that daily observation.
- **Forward returns:** begin at the next daily observation after signal generation; 30/90/180-observation horizons.
- **Cycle boundaries:** halving dates 28 Nov 2012, 9 Jul 2016, 11 May 2020 and 20 Apr 2024. The current cycle is incomplete.
- Coin Metrics PriceUSD is a daily USD reference close. Historical provider coverage and methodology may differ from modern exchange candles.
""")
    with st.expander("Recent signal history", expanded=False):
        st.dataframe(
            history[["time", "close", "halving_cycle", "cycle_phase", "regime", "action",
                     "forward_return_30d", "forward_return_90d", "forward_return_180d"]].tail(500),
            use_container_width=True, hide_index=True,
        )
except HistoricalPriceError as exc:
    st.error(f"Historical BTC price data unavailable: {exc}")
    st.caption("No fallback or synthetic price history is substituted.")
except (ValueError, KeyError) as exc:
    st.error(f"Unable to calculate historical validation safely: {exc}")
