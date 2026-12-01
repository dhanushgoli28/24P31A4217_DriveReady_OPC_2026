# Powerproductes.com — Human-in-the-Loop Electrical Order & Spec Agent

An Agentic AI workflow built with **LangGraph**, **LangChain**, **Groq (`openai/gpt-oss-120b`)**, and **Pydantic** for [Powerproductes.com](https://www.powerproductes.com)—an Indian electrical, hardware, and home appliances e-commerce storefront.

## Problem Statement
Customers and contractors ordering electrical equipment (ceiling fans, electric geysers, PVC wires, MCBs, LED bulbs) often submit unstructured natural-language requests and require safety/specification verification alongside store-owner approval before fulfillment.

This agent automates end-to-end order intake while keeping a human in the loop:
1. **Structured Order & Spec Extraction (`sales` node):** Parses natural-language customer messages into validated Pydantic schemas, maps requests to real `powerproductes.com` SKUs, attaches electrical safety notes (e.g., MCB amperage & wire gauge pairing), and computes total INR pricing.
2. **Human-in-the-Loop Approval (`owner_approval` node):** Uses LangGraph's `interrupt()` and `InMemorySaver` checkpointing to pause execution and request store-owner confirmation (`yes` / `no`).
3. **Conditional Fulfillment (`operations` / `decline` nodes):** Logs approved orders to `data/orders.csv` or gracefully declines unapproved orders.

## Project Structure
```text
├── app.py              # CLI interface with LangGraph interrupt & Command(resume) loop
├── graph.py            # StateGraph definition, Pydantic Order schema, and workflow nodes
├── tools.py            # Groq LLM setup, Powerproductes SKU catalog, spec notes & CSV logger
├── requirements.txt    # Python dependencies
└── data/
    └── orders.csv      # Auto-generated log of owner-approved orders
```

## Setup & Usage

1. **Clone the repository and create a virtual environment:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure your Groq API key:**
   Create a `.env` file in the root directory (UTF-8 encoded):
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. **Run the agent:**
   ```bash
   python app.py
   ```

## Example Interaction
```text
Customer (or 'quit'): Hi, I'm Dhanush from Kakinada. I need 2 V-Guard Glado 400 Oro Impact 1200mm ceiling fans.
OWNER, approve? Dhanush · 2 x V GUARD GLADO 400 ORO IMPACT 1200MM · Kakinada · contractor=False · [1200mm sweep · Pair with 10A MCB] · Rs 4600
yes / no: yes
Bot: Confirmed, Dhanush! 2 x V GUARD GLADO 400 ORO IMPACT 1200MM (1200mm sweep · Pair with 10A MCB) for delivery to Kakinada, Rs 4600.
```