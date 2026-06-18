"""
pages/3_Quote.py
------------------
Self-service quotation tool. Collects customer + project details, applies
pricing logic (pricing.py), generates a downloadable PDF quote
(pdf_generator.py), and logs the lead to leads.csv.
"""

import os

import pandas as pd
import streamlit as st

from utils import (
    inject_css, page_header, site_footer,
    append_row, now_str, LEADS_CSV, LEADS_FIELDS,
)
from pricing import calculate_quote, parse_system_size_kw, SYSTEM_SIZE_OPTIONS
from pdf_generator import build_quote_pdf, next_quote_number

st.set_page_config(page_title="Get a Quote | Voltsage Solutions", page_icon="📄", layout="wide")
inject_css()

page_header("Self-Service Quotation Tool", "A free, itemised estimate in under two minutes.")


def _next_sequence_number() -> int:
    """
    Counts existing leads (via pandas) to generate the next sequential
    quote number. No leads yet -> sequence 1; one existing lead -> 2, etc.
    """
    if not os.path.exists(LEADS_CSV):
        return 1
    existing = pd.read_csv(LEADS_CSV)
    return len(existing) + 1


with st.form("quote_form"):
    st.markdown("#### Your details")
    c1, c2, c3 = st.columns(3)
    with c1:
        name = st.text_input("Customer Name *")
    with c2:
        email = st.text_input("Email *")
    with c3:
        phone = st.text_input("Phone")

    st.markdown("#### Property address")
    a1, a2, a3 = st.columns(3)
    with a1:
        postcode = st.text_input("Postcode *")
    with a2:
        street = st.text_input("Street")
    with a3:
        city = st.text_input("City")

    st.markdown("#### Project details")
    d1, d2, d3 = st.columns(3)
    with d1:
        service_type = st.selectbox("Service Type", ["Solar Installation", "Consultation", "Site Visit"])
    with d2:
        system_size_label = st.selectbox("System Size", SYSTEM_SIZE_OPTIONS)
    with d3:
        custom_kw = 0.0
        if system_size_label == "Custom":
            custom_kw = st.number_input("Custom size (kW)", min_value=0.5, max_value=50.0, value=4.0, step=0.5)

    add_battery = st.checkbox("Add Battery Storage?")
    notes = st.text_area("Additional notes", placeholder="Anything we should know — roof type, access, timing, etc.")

    submitted = st.form_submit_button("Generate My Quote", type="primary")

if submitted:
    errors = []
    if not name.strip():
        errors.append("Customer name is required.")
    if not email.strip() or "@" not in email:
        errors.append("A valid email address is required.")
    if not postcode.strip():
        errors.append("Postcode is required.")
    if system_size_label != "Custom" and service_type != "Solar Installation":
        pass  # size is irrelevant for consultation/site visit, no error needed
    if system_size_label == "Custom" and custom_kw <= 0 and service_type == "Solar Installation":
        errors.append("Please enter a custom system size greater than zero.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        system_size_kw = parse_system_size_kw(system_size_label, custom_kw)
        breakdown = calculate_quote(service_type, system_size_kw, add_battery)

        quote_number = next_quote_number(_next_sequence_number())
        address_line = ", ".join(part for part in [street, city, postcode] if part.strip())

        pdf_bytes = build_quote_pdf(
            quote_number=quote_number,
            customer_name=name,
            customer_email=email,
            customer_phone=phone,
            address_line=address_line,
            service_type=service_type,
            system_size_label=system_size_label if service_type == "Solar Installation" else "N/A",
            add_battery=add_battery,
            notes=notes,
            breakdown=breakdown,
        )

        append_row(LEADS_CSV, LEADS_FIELDS, {
            "date": now_str(),
            "quote_number": quote_number,
            "name": name,
            "email": email,
            "phone": phone,
            "postcode": postcode,
            "service_type": service_type,
            "system_size_kw": system_size_kw if service_type == "Solar Installation" else "",
            "battery": "Yes" if add_battery else "No",
            "total_inc_vat_gbp": breakdown["total"],
        })

        st.success(f"Quote {quote_number} generated — see the breakdown below.")

        st.markdown("#### Cost breakdown")
        rows = [("Service / design fee", breakdown["service_fee"])]
        if breakdown["system_cost"] > 0:
            rows.append((f"System cost ({system_size_label})", breakdown["system_cost"]))
        if breakdown["battery_cost"] > 0:
            rows.append(("Battery storage", breakdown["battery_cost"]))
        rows.append(("Subtotal", breakdown["subtotal"]))
        rows.append(("VAT (20%)", breakdown["vat"]))
        rows.append(("**Total Due**", breakdown["total"]))

        for label, amount in rows:
            lc, rc = st.columns([3, 1])
            lc.markdown(label)
            rc.markdown(f"£{amount:,.2f}")

        st.download_button(
            "⬇️ Download Your PDF Quote",
            data=pdf_bytes,
            file_name=f"{quote_number}.pdf",
            mime="application/pdf",
            type="primary",
        )
        st.caption("This quote is valid for 14 days. A member of our team will be in touch shortly.")

site_footer()
