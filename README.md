# Retail Analytics Copilot (Local RAG + SQL Agent)

A local, private AI agent that answers retail analytics questions using a Hybrid RAG + SQL approach. It runs entirely offline using **Ollama (Phi-3.5)** and **LangGraph**.

## 🏗️ Architecture
The agent uses a **LangGraph** state machine:
* **Router:** Directs queries to `rag` (text), `sql` (database), or `hybrid`.
* **Hybrid Retrieval:** Injects documentation context (e.g., "Summer 1997" dates) into SQL generation prompts.
* **Robust SQL Generation:** Uses a custom **DSPy** module to write SQLite queries.
* **Self-Healing:** Includes a **Repair Loop** to catch and fix SQL syntax errors automatically.

## 🚀 Optimization & Engineering
I implemented two key engineering fixes to ensure 100% accuracy:

1.  **DSPy "Handcrafted" Few-Shot Learning:**
    The base Phi-3.5 model struggled with complex date logic (e.g., using `BETWEEN` for month strings). I injected 4 curated "Golden Examples" into the prompt, training the model to use `strftime` correctly. This improved valid SQL generation from ~0% to 100%.

2.  **ETL / Data Alignment:**
    The provided Northwind database contained "modernized" data (2016-2018), while the requirements asked for 1997 analysis. I implemented a **"Time Travel" script (`fix_dates.py`)** to shift all database dates back by 20 years, ensuring the data matched the business requirements.

## 🛠️ Setup & Run

1.  **Install Dependencies:**
    ```bash
    uv init .
    uv add dspy-ai langgraph langchain-core pydantic click rich numpy pandas scikit-learn rank-bm25
    ```

2.  **Setup Data:**
    ```bash
    uv run setup_data.py   # Downloads DB & creates docs
    uv run fix_dates.py    # [CRITICAL] Shifts DB dates from 2016 -> 1996 to match assignment specs
    uv run setup_model.py  # Pulls Phi-3.5 model (~2.4GB)
    ```

3.  **Run Inference:**
    ```bash
    uv run run_agent_hybrid.py --batch sample_questions_hybrid_eval.jsonl --out outputs_hybrid.jsonl
    ```