"""Evidence-led research note composer with explicit export."""
from datetime import datetime, timezone

import streamlit as st

st.title("Research Notes")
st.caption("Compose a structured BTC research note and export it as Markdown. Notes remain in this browser session until downloaded.")

with st.form("research_note_form"):
    title = st.text_input("Note title", placeholder="e.g. ETF demand divergence")
    observation_date = st.date_input("Observation date")
    facts = st.text_area("Observed facts", placeholder="Source-backed values, units and timestamps...")
    calculations = st.text_area("Calculated metrics", placeholder="Formula, parameters and input data...")
    interpretation = st.text_area("Interpretation", placeholder="What the evidence may imply...")
    counter_evidence = st.text_area("Counter-evidence / alternative explanations")
    hypotheses = st.text_area("Hypotheses and invalidation conditions")
    unknowns = st.text_area("Unknowns, missing or delayed data")
    submitted = st.form_submit_button("Build research note", type="primary")

if submitted:
    safe_title = title.strip() or "Untitled BTC research note"
    note = f"""# {safe_title}

- Observation date: {observation_date.isoformat()}
- Created (UTC): {datetime.now(timezone.utc).isoformat()}

## Observed facts
{facts.strip() or "Not supplied."}

## Calculated metrics
{calculations.strip() or "Not supplied."}

## Interpretation
{interpretation.strip() or "Not supplied."}

## Counter-evidence / alternative explanations
{counter_evidence.strip() or "Not supplied."}

## Hypotheses and invalidation conditions
{hypotheses.strip() or "Not supplied."}

## Unknowns
{unknowns.strip() or "Not supplied."}

---
This note separates observations from calculations and interpretation. It is not an automated buy/sell signal.
"""
    st.session_state["btc_research_note"] = note
    st.success("Research note generated. Download it to keep a persistent copy.")

if st.session_state.get("btc_research_note"):
    st.markdown(st.session_state["btc_research_note"])
    st.download_button(
        "Download research note (.md)",
        data=st.session_state["btc_research_note"],
        file_name="btc-research-note.md",
        mime="text/markdown",
        use_container_width=True,
    )
else:
    st.info("No note generated in this session yet. Fill the form above and select Build research note.")
