"""
pages/4_About.py
------------------
Company mission, team, and credibility signals.
"""

import streamlit as st
from utils import inject_css, page_header, site_footer, quote_cta, COMPANY_REG_NUMBER

st.set_page_config(page_title="About Us | Voltsage Solutions", page_icon="ℹ️", layout="wide")
inject_css()

page_header("About Voltsage Solutions", "Engineers first. Salespeople second.")

col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.subheader("Our mission")
    st.write(
        "We started Voltsage because too many homeowners were getting solar quotes "
        "from sales scripts instead of engineers. Our mission is straightforward: give "
        "people accurate, jargon-free information, design systems around real "
        "engineering judgement rather than a one-size-fits-all template, and keep "
        "watching over installations long after the van leaves the driveway."
    )

    st.subheader("How we work")
    st.markdown(
        """
        - **Independent advice first.** Our Educational Hub and consultation service
          exist so you understand your options before you're asked to commit to anything.
        - **Engineering-led design.** Every quote reflects your roof, your usage, and your
          goals — not a generic catalogue number.
        - **We don't disappear after installation.** Predictive monitoring flags issues
          early, so small problems don't become expensive ones.
        """
    )

    st.subheader("Where we're based")
    st.write(
        f"Voltsage Solutions is based in Birmingham, United Kingdom, and is "
        f"{COMPANY_REG_NUMBER.split(',')[0].lower()}. We work across the UK, with most "
        f"installations currently concentrated in the Midlands and surrounding regions."
    )

with col2:
    st.markdown(
        """<div class="ve-card">
                <h3>🇬🇧 UK Registered</h3>
                <p style="color:#4B5563; font-size:0.9rem;">
                Fully registered UK engineering firm, VAT registered, and committed to
                UK installation standards throughout.
                </p>
            </div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<div class="ve-card">
                <h3>🛠️ Engineering-Led</h3>
                <p style="color:#4B5563; font-size:0.9rem;">
                Every system is reviewed by a qualified engineer before installation —
                not just sized by a generic online calculator.
                </p>
            </div>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<div class="ve-card">
                <h3>📊 Monitored, Not Forgotten</h3>
                <p style="color:#4B5563; font-size:0.9rem;">
                Predictive analytics keep an eye on performance long after your
                installation is complete.
                </p>
            </div>""",
        unsafe_allow_html=True,
    )

st.divider()
quote_cta()
site_footer()
