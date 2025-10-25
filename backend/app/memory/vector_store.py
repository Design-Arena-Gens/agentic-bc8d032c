import chromadb
from chromadb.config import Settings
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import uuid

class VectorMemoryStore:
    """Long-term memory system using ChromaDB for storing and retrieving trading sessions"""
    
    def __init__(self):
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        
        try:
            self.collection = self.client.get_collection("trading_sessions")
        except:
            self.collection = self.client.create_collection(
                name="trading_sessions",
                metadata={"description": "Trading session memories and analysis"}
            )
    
    async def store_session(self, session_data: Dict[str, Any]) -> str:
        """Store a trading session in vector memory"""
        session_id = session_data.get("session_id", str(uuid.uuid4()))
        
        text_repr = f"""
        Session: {session_id}
        Timestamp: {session_data.get('timestamp', datetime.utcnow().isoformat())}
        Analysis: {json.dumps(session_data.get('analysis', {}))}
        Signal: {json.dumps(session_data.get('signal', {}))}
        Outcome: {session_data.get('outcome', 'pending')}
        """
        
        self.collection.add(
            documents=[text_repr],
            metadatas=[{
                "session_id": session_id,
                "timestamp": session_data.get('timestamp', datetime.utcnow().isoformat()),
                "signal_type": session_data.get('signal', {}).get('signal_type', 'none'),
                "confidence": str(session_data.get('signal', {}).get('confidence', 0)),
                "outcome": session_data.get('outcome', 'pending')
            }],
            ids=[session_id]
        )
        
        return session_id
    
    async def retrieve_similar_sessions(self, query_data: Dict[str, Any], n_results: int = 5) -> List[Dict[str, Any]]:
        """Retrieve similar past trading sessions"""
        query_text = f"""
        Analysis: {json.dumps(query_data.get('analysis', {}))}
        Market Conditions: {json.dumps(query_data.get('market_conditions', {}))}
        """
        
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            
            similar_sessions = []
            if results and results['metadatas']:
                for i, metadata in enumerate(results['metadatas'][0]):
                    similar_sessions.append({
                        "session_id": metadata.get('session_id'),
                        "timestamp": metadata.get('timestamp'),
                        "signal_type": metadata.get('signal_type'),
                        "confidence": float(metadata.get('confidence', 0)),
                        "outcome": metadata.get('outcome'),
                        "similarity_score": 1 - results['distances'][0][i] if results.get('distances') else 0
                    })
            
            return similar_sessions
            
        except Exception as e:
            return []
    
    async def update_session_outcome(self, session_id: str, outcome: str, pnl: float = 0) -> bool:
        """Update the outcome of a trading session"""
        try:
            self.collection.update(
                ids=[session_id],
                metadatas=[{"outcome": outcome, "pnl": str(pnl)}]
            )
            return True
        except:
            return False
    
    async def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about stored sessions"""
        try:
            all_data = self.collection.get()
            total_sessions = len(all_data['ids']) if all_data['ids'] else 0
            
            return {
                "total_sessions": total_sessions,
                "collection_name": "trading_sessions"
            }
        except:
            return {"total_sessions": 0, "collection_name": "trading_sessions"}

vector_memory = VectorMemoryStore()
