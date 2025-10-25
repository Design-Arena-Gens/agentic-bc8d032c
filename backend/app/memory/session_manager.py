from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class SessionManager:
    """In-memory session management for active trading sessions"""
    
    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.session_history: List[Dict[str, Any]] = []
    
    def create_session(self, user_id: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Create a new trading session"""
        session_id = str(uuid.uuid4())
        
        session = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "analyses": [],
            "signals": [],
            "executions": [],
            "metadata": metadata or {}
        }
        
        self.active_sessions[session_id] = session
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get an active session"""
        return self.active_sessions.get(session_id)
    
    def add_analysis(self, session_id: str, analysis: Dict[str, Any]) -> bool:
        """Add an analysis to a session"""
        session = self.active_sessions.get(session_id)
        if session:
            session["analyses"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "data": analysis
            })
            return True
        return False
    
    def add_signal(self, session_id: str, signal: Dict[str, Any]) -> bool:
        """Add a trading signal to a session"""
        session = self.active_sessions.get(session_id)
        if session:
            session["signals"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "data": signal
            })
            return True
        return False
    
    def add_execution(self, session_id: str, execution: Dict[str, Any]) -> bool:
        """Add a trade execution to a session"""
        session = self.active_sessions.get(session_id)
        if session:
            session["executions"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "data": execution
            })
            return True
        return False
    
    def close_session(self, session_id: str) -> bool:
        """Close a trading session"""
        session = self.active_sessions.get(session_id)
        if session:
            session["status"] = "closed"
            session["closed_at"] = datetime.utcnow().isoformat()
            self.session_history.append(session)
            del self.active_sessions[session_id]
            return True
        return False
    
    def get_user_sessions(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all sessions for a user"""
        active = [s for s in self.active_sessions.values() if s["user_id"] == user_id]
        history = [s for s in self.session_history if s["user_id"] == user_id]
        return active + history
    
    def get_session_stats(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get statistics for a session"""
        session = self.active_sessions.get(session_id)
        if not session:
            session = next((s for s in self.session_history if s["session_id"] == session_id), None)
        
        if session:
            return {
                "session_id": session_id,
                "status": session["status"],
                "total_analyses": len(session["analyses"]),
                "total_signals": len(session["signals"]),
                "total_executions": len(session["executions"]),
                "created_at": session["created_at"],
                "closed_at": session.get("closed_at")
            }
        return None

session_manager = SessionManager()
