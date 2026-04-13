# Fina Finance AI

Hi — this is my **first full project** I’m comfortable sharing publicly. I built it to get hands-on with a **real app** (not just notebooks): a small Streamlit UI, a bit of logic, live-ish market data, and **LLM-powered** explanations and chat. I’m treating it as a **stepping stone** toward deeper work in **AI and ML** — starting from “use an API well and ship something useful,” then growing from there.

If you’re another beginner: clone it, break it, fix it. That’s how I’m learning too. I leave this as a open source to be accessed and developed through your own insights .

---

## What it does

**Fina** v1 is a personal finance assistant aimed at an **Indian** context (₹, SIP, PPF, ELSS, Nifty, etc.). In one flow you can:

- See a **live market snapshot** (where data is available via Yahoo Finance).
- Enter **income and expenses**, pick an **investor level** (beginner → advanced), and **calculate** a simple long-term projection toward a **₹1 Crore** goal.
- View **metrics**, strategy text, **investment ideas** (expandable cards), an illustrative **SIP allocation pie chart** with per-instrument detail, and an optional **growth chart**.
- Get **short AI insights** (Groq) based on your numbers, and **chat** with an advisor persona that knows your last calculated plan when you’ve run a calculation.In future , I m planning on using a more powerful model , when needed . 

Data you calculate can be **saved locally** in SQLite (`finance.db`) on your machine — it’s not a hosted product; you run it yourself.
it saves the data from each user to give entries for data analysis , which then can be accessed by our api's to give more centered results .

Plans for v2 :
- Get a better AI model 
- to integrate ML models to give analytical adivices .
- Other module using ML --- finance treacker ---

## Tech stack

| Piece | Role |
|--------|------|
| **Streamlit** | Web UI |
| **Python** | App + finance logic (`app.py`, `finance.py`) |
| **SQLite** | Local persistence |
| **yfinance** | Market data |
| **Groq API** | Insights + chat (Llama-class model) |
| **Matplotlib** | Charts |

I learned everything as I went through the code , function by funtion , I did use AI to debug like cursor . Most of the functions are done by hand and with insight from me about bussiness .

---

## Prerequisites

- **Python 3.10+** recommended (3.9 may work; I develop on a current 3.x).
- A **Groq** API key if you want AI insights and chat ([Groq Console](https://console.groq.com/) — free tier is enough to experiment).

---

## Setup

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd "Project fina"
   ```

2. **Create a virtual environment** (recommended)

   ```bash
   python -m venv .venv
   ```

   Activate it:

   - **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
   - **macOS / Linux:** `source .venv/bin/activate`

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment variables**

   Create a file named `.env` in the project root (same folder as `app.py`). **Do not commit this file** — add `.env` to `.gitignore` if it isn’t already.

   ```env
   GROQ_API_KEY=your_key_here
   ```

   Without `GROQ_API_KEY`, the app still runs for calculations and market data; AI sections will show a clear message instead of failing mysteriously.

---

## Run the app

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`). Open it in your browser.

---

## Project layout

```
.
├── app.py           # Streamlit UI, theme injection, flows
├── finance.py       # DB, savings/investment math, market fetch, Groq prompts
├── requirements.txt # Python dependencies
├── README.md        # You are here
└── finance.db       # Created automatically after first save (local SQLite)
```

---

## What I’m learning (and what’s next for me)

This project forced me to think beyond “run a model once”:

- Wiring **APIs** safely (keys in `.env`, no secrets in code).
- **Session state** and reruns in Streamlit.
- **UX basics**: dark theme, errors that say something useful, keeping the layout readable.
- **Prompting** and system context for a small finance assistant.

**Next steps on my path toward AI/ML** might include: evaluation of answers, retrieval over real docs, a proper config for models, tests, or a tiny “progress over time” feature — but I’m deliberately not pretending this repo is more than it is. It’s a **first project** and a **base camp**, not a finished product.

---

## Important disclaimer

This tool is for **education and exploration only**. It is **not** financial, tax, or investment advice. Numbers and projections are **illustrative**. Markets and APIs can be wrong or unavailable. **Always** verify with a qualified professional before making real decisions.

---

## Acknowledgements

- **Groq** for fast LLM inference APIs.
- **Streamlit** for making a solo dev’s first UI feel achievable.

---

## License

I haven’t picked a license yet. If you fork or reuse, please treat this as **personal / educational** until I add one. (Suggestions welcome.)

---

Thanks for reading. If you’re early in your journey too — keep building.
