"""
pages/2_Learn.py
------------------
The Educational Hub — "Ask a Layman Question". This is the core feature
that sets Voltsage's site apart: a free-text box where anyone can ask a
plain-English question about solar and get a friendly, jargon-free answer
with a visual aid, key takeaways, and a rough savings estimate where
relevant.

Primary engine: rule-based FAQ matching (faq_engine.py) — works fully
offline, no API key required.
Optional engine: a lightweight LLM call (ai_engine.py) — opt-in toggle,
falls back to the rule-based engine automatically on any failure.
"""

import streamlit as st

from utils import (
    inject_css, page_header, site_footer, quote_cta,
    append_row, now_str, QUESTIONS_CSV, QUESTIONS_FIELDS,
    AVG_UK_SUN_HOURS_PER_DAY, ELECTRICITY_RATE_GBP_PER_KWH,
)
from faq_engine import match_question, estimate_payback
from ai_engine import is_ai_available, get_ai_answer

st.set_page_config(page_title="Learn | Voltsage Solutions", page_icon="💡", layout="wide")
inject_css()

page_header(
    "Ask a Layman Question",
    "No jargon, no pressure — just plain-English answers about solar, written like "
    "a conversation with a consultant, not a spec sheet.",
)

with st.expander("💬 Want AI-enhanced answers? (optional, off by default)"):
    st.write(
        "By default, every answer below comes from our own curated knowledge base — "
        "no external API, no key required. If you've configured an OpenAI key in "
        "`secrets.toml`, you can optionally enable AI-generated answers for questions "
        "outside our top 10. It automatically falls back to the standard answers if "
        "anything goes wrong."
    )
    use_ai = st.checkbox("Use AI-enhanced answers", value=False, disabled=not is_ai_available())
    if not is_ai_available():
        st.caption("No OPENAI_API_KEY found in secrets.toml — this toggle is inactive.")

st.markdown("##### Common starting points")
common_qs = [
    "Will solar work on a north-facing roof?",
    "How many panels do I need for a 3-bedroom house?",
    "Do I need a battery?",
    "How long until it pays for itself?",
    "What happens during a power cut?",
]
chip_cols = st.columns(len(common_qs))
prefill = None
for col, q in zip(chip_cols, common_qs):
    with col:
        if st.button(q, use_container_width=True, key=f"chip_{q}"):
            prefill = q

question = st.text_input(
    "Ask anything about solar in your own words",
    value=prefill or "",
    placeholder="e.g. Will solar work on a north-facing roof?",
)
ask_clicked = st.button("Get my answer", type="primary")

if ask_clicked and question.strip():
    result = None
    used_ai = False

    if use_ai and is_ai_available():
        ai_result = get_ai_answer(question)
        if ai_result:
            result = {
                "topic": "AI-generated answer",
                "answer": ai_result["answer"],
                "diagram": None,
                "takeaways": ai_result.get("takeaways", []),
                "savings_note": None,
            }
            used_ai = True

    if result is None:
        result = match_question(question)

    # Log the question (anonymised — no user identity is captured here)
    append_row(QUESTIONS_CSV, QUESTIONS_FIELDS, {
        "date": now_str(),
        "question": question.strip(),
        "matched_topic": result.get("topic", "unknown"),
    })

    st.success("Here's your answer 👇")
    st.markdown(f"#### {result['topic']}")
    st.write(result["answer"])

    if result.get("diagram"):
        st.markdown(f'<div class="ve-diagram">{result["diagram"]}</div>', unsafe_allow_html=True)

    if result.get("takeaways"):
        st.markdown("**Key takeaways:**")
        bullets = "".join(f"<li>{t}</li>" for t in result["takeaways"])
        st.markdown(f'<div class="ve-takeaway"><ul>{bullets}</ul></div>', unsafe_allow_html=True)

    # Rough savings/payback estimate for sizing- and payback-related answers
    if result.get("savings_note") == "estimate" and not used_ai:
        st.markdown("**Rough savings estimate** *(illustrative, based on UK averages)*")
        size_for_estimate = st.select_slider(
            "See how this changes with system size:",
            options=[2, 3, 4, 5, 6, 8, 10],
            value=4,
            key="estimate_slider",
        )
        install_cost_guess = size_for_estimate * 1400 + 150
        est = estimate_payback(size_for_estimate, install_cost_guess)
        e1, e2, e3 = st.columns(3)
        e1.metric("Est. annual generation", f"{est['annual_kwh']:,} kWh")
        e2.metric("Est. annual saving", f"£{est['annual_saving_gbp']:,}")
        e3.metric("Est. payback", f"{est['payback_years']} yrs" if est["payback_years"] else "—")
        st.caption(
            f"Based on ~{AVG_UK_SUN_HOURS_PER_DAY} effective sun hours/day (UK annual average) "
            f"and an electricity rate of ~£{ELECTRICITY_RATE_GBP_PER_KWH}/kWh. A formal quote "
            f"will use your real roof and usage data instead of these averages."
        )

    st.divider()
    st.write("Ready to turn this into a real number for your home?")
    quote_cta()

elif ask_clicked:
    st.warning("Type a question above first — I'd love to help!")

site_footer()
