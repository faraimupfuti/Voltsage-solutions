"""
pdf_generator.py
-----------------
Builds the professional PDF quotation document handed to the customer on
the Quote page. Uses reportlab's Platypus layer for a clean, table-based
layout that is easy to restyle.
"""

import io
from datetime import datetime, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)

from utils import (
    COMPANY_NAME, COMPANY_ADDRESS_LINE1, COMPANY_ADDRESS_LINE2,
    COMPANY_PHONE, COMPANY_EMAIL, COMPANY_VAT_NUMBER, COMPANY_REG_NUMBER,
    COLOR_PRIMARY, COLOR_ACCENT, VAT_LABEL,
)

NAVY = colors.HexColor(COLOR_PRIMARY)
ORANGE = colors.HexColor(COLOR_ACCENT)
LIGHT_ROW = colors.HexColor("#F2F5FA")


def next_quote_number(sequence: int) -> str:
    year = datetime.now().year
    return f"VS-{year}-{sequence:03d}"


def build_quote_pdf(
    quote_number: str,
    customer_name: str,
    customer_email: str,
    customer_phone: str,
    address_line: str,
    service_type: str,
    system_size_label: str,
    add_battery: bool,
    notes: str,
    breakdown: dict,
) -> bytes:
    """
    Returns the finished PDF as raw bytes, ready for st.download_button.
    `breakdown` is the dict returned by pricing.calculate_quote().
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=18 * mm, bottomMargin=18 * mm,
        leftMargin=18 * mm, rightMargin=18 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "VETitle", parent=styles["Title"], textColor=NAVY, fontSize=20, spaceAfter=2,
    )
    label_style = ParagraphStyle(
        "VELabel", parent=styles["Normal"], textColor=colors.HexColor("#5B6577"), fontSize=9,
    )
    body_style = ParagraphStyle(
        "VEBody", parent=styles["Normal"], fontSize=10, leading=14, alignment=4,  # justified
    )
    section_style = ParagraphStyle(
        "VESection", parent=styles["Heading2"], textColor=NAVY, fontSize=12, spaceBefore=14, spaceAfter=6,
    )

    story = []

    # --- Header -------------------------------------------------------
    header_table = Table(
        [[
            Paragraph(f"<b>{COMPANY_NAME}</b>", title_style),
            Paragraph(
                f"Quote No: <b>{quote_number}</b><br/>"
                f"Date: {datetime.now().strftime('%d %B %Y')}<br/>"
                f"Valid for: 14 days",
                label_style,
            ),
        ]],
        colWidths=[110 * mm, 62 * mm],
    )
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ]))
    story.append(header_table)
    story.append(Paragraph(
        f"{COMPANY_ADDRESS_LINE1}, {COMPANY_ADDRESS_LINE2}<br/>"
        f"Tel: {COMPANY_PHONE} &nbsp;|&nbsp; Email: {COMPANY_EMAIL}<br/>"
        f"{COMPANY_REG_NUMBER} &nbsp;|&nbsp; VAT No: {COMPANY_VAT_NUMBER}",
        label_style,
    ))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", color=ORANGE, thickness=2))
    story.append(Spacer(1, 10))

    # --- Customer details ----------------------------------------------
    story.append(Paragraph("Quotation Prepared For", section_style))
    cust_table = Table(
        [
            ["Name", customer_name or "—"],
            ["Email", customer_email or "—"],
            ["Phone", customer_phone or "—"],
            ["Property Address", address_line or "—"],
        ],
        colWidths=[40 * mm, 132 * mm],
    )
    cust_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#5B6577")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#E3E8EF")),
    ]))
    story.append(cust_table)

    # --- Itemised breakdown ---------------------------------------------
    story.append(Paragraph("Service Summary", section_style))
    battery_text = "Yes — included below" if add_battery else "No"
    summary_table = Table(
        [
            ["Service Type", service_type],
            ["System Size", system_size_label],
            ["Battery Storage", battery_text],
        ],
        colWidths=[40 * mm, 132 * mm],
    )
    summary_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#5B6577")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#E3E8EF")),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Cost Breakdown", section_style))
    rows = [["Item", "Amount (GBP)"]]
    rows.append(["Service / design fee", f"£{breakdown['service_fee']:,.2f}"])
    if breakdown["system_cost"] > 0:
        rows.append([f"System cost ({system_size_label})", f"£{breakdown['system_cost']:,.2f}"])
    if breakdown["battery_cost"] > 0:
        rows.append(["Battery storage", f"£{breakdown['battery_cost']:,.2f}"])
    rows.append(["Subtotal", f"£{breakdown['subtotal']:,.2f}"])
    rows.append([VAT_LABEL, f"£{breakdown['vat']:,.2f}"])
    rows.append(["Total Due", f"£{breakdown['total']:,.2f}"])

    cost_table = Table(rows, colWidths=[112 * mm, 60 * mm])
    style_cmds = [
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#E3E8EF")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#FFF4EC")),
        ("TEXTCOLOR", (0, -1), (-1, -1), NAVY),
    ]
    # alternating row shading for the itemised rows (excludes header & total)
    for i in range(1, len(rows) - 1):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT_ROW))
    cost_table.setStyle(TableStyle(style_cmds))
    story.append(cost_table)
    story.append(Spacer(1, 10))

    if notes:
        story.append(Paragraph("Additional Notes", section_style))
        story.append(Paragraph(notes, body_style))
        story.append(Spacer(1, 8))

    # --- Terms ------------------------------------------------------------
    story.append(Paragraph("Terms & Validity", section_style))
    valid_until = (datetime.now() + timedelta(days=14)).strftime("%d %B %Y")
    story.append(Paragraph(
        f"This quotation is valid for 14 days from the date of issue, until "
        f"<b>{valid_until}</b>. Prices include VAT at the standard UK rate as shown above. "
        f"This is a preliminary estimate based on the information provided; a final price "
        f"will be confirmed following a site survey. To proceed, simply reply to the email "
        f"this quote was sent with, or contact us using the details above.",
        body_style,
    ))

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E3E8EF"), thickness=1))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"{COMPANY_NAME} — {COMPANY_REG_NUMBER}. Thank you for considering us for your project.",
        label_style,
    ))

    doc.build(story)
    return buffer.getvalue()
