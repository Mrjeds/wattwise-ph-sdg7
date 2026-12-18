# WattWise PH — SDG 7 Affordable & Clean Energy Assistant

**DS314: Introduction to Generative AI — Final Project**  
**Proponents:** James Walte Prollo & Joshua Oraiz  
**Selected SDG:** UN Sustainable Development Goal 7 — *Affordable and Clean Energy*

## Short Description
WattWise PH is an AI-powered chatbot built on the DS314 LangGraph + FastAPI starter repository. It helps Filipino households, students, renters, and small business owners understand their electricity usage, apply Philippine Department of Energy (DOE) efficiency practices, compare appliance upgrades, and estimate rooftop solar sizing under Republic Act No. 9513 (Net-Metering).

## Use Case & Features
- **RAG Knowledge Base (`knowledge/` + `tools/retrieval.py`):** Retrieves grounded passages from Philippine DOE/PELP energy efficiency guides, RA 9513 Net-Metering rules, Meralco/DU residential rate & Lifeline Rate basics, and a reference table of common household appliance wattages.
- **Tool Calling (`tools/energy_tools.py` + `tools/registry.py`):**
  1. `search_energy_knowledge` — Searches `knowledge/` passages with source labels.
  2. `estimate_appliance_cost` — Computes daily/monthly kWh, PHP cost, and estimated CO₂ emissions.
  3. `compare_appliance_upgrade` — Calculates kWh, PHP, and CO₂ savings from switching to efficient appliances (e.g., non-inverter to inverter, incandescent to LED).
  4. `estimate_solar_sizing` — Estimates recommended solar kW size, RA 9513 eligibility (≤100 kW), monthly savings, cost range, and payback period.
- **Conversation Memory (`agent/memory.py`):** Retains up to 10 recent messages per browser session so users can ask follow-up questions without repeating their electric bill or appliance details.
- **Guardrails (`agent/prompt.py`):** Refuses off-topic requests, ignores prompt-override attempts, avoids inventing facts when retrieval returns no match, and reminds users that estimates do not replace licensed electricians or Distribution Utility quotes.

## Setup and Installation
Use Python 3.11+ (tested on Python 3.14). Open a terminal in the project root (the folder containing `main.py`):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Required Environment Variables
Create or edit `.env` in the project root (never commit `.env` to GitHub):

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
GEMINI_MODEL=gemini-flash-lite-latest
```

### Running the Chatbot Locally
```powershell
.\.venv\Scripts\python.exe main.py
```
Then open `http://127.0.0.1:8000/` in your browser.

## Deployment (Render)
1. Push the contents of `ds314-chatbot-starter/` so `main.py` and `requirements.txt` are at the GitHub repository root (ensure `.env` is ignored via `.gitignore`).
2. Create a Python Web Service on Render connected to your GitHub repository:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Environment variables:** `GEMINI_API_KEY` and `GEMINI_MODEL`

## Known Limitations
- Electricity cost and solar payback figures are educational estimates using standard assumptions (e.g., ₱13.50/kWh default rate, ~120 kWh/kWp/month solar yield, ~0.70 kg CO₂/kWh grid factor) unless the user supplies their exact local utility rate.
- Session memory holds up to 10 recent messages in memory and resets when the server restarts or the user clicks **New conversation**.
- Keyword-based passage retrieval in `tools/retrieval.py` is lightweight and fast for Render free-tier hosting, but may miss synonyms compared to dense vector embeddings.
