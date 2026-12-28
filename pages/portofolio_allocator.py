import datetime
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Portfolio Allocator", page_icon="⚖️", layout="wide")

st.title("⚖️ Portfolio Allocator")
st.caption("Scenario-based target allocation across Indonesian equities, crypto, gold and liquidity. This is a planning tool, not a personalized investment recommendation.")
st.info("Preset weights are strategic model assumptions. They are not calculated risk parity weights and do not use live volatility/correlation optimisation.")

ASSETS = [
    "BBCA (Indonesian Equity)",
    "ADRO (Cyclical Equity)",
    "PACK (Special Situation)",
    "FORU (Special Situation)",
    "DOOH (Special Situation)",
    "BTC (Crypto)",
    "Gold",
    "IDR Cash",
]
PROFILES = {
    "Conservative": [35, 10, 5, 2, 3, 5, 30, 10],
    "Balanced": [25, 15, 8, 5, 7, 15, 15, 10],
    "Aggressive": [15, 15, 12, 10, 10, 25, 5, 8],
    "Macro-Volatility (High Beta)": [5, 10, 15, 15, 15, 30, 5, 5],
}

col1, col2 = st.columns(2)
with col1:
    capital = st.number_input("Investment capital (IDR)", min_value=1_000_000, value=100_000_000, step=1_000_000, format="%d")
with col2:
    profile = st.selectbox("Allocation scenario", list(PROFILES), index=1)

st.subheader("Asset selection")
selected = st.multiselect("Include assets", ASSETS, default=ASSETS)
if not selected:
    st.warning("Select at least one asset to calculate an allocation.")
    st.stop()

weights = dict(zip(ASSETS, PROFILES[profile]))
raw = {asset: weights[asset] for asset in selected}
total = sum(raw.values())
if total <= 0:
    st.error("The selected assets have zero combined preset weight. Choose another asset or scenario.")
    st.stop()

alloc = {asset: value / total * 100 for asset, value in raw.items()}
rows = [{"Asset": asset, "Preset weight (%)": raw[asset], "Rebalanced weight (%)": pct,
         "Allocation (IDR)": capital * pct / 100} for asset, pct in alloc.items()]
df = pd.DataFrame(rows)

st.subheader(f"{profile} allocation")
metric1, metric2, metric3 = st.columns(3)
metric1.metric("Allocated capital", f"Rp {capital:,.0f}")
metric2.metric("Assets included", len(selected))
metric3.metric("Total allocation", f"{sum(alloc.values()):.2f}%")

left, right = st.columns([1.2, 1])
with left:
    fig = px.pie(df, values="Rebalanced weight (%)", names="Asset", hole=0.48)
    fig.update_layout(template="plotly_dark", margin=dict(t=20, b=10, l=10, r=10), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.dataframe(df.style.format({
        "Preset weight (%)": "{:.1f}%",
        "Rebalanced weight (%)": "{:.2f}%",
        "Allocation (IDR)": "Rp {:,.0f}",
    }), hide_index=True, use_container_width=True)

excluded = [a for a in ASSETS if a not in selected]
if excluded:
    st.warning("Excluded assets cause the remaining preset weights to be scaled proportionally. This can materially increase concentration; review the resulting weights rather than treating them as an unchanged target.")
st.caption("Preset weights are illustrative and manually defined. No expected return, volatility, correlation, liquidity, tax, fee or drawdown model is applied.")

st.divider()
st.subheader("Export")
def make_workbook(frame, amount, scenario):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        frame.to_excel(writer, index=False, sheet_name="Allocation")
        wb, ws = writer.book, writer.sheets["Allocation"]
        header = wb.add_format({"bold": True, "font_color": "white", "bg_color": "#1F4E78"})
        money = wb.add_format({"num_format": '"Rp" #,##0'})
        pct = wb.add_format({"num_format": '0.00"%"'})
        for i, name in enumerate(frame.columns):
            ws.write(0, i, name, header)
        ws.set_column("A:A", 30)
        ws.set_column("B:C", 22, pct)
        ws.set_column("D:D", 24, money)
        ws.write(len(frame) + 2, 0, f"Scenario: {scenario}")
        ws.write(len(frame) + 3, 0, f"Capital (IDR): {amount:,.0f}")
        ws.write(len(frame) + 4, 0, f"Generated: {datetime.date.today().isoformat()}")
    return output.getvalue()

st.download_button("Download allocation (.xlsx)", data=make_workbook(df, capital, profile),
                   file_name=f"YS_Allocation_{profile.replace(' ', '_')}.xlsx",
                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                   use_container_width=True)
