"""
faq_engine.py
-------------
A lightweight, dependency-free rule-based FAQ engine for the "Ask a Layman
Question" page. It works fully offline with no API key, matching a typed
question against a bank of the ten most common questions Voltsage gets
asked, using simple keyword overlap.

If you want to layer in a real LLM later, see `ai_engine.py` — the Learn
page already has a toggle wired up for that and falls back to this engine
automatically if no API key is configured or the request fails.

HOW TO ADD YOUR OWN FAQ:
Append a new dict to FAQ_BANK with the same shape as the examples below.
`keywords` should list the words/phrases most likely to appear when a
customer asks that question in their own words — the more natural
variations you list, the better the matching.
"""

import re
from utils import AVG_UK_SUN_HOURS_PER_DAY, AVG_PANEL_OUTPUT_KW, ELECTRICITY_RATE_GBP_PER_KWH

FAQ_BANK = [
    {
        "id": "orientation",
        "topic": "Roof orientation & shading",
        "keywords": ["north", "north-facing", "south", "east", "west", "facing",
                     "orientation", "direction", "shaded", "shade", "shadow", "angle", "tilt"],
        "answer": (
            "South-facing roofs catch the most sun in the UK, but they're not the only "
            "option. East and west-facing roofs typically still produce 75-85% of what a "
            "south-facing roof would, just spread differently across the day (more in the "
            "morning for east, more in the afternoon for west). A north-facing roof is the "
            "toughest case — it usually generates 30-40% less — but it can still be worth "
            "it if you have a lot of roof space, or we can sometimes split panels across "
            "two roof faces to even things out."
        ),
        "diagram": (
            "        ☀️  Sun path over a UK roof (summer)\n"
            "             .  .  .\n"
            "        .              .\n"
            "   East ──────────────────── West\n"
            "        \\      roof       /\n"
            "         \\   (south-     /\n"
            "          \\  facing =   /\n"
            "           \\  best) ⬇  /\n"
            "            \\________/\n"
            "         Best tilt angle: ~30-35°"
        ),
        "takeaways": [
            "South-facing is ideal, but east/west still works well (75-85% of south output).",
            "North-facing roofs lose roughly 30-40% of potential output, but aren't ruled out.",
            "Splitting panels across two roof faces can balance generation through the day.",
            "A short site survey tells us your exact roof pitch, angle, and any shading from trees or chimneys.",
        ],
        "savings_note": None,
    },
    {
        "id": "sizing",
        "topic": "How many panels / what size system",
        "keywords": ["how many panels", "system size", "kw", "size do i need",
                     "3 bedroom", "3-bedroom", "bedroom house", "household", "size system"],
        "answer": (
            "For a typical 3-bedroom UK home using around 3,000-3,500 kWh of electricity a "
            "year, most households are well served by a 3-4kW system, which is roughly 8-10 "
            "standard panels. Bigger homes, electric vehicles, or heat pumps usually push "
            "that up to 5-6kW (12-16 panels). We size every system against your actual "
            "usage and roof space rather than a one-size-fits-all number."
        ),
        "diagram": (
            "  Rough sizing guide (UK averages)\n"
            "  ─────────────────────────────────\n"
            "  Small flat / 1-2 bed   →  2-3 kW   (5-7 panels)\n"
            "  3-bed semi/terrace     →  3-4 kW   (8-10 panels)\n"
            "  4-5 bed detached       →  5-6 kW   (12-16 panels)\n"
            "  + EV or heat pump      →  add 1-2 kW"
        ),
        "takeaways": [
            "A 3-4kW system (8-10 panels) suits most 3-bedroom homes.",
            "Each panel produces roughly 0.4kW under good conditions.",
            "Electric vehicles and heat pumps significantly increase the ideal system size.",
            "We always confirm sizing against your actual annual electricity usage, not guesswork.",
        ],
        "savings_note": "estimate",
    },
    {
        "id": "battery",
        "topic": "Battery storage",
        "keywords": ["battery", "batteries", "storage", "store energy", "store power",
                     "night time", "nighttime", "evening"],
        "answer": (
            "A battery stores the solar power you generate during the day so you can use "
            "it in the evening instead of buying electricity from the grid at full price. "
            "Without one, any electricity you don't use immediately is exported back to the "
            "grid, usually for a much lower rate than you pay to import it. Batteries add "
            "cost upfront, but they typically let you use 30-60% more of your own solar "
            "power rather than exporting it cheaply."
        ),
        "diagram": (
            "   Daytime: ☀️ panels → home use → SPARE → [BATTERY] (charges)\n"
            "   Evening: 🌙 home use ← [BATTERY] (discharges) ← saved daytime power\n"
            "   Without a battery, that spare daytime power is exported to the grid\n"
            "   at a lower rate than you'd pay to import it back at night."
        ),
        "takeaways": [
            "Batteries store daytime solar power for evening use, when you'd otherwise buy from the grid.",
            "Without a battery, unused power is exported at a lower rate than the import price.",
            "A battery typically increases self-use of your own solar power by 30-60%.",
            "Not essential — many customers add one later once the panels have paid for themselves.",
        ],
        "savings_note": None,
    },
    {
        "id": "payback",
        "topic": "Payback period & savings",
        "keywords": ["payback", "pay for itself", "how long", "break even", "worth it",
                     "savings", "save money", "return on investment", "roi"],
        "answer": (
            "Most UK domestic solar systems pay for themselves in 7-11 years through a "
            "mix of reduced electricity bills and, where applicable, export payments for "
            "power you sell back to the grid. After that, you're generating largely free "
            "electricity for the remaining 15-20+ years of the panels' working life."
        ),
        "diagram": (
            "  Typical payback timeline\n"
            "  Year 0 ───────── Year 8 ─────────────────── Year 25+\n"
            "  Install cost     Roughly paid back           Mostly free electricity\n"
            "  recovered via    via bill savings +          for remaining panel life\n"
            "  annual savings   export payments"
        ),
        "takeaways": [
            "Typical UK payback period is around 7-11 years, depending on system size and usage.",
            "Savings come from both reduced bills and export payments for surplus power.",
            "Panels are typically warrantied for 20-25 years, so most of that period is 'free' electricity.",
            "We provide a personalised payback estimate as part of every formal quote.",
        ],
        "savings_note": "estimate",
    },
    {
        "id": "maintenance",
        "topic": "Maintenance",
        "keywords": ["maintenance", "clean", "cleaning", "upkeep", "service",
                     "look after", "maintain"],
        "answer": (
            "Solar panels are largely maintenance-free. UK rain naturally washes most dirt "
            "off, and there are no moving parts to wear out. We recommend a visual check "
            "once or twice a year (or after a storm) and a professional inspection every "
            "3-5 years to check connections and the inverter — the box that converts the "
            "panels' output into power your home can use."
        ),
        "diagram": (
            "  Maintenance schedule\n"
            "  ─────────────────────\n"
            "  Day-to-day  →  Nothing — UK rain keeps panels clean\n"
            "  1-2x / year →  Quick visual check for debris or damage\n"
            "  Every 3-5yr →  Professional inspection of wiring & inverter"
        ),
        "takeaways": [
            "No moving parts — UK rainfall handles most cleaning naturally.",
            "A quick visual check once or twice a year is usually all that's needed.",
            "A professional inspection every 3-5 years checks wiring and the inverter.",
            "Our predictive monitoring can flag underperformance automatically, often before you'd notice it.",
        ],
        "savings_note": None,
    },
    {
        "id": "winter",
        "topic": "Winter & cloudy day performance",
        "keywords": ["winter", "cloudy", "rain", "rainy", "overcast", "dark",
                     "short days", "snow", "cold"],
        "answer": (
            "Panels keep generating on cloudy days and through winter, just at reduced "
            "output — typically 10-25% of a clear summer day's generation, since they "
            "respond to daylight, not direct heat (in fact, panels run slightly more "
            "efficiently when cool). Shorter winter days mean less total generation overall, "
            "which is why UK systems are usually sized around annual, not just summer, usage."
        ),
        "diagram": (
            "  Relative daily output across the year (illustrative)\n"
            "  Summer  ████████████████████  100%\n"
            "  Spring  █████████████          65%\n"
            "  Autumn  ██████████              50%\n"
            "  Winter  ████                    15-20%"
        ),
        "takeaways": [
            "Panels generate from daylight, not heat — they even run slightly more efficiently when cool.",
            "Cloudy days typically still produce 10-25% of clear-sky output.",
            "Winter generation is lower mainly due to shorter days, not cold weather itself.",
            "Systems are sized against annual usage, so winter dips are factored into the savings estimate.",
        ],
        "savings_note": None,
    },
    {
        "id": "cost",
        "topic": "Cost & pricing overview",
        "keywords": ["cost", "price", "how much", "expensive", "cheap", "budget", "quote price"],
        "answer": (
            "A typical 3-4kW residential system in the UK costs roughly £5,000-£7,000 "
            "fully installed, before any battery. Larger 5-6kW systems with a battery "
            "often land between £9,000-£14,000. Exact pricing depends on roof access, "
            "panel quality, and whether scaffolding is needed — our self-service quote "
            "tool gives you a personalised, itemised estimate in a couple of minutes."
        ),
        "diagram": None,
        "takeaways": [
            "3-4kW systems: roughly £5,000-£7,000 installed.",
            "5-6kW systems with a battery: roughly £9,000-£14,000.",
            "Roof access, scaffolding, and panel/inverter quality all affect the final price.",
            "Use the formal quote tool for a number specific to your home, not a generic average.",
        ],
        "savings_note": None,
    },
    {
        "id": "lifespan",
        "topic": "Lifespan & warranty",
        "keywords": ["lifespan", "how long do panels last", "warranty", "guarantee",
                     "years last", "degrade", "wear out", "last", "lasting"],
        "answer": (
            "Most panels are warrantied to still produce at least 80-85% of their original "
            "output after 25 years, and many keep working well beyond that — they degrade "
            "very slowly, typically around 0.5% less output per year. Inverters (the unit "
            "converting solar power for home use) usually last 10-15 years and may need "
            "replacing once during the system's lifetime."
        ),
        "diagram": None,
        "takeaways": [
            "Panels are typically warrantied for 25 years, often still working well after that.",
            "Output degrades slowly — around 0.5% per year on average.",
            "Inverters usually last 10-15 years and may need one replacement over the system's life.",
            "We'll always tell you exactly what's covered, and for how long, before you commit.",
        ],
        "savings_note": None,
    },
    {
        "id": "permission",
        "topic": "Planning permission & grid connection",
        "keywords": ["planning permission", "permission", "listed building", "conservation",
                     "grid connection", "dno", "national grid", "permitted development"],
        "answer": (
            "Most UK homes can install solar under 'permitted development' rights, meaning "
            "no planning permission is needed — the main exceptions are listed buildings "
            "and some conservation areas, which we'll flag during your survey. Separately, "
            "your installer (us) notifies your electricity network operator (the DNO) "
            "before connecting the system, which is a standard paperwork step we handle "
            "for you, not something you need to organise."
        ),
        "diagram": None,
        "takeaways": [
            "Most installations don't need planning permission under permitted development rights.",
            "Listed buildings and some conservation areas are the main exceptions.",
            "Grid connection notification (to your DNO) is handled by us as standard paperwork.",
            "We confirm any planning requirements for your specific property during the site survey.",
        ],
        "savings_note": None,
    },
    {
        "id": "blackout",
        "topic": "Power cuts & grid independence",
        "keywords": ["power cut", "blackout", "grid goes down", "outage", "without grid",
                     "off grid", "power outage"],
        "answer": (
            "By default, standard grid-connected solar systems switch off automatically "
            "during a power cut, for safety reasons — this prevents your panels from "
            "feeding power back into a grid that engineers may be working on. If backup "
            "power during outages matters to you, it's possible with the right type of "
            "battery and inverter (an 'EPS' or backup-capable setup), which we can include "
            "in your quote."
        ),
        "diagram": None,
        "takeaways": [
            "Standard solar systems switch off in a power cut as a built-in safety feature.",
            "This protects grid engineers working on the network during an outage.",
            "Backup power during outages is possible with the right battery/inverter combination.",
            "Let us know if blackout resilience matters to you, and we'll quote the right setup.",
        ],
        "savings_note": None,
    },
]

GENERIC_FALLBACK = {
    "topic": "General enquiry",
    "answer": (
        "That's a great question, and it's specific enough that I'd rather give you an "
        "accurate answer than a guess. The most common things people ask us about are roof "
        "orientation, system sizing, battery storage, cost, and payback time — if one of "
        "those is close to what you meant, try rephrasing with one of those words. "
        "Otherwise, one of our engineers can answer this properly, free of charge, with no "
        "obligation."
    ),
    "diagram": None,
    "takeaways": [
        "Try mentioning a specific topic like roof, battery, cost, or payback for a tailored answer.",
        "Every question is logged so we can keep improving these answers over time.",
        "A real engineer can answer anything unusual directly, at no cost.",
        "A formal quote is still free and doesn't commit you to anything.",
    ],
    "savings_note": None,
}


def _normalise(text: str):
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)?", text.lower())


def match_question(question: str):
    """
    Returns the best-matching FAQ dict (plus a 'score') for a free-text
    question, or GENERIC_FALLBACK if nothing scores well enough.
    """
    q_lower = question.lower()
    q_tokens = set(_normalise(question))

    best_entry = None
    best_score = 0

    for entry in FAQ_BANK:
        score = 0
        for kw in entry["keywords"]:
            if " " in kw or "-" in kw:
                # phrase keyword: check substring match directly
                if kw in q_lower:
                    score += 2
            elif kw in q_tokens:
                score += 1
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry is None or best_score == 0:
        result = dict(GENERIC_FALLBACK)
        result["score"] = 0
        return result

    result = dict(best_entry)
    result["score"] = best_score
    return result


def estimate_payback(system_size_kw: float, install_cost_gbp: float):
    """
    Very rough, UK-average illustrative payback estimate — NOT a substitute
    for a personalised survey. Used to populate the 'savings_note' shown on
    sizing/payback answers in the Learn page.
    """
    annual_kwh = system_size_kw * AVG_UK_SUN_HOURS_PER_DAY * 365 * 0.85  # 0.85 = system losses factor
    annual_saving_gbp = annual_kwh * ELECTRICITY_RATE_GBP_PER_KWH * 0.6  # ~60% assumed self-use without battery
    payback_years = install_cost_gbp / annual_saving_gbp if annual_saving_gbp > 0 else None
    return {
        "annual_kwh": round(annual_kwh),
        "annual_saving_gbp": round(annual_saving_gbp),
        "payback_years": round(payback_years, 1) if payback_years else None,
    }
