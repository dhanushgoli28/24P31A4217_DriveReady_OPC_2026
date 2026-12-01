# Task 6: Powerproductes.com — Multi-Agent Intent Router & Supervisor Graph with LangGraph (`StateGraph`)

A Google Colab implementation for **Day 6 (Multi-Agent Orchestration, Intent Routing & Tool-Calling Sub-Agents)** of the AI Agents Workshop, built with **LangGraph (`StateGraph`)**, **LangChain (`create_agent`)**, **ChromaDB**, **Pydantic**, and **Groq (`openai/gpt-oss-120b`)** for [Powerproductes.com](https://www.powerproductes.com).

## Problem Statement

An electrical and home-appliances e-commerce platform handles distinct customer intents that require different tools, safety checks, and guardrails—from general greetings and store policy/MCB sizing inquiries to real-time inventory checks and automated order placement. Routing everything through a single monolithic prompt increases latency and tool-selection errors.

This Task 6 notebook implements a stateful **LangGraph Supervisor / Router architecture** for `powerproductes.com`:

1. **Structured Intent Classification (`classify` node):**

   * Uses `llm.with_structured_output(IntentRoute)` with a Pydantic schema (`Literal["order", "faq", "other"]`) to classify incoming customer messages deterministically.

2. **Conditional Graph Routing (`route_intent` edge):**

   * Dynamically branches execution in a compiled `StateGraph` (`START -> classify -> [faq | order | other] -> END`) and renders a live Mermaid architecture diagram.

3. **Specialized Tool-Calling Sub-Agents:**

   * **`faq_agent` (`Policy & Technical Spec Advisor`):** Queries an in-memory **ChromaDB** collection (`powerproductes_faq`) via `search_faq` and verifies product details via `check_product` to answer shipping, 7-day sealed return, cancellation, UPI/COD payment, and MCB sizing (`20A` for geysers, `10A` for ceiling fans/wires) questions.

   * **`order_agent` (`BOM & Order Assistant`):** Verifies live SKU pricing, electrical specs, and stock counts via `check_product` before decrementing inventory and logging `PP-1001` orders via `create_order`.

   * **`other_node`:** Handles general greetings and storefront overviews concisely.

## Repository Contents

```
├── Task_6_Powerproductes.ipynb   # Colab notebook with LangGraph StateGraph, ChromaDB RAG & sub-agents
└── README.md                     # Project architecture, setup instructions, and sample graph trace

```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_6_Powerproductes.ipynb` to [Google Colab](https://colab.research.google.com).

2. **Configure Your Groq API Key:**

   * Open the **Secrets (key icon)** panel in the left sidebar of Google Colab.

   * Add a secret named `GROQ_API_KEY` with your Groq API key and enable **Notebook access**.

3. **Run All Cells:**

   * **Cell 1–2:** Installs `chromadb`, `langchain`, `langchain-groq`, `langgraph`, and `pydantic`; initializes the `powerproductes_faq` vector collection, electrical SKU catalog (`SKU-101`, `SKU-204`, `SKU-309`, `SKU-412`), and domain tools.

   * **Cell 3:** Defines `SupportState`, the Pydantic `IntentRoute` classifier, and the specialized `faq_agent` and `order_agent` sub-agents.

   * **Cell 4:** Builds and compiles the `StateGraph` and displays the Mermaid workflow diagram.

   * **Cell 5:** Streams 5 end-to-end test queries using `stream_mode="updates"` to inspect node-by-node routing and responses.

## Sample Graph Execution Trace

```
======================================================================
USER: What is your return policy and which MCB rating is required for electric water heaters?
[classify] -> {'intent': 'faq'}
[faq] -> {'reply': 'Unused electrical items in original sealed packaging can be returned within 7 days of delivery with unboxing video proof. Electric water heaters (geysers) require a dedicated 20A MCB.'}
======================================================================
USER: Please place an order for 2 units of SKU-101 for dhanush@example.com
[classify] -> {'intent': 'order'}
[order] -> {'reply': 'Order PP-1001 created for 2x V-Guard Glado 400 Oro Impact 1200mm Ceiling Fan (Total: ₹4,600, Spec: 1200mm sweep · Pair with 10A MCB).'}

```