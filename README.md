# Voltsage Solutions — Website

A self-contained Streamlit website for Voltsage Solutions, a UK solar PV
design, installation, consultancy, and predictive maintenance firm. Built
around two goals: generating leads through a self-service PDF quotation
tool, and educating visitors with a plain-English "Ask a Layman Question"
hub.

## Pages

| Page | What it does |
|---|---|
| **Home** | Hero, key stats, services preview |
| **Services** | Detailed cards for all four service lines |
| **Learn** | Free-text Q&A engine with diagrams, takeaways, and rough savings estimates |
| **Quote** | Self-service quote form → PDF download + lead logged to CSV |
| **About** | Mission, approach, location |
| **Contact** | Address/phone/email + a contact form logged to CSV |

## Project structure

```
voltsage/
├── app.py                  # Home page (entry point)
├── pages/
│   ├── 1_Services.py
│   ├── 2_Learn.py
│   ├── 3_Quote.py
│   ├── 4_About.py
│   └── 5_Contact.py
├── utils.py                 # Branding, styling, CSV helpers — edit here to rebrand
├── faq_engine.py             # Rule-based FAQ bank + matching logic
├── ai_engine.py               # Optional OpenAI-powered answers (off by default)
├── pricing.py                  # Quote pricing logic
├── pdf_generator.py             # Builds the PDF quote (reportlab)
├── data/                          # CSV "database" (sample rows included)
│   ├── leads.csv
│   ├── questions.csv
│   └── contact_messages.csv
├── .streamlit/
│   ├── config.toml                 # Theme colours
│   └── secrets.toml.example         # Copy → secrets.toml to enable AI answers
└── requirements.txt
```

A note on navigation: the brief mentioned `streamlit-option-menu`, but this
build uses Streamlit's native `pages/` folder convention instead — it
ships in modern Streamlit, needs no extra dependency, and renders an
automatic sidebar with no routing code to maintain. `st.page_link` is used
for in-page "Get a Quote" call-to-action buttons.

## Local setup

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run it
streamlit run app.py
```

The site opens at `http://localhost:8501`. No API keys or external
accounts are required to use every feature — the Learn page's rule-based
engine and the Quote page's PDF generator both work fully offline.

## Deploying to Streamlit Community Cloud

1. Push this folder to a GitHub repository (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with
   GitHub.
3. Click **New app**, select the repository, branch, and set the main
   file path to `app.py`.
4. Click **Deploy**. Streamlit Cloud installs `requirements.txt`
   automatically.
5. (Optional) If you want AI-enhanced Learn answers, go to **App
   settings → Secrets** and paste:
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
   Without this, the site works identically using the rule-based engine.

### A note on the `data/` CSVs on Streamlit Cloud

Streamlit Cloud's filesystem is ephemeral — anything written to `data/*.csv`
while the app is running (new leads, new questions, new contact messages)
will reset whenever the app restarts or redeploys. For a production
deployment with real customers, swap the `append_row()` calls in `utils.py`
for a real database or a Google Sheet (e.g., via `gspread`) so lead data
survives restarts.

## Customizing

**Branding / contact details / pricing assumptions:** all in `utils.py`
at the top — company name, address, phone, brand colours, and the UK
solar averages used in rough estimates.

**Pricing:** edit the constants at the top of `pricing.py` —
`SERVICE_FEES_GBP`, `COST_PER_KW_GBP`, and `BATTERY_SURCHARGE_GBP`. VAT
rate lives in `utils.py` as `VAT_RATE` (currently set to the standard 20%
per the project brief — note that UK residential solar/battery
installations may qualify for a 0% VAT relief; check current HMRC
guidance before using this for real quotes).

**Adding a new FAQ to the Learn page:** open `faq_engine.py` and append a
new dictionary to `FAQ_BANK`, following the shape of the existing entries:

```python
{
    "id": "your_id",
    "topic": "Short topic name",
    "keywords": ["word1", "word2", "a phrase"],
    "answer": "Plain-English answer, a few sentences.",
    "diagram": "Optional ASCII diagram, or None",
    "takeaways": ["Bullet 1", "Bullet 2", "Bullet 3"],
    "savings_note": None,  # or "estimate" to show the payback calculator
}
```
The more natural keyword variations you list, the better the matching —
no machine learning involved, just keyword overlap, so it's fully
predictable and easy to debug.

**Enabling AI-enhanced answers:** copy `.streamlit/secrets.toml.example`
to `.streamlit/secrets.toml`, add your `OPENAI_API_KEY`, then tick the
checkbox in the expander at the top of the Learn page. Any failure (no
key, no internet, API error) silently falls back to the rule-based engine
— visitors never see a broken page.

## Known limitations of this demo

- CSV files are used as a simple data store; they are not safe for
  concurrent writes at high traffic and reset on Streamlit Cloud restarts
  (see note above).
- The contact form logs messages to CSV; a commented-out `smtplib` example
  for sending real emails is included at the bottom of `pages/5_Contact.py`.
- All pricing and UK solar averages are illustrative defaults for this
  demo — replace with your real rate card and verified figures before
  using this for live customer quotes.
