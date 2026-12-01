# Task 4: Powerproductes.com — Tool-Calling Agent, Google Sheets Logger & Trace Analysis

A Google Colab implementation for **Day 2 (Tool Calling, Structured Output & Agent Diagnostics)** of the AI Agents Workshop, built with **LangChain (`langchain-groq`)**, **Pydantic**, and **`gspread`** for [Powerproductes.com](https://www.powerproductes.com).

## Problem Statement

An e-commerce assistant for electrical products cannot rely on text generation alone—it must look up live discounted SKU prices, verify store dispatch hours, validate unstructured customer orders into strict database fields, and record confirmed orders into an operational spreadsheet without corrupting data.

This Task 4 notebook implements a complete tool-using agent workflow for `powerproductes.com`:

1. **Google Sheets Persistence (`gspread`):** Authenticates with Google Colab (`auth.authenticate_user()`) and automatically initializes or opens the **`Powerproductes Orders`** spreadsheet (`name`, `item`, `qty`, `delivery_city`, `bulk_contractor`, `total`).
2. **Custom `@tool` Suite & Agent Loop (`create_agent`):**
   * `get_price(item, qty)`: Computes exact INR totals from the Powerproductes catalog (`V-Guard` fans/wires/water heaters, `Hager` MCBs, `Osram` LEDs).
   * `is_open(day)`: Returns store dispatch and customer support hours.
   * `log_order(...)`: Validates parameters against the Pydantic `Order` model before appending confirmed orders to Google Sheets.
3. **Structured Output Extraction (`with_structured_output`):** Tests `Order` schema parsing across 5 messy, natural-language customer and contractor messages.
4. **Tool-Routing Diagnostics & Trace Inspection:** Demonstrates how poor tool naming/docstrings (`tool1` — *"Mangled tool that does stuff"*) degrades LLM tool selection, and uses `.pretty_print()` to count model generations vs. tool invocations.

## Repository Contents

```text
├── Task_4_Powerproductes.ipynb   # Colab notebook with tool-calling agent, Google Sheets logger & trace analysis
└── README.md                     # Project overview, setup instructions, and trace summary
```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_4_Powerproductes.ipynb` to [Google Colab](https://colab.research.google.com).

2. **Add Your Groq API Key in Colab Secrets:**
   * Click the **key icon (Secrets)** in the left sidebar of Google Colab.
   * Add a secret named `GROQ_API_KEY` with your Groq key and toggle **Notebook access** ON.

3. **Run & Authenticate Google Sheets:**
   * Run **Cell 1** and complete the Google account authorization pop-up so `gspread` can create and update your **`Powerproductes Orders`** Google Sheet.
   * Run the remaining cells to test multi-turn tool calls, `with_structured_output(Order)` parsing, the `tool1` diagnostic check, and `.pretty_print()` trace logging.

## Sample Trace Output

```text
--- AGENT TRACE (pretty_print) ---
Human Message: Are you open on Wednesday? Also log an order for 1 v-guard 3lt valco water heater for Vinay in Nellore, contractor order.
Ai Message -> Tool Calls: is_open(day='wednesday')
Tool Message: Open 9 am to 8 pm on wednesday.
Ai Message -> Tool Calls: log_order(name='Vinay', item='v-guard 3lt valco water heater', qty=1, delivery_city='Nellore', bulk_contractor=True)
Tool Message: Saved: 1 x v-guard 3lt valco water heater for Vinay in Nellore, Rs 3100.
Ai Message: Yes, we're open Wednesday from 9 am to 8 pm. Your contractor order for 1 V-Guard 3LT Valco water heater for Vinay in Nellore is confirmed (Rs 3100).

--- TRACE SUMMARY ---
Total model generations: 3
Total tool invocations: 2
```