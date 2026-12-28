import yfinance as yf
import pandas as pd

from common import send_telegram_msg, notify_failure, get_yf_session, compute_rsi, compute_bollinger_pctb, flatten_yf_columns


def run_pack_engine():
    print("Fetching market data for PACK.JK and USD/IDR...")
    session = get_yf_session()
    try:
        df = flatten_yf_columns(yf.download("PACK.JK", period="2y", progress=False, session=session))
        fx_df = flatten_yf_columns(yf.download("IDR=X", period="1y", progress=False, session=session))
    except Exception as exc:
        notify_failure("PACK", exc)
        return

    if df.empty or fx_df.empty:
        notify_failure("PACK", Exception("Empty dataset from yfinance (PACK.JK or IDR=X)"))
        return

    df = df.dropna(subset=["Close"]).copy()
    fx_df = fx_df.dropna(subset=["Close"]).copy()
    if len(df) < 200 or len(fx_df) < 50:
        notify_failure("PACK", Exception("Insufficient history for 200-day trend / 50-day FX average"))
        return

    df["MA50"] = df["Close"].rolling(50).mean()
    df["MA200"] = df["Close"].rolling(200).mean()
    df["pct_vs_200ma"] = (df["Close"] / df["MA200"] - 1) * 100
    df["RSI14"] = compute_rsi(df["Close"])
    df["BB_pctB"] = compute_bollinger_pctb(df["Close"])
    fx_df["MA50"] = fx_df["Close"].rolling(50).mean()

    latest = df.dropna().iloc[-1]
    latest_fx = fx_df.dropna().iloc[-1]
    buy_count = sell_count = 0

    # Keep this aligned with the PACK matrix: weaker IDR is a positive FX
    # tailwind in the current model (USD/IDR above its 50-day average).
    signals = [
        latest["MA50"] > latest["MA200"],
        latest["pct_vs_200ma"] <= -15,
        latest["RSI14"] <= 35,
        latest["BB_pctB"] <= 0,
        latest_fx["Close"] > latest_fx["MA50"],
    ]
    for index, is_buy in enumerate(signals):
        if index == 1 and latest["pct_vs_200ma"] > -15:
            if latest["pct_vs_200ma"] >= 15:
                sell_count += 1
        elif index == 2 and latest["RSI14"] > 35:
            if latest["RSI14"] >= 70:
                sell_count += 1
        elif index == 3 and latest["BB_pctB"] > 0:
            if latest["BB_pctB"] >= 1:
                sell_count += 1
        elif index in (0, 4) and not is_buy:
            sell_count += 1
        elif is_buy:
            buy_count += 1

    if buy_count >= 3:
        verdict = "🟢 PACK BUY ZONE"
        detail = f"{buy_count}/5 buy signals aligned."
    elif sell_count >= 3:
        verdict = "🔴 PACK SELL ZONE"
        detail = f"{sell_count}/5 sell signals aligned."
    else:
        verdict = "⚪ NEUTRAL REGIME"
        detail = f"{buy_count} buy / {sell_count} sell signals. No alert sent."
        print(detail)
        return

    message = (
        f"🚨 *PACK MARKET REGIME ALERT* 🚨\n\n"
        f"*Verdict:* {verdict}\n"
        f"*Price:* Rp{latest['Close']:,.0f}\n"
        f"*% vs 200 DMA:* {latest['pct_vs_200ma']:+.2f}%\n"
        f"*RSI (14):* {latest['RSI14']:.1f}\n"
        f"*USD/IDR:* {latest_fx['Close']:,.0f}\n\n"
        f"_{detail}_"
    )
    send_telegram_msg(message)


if __name__ == "__main__":
    run_pack_engine()
