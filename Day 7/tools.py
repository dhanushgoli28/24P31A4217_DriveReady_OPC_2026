import csv, os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

# Real discounted INR catalog prices from powerproductes.com
CATALOG = {
    "V GUARD GLADO 400 ORO IMPACT 1200MM": 2300,
    "V GUARD 3LT VALCO ELECTRIC WATER HEATER WITH PIPES": 3100,
    "V GUARD 1 SQMM PVC WIRE 90 METERS": 1911,
    "Hager Mcb 10A 10KA": 150,
    "Hager Mcb 20A 10Ka": 150,
    "V GUARD GLADO PRIME TITANIUM ROSE": 3200,
    "Osram Led 0.5w Yellow B22d": 49,
}

# Quick electrical spec/safety lookup per SKU
SPEC_NOTES = {
    "V GUARD GLADO 400 ORO IMPACT 1200MM": "1200mm sweep · Pair with 10A MCB",
    "V GUARD 3LT VALCO ELECTRIC WATER HEATER WITH PIPES": "3L Instant · Dedicated 20A MCB required",
    "V GUARD 1 SQMM PVC WIRE 90 METERS": "90m coil · Max 10A lighting/fan circuit",
    "Hager Mcb 10A 10KA": "10A protection · Lighting & ceiling fans",
    "Hager Mcb 20A 10Ka": "20A protection · Geysers & heavy loads",
    "V GUARD GLADO PRIME TITANIUM ROSE": "1200mm decorative · Pair with 10A MCB",
    "Osram Led 0.5w Yellow B22d": "0.5W B22d · Standard 10A lighting circuit",
}

def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved Powerproductes order to the orders file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["name", "item", "qty", "delivery_city", "bulk_contractor", "spec_note", "total"]
        )
        if is_new:
            writer.writeheader()
        writer.writerow(order)