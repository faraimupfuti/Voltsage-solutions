"""
utils.py
--------
Shared constants, branding, and small helper functions used by every page
of the Voltsage Solutions site.

EDIT THIS FILE to update company details, brand colours, or UK pricing
assumptions everywhere on the site in one place.
"""

import os
import csv
from datetime import datetime

import streamlit as st

# ---------------------------------------------------------------------------
# Company information — edit these to rebrand the whole site
# ---------------------------------------------------------------------------
COMPANY_NAME = "Voltsage Solutions"
COMPANY_TAGLINE = "Powering Tomorrow, Intelligently."
COMPANY_ADDRESS_LINE1 = "14 Solaris House, Bridge Street"
COMPANY_ADDRESS_LINE2 = "Birmingham, B1 2JT, United Kingdom"
COMPANY_PHONE = "+44 121 555 0173"
COMPANY_EMAIL = "info@voltsage-solutions.co.uk"
COMPANY_VAT_NUMBER = "GB 123 4567 89"
COMPANY_REG_NUMBER = "Registered in England & Wales, Company No. 14829301"
COMPANY_STATS = [
    ("50+", "Installations Completed"),
    ("98%", "Client Satisfaction"),
    ("12 yrs", "Combined Engineering Experience"),
    ("24/7", "Monitoring & Support"),
]

# ---------------------------------------------------------------------------
# Brand colours
# ---------------------------------------------------------------------------
COLOR_PRIMARY = "#0A2E5C"   # Dark blue
COLOR_ACCENT = "#FF6B00"    # Electric orange
COLOR_BG = "#F5F7FA"        # Light grey
COLOR_TEXT = "#1B1F23"

# ---------------------------------------------------------------------------
# UK solar assumptions used for rough, illustrative estimates across the
# site. These are reasonable national averages, not site-specific surveys —
# every page that uses them says so. Review periodically and adjust here.
# ---------------------------------------------------------------------------
AVG_UK_SUN_HOURS_PER_DAY = 3.0          # effective annual-average generation hours
AVG_PANEL_OUTPUT_KW = 0.4               # typical output per panel, kW
ELECTRICITY_RATE_GBP_PER_KWH = 0.28     # approx UK domestic unit rate
VAT_RATE = 0.20                         # standard UK VAT rate
# Note: at the time of writing, qualifying residential solar PV/battery
# installations in the UK benefit from a 0% VAT relief. This demo applies
# the standard 20% rate as specified in the project brief — adjust
# VAT_RATE above (and the "vat_label" below) to reflect current HMRC rules
# for production use.
VAT_LABEL = "VAT (20%)"

# ---------------------------------------------------------------------------
# Data storage paths (simple CSV "database" for this self-contained demo)
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
LEADS_CSV = os.path.join(DATA_DIR, "leads.csv")
QUESTIONS_CSV = os.path.join(DATA_DIR, "questions.csv")
CONTACT_CSV = os.path.join(DATA_DIR, "contact_messages.csv")

LEADS_FIELDS = [
    "date", "quote_number", "name", "email", "phone", "postcode",
    "service_type", "system_size_kw", "battery", "total_inc_vat_gbp",
]
QUESTIONS_FIELDS = ["date", "question", "matched_topic"]
CONTACT_FIELDS = ["date", "name", "email", "message"]


def _ensure_csv(path, fields):
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(fields)


def append_row(path, fields, row: dict):
    """Append a single row to one of the site's CSV logs, creating it first if needed."""
    _ensure_csv(path, fields)
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=fields).writerow(row)


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
def inject_css():
    """Injects the site-wide custom CSS. Call once near the top of every page."""
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {COLOR_BG};
        }}
        h1, h2, h3 {{
            color: {COLOR_PRIMARY};
            font-family: 'Helvetica Neue', Arial, sans-serif;
        }}
        .ve-badge {{
            display: inline-block;
            background-color: {COLOR_PRIMARY};
            color: white;
            padding: 4px 14px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            margin-bottom: 0.5rem;
        }}
        .ve-hero {{
            padding: 2.2rem 2rem;
            border-radius: 14px;
            background: linear-gradient(135deg, {COLOR_PRIMARY} 0%, #133E7C 100%);
            color: white;
            margin-bottom: 1.6rem;
        }}
        .ve-hero h1 {{
            color: white;
            margin-bottom: 0.3rem;
        }}
        .ve-hero p {{
            color: #DCE6F5;
            font-size: 1.05rem;
        }}
        .ve-card {{
            background-color: white;
            border-radius: 12px;
            padding: 1.4rem;
            border: 1px solid #E3E8EF;
            border-top: 4px solid {COLOR_ACCENT};
            height: 100%;
            margin-bottom: 1rem;
        }}
        .ve-card h3 {{
            margin-top: 0;
        }}
        .ve-stat {{
            text-align: center;
            padding: 0.8rem 0;
        }}
        .ve-stat .num {{
            font-size: 2rem;
            font-weight: 700;
            color: {COLOR_ACCENT};
        }}
        .ve-stat .label {{
            font-size: 0.85rem;
            color: #4B5563;
        }}
        .ve-diagram {{
            background-color: #0E1B2E;
            color: #9FE3A6;
            font-family: 'Courier New', monospace;
            padding: 1rem 1.2rem;
            border-radius: 10px;
            white-space: pre;
            overflow-x: auto;
            font-size: 0.82rem;
            line-height: 1.25rem;
            margin: 0.8rem 0;
        }}
        .ve-takeaway {{
            background-color: #FFF4EC;
            border-left: 4px solid {COLOR_ACCENT};
            padding: 0.9rem 1.1rem;
            border-radius: 6px;
            margin: 0.6rem 0;
        }}
        .ve-footer {{
            text-align: center;
            color: #8A94A6;
            font-size: 0.78rem;
            margin-top: 3rem;
            padding-top: 1rem;
            border-top: 1px solid #E3E8EF;
        }}
        div[data-testid="stForm"] {{
            background-color: white;
            border-radius: 12px;
            padding: 1.4rem;
            border: 1px solid #E3E8EF;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = ""):
    st.markdown(
        f"""
        <div class="ve-hero">
            <span class="ve-badge">🇬🇧 UK REGISTERED ENGINEERING FIRM</span>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def site_footer():
    st.markdown(
        f"""
        <div class="ve-footer">
            {COMPANY_NAME} &middot; {COMPANY_ADDRESS_LINE2} &middot; {COMPANY_REG_NUMBER} &middot; VAT {COMPANY_VAT_NUMBER}
        </div>
        """,
        unsafe_allow_html=True,
    )


def quote_cta(key_suffix: str = ""):
    """A consistent 'Get a formal quote' call-to-action used across the site."""
    st.page_link("pages/3_Quote.py", label="📄  Get a Formal Quote", icon=None)
