"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.db import engine, Base
from app.api import reconciliation, systems
from app.websocket.manager import manager

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ReconEngine API",
    description="Real-Time Transaction Reconciliation Engine",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(reconciliation.router, prefix="/api", tags=["reconciliation"])
app.include_router(systems.router, prefix="/api", tags=["systems"])


@app.websocket("/ws/mismatches")
async def websocket_endpoint(websocket):
    """WebSocket endpoint for real-time mismatch updates."""
    await manager.connect(websocket)
    try:
        # Send initial connection message
        await websocket.send_json({"type": "connected", "message": "WebSocket connected"})
        while True:
            # Keep connection alive and wait for messages
            try:
                data = await websocket.receive_text()
                # Echo back or handle client messages if needed
                await websocket.send_json({"type": "pong", "message": "received"})
            except Exception:
                break
    except Exception:
        pass
    finally:
        manager.disconnect(websocket)


@app.get("/")
async def root():
    return {"message": "ReconEngine API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

