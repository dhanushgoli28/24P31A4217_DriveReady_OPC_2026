# Task 2: Powerproductes.com — Conversational Memory, Sliding Window & Price Lookup

A Google Colab implementation for **Day 1 / Day 2 (Stateful Chat & Tools)** of the AI Agents Workshop, built with the **OpenAI Python SDK (`openai`)** pointed at **Groq (`openai/gpt-oss-20b`)** for [Powerproductes.com](https://www.powerproductes.com).

## Problem Statement
Because LLMs are stateless between API calls, an electrical storefront chatbot will forget a customer's name, delivery city, and selected equipment (fans, water heaters, MCBs, PVC wires) unless the application manages conversation state. At the same time, resending an unbounded chat history increases token cost and risks overflowing the context window.

This Task 2 notebook solves both challenges for `powerproductes.com`:
1. **Stateful Multi-Turn Memory with Sliding Window (`MAX_TURNS = 8`):** Appends user and assistant turns to `history` while always pinning the `system` prompt (`history[0]`) and trimming older turns (`history[1:][-MAX_TURNS:]`) to control token usage.
2. **Logged Catalog Pricing Helper (`@log_call` + `get_price`):** Wraps deterministic INR price multiplication (`CATALOG[item] * qty`) with a Python decorator that logs every function call and return value.
3. **Grounded Electrical Rules & Graceful Error Handling:** Injects `CATALOG` JSON, MCB pairing rules (20A for 3L water heaters, 10A for 1200mm ceiling fans/1 sqmm wires), and `24–48 hour` dispatch policies into the system prompt, while catching `RateLimitError` and `APIConnectionError`.

## Repository Contents
```text
├── Task_2_Powerproductes.ipynb   # Google Colab notebook with sliding-window chat, @log_call pricing & Groq client
└── README.md                     # Project overview and setup instructions
```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_2_Powerproductes.ipynb` to [Google Colab](https://colab.research.google.com).

2. **Add Your Groq API Key in Colab Secrets:**
   * Click the **key icon (Secrets)** in the left sidebar of Google Colab.
   * Create a secret named `GROQ_API_KEY` and paste your key from [console.groq.com/keys](https://console.groq.com/keys).
   * Toggle **Notebook access** ON.

3. **Run All Cells:**
   Click **Runtime → Run all** to test `get_price("hager mcb 20a", 4)` and start the interactive `You:` / `Bot:` multi-turn chat loop (type `bye`, `exit`, or `quit` to stop).

## Example Interaction
```text
   [log] get_price('hager mcb 20a', 4) -> 600
Total for 4 Hager 20A MCBs: 600
You: Can you deliver 2 V-Guard Glado 1200mm ceiling fans in 3 hours?
Bot: Standard dispatch takes 24–48 hours across Andhra Pradesh & India, so I can't promise a 3-hour delivery. Would you like to place the order for 2 V-Guard Glado 1200mm ceiling fans at Rs 2,300 each?
You: Okay, send them to Kakinada. I am Dhanush. Which MCB do I need?
Bot: Got it, Dhanush! For 2 V-Guard Glado 1200mm ceiling fans to Kakinada, you'll need a 10A MCB (Hager MCB 10A is Rs 150).
You: What is my name and what did I order?
Bot: Your name is Dhanush, and you ordered 2 V-Guard Glado 1200mm ceiling fans for delivery to Kakinada.
You: bye
Bot: Thank you for shopping at Powerproductes.com!
```