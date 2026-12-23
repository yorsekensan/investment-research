# ⚡ YS Investment Research Terminal

An institutional-grade quantitative research terminal focused on **BTC, Gold, USD/IDR**, and core Indonesian equities (**BBCA, ADRO, PACK, FORU**). Built on Python and Streamlit, this terminal evaluates assets using a **100-Point Hierarchical Conviction Matrix**.

## 🌐 Application Architecture
The platform operates as a dual-layer engine:
1. **Frontend Dashboard (Streamlit Cloud):** Interactive web application providing real-time conviction scoring, dynamic chart visualizations, risk-adjusted portfolio allocation, and historical backtesting.
2. **Backend Automated Alerts (GitHub Actions):** Passively scheduled engine that crunches daily market data and broadcasts regime change alerts (with selective significant news) directly to Telegram.

## 🚀 Core Features
* **🏠 Command Center:** High-level dashboard aggregating conviction scores, live pricing, and macro regimes across tracked assets.
* **📊 Macro Asset Matrices:** Specialized quantitative evaluation pages for BTC, Gold, USD/IDR, and Indonesian stocks.
* **⚖️ Portfolio Allocator:** Interactive capital allocation tool.
* **🔬 Historical Backtester:** Simulation engine for historical regime transitions.

## ⚙️ 100-Point Hierarchical Conviction Engine

Regimes are evaluated daily using a weighted multi-factor model tailored per asset type:
- Long-Term Trend, Macro Overlay (DXY, ^TNX, USD/IDR, etc.), Sector Relative Strength, Medium-Term Trend, Trend Velocity (MACD), Momentum (RSI).

### Regime Thresholds
* 🟢 **Macro Bull Engine:** `Score ≥ 70%`
* ⚪ **Neutral / Sideways Chop:** `31% ≤ Score ≤ 69%`
* 🔴 **Severe Bear Market:** `Score ≤ 30%`

---

## ☁️ Online Deployment & Cloud Setup

Optimized for zero-cost serverless hosting via Streamlit Community Cloud and GitHub Actions.

### Automated Alerts (GitHub Actions)
Configure secrets: `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID`.

---
