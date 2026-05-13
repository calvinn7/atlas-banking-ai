"""Atlas Banking AI — FastAPI entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from services.rag_service import RAGService
from services.banking_service import BankingService
from agents.graph import build_agent_graph
from routers import chat as chat_router


# ---------------------------------------------------------------------------
# Lifespan — initialise shared resources once on startup
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown logic."""
    # Initialise ChromaDB FAQ collection
    RAGService.init()

    # Compile the LangGraph agent and store on app state
    app.state.agent_graph = build_agent_graph()
    print("🤖 LangGraph agent compiled and ready")

    yield  # ← app is running

    # Cleanup (nothing to do for now)
    print("👋 Shutting down Atlas Banking AI")


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Atlas Banking AI",
    description="AI-powered banking assistant for Southeast Asia",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(chat_router.router, prefix="/api/chat", tags=["Chat"])


# ---------------------------------------------------------------------------
# Utility endpoints
# ---------------------------------------------------------------------------

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "atlas-banking-ai"}


@app.get("/api/accounts")
async def list_accounts():
    """Return all demo accounts (used by the frontend account picker)."""
    return BankingService.list_accounts()
