from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import Dict, Any, Optional
from ...models.schemas import ImageUploadRequest, AnalysisResponse, OCRResult, MarketAnalysis, TradingSignal, AgentDecision
from ...services.ocr_service import ocr_service
from ...agents.orchestrator import agent_orchestrator
from ...memory.session_manager import session_manager
from ...memory.vector_store import vector_memory
from ...core.security import get_current_user
from datetime import datetime
import time
import uuid

router = APIRouter()

@router.post("/analyze", response_model=Dict[str, Any])
async def analyze_trading_image(
    request: ImageUploadRequest,
    current_user: Dict = Depends(get_current_user)
):
    """
    Analyze a trading screenshot using OCR, multi-agent analysis, and generate trading signals
    """
    start_time = time.time()
    
    try:
        session_id = request.session_id
        if not session_id:
            session_id = session_manager.create_session(
                user_id=current_user["user_id"],
                metadata=request.metadata
            )
        
        ocr_result = await ocr_service.process_image(request.image_base64)
        
        agent_results = await agent_orchestrator.process_trading_data(
            ocr_data=ocr_result,
            context=request.metadata
        )
        
        session_manager.add_analysis(session_id, {
            "ocr_result": ocr_result,
            "agent_results": agent_results
        })
        
        if agent_results.get("final_signal"):
            session_manager.add_signal(session_id, agent_results["final_signal"])
        
        await vector_memory.store_session({
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
            "analysis": agent_results,
            "signal": agent_results.get("final_signal"),
            "outcome": "pending"
        })
        
        similar_sessions = await vector_memory.retrieve_similar_sessions(
            query_data={"analysis": agent_results},
            n_results=3
        )
        
        processing_time = time.time() - start_time
        
        return {
            "session_id": session_id,
            "ocr_result": ocr_result,
            "agent_results": agent_results,
            "trading_signal": agent_results.get("final_signal"),
            "similar_sessions": similar_sessions,
            "processing_time": processing_time,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.get("/session/{session_id}")
async def get_session(
    session_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get session details"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return session

@router.get("/sessions")
async def get_user_sessions(
    current_user: Dict = Depends(get_current_user)
):
    """Get all sessions for the current user"""
    sessions = session_manager.get_user_sessions(current_user["user_id"])
    return {"sessions": sessions, "total": len(sessions)}

@router.post("/session/{session_id}/close")
async def close_session(
    session_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Close a trading session"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    success = session_manager.close_session(session_id)
    return {"success": success, "session_id": session_id}

@router.get("/memory/stats")
async def get_memory_stats(
    current_user: Dict = Depends(get_current_user)
):
    """Get vector memory statistics"""
    stats = await vector_memory.get_session_stats()
    return stats
