"""
pages/5_Contact.py
---------------------
UK contact details plus a simple contact form. Messages are appended to
contact_messages.csv. To send real emails instead/as well, see the
commented-out smtplib block near the bottom of this file.
"""

import streamlit as st

from utils import (
    inject_css, page_header, site_footer,
    append_row, now_str, CONTACT_CSV, CONTACT_FIELDS,
    COMPANY_ADDRESS_LINE1, COMPANY_ADDRESS_LINE2, COMPANY_PHONE, COMPANY_EMAIL,
)

st.set_page_config(page_title="Contact | Voltsage Solutions", page_icon="📞", layout="wide")
inject_css()

page_header("Get in Touch", "Questions, quotes, or just want to talk to a person? We're here.")

col1, col2 = st.columns([1, 1.4], gap="large")

with col1:
    st.markdown(
        f"""<div class="ve-card">
                <h3>📍 Address</h3>
                <p>{COMPANY_ADDRESS_LINE1}<br/>{COMPANY_ADDRESS_LINE2}</p>
                <h3>📞 Phone</h3>
                <p>{COMPANY_PHONE}</p>
                <h3>✉️ Email</h3>
                <p>{COMPANY_EMAIL}</p>
            </div>""",
        unsafe_allow_html=True,
    )

with col2:
    with st.form("contact_form"):
        name = st.text_input("Your Name *")
        email = st.text_input("Your Email *")
        message = st.text_area("Message *", height=160)
        sent = st.form_submit_button("Send Message", type="primary")

    if sent:
        if not name.strip() or not email.strip() or "@" not in email or not message.strip():
            st.error("Please fill in your name, a valid email, and a message before sending.")
        else:
            append_row(CONTACT_CSV, CONTACT_FIELDS, {
                "date": now_str(),
                "name": name,
                "email": email,
                "message": message,
            })
            st.success("Thanks — your message has been received. We'll get back to you shortly.")

site_footer()

# ---------------------------------------------------------------------------
# OPTIONAL: send a real email via smtplib instead of (or alongside) the CSV
# log above. Uncomment and configure with your SMTP provider's details,
# stored in .streamlit/secrets.toml as SMTP_HOST / SMTP_USER / SMTP_PASSWORD.
# ---------------------------------------------------------------------------
# import smtplib
# from email.mime.text import MIMEText
#
# def send_contact_email(name, email, message):
#     msg = MIMEText(f"From: {name} <{email}>\n\n{message}")
#     msg["Subject"] = "New Voltsage website enquiry"
#     msg["From"] = st.secrets["SMTP_USER"]
#     msg["To"] = COMPANY_EMAIL
#     with smtplib.SMTP_SSL(st.secrets["SMTP_HOST"], 465) as server:
#         server.login(st.secrets["SMTP_USER"], st.secrets["SMTP_PASSWORD"])
#         server.send_message(msg)
