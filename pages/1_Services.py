"""
pages/1_Services.py
--------------------
Detailed breakdown of Voltsage's four core service lines.
"""

import streamlit as st
from utils import inject_css, page_header, site_footer, quote_cta

st.set_page_config(page_title="Services | Voltsage Solutions", page_icon="⚡", layout="wide")
inject_css()

page_header("Our Services", "Four core capabilities, one engineering team.")

SERVICES = [
    {
        "icon": "☀️",
        "title": "Solar PV System Design & Installation",
        "summary": (
            "Full end-to-end delivery: site survey, system design, panel and inverter "
            "selection, installation, and commissioning for homes and small businesses."
        ),
        "includes": [
            "Roof survey and shading analysis",
            "Custom system sizing based on your actual usage",
            "MCS-aligned installation and commissioning",
            "Optional battery storage integration",
        ],
    },
    {
        "icon": "🧭",
        "title": "Energy Consultation Services",
        "summary": (
            "Independent, vendor-neutral advice for anyone weighing up solar, storage, "
            "or wider energy efficiency options before committing to a project."
        ),
        "includes": [
            "Feasibility and payback assessment",
            "Comparison of system options and providers",
            "Tariff and export-rate guidance",
            "Written report you can take to any installer",
        ],
    },
    {
        "icon": "🔌",
        "title": "Power Infrastructure Design",
        "summary": (
            "Electrical infrastructure work for larger or more complex sites, including "
            "grid connectivity and transformer specification."
        ),
        "includes": [
            "Grid connection applications and DNO liaison",
            "Transformer and switchgear specification",
            "Load and capacity studies",
            "Commercial and multi-unit site design",
        ],
    },
    {
        "icon": "📊",
        "title": "Predictive Analytics & Maintenance Monitoring",
        "summary": (
            "Ongoing monitoring of installed systems that flags underperformance, faults, "
            "or maintenance needs before they become costly problems."
        ),
        "includes": [
            "Real-time generation monitoring",
            "Automated underperformance alerts",
            "Scheduled inspection reminders",
            "Performance reporting over time",
        ],
    },
]

for service in SERVICES:
    with st.container():
        col1, col2 = st.columns([1, 4])
        with col1:
            st.markdown(f"<div style='font-size:3rem;'>{service['icon']}</div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"### {service['title']}")
            st.write(service["summary"])
            bullets = "".join(f"<li>{item}</li>" for item in service["includes"])
            st.markdown(f"<ul>{bullets}</ul>", unsafe_allow_html=True)
    st.divider()

st.subheader("Ready to move forward?")
c1, c2 = st.columns(2)
with c1:
    quote_cta()
with c2:
    st.page_link("pages/2_Learn.py", label="💡  Still have questions? Ask here", icon=None)

site_footer()
