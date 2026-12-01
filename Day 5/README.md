# Task 5: Powerproductes.com — ChromaDB Policy RAG, Thread Memory (`InMemorySaver`) & Automated Evaluation

A Google Colab implementation for **Day 5 (Vector Store RAG, Checkpointed Thread Memory & Support Automation)** of the AI Agents Workshop, built with **ChromaDB**, **LangChain (`langchain-groq`)**, and **LangGraph (`InMemorySaver`)** for [Powerproductes.com](https://www.google.com/search?q=https%3A%2F%2Fwww.powerproductes.com).

## Problem Statement

Customer support for an electrical and home-appliances storefront requires two distinct capabilities: retrieving accurate store policies (shipping thresholds, COD limits, 7-day sealed returns, unboxing replacement proof, MCB safety pairing, local installation rules) without hallucinating, and maintaining isolated conversation memory across simultaneous customers while looking up live product prices, tracking shipments, or logging return tickets.

This Task 5 notebook implements a grounded support and specification agent for `powerproductes.com`:

1. **ChromaDB Policy & Spec Knowledge Base (`powerproductes_faq`):**

   * Indexes 12 store policy and electrical sizing facts into an in-memory ChromaDB vector collection.

   * Exposes `@tool def search_faq(question)` so the agent retrieves top-3 relevant policy chunks at query time and answers strictly from grounded context.

2. **Multi-Tool Customer Support Suite (`create_agent`):**

   * `get_product_info(product)`: Returns live discounted INR prices and stock status for Powerproductes SKUs (`V-Guard` fans/wires/geysers, `Hager` MCBs, `Osram` LEDs).

   * `track_order(order_id)`: Checks dispatch and delivery status from the Kakinada fulfillment hub.

   * `log_return(...)`: Captures customer name, order ID, item, and issue reason to log a return or replacement ticket.

3. **Thread-Isolated Memory (`InMemorySaver`):**

   * Uses LangGraph's `InMemorySaver()` checkpointer with `thread_id` (`"dhanush"`, `"sravani"`) so multi-turn chats remember each customer's name, cart value, and prior policy questions without cross-talk.

4. **Automated `tests.csv` Evaluation:**

   * Evaluates 6 policy, electrical sizing (`20A` MCB for water heaters), and out-of-scope escalation (`solar panels` → `"I'll check with the support team"`) test cases via `pandas`.

## Repository Contents

```
├── Task_5_Powerproductes.ipynb   # Colab notebook with ChromaDB RAG, InMemorySaver & automated eval
├── tests.csv                     # Grounded policy & spec evaluation dataset
└── README.md                     # Project overview, setup instructions, and sample output

```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_5_Powerproductes.ipynb` to [Google Colab](https://www.google.com/search?q=https%3A%2F%2Fcolab.research.google.com).

2. **Add Your Groq API Key in Colab Secrets:**

   * Click the **key icon (Secrets)** in the left sidebar of Google Colab.

   * Add a secret named `GROQ_API_KEY` with your Groq API key and toggle **Notebook access** ON.

3. **Run All Cells:**

   * **Cell 1–2:** Installs `chromadb`, `langchain`, `langchain-groq`, and `langgraph`, populates the `powerproductes_faq` collection, and defines `search_faq`.

   * **Cell 3:** Runs multi-thread conversations (`dhanush` and `sravani`) verifying free shipping above ₹999, return windows, and thread memory.

   * **Cell 4–5:** Writes `tests.csv` and runs automated pass/fail accuracy scoring across all test queries.

## Sample Output

```
12 facts stored
Hi Dhanush! Yes, shipping is free for orders above ₹999. Since your cart totals ₹2,300 for the V-Guard ceiling fan, you get free pan-India shipping!
Your name is Dhanush, and you won't pay any shipping on your ₹2,300 cart—shipping is free for orders above ₹999.

[1] Pass=True | Q: Is shipping free above Rs 999?
[2] Pass=True | Q: How many days for returns?
[3] Pass=True | Q: How long do refunds take?
[4] Pass=True | Q: Do you support COD?
[5] Pass=True | Q: Which MCB is required for a water heater?
[6] Pass=True | Q: Do you sell solar panels?
Pass rate: 6/6 (100%)

```