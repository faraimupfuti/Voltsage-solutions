"""
pricing.py
----------
Centralised pricing logic for the self-service quotation tool.

EDIT THE CONSTANTS BELOW to update Voltsage's pricing without touching any
page code. All figures are illustrative defaults for this demo — replace
with your real rate card before going live.
"""

from utils import VAT_RATE

# Flat service fees by engagement type
SERVICE_FEES_GBP = {
    "Solar Installation": 150,   # design & project management fee, on top of per-kW cost
    "Consultation": 250,         # flat fee, no per-kW cost
    "Site Visit": 120,           # flat fee, no per-kW cost
}

# Installed cost per kW of system size (panels, mounting, inverter, labour)
COST_PER_KW_GBP = 1400

# Flat surcharge for adding battery storage (typical ~5kWh domestic battery)
BATTERY_SURCHARGE_GBP = 3500

SYSTEM_SIZE_OPTIONS = ["3kW", "5kW", "10kW", "Custom"]


def parse_system_size_kw(system_size_label: str, custom_kw: float = 0) -> float:
    if system_size_label == "Custom":
        return max(float(custom_kw or 0), 0)
    return float(system_size_label.replace("kW", ""))


def calculate_quote(service_type: str, system_size_kw: float, add_battery: bool):
    """
    Returns a dict with an itemised breakdown:
        {service_fee, system_cost, battery_cost, subtotal, vat, total}
    """
    service_fee = SERVICE_FEES_GBP.get(service_type, 0)

    # Per-kW system cost only applies to an actual installation, not a
    # standalone consultation or site visit.
    if service_type == "Solar Installation":
        system_cost = round(max(system_size_kw, 0) * COST_PER_KW_GBP, 2)
    else:
        system_cost = 0.0

    battery_cost = BATTERY_SURCHARGE_GBP if (add_battery and service_type == "Solar Installation") else 0.0

    subtotal = round(service_fee + system_cost + battery_cost, 2)
    vat = round(subtotal * VAT_RATE, 2)
    total = round(subtotal + vat, 2)

    return {
        "service_fee": service_fee,
        "system_cost": system_cost,
        "battery_cost": battery_cost,
        "subtotal": subtotal,
        "vat": vat,
        "total": total,
    }
