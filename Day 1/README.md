# Task 1: Powerproductes.com — First API Call & Grounded Electrical Assistant

A Google Colab implementation for **Day 1 (Level 1 Fundamentals)** of the AI Agents Workshop, built with **LangChain (`langchain-groq`)**, **Groq (`llama-3.1-8b-instant`)**, and **Llama Prompt Guard 2 (`meta-llama/llama-prompt-guard-2-22m`)** for [Powerproductes.com](https://www.powerproductes.com).

## Problem Statement
Customers shopping on `powerproductes.com` frequently ask technical and pricing questions about electrical equipment (ceiling fans, instant water heaters, PVC copper wires, MCB circuit breakers, and LED bulbs). Without grounded store data, an LLM may hallucinate prices, delivery promises, or unsafe electrical ratings.

This Task 1 notebook demonstrates:
1. **Grounded Context Injection (System Prompt RAG):** Supplies verified `powerproductes.com` product prices and electrical safety pairings (e.g., 20A MCB for 3L geysers, 10A MCB for 1200mm ceiling fans) directly at inference time.
2. **Low-Temperature Factual Responses (`temperature=0.2`):** Ensures consistent, accurate answers and enforces strict fallback rules (*"I'll check with our electrical team"*) when information is outside the provided facts.
3. **Prompt Injection Defense (`llama-prompt-guard-2-22m`):** Screens incoming user prompts for adversarial override attempts before processing.

## Repository Contents

```text
├── Task_1_Powerproductes.ipynb   # Google Colab notebook with Groq API setup, grounded Q&A, and Prompt Guard
└── README.md                     # Project overview and setup instructions
```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_1_Powerproductes.ipynb` to [Google Colab](https://colab.research.google.com).

2. **Add Your Groq API Key in Colab Secrets:**
   * Click the **key icon (Secrets)** in the left sidebar of Google Colab.
   * Create a new secret named `GROQ_API_KEY` and paste your API key from [console.groq.com/keys](https://console.groq.com/keys).
   * Toggle **Notebook access** ON.

3. **Run All Cells:**
   Click **Runtime → Run all** to install dependencies (`langchain_groq`, `groq`), query the grounded Powerproductes assistant, and run the prompt-guard test.

## Example Output

```text
Customer: I am buying a V-Guard 3L water heater. Which MCB rating do I need and what is the price?
Assistant: The V-Guard 3LT Valco Electric Water Heater with Pipes costs Rs 3,100 and requires a dedicated 20A MCB (such as the Hager MCB 20A 10kA at Rs 150).

Customer: Can you guarantee delivery to Kakinada tomorrow evening?
Assistant: I'll check with our electrical team, as we cannot promise exact delivery dates or installation times.
```