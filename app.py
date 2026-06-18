"""
app.py
------
Home page and entry point for the Voltsage Solutions website.

Run locally with:  streamlit run app.py
Streamlit automatically turns every file in pages/ into a navigable page
in the sidebar — no extra routing code needed.
"""

import streamlit as st
from utils import (
    inject_css, page_header, site_footer, quote_cta,
    COMPANY_NAME, COMPANY_TAGLINE, COMPANY_STATS,
)

st.set_page_config(
    page_title=f"{COMPANY_NAME} | Solar Engineering, UK",
    page_icon="⚡",
    layout="wide",
)

inject_css()

page_header(
    COMPANY_NAME,
    f"<b>{COMPANY_TAGLINE}</b> &nbsp;—&nbsp; UK-based solar PV design, installation, "
    f"consultancy, and predictive maintenance analytics.",
)

col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.subheader("Solar, done properly.")
    st.write(
        "We design, install, and monitor solar PV systems for homes and small "
        "businesses across the UK. Every project is backed by real engineering "
        "judgement — not a generic catalogue quote — and our predictive "
        "monitoring keeps watching your system long after installation day."
    )
    st.write(
        "Not sure where to start? Ask us anything in plain English on the "
        "**Learn** page, or jump straight to a free, itemised quote below."
    )
    b1, b2 = st.columns(2)
    with b1:
        st.page_link("pages/2_Learn.py", label="💡  Ask a Question First", icon=None)
    with b2:
        quote_cta()

with col2:
    st.markdown("#### By the numbers")
    stat_cols = st.columns(2)
    for i, (num, label) in enumerate(COMPANY_STATS):
        with stat_cols[i % 2]:
            st.markdown(
                f"""<div class="ve-card ve-stat">
                        <div class="num">{num}</div>
                        <div class="label">{label}</div>
                    </div>""",
                unsafe_allow_html=True,
            )

st.divider()

st.subheader("What we do")
c1, c2, c3, c4 = st.columns(4)
services_preview = [
    ("☀️", "Solar PV Design & Installation", "End-to-end residential and commercial PV systems."),
    ("🧭", "Energy Consultation", "Independent advice before you commit to anything."),
    ("🔌", "Power Infrastructure", "Grid connectivity, transformers, and electrical design."),
    ("📊", "Predictive Maintenance", "Monitoring that flags issues before they cost you money."),
]
for col, (icon, title, desc) in zip([c1, c2, c3, c4], services_preview):
    with col:
        st.markdown(
            f"""<div class="ve-card">
                    <div style="font-size:1.8rem;">{icon}</div>
                    <h3>{title}</h3>
                    <p style="color:#4B5563; font-size:0.9rem;">{desc}</p>
                </div>""",
            unsafe_allow_html=True,
        )

st.page_link("pages/1_Services.py", label="See all services in detail →", icon=None)

site_footer()
