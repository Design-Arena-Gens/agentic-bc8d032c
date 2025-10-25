from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1 import api_router
from .core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Trading Assistant API",
    description="Institutional-grade AI Trading Assistant with OCR, Multi-Agent Analysis, and Real-time Execution",
    version="2.5.0"
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/healthz")
async def healthz():
    return {
        "status": "ok",
        "version": "2.5.0",
        "environment": settings.ENVIRONMENT
    }

@app.get("/")
async def root():
    return {
        "message": "AI Trading Assistant API",
        "version": "2.5.0",
        "docs": "/docs",
        "health": "/healthz"
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Starting AI Trading Assistant API v2.5.0")
    logger.info(f"Environment: {settings.ENVIRONMENT}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down AI Trading Assistant API")
