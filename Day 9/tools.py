import csv, logging, os, smtplib
from email.message import EmailMessage
import chromadb
import gspread
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool

load_dotenv()  # reads secrets from .env
log = logging.getLogger("team")

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

CATALOG = {
    "v-guard glado 1200mm ceiling fan": 2300,
    "v-guard 3lt valco water heater": 3100,
    "v-guard 1 sqmm pvc wire 90m": 1911,
    "hager mcb 10a": 150,
    "hager mcb 20a": 150,
    "osram 0.5w yellow led bulb": 49,
}

SPEC_NOTES = {
    "v-guard glado 1200mm ceiling fan": "1200mm sweep · Pair with 10A MCB",
    "v-guard 3lt valco water heater": "3L Instant Geyser · Dedicated 20A MCB required",
    "v-guard 1 sqmm pvc wire 90m": "1.0 sqmm copper · Max 10A circuit",
    "hager mcb 10a": "10A 10kA Single Pole MCB · Lighting/Fan circuit",
    "hager mcb 20a": "20A 10kA Single Pole MCB · Water heater/heavy load circuit",
    "osram 0.5w yellow led bulb": "0.5W B22d LED · Low-power night/indicator lamp",
}

HOURS = {
    "monday": "9 am to 8 pm",
    "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm",
    "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm",
    "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm",
}

FAQS = {
    "shipping":     "We dispatch within 24-48 hours across Andhra Pradesh and 3-5 business days pan-India. Shipping is Rs 60, free above Rs 999.",
    "payment":      "We accept UPI, credit/debit cards, net banking, and Cash on Delivery (COD) up to Rs 5,000.",
    "cancellation": "Orders can be cancelled free of charge within 2 hours of placement before warehouse dispatch.",
    "returns":      "Unused electrical items in original sealed packaging can be returned or replaced within 7 days with unboxing video proof.",
    "warranty":     "All V-Guard, Hager, Siemens, and Osram products carry official manufacturer warranty against manufacturing defects.",
    "mcb_sizing":   "Electric water heaters (geysers) require a dedicated 20A MCB; ceiling fans and 1 sqmm PVC lighting wires pair with a 10A MCB.",
    "installation": "Powerproductes.com supplies genuine electrical products only; on-site electrician installation must be arranged locally by the buyer.",
    "bulk_orders":  "Contractor and bulk orders of 10 or more units qualify for GST invoice billing and special pricing approval from the owner.",
    "tracking":     "Tracking links are shared via email and SMS once dispatched from our Kakinada hub.",
    "pickup":       "Store pickup & dispatch desk hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="powerproductes_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

# Initialize Google Sheets service account adapter (gracefully falls back to CSV if not yet configured)
sheet = None
try:
    if os.path.exists("credentials.json") and os.environ.get("SHEET_ID"):
        gc = gspread.service_account(filename="credentials.json")
        sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1
except Exception:
    log.exception("Google Sheets initialization warning; CSV backup will be used")


def save_order_csv(order: dict, path: str = "data/orders.csv") -> None:
    """Fallback local CSV logger so no approved order is ever lost."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    fieldnames = ["name", "item", "qty", "delivery_city", "bulk_contractor", "spec_note", "total"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow({k: order.get(k, "") for k in fieldnames})


def save_order(order: dict) -> None:
    """Save approved order to Google Sheets, falling back to CSV if Sheets fails."""
    row = [
        order["name"],
        order["item"],
        order["qty"],
        order["delivery_city"],
        "Yes" if order["bulk_contractor"] else "No",
        order["spec_note"],
        order["total"],
    ]
    try:
        if sheet is None:
            raise RuntimeError("Google Sheet not connected")
        sheet.append_row(row)
        log.info("sheets: row added for %s", order["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_order_csv(order)


def send_email(to: str, subject: str, body: str) -> None:
    """Send invoice copy via Gmail SMTP_SSL using an App Password."""
    sender = os.environ.get("GMAIL_ADDRESS", "")
    password = os.environ.get("GMAIL_APP_PASSWORD", "")
    if not sender or not password or not to:
        log.warning("gmail: skipped sending email (missing GMAIL_ADDRESS, GMAIL_APP_PASSWORD, or recipient)")
        return
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(msg)
        log.info("gmail: sent '%s' to %s", subject, to)
    except Exception:
        log.exception("Email failed")


@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total discounted INR price and electrical spec note for a catalog item.

    Args:
        item: Catalog item, e.g. "v-guard glado 1200mm ceiling fan", "v-guard 3lt valco water heater",
              "v-guard 1 sqmm pvc wire 90m", "hager mcb 10a", "hager mcb 20a", or "osram 0.5w yellow led bulb"
        qty: Quantity requested
    """
    key = item.lower().strip()
    price = CATALOG.get(key)
    if price is None:
        return f"'{item}' is not in our catalog. Available items: {', '.join(CATALOG)}."
    spec = SPEC_NOTES.get(key, "")
    return f"{qty} x {item} = Rs {price * qty} ({spec})"


@tool
def is_open(day: str) -> str:
    """Check Powerproductes.com dispatch and support hours for a day of the week, e.g. 'sunday'."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."


@tool
def search_faq(question: str) -> str:
    """Search Powerproductes.com policies, warranty, installation, shipping, payment, and MCB sizing FAQs.
    Use for rules, policies, and electrical sizing guidance, not for exact catalog prices."""
    results = faq.query(query_texts=[question], n_results=3)
    docs = results.get("documents", [[]])[0]
    return "\n".join(docs) if docs else "No matching policy found."