# Task 8: Powerproductes.com — Multi-Agent AI Workforce with Supervisor (`LangGraph`)

A production-structured multi-agent workforce built with **LangGraph (`StateGraph`)**, **LangChain (`create_agent`)**, **ChromaDB**, **Pydantic**, and **Groq (`openai/gpt-oss-120b`)** for [Powerproductes.com](https://www.powerproductes.com).

## Overview
This project coordinates a three-agent electrical e-commerce team (**Sales & Technical Spec Support**, **Marketing**, and **Operations**) managed by a central **Supervisor** with human-in-the-loop **Owner Approval** (`interrupt()` / `Command(resume=...)`), multi-turn session memory, recursion loop protection, and persistent audit logging (`team.log` and `data/orders.csv`).

---

## 1. Workforce Role Cards

| Role | Job | Tools | Reads | Writes | Approval Required? | Never |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Marketing** | Draft promotional posts & festive offers | None (drafting only) | `message` | `post`, `reply`, `done` | Owner reviews draft before posting | Invent prices or unapproved discounts |
| **Sales & Support** | Answer specs/policies; collect complete orders | `get_price`, `is_open`, `search_faq` | `message`, `messages` | `reply`, `order`, `done` | Only for custom bulk discounts | Promise exact delivery hours or save orders |
| **Operations** | Log approved orders & generate INR invoices | `save_order` | `order` | `invoice`, `reply`, `done` | **Mandatory** via `owner_approval` | Chat with customers outside confirmation |

---

## 2. Architecture & Shared-State Contract (`TeamState`)
All workers communicate exclusively through `TeamState` (`team.py`) with **one writer per critical state key**:

* `message` (`str`) — written by `app.py` | read by `supervisor`, `sales`, `marketing`
* `messages` (`Annotated[list[str], operator.add]`) — multi-turn conversation history | read by `supervisor`, `sales`
* `reply` (`str`) — written by active worker | read by `app.py`
* `order` (`dict`) — written by **`sales` ONLY** | read by `owner_approval`, `operations`
* `approved` (`bool`) — written by **`owner_approval` ONLY** | read by `supervisor`, `after_approval`
* `invoice` (`str`) — written by **`operations` ONLY** | read by `app.py`
* `post` (`str`) — written by **`marketing` ONLY** | read by `app.py`
* `done` (`list`) — appended by each worker | read by `supervisor`
* `next` (`str`) — written by **`supervisor` ONLY** | read by conditional `route` edge

### Hybrid Supervisor & Safety Guardrails
1. **Deterministic Code Rules First:** Instant, zero-token checks terminate completed requests immediately (`"approved" in state`, `"marketing" in done`, or `"sales" in done and not state.get("order")`).
2. **Structured LLM Routing:** For ambiguous inputs, `llm.with_structured_output(Decision)` selects from `Literal["marketing", "sales", "operations", "FINISH"]` with a logged `reason`.
3. **Human-in-the-Loop Gate:** Routing to `operations` always passes through `owner_approval` (`interrupt()`), ensuring no order is invoiced or saved to CSV without explicit owner confirmation (`yes` / `no`).
4. **Loop Fuse:** Configured with top-level `"recursion_limit": 15` and `GraphRecursionError` exception handling.

---

## 3. Repository Structure

```text
├── app.py               # Terminal runner, multi-turn session management, owner approval & logging
├── team.py              # TeamState contract, hybrid supervisor, and compiled LangGraph StateGraph
├── agents.py            # sales, marketing, owner_approval, operations, and decline worker nodes
├── tools.py             # Groq LLM client, SKU catalog, spec notes, ChromaDB FAQ store & CSV logger
├── requirements.txt     # Python dependencies (UTF-8)
├── .gitignore           # Excludes .env, .venv, data/, and team.log
└── README.md            # Architecture & setup documentation
```

---

## 4. Setup & Running Locally (VS Code)

1. **Create & activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure environment variables:**
   Create a `.env` file in the project root (UTF-8 encoded):
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
4. **Start the AI Workforce:**
   ```powershell
   python app.py
   ```

---

## 5. End-to-End Verification Flows

1. **Technical Spec & Policy Query (`sales` → `FINISH`, no approval):**
   > `Which MCB rating do I need for a V-Guard 3L water heater and do you provide installation?`
2. **Multi-Turn Retail Order + Owner Approval (`sales` → `owner_approval` → `operations` → `FINISH`):**
   > Turn 1: `Hi, I'm Sriharsha and I want to order a V-Guard 3LT Valco water heater.`  
   > Turn 2: `1 unit, Tuni`  
   > Owner Prompt: `yes` *(Saves row to `data/orders.csv` and prints itemized invoice)*
3. **Contractor Order + Owner Decline (`sales` → `owner_approval` → `decline` → `FINISH`):**
   > `This is Prasad in Vijayawada, order 3 coils of V-Guard 1 sqmm PVC wire 90m, contractor bulk order.`  
   > Owner Prompt: `no` *(Declines order politely without modifying `data/orders.csv`)*
4. **Owner Marketing Post (`marketing` → `FINISH`):**
   > `Owner: Write a short festive offer post for our V-Guard ceiling fans and Osram LED bulbs.`
5. **Audit Trail (`team.log`):**
   Inspect `team.log` to verify timestamped supervisor routing reasons, extracted order payloads, owner decisions, and invoice totals.