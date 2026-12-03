# Powerproductes.com — Multi-Agent AI Workforce (Website Widget & Telegram Bot)

An autonomous, human-in-the-loop **Multi-Agent AI Workforce** built for **Powerproductes.com** (Indian electrical appliances, switchgear, wires, and lighting). Powered by **LangGraph**, **Groq LLM**, **ChromaDB**, **FastAPI**, and **python-telegram-bot**, it handles technical electrical/MCB spec queries, collects multi-turn customer orders, pauses for real-time **Store Owner Approval**, and logs confirmed orders to **Google Sheets** (with automatic CSV fallback) while emailing INR invoices.

---

## Architecture & Agent Workforce

```text
Customer (Website Chat Widget / Telegram Bot)
                     │
                     ▼
           ┌───────────────────┐
           │    Supervisor     │  (LangGraph Router + MemorySaver Checkpointer)
           └─────────┬─────────┘
         ┌───────────┼───────────┐
         ▼           ▼           ▼
   ┌──────────┐ ┌──────────┐ ┌────────────────┐
   │  Sales   │ │Marketing │ │ Owner Approval │  ◄── Human-in-the-Loop Interrupt
   │  Agent   │ │  Agent   │ │   (Yes / No)   │
   └────┬─────┘ └──────────┘ └───────┬────────┘
        │                            │ (On Approval)
        ▼                            ▼
  ChromaDB Catalog            ┌──────────────┐
  & MCB Spec Lookup           │  Operations  │ ──► Google Sheets / data/orders.csv
                              │    Agent     │ ──► Gmail Invoice Notification
                              └──────────────┘
```

### Key Capabilities
* **Catalog & Electrical Spec Grounding (`tools.py`):** Semantic ChromaDB search (`search_catalog`) and exact deterministic INR price/spec calculation (`get_price`) across V-Guard fans, water heaters, PVC wires, Hager MCBs, and Osram LED bulbs—preventing price or rating hallucinations.
* **Multi-Turn Order Collection (`agents.py`):** Tracks customer conversations across turns (`thread_id`) to extract Customer Name, SKU, Quantity, Delivery City, and Contractor/GST status.
* **Human-in-the-Loop Owner Approval (`team.py`):** Uses LangGraph `interrupt()` so no order is confirmed or invoiced until the Store Owner approves it via **Telegram Inline Buttons (`Approve` / `Decline`)** or the **Web Owner Console (`/owner`)**.
* **Automated Order Logging & Invoicing:** Approved orders append directly to **Google Sheets** (with automatic fallback to `data/orders.csv` if `credentials.json` is omitted) and trigger an automated **Gmail** invoice copy.
* **Dual Deployment Channels:**
  1. **Telegram Bot (`bot.py`):** Customer ordering + instant owner approval buttons on mobile.
  2. **Embeddable Website Widget (`server.py` + `widget.js`):** Drop-in `<script>` integration for `powerproductes.com` + PIN/Key-protected Owner Dashboard (`/owner`).

---

## Project Structure

```text
Powerproductes-AI-Workforce/
├── agents.py          # Sales, Marketing, Operations agents & catalog normalization
├── team.py            # LangGraph Supervisor state machine & interrupt checkpointing
├── tools.py           # Product catalog, ChromaDB indexing, Google Sheets/CSV & Gmail tools
├── bot.py             # Telegram bot interface with inline Approve/Decline buttons
├── server.py          # FastAPI backend, /widget.js script, Demo Storefront & /owner console
├── requirements.txt   # Python dependencies
├── .env               # API keys & configuration (excluded from Git)
├── credentials.json   # Google Service Account key for Sheets (excluded from Git)
└── data/
    ├── chroma/        # Local ChromaDB vector index for catalog search
    └── orders.csv     # Automatic local fallback log for approved orders
```

---

## Setup & Installation

### 1. Clone & Create Virtual Environment
```powershell
git clone <your-repo-url>
cd Powerproductes-AI-Workforce
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
Create a `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_groq_api_key

# Required for Telegram Bot (bot.py)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
OWNER_CHAT_ID=your_numeric_telegram_chat_id

# Required for Website Server Owner Dashboard (server.py)
OWNER_API_KEY=powerproductes-owner-secret

# Optional — Google Sheets Live Sync (falls back to data/orders.csv if omitted)
SHEET_ID=your_google_sheet_id

# Optional — Gmail Invoice Delivery
GMAIL_ADDRESS=your_gmail@gmail.com
GMAIL_APP_PASSWORD=your_16_char_app_password
OWNER_EMAIL=owner_email@gmail.com
```

### 3. Optional: Google Sheets Setup (`credentials.json`)
1. Enable **Google Sheets API** and **Google Drive API** in Google Cloud Console.
2. Create a **Service Account**, download its JSON key, and save it as `credentials.json` in the project root.
3. Share your target Google Sheet (`Powerproductes Orders`) with the service account's `client_email` as **Editor**, with Row 1 headers:
   `name | item | qty | delivery_city | bulk_contractor | spec_note | total`

---

## Running the System

### Option A: Run the Telegram Bot
```powershell
python bot.py
```
* **Commands:** `/start` (reset session), `/menu` (view catalog & MCB guide), `/myid` (get your numeric Telegram chat ID for `OWNER_CHAT_ID`).
* **Testing:** Message the bot via its direct link (`https://t.me/<YourBotUsername>`) from a customer account, place an order, and tap **Approve** on the Owner phone.

### Option B: Run the Website AI Server & Owner Console
```powershell
uvicorn server:app --reload --port 8000
```
* **Customer Storefront Demo & Chat Widget:** `http://localhost:8000/`
* **Store Owner Approval & Marketing Console:** `http://localhost:8000/owner` (Authenticate using `OWNER_API_KEY`)
* **Health Check:** `http://localhost:8000/health`

### Embedding on Live `powerproductes.com`
Once `server.py` is deployed over HTTPS (e.g., Render, Railway, or AWS), add this single line before `</body>` on `powerproductes.com`:
```html
<script src="https://YOUR-DEPLOYED-DOMAIN/widget.js" data-api="https://YOUR-DEPLOYED-DOMAIN"></script>
```

---

## Security & Git Hygiene
Ensure `.gitignore` excludes sensitive files before pushing to GitHub:
```gitignore
.venv/
.env
credentials.json
data/
__pycache__/
*.log
```