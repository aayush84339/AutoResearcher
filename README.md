# AutoResearcher 🔬

**Autonomous Multi-Agent Research Assistant for Scientific Literature**

An end-to-end literature review pipeline powered by **7 specialized AI agents**, orchestrated with **LangGraph**, and backed by **Gemini**, **arXiv**, and **Semantic Scholar**.

---

## ✨ Features

| Feature | Detail |
|---|---|
| 🧠 Planner Agent | Decomposes your query into focused sub-searches |
| 🔍 Search Agent | Queries arXiv + Semantic Scholar simultaneously |
| 📄 Retriever Agent | Downloads PDFs (falls back to abstracts) |
| 🔬 Analyzer Agent | Extracts objective, method, datasets, results, limitations |
| ⚖️ Comparator Agent | Generates methodology comparison tables |
| 💡 Insight Agent | Identifies trends, gaps, and future directions |
| 📝 Report Agent | Produces a full structured Markdown report with citations |

---

## 🚀 Quick Start

### 1. Clone / Download
```bash
cd autoResearcher
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your API key
```bash
# Copy the example env file
copy .env.example .env      # Windows
cp .env.example .env        # macOS/Linux

# Open .env and add your Gemini API key
# Get a free key at: https://aistudio.google.com/app/apikey
GOOGLE_API_KEY=your_key_here
```

### 5. Run the app
```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🖥️ CLI Usage

You can also run the pipeline directly from the terminal:

```bash
python graph/workflow.py "KV Cache Compression in Large Language Models"
```

The final report is saved to `reports/` as a `.md` file.

---

## 📁 Project Structure

```
autoResearcher/
│
├── app.py                  # Streamlit frontend
├── requirements.txt        # Dependencies
├── .env.example            # API key template
│
├── agents/
│   ├── planner.py          # Decomposes query into sub-queries
│   ├── search.py           # arXiv + Semantic Scholar retrieval
│   ├── retriever.py        # PDF download / abstract fallback
│   ├── analyzer.py         # Per-paper LLM analysis
│   ├── comparator.py       # Cross-paper comparison table
│   ├── insight.py          # Trend & gap extraction
│   └── report.py           # Final report assembly
│
├── graph/
│   ├── state.py            # Shared ResearchState TypedDict
│   └── workflow.py         # LangGraph StateGraph definition
│
├── rag/
│   ├── embeddings.py       # HuggingFace MiniLM embeddings
│   ├── vectorstore.py      # FAISS vector store
│   └── retriever.py        # RAG chunk retrieval
│
├── tools/
│   ├── arxiv.py            # arXiv API wrapper
│   ├── semantic.py         # Semantic Scholar API client
│   └── pdf_parser.py       # PDF → text extraction
│
└── reports/                # Generated reports saved here
```

---

## 🏗️ Architecture

```
User Query
    │
    ▼
[Planner Agent]   ── generates sub-queries & outline
    │
    ▼
[Search Agent]    ── arXiv + Semantic Scholar APIs
    │
    ▼
[Retriever Agent] ── PDF text or abstract fallback
    │
    ▼
[Analyzer Agent]  ── per-paper structured extraction (LLM)
    │
    ▼
[Comparator Agent]── comparison table + discussion (LLM)
    │
    ▼
[Insight Agent]   ── trends, gaps, future work (LLM)
    │
    ▼
[Report Agent]    ── executive summary + full Markdown report
    │
    ▼
Final Report (.md) saved to reports/
```

All agents share a single `ResearchState` TypedDict and are connected as nodes in a **LangGraph `StateGraph`**.

---

## 📋 Sample Output

The generated report includes:

- **Executive Summary** — overview of the field
- **Research Objectives** — what the review covers
- **Paper-wise Summaries** — for each paper: objective, method, datasets, results, limitations
- **Methodology Comparison Table** — side-by-side comparison
- **Methodological Discussion** — prose comparison of approaches
- **Trends & Insights** — emerging directions, research gaps
- **Future Work** — concrete research suggestions
- **References** — all papers with clickable links

---

## 🔑 API Keys Required

| Service | Key | Where to get |
|---|---|---|
| Google Gemini | `GOOGLE_API_KEY` | [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| arXiv | *(none)* | Free, no key needed |
| Semantic Scholar | *(none)* | Free, no key needed |

---

## 🛠️ Troubleshooting

**`GOOGLE_API_KEY not set`** — Add your key to `.env` or paste it in the Streamlit sidebar.

**Semantic Scholar returns empty** — The free tier has rate limits. The app already adds a 1-second delay between requests. Wait a moment and retry.

**PDF extraction fails** — Many PDFs succeed; arXiv abstract is used as fallback for others. The report will still be comprehensive.

**`faiss-cpu` install fails on Windows** — Try `pip install faiss-cpu --no-cache-dir`. The RAG layer is optional; the main pipeline works without it.

---

## 📜 License

MIT — free to use, modify, and distribute.
