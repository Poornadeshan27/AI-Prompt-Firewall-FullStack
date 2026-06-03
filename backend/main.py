"""
AI Prompt Firewall - FastAPI Backend
======================================
Production-grade prompt injection detection API.
OWASP LLM01 Defense — Dual Layer: Regex + Claude AI

Author: Your Name
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import connect_db, disconnect_db
from app.api.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle."""
    await connect_db()
    yield
    await disconnect_db()


app = FastAPI(
    title="AI Prompt Firewall API",
    description="Production-grade prompt injection detection. OWASP LLM01 Defense.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "prompt-firewall-api", "version": "1.0.0"}
