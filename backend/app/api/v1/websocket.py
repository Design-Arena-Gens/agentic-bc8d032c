from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Dict, List
from datetime import datetime
import json
import asyncio

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
    
    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass
    
    async def broadcast(self, message: dict):
        for user_connections in self.active_connections.values():
            for connection in user_connections:
                try:
                    await connection.send_json(message)
                except:
                    pass

manager = ConnectionManager()

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket endpoint for real-time trading updates
    """
    await manager.connect(websocket, user_id)
    
    try:
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            response = {
                "type": "echo",
                "data": message,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            await manager.send_personal_message(response, user_id)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        await manager.broadcast({
            "type": "user_disconnected",
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        manager.disconnect(websocket, user_id)

async def send_signal_update(user_id: str, signal: dict):
    """Helper function to send signal updates via WebSocket"""
    await manager.send_personal_message({
        "type": "signal_update",
        "signal": signal,
        "timestamp": datetime.utcnow().isoformat()
    }, user_id)

async def send_market_update(user_id: str, market_data: dict):
    """Helper function to send market updates via WebSocket"""
    await manager.send_personal_message({
        "type": "market_update",
        "data": market_data,
        "timestamp": datetime.utcnow().isoformat()
    }, user_id)
