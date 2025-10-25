from fastapi import APIRouter
from . import analysis, auth, execution, websocket

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(execution.router, prefix="/execution", tags=["execution"])
api_router.include_router(websocket.router, prefix="/ws", tags=["websocket"])
