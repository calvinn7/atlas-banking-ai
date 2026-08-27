# 🏦 Atlas Banking AI

> AI-powered conversational banking assistant for Southeast Asia — built with **LangGraph**, **Gemini 2.5 Flash**, **FastAPI**, and **Next.js**.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.4+-purple.svg)](https://github.com/langchain-ai/langgraph)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![Gemini](https://img.shields.io/badge/Gemini_2.5_Flash-4285F4.svg)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 Overview

Atlas Banking AI is a **production-patterned** conversational AI system that demonstrates:

- 🤖 **LangGraph ReAct Agent** — autonomous tool-calling loop with state management
- 🔧 **7 Banking Tools** — balance checks, transactions, fraud alerts, loans, FX, FAQ
- 📡 **SSE Streaming** — real-time token streaming with tool-call visualization
- 🛡️ **Guardrails** — PII masking, prompt injection detection, financial disclaimers
- 🌏 **SE Asian Context** — Singapore, Malaysia, Indonesia, Thailand (SGD, MYR, IDR, THB)
- 📚 **RAG** — ChromaDB-powered banking FAQ search

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Next.js Frontend                           │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────────────┐  │
│  │ Sidebar  │  │ Chat UI      │  │ Tool-Call Visualizer      │  │
│  │ (Accts)  │  │ (SSE Stream) │  │ (Real-time agent actions) │  │
│  └──────────┘  └──────┬───────┘  └───────────────────────────┘  │
│                       │ POST /api/chat (SSE)                    │
└───────────────────────┼─────────────────────────────────────────┘
                        │
┌───────────────────────┼─────────────────────────────────────────┐
│                  FastAPI Backend                                 │
│                       │                                          │
│  ┌────────────────────▼────────────────────┐                    │
│  │         LangGraph Agent (ReAct)         │                    │
│  │  ┌─────────┐    ┌────────────────┐      │                    │
│  │  │ Gemini  │───▶│ Tool Router    │      │                    │
│  │  │ 2.5     │    │ (should_continue)│     │                    │
│  │  │ Flash   │◀───│                │      │                    │
│  │  └─────────┘    └───────┬────────┘      │                    │
│  └─────────────────────────┼───────────────┘                    │
│                            │                                     │
│  ┌─────────────────────────▼───────────────┐                    │
│  │              7 Tools                     │                    │
│  │  💰 Balance  📊 Transactions  🛡️ Fraud  │                    │
│  │  🏦 Loans   💱 FX Rates    🔍 FAQ      │                    │
│  │  📋 List Accounts                       │                    │
│  └─────────────────────────┬───────────────┘                    │
│                            │                                     │
│  ┌──────────────┐  ┌──────▼──────┐  ┌──────────────┐           │
│  │  Guardrails  │  │  Banking    │  │  RAG Service  │           │
│  │  (PII mask)  │  │  Service    │  │  (ChromaDB)   │           │
│  └──────────────┘  └──────┬──────┘  └──────┬───────┘           │
│                           │                 │                    │
│                    ┌──────▼──────┐  ┌───────▼──────┐            │
│                    │ Mock Data   │  │ Banking FAQ  │            │
│                    │ (JSON)      │  │ (18 entries) │            │
│                    └─────────────┘  └──────────────┘            │
└──────────────────────────────────────────────────────────────────┘
```

### Agent Flow (LangGraph ReAct Pattern)

```
User Message → Agent (Gemini) → has tool calls? ─── Yes ──→ Execute Tools ──┐
                    ▲                    │                                     │
                    │                    No                                    │
                    │                    ▼                                     │
                    └────────────── Stream Response ← ────────────────────────┘
```

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 **Multi-turn Chat** | Full conversation history with context awareness |
| 🔧 **Tool Calling** | Agent autonomously decides which banking tools to invoke |
| 📡 **SSE Streaming** | Token-by-token response streaming with real-time tool visualization |
| 💰 **Balance Enquiry** | Check account balance and status |
| 📊 **Transaction History** | View, filter, and search recent transactions |
| 🛡️ **Fraud Detection** | Check for flagged or suspicious transactions |
| 🏦 **Loan Calculator** | DSR-based loan eligibility with monthly payment estimates |
| 💱 **FX Rates** | Currency conversion across SE Asian currencies |
| 📚 **Banking FAQ (RAG)** | Semantic search over banking policies via ChromaDB |
| 🔐 **Guardrails** | PII masking, prompt injection detection, financial disclaimers |

---

## 🧠 Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **LangGraph over plain LangChain** | State-machine agent gives deterministic tool routing, streaming support, and conditional edges |
| **SSE over WebSocket** | Simpler for unidirectional streaming; no need for bidirectional comms in a chat assistant |
| **ReAct pattern** | Agent autonomously decides which tools to call, enabling natural multi-step reasoning |
| **Mock data over real DB** | Focuses the demo on AI architecture rather than CRUD operations |
| **ChromaDB for RAG** | Lightweight, embedded, zero-infrastructure vector DB for FAQ semantic search |
| **Vanilla CSS over Tailwind** | Custom design system with full control, zero external CSS dependencies |
| **SE Asian banking context** | Differentiates from generic US-centric demos; demonstrates cultural awareness |
| **Gemini 2.5 Flash** | Fast inference, strong tool-calling support, cost-effective for real-time streaming |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Google Gemini API Key ([Get one here](https://aistudio.google.com/apikey))

### 1. Clone & Configure

```bash
git clone https://github.com/calvinn7/atlas-banking-ai.git
cd atlas-banking-ai

# Create environment file
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### 2. Start Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. Open Browser

- **Frontend:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs

### Docker (Alternative)

```bash
docker compose up --build
```

Then open http://localhost:3000.

---

## 🔧 Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **LLM** | Gemini 2.5 Flash | Fast, tool-calling support, cost-effective |
| **Agent** | LangGraph | State-machine agents, streaming, conditional routing |
| **Backend** | FastAPI | Async-native, SSE support, auto-generated docs |
| **Vector DB** | ChromaDB | Lightweight, embedded RAG for banking FAQ |
| **Frontend** | Next.js 14 | App Router, React 18, TypeScript |
| **Styling** | Vanilla CSS | Custom design system, zero dependencies |
| **Streaming** | SSE (Server-Sent Events) | Real-time agent action visualization |

---

## 🗂️ Project Structure

```
atlas-banking-ai/
├── backend/
│   ├── main.py                 # FastAPI entry point + lifespan
│   ├── config.py               # Environment configuration
│   ├── agents/
│   │   ├── graph.py            # LangGraph ReAct agent
│   │   ├── state.py            # Agent state (TypedDict)
│   │   ├── tools.py            # 7 banking tools
│   │   └── prompts.py          # System prompt
│   ├── routers/
│   │   └── chat.py             # SSE streaming endpoint
│   ├── services/
│   │   ├── banking_service.py  # Account, transaction, loan, FX logic
│   │   ├── rag_service.py      # ChromaDB FAQ search
│   │   └── guardrails.py       # PII masking, input validation
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   └── data/
│       ├── accounts.json       # 6 SE Asian demo accounts
│       ├── transactions.json   # 27 realistic transactions
│       └── banking_faq.json    # 18 banking FAQ entries
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx      # Root layout + metadata
│   │   │   ├── page.tsx        # Main chat page
│   │   │   └── globals.css     # Design system (700+ lines)
│   │   ├── components/
│   │   │   ├── Sidebar.tsx     # Account picker + branding
│   │   │   └── ChatItemView.tsx# Message + tool-call rendering
│   │   └── lib/
│   │       ├── api.ts          # SSE stream consumer
│   │       └── types.ts        # TypeScript interfaces
│   ├── package.json
│   └── next.config.js          # API proxy to backend
├── docker-compose.yml          # One-command deployment
├── .env.example
├── .gitignore
└── README.md
```

---

## 🤖 Demo Accounts

| Account | Customer | Country | Currency |
|---------|----------|---------|----------|
| ACC-SG-10042 | Lim Wei Jie | 🇸🇬 Singapore | SGD |
| ACC-SG-10078 | Priya Nair | 🇸🇬 Singapore | SGD |
| ACC-MY-20015 | Ahmad Razak bin Ismail | 🇲🇾 Malaysia | MYR |
| ACC-MY-20089 | Tan Mei Ling | 🇲🇾 Malaysia | MYR |
| ACC-ID-30021 | Budi Santoso | 🇮🇩 Indonesia | IDR |
| ACC-TH-40007 | Somchai Prasert | 🇹🇭 Thailand | THB |

---

## 💡 Example Conversations

**Balance enquiry:**
> "What's my current balance?" → Agent calls `get_account_balance` → Responds with formatted balance

**Fraud check:**
> "Are there any suspicious transactions on my account?" → Agent calls `check_fraud_alerts` → Reports flagged items

**Loan application:**
> "I earn 8500 SGD monthly, can I get a 50K loan over 5 years?" → Agent calls `calculate_loan_eligibility` → Returns eligibility + EMI

**Currency conversion:**
> "How much is 1000 SGD in Malaysian Ringgit?" → Agent calls `get_exchange_rate` → Shows conversion

**Policy question:**
> "How do I register for PayNow?" → Agent calls `search_banking_faq` → RAG-powered answer

---

## 🧪 Testing

```bash
# Test Gemini API connectivity
cd backend
python test_gemini.py

# Verify backend health
curl http://localhost:8000/api/health

# Run frontend lint
cd frontend
npm run lint
```

---

## 🛡️ Guardrails & Safety

| Guardrail | Implementation |
|-----------|---------------|
| **PII Masking** | Regex-based detection of NRIC, IC numbers, phone numbers, emails, card numbers |
| **Prompt Injection Detection** | Pattern matching against known injection phrases |
| **Financial Disclaimers** | Automatic disclaimer appended to responses touching financial advice topics |
| **Input Validation** | Pydantic schemas with length limits on all API inputs |
| **Tool Isolation** | Tools operate on mock data — no real banking system access |

---

## 🔮 Future Enhancements

- [ ] Persistent chat history with database storage
- [ ] Multi-language support (Bahasa, Thai, Mandarin)
- [ ] User authentication & real account linking
- [ ] LLM-based content filtering for advanced guardrails
- [ ] Comprehensive unit & integration test suite
- [ ] Rate limiting & request throttling
- [ ] Conversation analytics dashboard

---

## 📄 License

MIT License

---

## 🙏 Acknowledgements

- [LangGraph](https://github.com/langchain-ai/langgraph) — Agent orchestration framework
- [Google Gemini](https://ai.google.dev/) — Large language model
- [FastAPI](https://fastapi.tiangolo.com/) — Python web framework
- [ChromaDB](https://www.trychroma.com/) — Vector database
- [Next.js](https://nextjs.org/) — React framework
