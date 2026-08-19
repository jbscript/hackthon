# 🛡️ U.S. Bank AI Fraud Investigation Dashboard

An agentic AI fraud risk investigation application built for U.S. Bank using **OpenAI**, **LangGraph**, **ChromaDB**, **Streamlit**, and **Pandas**.

---

## 📌 Overview

When a payment transaction occurs, bank fraud analysts must evaluate whether it is legitimate or fraudulent. Doing this manually requires cross-referencing multiple database tables and navigating complex bank policy documents.

This application automates the entire investigation workflow using an **AI Agent**:
1. Queries database tables (**Table A: Transactions** and **Table B: Customer Profiles**).
2. Calculates physical travel velocity and network anomalies (IP proxies, Tor exit nodes).
3. Searches the bank's **Enterprise Risk Policy Manual** using **Retrieval-Augmented Generation (RAG)** via **ChromaDB**.
4. Synthesizes a grounded risk assessment report complete with **Risk Scores**, **Key Findings**, and **Exact Policy Citations**.

---

## 🏗️ Architecture & Internal Working (Beginner's Guide)

### High-Level Data Flow

```
┌─────────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│  Streamlit UI   │ ────▶ │  LangGraph Agent     │ ────▶ │   OpenAI GPT Model   │
│ (app.py)        │ ◀──── │  (agent/graph.py)    │ ◀──── │  (Tool-calling LLM)  │
└─────────────────┘       └──────────────────────┘       └──────────────────────┘
                                  │      │
                                  ▼      ▼
                       ┌────────────┐  ┌──────────────────────┐
                       │  Tool 1:   │  │  Tool 2: Policy RAG   │
                       │  Pandas DB │  │  (ChromaDB Vector)   │
                       └────────────┘  └──────────────────────┘
```

---

### Step-by-Step Execution Journey

#### Step 1: Database Lookup (Structured Data)
- **File**: `data/mock_transactions.py` & `agent/tools.py`
- When you enter a Transaction ID (e.g. `TXN_99812`), the agent calls the function-calling tool `lookup_transaction`.
- This tool queries two Pandas DataFrames:
  - **Table A (`transactions`)**: Contains transaction amount, merchant, location (`London, UK`), timestamp (`10:15Z`), IP address (`185.220.101.4`), and proxy flag (`ip_is_proxy=True`).
  - **Table B (`customer_profiles`)**: Contains customer details, home city (`Minneapolis, USA`), average transaction amount (`$120.00`), and monthly spend.

#### Step 2: Anomaly Detection by the Model
- The OpenAI model receives the raw JSON output from `lookup_transaction` and calculates anomalies:
  - **Location & Time Delta**: A card swipe occurred in Minneapolis at `09:45Z`, followed by London at `10:15Z` (30 minutes later across 4,000+ miles = implied speed > 8,000 mph).
  - **Network Anomaly**: The IP is flagged as a Tor exit node.
  - **Amount Anomaly**: $1,450.00 is **12.1x** the customer's average transaction amount ($120.00).

#### Step 3: Policy RAG Retrieval (Unstructured Data)
- **File**: `vectorstore/build_index.py` & `agent/tools.py`
- The model formulates search queries (e.g., `"Impossible Travel Velocity"`, `"Anonymizing Proxies Tor"`) and invokes `search_risk_policy`.
- `search_risk_policy` queries **ChromaDB**, a vector database containing embeddings of `data/risk_policy.txt`:
  - **Section 4.2 (Impossible Travel Velocity)**: Mandates HIGH RISK rating (Score ≥ 80) if speed > 500 mph.
  - **Section 5.3 (Anonymizing Proxies & Tor)**: Mandates HIGH RISK rating (Score ≥ 85) for card-not-present transactions using Tor exit nodes.

#### Step 4: LangGraph Orchestration
- **File**: `agent/graph.py`
- LangGraph manages the agent's state graph loop:
  1. `agent` node calls LLM.
  2. If LLM requests tool calls, execution routes to `tools` node.
  3. Results return to `agent` node for final synthesis.
  4. Once satisfied, the agent outputs a structured JSON report.

#### Step 5: UI Rendering & Telemetry
- **File**: `app.py`
- Streamlit parses the agent's JSON output and renders:
  - Color-coded Risk Badges (🔴 HIGH / 🟢 LOW).
  - Visual Risk Score Gauge (`85/100`).
  - Bulleted Quantitative Key Findings.
  - Policy Compliance expander with exact quotes.
  - Live Server-Side Telemetry Inspector showing request latency and model turns.

---

## 🚀 How to Run the Application

### 1. Prerequisites
- Python **3.10** or higher
- Git

### 2. Environment Setup

Clone the repository and enter the directory:
```bash
cd /path/to/hackathon
```

Create and activate a Python virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate   # On macOS/Linux
# venv\Scripts\activate     # On Windows
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configure API Key

Create a `.env` file in the root folder (or edit `.env`):
```env
OPENAI_API_KEY=sk-proj-your-actual-openai-api-key
OPENAI_MODEL=gpt-4o-mini
```

### 4. Build the Vector Index (ChromaDB)

Run the one-time indexing script to convert `data/risk_policy.txt` into vector embeddings:
```bash
python -m vectorstore.build_index
```
*Output:* `Successfully indexed 6 policy sections into ChromaDB at .../vectorstore/chroma_db`

### 5. Launch the Streamlit Dashboard

Start the local web server:
```bash
streamlit run app.py
```

Open your browser and navigate to:
```text
http://localhost:8501
```

---

## 📁 Project Structure Reference

```
fraud-dashboard/
├── .env                      # OpenAI API Key & Model config
├── .gitignore                # Excludes secrets, venv, and vector DB cache
├── requirements.txt          # Python dependencies
├── app.py                    # Streamlit Web Application entrypoint
├── data/
│   ├── __init__.py
│   ├── mock_transactions.py   # Table A (Transactions) & Table B (Customer Profiles)
│   └── risk_policy.txt        # Enterprise Risk Policy document text
├── vectorstore/
│   ├── __init__.py
│   ├── build_index.py        # Vector embedding generator & ChromaDB manager
│   └── chroma_db/            # Local persistent vector database directory
├── agent/
│   ├── __init__.py
│   ├── llm.py                # ChatOpenAI model configuration
│   ├── tools.py              # LangChain @tool definitions (DB Lookup + Policy Search)
│   └── graph.py              # LangGraph StateGraph agent definition
└── .streamlit/
    └── config.toml           # UI styling & telemetry configuration
```

---

## 🧪 Demo Test Scenarios

| Transaction ID | Customer | Amount | Key Anomaly | Expected Risk | Policy Matched |
|---|---|---|---|---|---|
| `TXN_99812` | Alice Smith | $1,450.00 | London swipe 30 min after Minneapolis card swipe + Tor Exit Node | 🔴 **HIGH RISK (Score ~85-90)** | Section 4.2 & Section 5.3 |
| `TXN_99811` | Alice Smith | $42.50 | Minneapolis POS swipe in home city over residential ISP | 🟢 **LOW RISK (Score ~10-15)** | Section 4.1 |

---

## 🛠️ Troubleshooting & FAQs

### Why don't I see `https://api.openai.com` in Chrome DevTools Network Tab?
Streamlit runs on a local Python backend server. The HTTP call to OpenAI is made **server-side inside Python**, not directly by your browser DOM. Check the **🌐 Live Server-Side OpenAI Telemetry Inspector** box inside the app UI to inspect request latency and payloads.

### How do I switch OpenAI models?
You can change `OPENAI_MODEL` in `.env`:
- `OPENAI_MODEL=gpt-4o-mini` (Fast & cost-effective)
- `OPENAI_MODEL=gpt-4o` (Maximum reasoning capability)
