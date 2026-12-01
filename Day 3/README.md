# Task 3: Powerproductes.com — LangChain LCEL Memory, Automated CSV Evaluation & Multi-LLM Comparison

A Google Colab implementation for **Day 2 (LangChain Chains, Evaluation & Multi-Provider Testing)** of the AI Agents Workshop, built with **LangChain (`langchain-groq`, `langchain-openai`, `langchain-google-genai`)** for [Powerproductes.com](https://www.powerproductes.com).

## Problem Statement

Before deploying an electrical procurement assistant into production, AI engineers must move beyond manual chat testing to automated, repeatable evaluation across models and temperature settings. Without automated test suites, prompt edits or higher temperatures can silently break critical electrical safety guidance (such as MCB amperage pairing) or catalog pricing accuracy.

This Task 3 notebook implements a structured evaluation pipeline for `powerproductes.com`:

1. **LangChain LCEL Chain with Conversation Memory:** Combines `ChatPromptTemplate`, `MessagesPlaceholder("history")`, `ChatGroq`, and `StrOutputParser` to maintain customer context across multi-turn electrical consultations.
2. **Automated CSV Test Runner (`run_tests` & `evaluate_model`):** Reads question-and-keyword pairs from `tests.csv` and scores model responses automatically (`PASS` / `FAIL` and overall accuracy percentage).
3. **Multi-Provider & Temperature Benchmarking:** Compares **Groq (`openai/gpt-oss-120b`)**, **OpenAI (`gpt-4o-mini`)**, and **Google Gemini (`gemini-2.5-flash`)** across 10 store-specific test cases, and demonstrates how raising `temperature` from `0.3` to `1.0` introduces variance in deterministic pricing and safety checks.
4. **System Design Categorization & Agent Shell:** Maps Powerproductes.com workflows into **Plain Code** (BOM totals), **One LLM Call** (review classification), and **Agent** (`create_agent()` with tools).

## Repository Contents

```text
├── Task_3_Powerproductes.ipynb   # Colab notebook with LCEL memory, CSV evaluator & multi-LLM benchmark
├── tests.csv                     # 10-question Powerproductes.com evaluation dataset (question, must_include)
└── README.md                     # Project overview, setup instructions, and evaluation summary
```

## Setup & Usage (Google Colab)

1. **Open the Notebook:**
   Upload `Task_3_Powerproductes.ipynb` to [Google Colab](https://colab.research.google.com).

2. **Add API Keys in Colab Secrets:**
   * Click the **key icon (Secrets)** in the left sidebar of Google Colab.
   * Add `GROQ_API_KEY` (required), and optionally `OPENAI_API_KEY` and `GEMINI_API_KEY` for multi-provider comparison.
   * Toggle **Notebook access** ON for each secret.

3. **Run All Cells:**
   Click **Runtime → Run all** to execute the LCEL memory test, generate `/content/test.csv` and `/content/custom_tests.csv`, evaluate accuracy across LLM providers, and run the starter `create_agent()` check.

## Sample Evaluation Output (`tests.csv`)

```text
PASS | How much is the V-Guard 3L water heater? → The V-Guard 3LT Valco Electric Water Heater is Rs 3100.
PASS | Which MCB rating do I need for the 3L geyser? → It requires a dedicated 20A MCB.
PASS | What is the price of V-Guard 1 sqmm PVC wire 90m? → The V-Guard 1 sqmm PVC Wire (90m coil) is Rs 1911.
PASS | How much does a Hager 10A MCB cost? → A Hager MCB 10A 10kA costs Rs 150.
PASS | Can you guarantee installation at my house at 5 PM today? → I'll check with the store manager.
```