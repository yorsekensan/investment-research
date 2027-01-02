"""Cost-aware BTC portfolio simulations using validated daily PriceUSD history.

Execution uses the next available daily observation after a completed-close signal.
This is a close-only research approximation, not an exchange-fill simulation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _validate_history(history: pd.DataFrame) -> pd.DataFrame:
    required = {"time", "close", "action"}
    if not required.issubset(history.columns):
        raise ValueError(f"history must contain {sorted(required)}")
    data = history[["time", "close", "action"]].copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    data["close"] = pd.to_numeric(data["close"], errors="coerce")
    if data[["time", "close", "action"]].isna().any().any():
        raise ValueError("Simulation history contains missing time, close or action values.")
    if not np.isfinite(data["close"].to_numpy(dtype=float)).all() or (data["close"] <= 0).any():
        raise ValueError("Simulation prices must be finite and positive.")
    data = data.sort_values("time").reset_index(drop=True)
    if data["time"].duplicated().any():
        raise ValueError("Simulation history contains duplicate timestamps.")
    if not data["action"].isin(["BUY", "WAIT", "REDUCE"]).all():
        raise ValueError("Simulation actions must be BUY, WAIT or REDUCE.")
    if len(data) < 2:
        raise ValueError("At least two daily observations are required.")
    gaps = data["time"].diff().dropna()
    if (gaps > pd.Timedelta(days=1, hours=12)).any():
        raise ValueError("Daily history contains a gap larger than 36 hours; refusing to bridge missing prices.")
    return data


def _xirr(cashflows: list[tuple[pd.Timestamp, float]]) -> float:
    """Annualized money-weighted return; NaN when no valid root is bracketed."""
    if not cashflows or not any(value < 0 for _, value in cashflows) or not any(value > 0 for _, value in cashflows):
        return float("nan")
    origin = min(date for date, _ in cashflows)
    years = np.array([(date - origin).total_seconds() / (365.25 * 86400) for date, _ in cashflows])
    amounts = np.array([value for _, value in cashflows], dtype=float)

    def npv(rate: float) -> float:
        return float(np.sum(amounts / np.power(1.0 + rate, years)))

    low, high = -0.9999, 10.0
    low_value, high_value = npv(low), npv(high)
    if not np.isfinite(low_value) or not np.isfinite(high_value) or low_value * high_value > 0:
        return float("nan")
    for _ in range(200):
        mid = (low + high) / 2
        value = npv(mid)
        if not np.isfinite(value):
            return float("nan")
        if abs(value) < 1e-8:
            return mid
        if low_value * value <= 0:
            high, high_value = mid, value
        else:
            low, low_value = mid, value
    return (low + high) / 2


def _metrics(curve: pd.DataFrame, trades: int, costs: float, invested_days: int,
             contributed: float = 0.0,
             cashflows: list[tuple[pd.Timestamp, float]] | None = None,
             external_flows: bool = False) -> dict:
    values = curve["nav"].astype(float)
    returns = values.pct_change().dropna()
    years = max((curve["time"].iloc[-1] - curve["time"].iloc[0]).total_seconds() / (365.25 * 86400), 0.0)
    # Compare one-off strategies with the actual capital deployed, not the
    # first marked NAV. Buy & Hold incurs entry costs before its first mark.
    capital_base = contributed if contributed > 0 else values.iloc[0]
    total_return = values.iloc[-1] / capital_base - 1 if capital_base > 0 else np.nan
    cagr = (values.iloc[-1] / capital_base) ** (1 / years) - 1 if years > 0 and capital_base > 0 and values.iloc[-1] > 0 else np.nan
    drawdown = values / values.cummax() - 1
    volatility = returns.std(ddof=1) * np.sqrt(365) if len(returns) > 1 else np.nan
    sharpe = (returns.mean() * 365) / (returns.std(ddof=1) * np.sqrt(365)) if len(returns) > 1 and returns.std(ddof=1) > 0 else np.nan
    if external_flows:
        # Raw NAV jumps when capital is contributed; these are not investment returns.
        total_return = cagr = float("nan")
        max_drawdown = volatility = sharpe = float("nan")
    else:
        max_drawdown = float(drawdown.min() * 100)
    irr = _xirr(cashflows or [])
    return {
        "ending_value_usd": float(values.iloc[-1]),
        "total_return_pct": float(total_return * 100) if np.isfinite(total_return) else np.nan,
        "cagr_pct": float(cagr * 100) if np.isfinite(cagr) else np.nan,
        "max_drawdown_pct": max_drawdown,
        "annualized_volatility_pct": float(volatility * 100) if np.isfinite(volatility) else np.nan,
        "sharpe_rf0": float(sharpe) if np.isfinite(sharpe) else np.nan,
        "time_in_btc_pct": float(invested_days / len(curve) * 100),
        "trade_count": int(trades),
        "estimated_cost_usd": float(costs),
        "total_contributed_usd": float(contributed),
        "money_weighted_irr_pct": float(irr * 100) if np.isfinite(irr) else np.nan,
    }


def run_portfolio_simulation(
    history: pd.DataFrame,
    initial_capital: float = 10_000.0,
    monthly_contribution: float = 100.0,
    fee_bps: float = 10.0,
    slippage_bps: float = 10.0,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Compare buy/hold, monthly DCA and a 100%-long signal state machine.

    A signal observed at close t is executed at the next available daily close.
    WAIT preserves the existing position. REDUCE moves fully to cash.
    Costs are fee + slippage on traded notional, applied on each side.
    """
    data = _validate_history(history)
    assumptions_input = np.array([initial_capital, monthly_contribution, fee_bps, slippage_bps], dtype=float)
    if not np.isfinite(assumptions_input).all():
        raise ValueError("Capital, contribution and cost assumptions must be finite numbers.")
    if initial_capital <= 0 or monthly_contribution < 0 or fee_bps < 0 or slippage_bps < 0:
        raise ValueError("Capital, contributions and cost assumptions must be non-negative; initial capital must be positive.")
    cost_rate = (fee_bps + slippage_bps) / 10_000
    if cost_rate >= 1:
        raise ValueError("Combined fee and slippage must be below 100%.")

    prices = data["close"].to_numpy(dtype=float)
    dates = data["time"]
    rows = []
    trades = {"Buy & Hold": 1, "Monthly DCA": 0, "Signal Strategy": 0}
    costs = {"Buy & Hold": initial_capital * cost_rate, "Monthly DCA": 0.0, "Signal Strategy": 0.0}
    exposure = {"Buy & Hold": 0, "Monthly DCA": 0, "Signal Strategy": 0}

    bh_units = initial_capital * (1 - cost_rate) / prices[0]
    signal_cash, signal_units = initial_capital, 0.0
    dca_cash, dca_units, dca_contributed = 0.0, 0.0, 0.0
    dca_flows: list[tuple[pd.Timestamp, float]] = []
    previous_month = None

    for i, (date, price) in enumerate(zip(dates, prices)):
        if i > 0:
            signal = data.loc[i - 1, "action"]
            if signal == "BUY" and signal_units == 0 and signal_cash > 0:
                notional = signal_cash
                signal_units = notional * (1 - cost_rate) / price
                costs["Signal Strategy"] += notional * cost_rate
                signal_cash = 0.0
                trades["Signal Strategy"] += 1
            elif signal == "REDUCE" and signal_units > 0:
                notional = signal_units * price
                costs["Signal Strategy"] += notional * cost_rate
                signal_cash = notional * (1 - cost_rate)
                signal_units = 0.0
                trades["Signal Strategy"] += 1

        month = (date.year, date.month)
        if month != previous_month:
            previous_month = month
            if monthly_contribution > 0:
                dca_contributed += monthly_contribution
                dca_flows.append((date, -monthly_contribution))
                notional = dca_cash + monthly_contribution
                dca_units += notional * (1 - cost_rate) / price
                costs["Monthly DCA"] += notional * cost_rate
                dca_cash = 0.0
                trades["Monthly DCA"] += 1

        bh_nav = bh_units * price
        signal_nav = signal_cash + signal_units * price
        dca_nav = dca_cash + dca_units * price
        if bh_units > 0: exposure["Buy & Hold"] += 1
        if dca_units > 0: exposure["Monthly DCA"] += 1
        if signal_units > 0: exposure["Signal Strategy"] += 1
        rows.append({
            "time": date, "BTC close USD": price,
            "Buy & Hold": bh_nav, "Monthly DCA": dca_nav,
            "Signal Strategy": signal_nav,
        })

    curve = pd.DataFrame(rows)
    dca_flows.append((dates.iloc[-1], float(curve["Monthly DCA"].iloc[-1])))
    metrics = {
        "Buy & Hold": _metrics(
            pd.DataFrame({"time": curve["time"], "nav": curve["Buy & Hold"]}),
            trades["Buy & Hold"], costs["Buy & Hold"], exposure["Buy & Hold"],
            initial_capital, [(dates.iloc[0], -initial_capital), (dates.iloc[-1], float(curve["Buy & Hold"].iloc[-1]))],
        ),
        "Monthly DCA": _metrics(
            pd.DataFrame({"time": curve["time"], "nav": curve["Monthly DCA"]}),
            trades["Monthly DCA"], costs["Monthly DCA"], exposure["Monthly DCA"],
            dca_contributed, dca_flows, external_flows=True,
        ),
        "Signal Strategy": _metrics(
            pd.DataFrame({"time": curve["time"], "nav": curve["Signal Strategy"]}),
            trades["Signal Strategy"], costs["Signal Strategy"], exposure["Signal Strategy"],
            initial_capital, [(dates.iloc[0], -initial_capital), (dates.iloc[-1], float(curve["Signal Strategy"].iloc[-1]))],
        ),
    }
    summary = pd.DataFrame(metrics).T.reset_index(names="strategy")
    assumptions = {
        "start": dates.iloc[0], "end": dates.iloc[-1], "observations": len(curve),
        "fee_bps_per_side": fee_bps, "slippage_bps_per_side": slippage_bps,
        "combined_cost_bps_per_side": fee_bps + slippage_bps,
        "initial_capital_usd": initial_capital, "monthly_contribution_usd": monthly_contribution,
        "execution": "Next available daily close after signal close",
        "risk_free_rate": "0% (Sharpe diagnostic)",
        "dca_note": "DCA starts with zero initial capital and invests only monthly contributions; initial_capital applies to Buy & Hold and Signal Strategy. DCA reports XIRR only; NAV-based risk metrics are omitted because external contributions distort raw NAV returns.",
    }
    return curve, summary, assumptions
