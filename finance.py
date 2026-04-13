import os
import sqlite3
import yfinance as yf
from groq import Groq
from dotenv import load_dotenv

load_dotenv()   # reads GROQ_API_KEY from .env automatically

GROQ_MODEL = "llama-3.3-70b-versatile"   # free, fast, excellent for finance Q&A

# ── Database ─────────────────────────────────────────────────────────────────

DB_NAME = "finance.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            income        REAL,
            expenses      REAL,
            savings       REAL,
            investment    REAL,
            years_needed  REAL
        )
    """)
    conn.commit()
    conn.close()

def save_user(income, expenses, savings, investment, years_needed):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "INSERT INTO users (income, expenses, savings, investment, years_needed) VALUES (?,?,?,?,?)",
        (income, expenses, savings, investment, years_needed)
    )
    conn.commit()
    conn.close()

def get_latest_record():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM users ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row

def get_all_records():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM users ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

# ── Core Finance Logic ────────────────────────────────────────────────────────

def calculate_savings(income, expenses):
    return max(income - expenses, 0)

INVESTMENT_LEVELS = {
    "1": {
        "level"       : "Beginner",
        "risk"        : "Low Risk",
        "return_rate" : 0.08,
        "plan"        : "Start with capital-safe, government-backed, and low-volatility instruments.",
        "invest_pct"  : 0.30,
        "options": [
            {
                "name"       : "PPF (Public Provident Fund)",
                "description": "Government-backed, 15-year lock-in. Tax-free returns under EEE status.",
                "returns"    : "7.1% p.a. (fixed, government-set)",
                "min_invest" : "₹500/year",
                "risk"       : "Zero — sovereign guarantee",
                "where"      : "Post office, SBI, HDFC Bank, ICICI Bank"
            },
            {
                "name"       : "FD (Fixed Deposit)",
                "description": "Lock in money for a fixed period. Returns are guaranteed.",
                "returns"    : "6.5%–7.5% p.a.",
                "min_invest" : "₹1,000",
                "risk"       : "Very low — DICGC insured up to ₹5 lakh",
                "where"      : "Any bank or NBFC (SBI, HDFC, Bajaj Finance)"
            },
            {
                "name"       : "RD (Recurring Deposit)",
                "description": "Fixed monthly deposit. Great habit-builder for new savers.",
                "returns"    : "6%–7% p.a.",
                "min_invest" : "₹100/month",
                "risk"       : "Very low",
                "where"      : "Any bank or post office"
            },
            {
                "name"       : "Liquid Mutual Funds",
                "description": "Short-term debt instruments. Better returns than savings account. Withdraw anytime.",
                "returns"    : "6.5%–7.5% p.a.",
                "min_invest" : "₹500 SIP or ₹5,000 lumpsum",
                "risk"       : "Very low",
                "where"      : "Groww, Zerodha Coin, Paytm Money"
            },
            {
                "name"       : "Nifty 50 Index Fund SIP",
                "description": "Monthly SIP tracking India's top 50 companies. Best starter equity option.",
                "returns"    : "12%–14% p.a. historical (not guaranteed)",
                "min_invest" : "₹500/month",
                "risk"       : "Moderate — market-linked but diversified",
                "where"      : "UTI Nifty 50, HDFC Index Fund via Groww/Zerodha"
            },
            {
                "name"       : "SGB (Sovereign Gold Bonds)",
                "description": "Government bonds linked to gold price + 2.5% p.a. interest. No storage risk.",
                "returns"    : "Gold appreciation + 2.5% p.a.",
                "min_invest" : "1 gram of gold (~₹6,000–7,000)",
                "risk"       : "Low — sovereign guarantee on interest",
                "where"      : "RBI, stock exchanges, banks (during issuance windows)"
            },
        ]
    },
    "2": {
        "level"       : "Intermediate",
        "risk"        : "Medium Risk",
        "return_rate" : 0.13,
        "plan"        : "Diversify across equity mutual funds, tax savers, and alternative assets.",
        "invest_pct"  : 0.50,
        "options": [
            {
                "name"       : "ELSS (Equity Linked Saving Scheme)",
                "description": "Tax-saving mutual fund with 3-year lock-in. Best combo of 80C saving + growth.",
                "returns"    : "12%–16% p.a. historical",
                "min_invest" : "₹500/month SIP",
                "risk"       : "Medium — equity-linked",
                "where"      : "Mirae Asset ELSS, Axis ELSS, Quant ELSS via Groww/Zerodha"
            },
            {
                "name"       : "Flexi-cap / Multi-cap Mutual Funds",
                "description": "Fund manager allocates freely across large, mid, small cap. All-weather fund.",
                "returns"    : "12%–18% p.a. historical",
                "min_invest" : "₹1,000/month SIP",
                "risk"       : "Medium",
                "where"      : "Parag Parikh Flexi Cap, Quant Flexi Cap"
            },
            {
                "name"       : "NPS (National Pension System)",
                "description": "Government pension scheme with extra ₹50,000 tax deduction under 80CCD(1B).",
                "returns"    : "9%–12% p.a. (equity mix)",
                "min_invest" : "₹500/contribution",
                "risk"       : "Low to Medium",
                "where"      : "eNPS portal, HDFC Pension, SBI Pension"
            },
            {
                "name"       : "REITs (Real Estate Investment Trusts)",
                "description": "Own commercial real estate without buying property. Pays quarterly dividends.",
                "returns"    : "8%–12% p.a.",
                "min_invest" : "~₹300–400 per unit",
                "risk"       : "Medium",
                "where"      : "Embassy REIT, Mindspace REIT via Zerodha/Groww"
            },
            {
                "name"       : "Gold ETF",
                "description": "Buy gold digitally on the stock exchange. Tracks actual gold price.",
                "returns"    : "~10–12% p.a. long term",
                "min_invest" : "~₹60–70 per unit",
                "risk"       : "Medium — commodity price risk",
                "where"      : "Nippon Gold ETF, HDFC Gold ETF via Zerodha/Upstox"
            },
            {
                "name"       : "Corporate Bonds / Debt Funds",
                "description": "Higher yield than FD for higher-rated bonds.",
                "returns"    : "7%–10% p.a.",
                "min_invest" : "₹1,000 (debt funds) or ₹10,000 (bonds)",
                "risk"       : "Low to Medium — credit risk on issuer",
                "where"      : "Wint Wealth, GoldenPi, Groww (debt funds)"
            },
        ]
    },
    "3": {
        "level"       : "Advanced",
        "risk"        : "High Risk",
        "return_rate" : 0.20,
        "plan"        : "Aggressive wealth creation through direct equity, small caps, and alternatives.",
        "invest_pct"  : 0.70,
        "options": [
            {
                "name"       : "Direct Equity (Individual Stocks)",
                "description": "Buy shares on NSE/BSE. High return potential with high volatility.",
                "returns"    : "Unlimited upside — can also lose capital",
                "min_invest" : "Price of 1 share",
                "risk"       : "High — requires research and monitoring",
                "where"      : "Zerodha, Upstox, Angel One, ICICI Direct"
            },
            {
                "name"       : "Small & Mid-cap Mutual Funds",
                "description": "High growth potential. Very volatile short term — needs 5–7 year horizon.",
                "returns"    : "15%–25% p.a. historical",
                "min_invest" : "₹500/month SIP",
                "risk"       : "High",
                "where"      : "Quant Small Cap, Nippon Small Cap, Axis Midcap"
            },
            {
                "name"       : "US / International Funds",
                "description": "Invest in S&P 500 or NASDAQ. Hedge against rupee depreciation.",
                "returns"    : "10%–18% p.a. in USD + forex gains",
                "min_invest" : "₹500/month SIP",
                "risk"       : "Medium-High — currency + market risk",
                "where"      : "Motilal Oswal S&P 500, Mirae Asset NYSE FANG+"
            },
            {
                "name"       : "PMS (Portfolio Management Service)",
                "description": "Professional manager handles your direct stock portfolio.",
                "returns"    : "15%–30% p.a. target (not guaranteed)",
                "min_invest" : "₹50 lakh minimum",
                "risk"       : "High",
                "where"      : "Marcellus, Motilal Oswal PMS, ASK Wealth"
            },
            {
                "name"       : "P2P Lending",
                "description": "Lend directly to borrowers via RBI-regulated platforms.",
                "returns"    : "10%–14% p.a.",
                "min_invest" : "₹500 per loan",
                "risk"       : "High — borrower default risk",
                "where"      : "LenDenClub, Faircent, Liqiloans"
            },
            {
                "name"       : "Crypto (Small Allocation Only)",
                "description": "Extremely volatile. Keep under 5% of portfolio. BTC and ETH only.",
                "returns"    : "Highly variable — can 10x or go to zero",
                "min_invest" : "₹100",
                "risk"       : "Very High",
                "where"      : "CoinDCX, WazirX"
            },
        ]
    }
}

def investment_plan(savings, choice):
    level_data   = INVESTMENT_LEVELS[choice]
    invest_pct   = level_data["invest_pct"]
    rate         = level_data["return_rate"]
    investment   = round(savings * invest_pct, 2)

    target       = 10_000_000    # ₹1 crore
    monthly_rate = rate / 12
    years_needed = 0

    if investment > 0:
        amount, months = 0, 0
        while amount < target and months < 600:
            amount  = (amount + investment) * (1 + monthly_rate)
            months += 1
        years_needed = round(months / 12, 1)

    amount = 0
    for _ in range(60):
        amount = (amount + investment) * (1 + monthly_rate)
    future_value = round(amount, 2)

    return {
        "level"        : level_data["level"],
        "risk"         : level_data["risk"],
        "plan"         : level_data["plan"],
        "return_rate"  : rate,
        "investment"   : investment,
        "years_needed" : years_needed,
        "future_value" : future_value,
        "options"      : level_data["options"],
    }

# ── Real Market Data ──────────────────────────────────────────────────────────

MARKET_TICKERS = {
    "Nifty 50"   : "^NSEI",
    "Sensex"     : "^BSESN",
    "Nifty Bank" : "^NSEBANK",
    "Gold (MCX)" : "GC=F",
}

ETF_TICKERS = {
    "Nifty BeES"    : "NIFTYBEES.NS",
    "Gold BeES"     : "GOLDBEES.NS",
    "SBI Nifty ETF" : "SETFNIF50.NS",
}

def get_market_data():
    """
    Returns for each ticker:
      - today_pct   : 1-day % change (like a live ticker)
      - fiveyr_pct  : 5-year % total return (like Google Finance graph label)
      - current     : latest closing price (kept for tooltip / reference)
      - currency    : ₹ or $
    """
    results = {}
    for name, ticker in {**MARKET_TICKERS, **ETF_TICKERS}.items():
        try:
            t    = yf.Ticker(ticker)
            hist = t.history(period="5y")   # pull 5 years in one call
            if len(hist) < 2:
                continue

            price_now   = hist["Close"].iloc[-1]
            price_prev  = hist["Close"].iloc[-2]
            price_5y    = hist["Close"].iloc[0]

            today_pct  = ((price_now - price_prev) / price_prev) * 100
            fiveyr_pct = ((price_now - price_5y)   / price_5y)   * 100

            currency = "₹" if (
                ".NS" in ticker
                or ticker.startswith("^NSE")
                or ticker.startswith("^BSE")
            ) else "$"

            results[name] = {
                "current"    : round(price_now, 2),
                "today_pct"  : round(today_pct, 2),
                "fiveyr_pct" : round(fiveyr_pct, 1),
                "currency"   : currency,
            }
        except Exception:
            pass
    return results

# ── Groq AI — Insights ────────────────────────────────────────────────────────

def get_ai_insights(income, expenses, savings, investment, level, years_needed, future_value):
    """One-shot personalised snapshot. No conversation history needed."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    savings_rate  = (savings / income * 100) if income > 0 else 0
    expense_ratio = (expenses / income * 100) if income > 0 else 0

    prompt = f"""You are a friendly personal finance advisor for an Indian user.
Analyse this profile and give exactly 4 short, actionable insights.

Profile:
- Monthly Income   : ₹{income:,.0f}
- Monthly Expenses : ₹{expenses:,.0f}  ({expense_ratio:.1f}% of income)
- Monthly Savings  : ₹{savings:,.0f}  ({savings_rate:.1f}% savings rate)
- Investor Level   : {level}
- Monthly Investment: ₹{investment:,.0f}
- Years to ₹1 Crore: {years_needed}
- 5-Year Projection: ₹{future_value:,.0f}

Rules:
- Each insight: max 2 sentences, specific to their numbers.
- Use Indian context (PPF, SIP, ELSS, Nifty, etc.).
- No bullet points. Separate insights with a blank line.
- Insight topics: (1) savings rate, (2) expense reduction tip,
  (3) is their investor level appropriate, (4) a motivational milestone."""

    response = client.chat.completions.create(
        model    = GROQ_MODEL,
        messages = [{"role": "user", "content": prompt}],
        max_tokens = 600,
        temperature = 0.7,
    )
    return response.choices[0].message.content

# ── Groq AI — Chatbot ─────────────────────────────────────────────────────────

def build_system_prompt(profile: dict) -> str:
    if not profile:
        return (
            "You are Fina, a friendly Indian personal finance advisor. "
            "The user hasn't calculated their plan yet — encourage them to enter "
            "their income and expenses and click Calculate. You can still answer "
            "general Indian finance questions (PPF, SIP, ELSS, Nifty, etc.) in the meantime. "
            "Keep replies concise — 3 to 5 sentences unless more detail is requested."
        )

    savings_rate  = (profile["savings"] / profile["income"] * 100) if profile["income"] > 0 else 0
    expense_ratio = (profile["expenses"] / profile["income"] * 100) if profile["income"] > 0 else 0

    return f"""You are Fina, a friendly and knowledgeable Indian personal finance advisor \
(NSE, BSE, SEBI, Indian tax law).

User's current profile:
  Monthly income    : ₹{profile["income"]:,.0f}
  Monthly expenses  : ₹{profile["expenses"]:,.0f}  ({expense_ratio:.1f}% of income)
  Monthly savings   : ₹{profile["savings"]:,.0f}  ({savings_rate:.1f}% savings rate)
  Investor level    : {profile["level"]} ({profile["risk"]})
  Monthly SIP       : ₹{profile["investment"]:,.0f}
  Target return     : {profile["return_rate"]*100:.0f}% p.a.
  Years to ₹1 Cr   : {profile["years_needed"]}
  5-year projection : ₹{profile["future_value"]:,.0f}

Guidelines:
- Answer specifically about this user's numbers when relevant.
- Be concrete — give real return ranges and platform names.
- Acknowledge risk honestly when discussing volatile instruments.
- Keep replies conversational, 3–6 sentences unless the user asks for a deep dive.
- Always use ₹ and Indian number formatting (lakhs, crores).
- Never invent fund NAVs or current prices."""


def get_chat_response(messages: list, profile: dict) -> str:
    """Full conversation history sent on every call — Groq is stateless like all LLM APIs."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    groq_messages = [{"role": "system", "content": build_system_prompt(profile)}] + messages

    response = client.chat.completions.create(
        model       = GROQ_MODEL,
        messages    = groq_messages,
        max_tokens  = 1024,
        temperature = 0.7,
    )
    return response.choices[0].message.content