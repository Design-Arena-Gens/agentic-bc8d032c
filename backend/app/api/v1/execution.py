from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, Optional
from ...models.schemas import TradeExecution, TradingSignal
from ...core.security import get_current_user
from ...memory.session_manager import session_manager
from datetime import datetime
import uuid

router = APIRouter()

executions_db = {}
positions_db = {}

@router.post("/execute/paper")
async def execute_paper_trade(
    signal: TradingSignal,
    current_user: Dict = Depends(get_current_user)
):
    """
    Execute a paper trade (simulated execution)
    """
    trade_id = str(uuid.uuid4())
    
    execution = {
        "trade_id": trade_id,
        "signal_id": signal.signal_id,
        "user_id": current_user["user_id"],
        "timestamp": datetime.utcnow().isoformat(),
        "execution_type": "paper",
        "signal_type": signal.signal_type,
        "entry_price": signal.entry_price,
        "quantity": signal.position_size or 1.0,
        "stop_loss": signal.stop_loss,
        "take_profit": signal.take_profit,
        "status": "executed",
        "notes": f"Paper trade executed for {signal.signal_type} signal"
    }
    
    executions_db[trade_id] = execution
    
    position_key = f"{current_user['user_id']}_{signal.signal_type}"
    if position_key not in positions_db:
        positions_db[position_key] = []
    positions_db[position_key].append(execution)
    
    return {
        "success": True,
        "execution": execution,
        "message": "Paper trade executed successfully"
    }

@router.get("/executions")
async def get_executions(
    current_user: Dict = Depends(get_current_user)
):
    """Get all executions for the current user"""
    user_executions = [
        exec_data for exec_data in executions_db.values()
        if exec_data["user_id"] == current_user["user_id"]
    ]
    return {"executions": user_executions, "total": len(user_executions)}

@router.get("/execution/{trade_id}")
async def get_execution(
    trade_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get execution details"""
    execution = executions_db.get(trade_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    if execution["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return execution

@router.get("/positions")
async def get_positions(
    current_user: Dict = Depends(get_current_user)
):
    """Get all open positions for the current user"""
    user_positions = []
    for key, positions in positions_db.items():
        if key.startswith(current_user["user_id"]):
            user_positions.extend(positions)
    
    return {"positions": user_positions, "total": len(user_positions)}

@router.post("/execution/{trade_id}/close")
async def close_position(
    trade_id: str,
    exit_price: float,
    current_user: Dict = Depends(get_current_user)
):
    """Close a position"""
    execution = executions_db.get(trade_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    if execution["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if execution["status"] == "closed":
        raise HTTPException(status_code=400, detail="Position already closed")
    
    entry_price = execution["entry_price"]
    quantity = execution["quantity"]
    
    if execution["signal_type"] == "buy":
        pnl = (exit_price - entry_price) * quantity
    else:
        pnl = (entry_price - exit_price) * quantity
    
    execution["status"] = "closed"
    execution["exit_price"] = exit_price
    execution["exit_timestamp"] = datetime.utcnow().isoformat()
    execution["pnl"] = pnl
    execution["pnl_percentage"] = (pnl / (entry_price * quantity)) * 100
    
    return {
        "success": True,
        "execution": execution,
        "pnl": pnl,
        "pnl_percentage": execution["pnl_percentage"]
    }

@router.get("/stats")
async def get_trading_stats(
    current_user: Dict = Depends(get_current_user)
):
    """Get trading statistics for the current user"""
    user_executions = [
        exec_data for exec_data in executions_db.values()
        if exec_data["user_id"] == current_user["user_id"]
    ]
    
    total_trades = len(user_executions)
    closed_trades = [e for e in user_executions if e["status"] == "closed"]
    winning_trades = [e for e in closed_trades if e.get("pnl", 0) > 0]
    losing_trades = [e for e in closed_trades if e.get("pnl", 0) < 0]
    
    total_pnl = sum(e.get("pnl", 0) for e in closed_trades)
    win_rate = (len(winning_trades) / len(closed_trades) * 100) if closed_trades else 0
    
    return {
        "total_trades": total_trades,
        "closed_trades": len(closed_trades),
        "open_trades": total_trades - len(closed_trades),
        "winning_trades": len(winning_trades),
        "losing_trades": len(losing_trades),
        "win_rate": win_rate,
        "total_pnl": total_pnl,
        "average_win": sum(e.get("pnl", 0) for e in winning_trades) / len(winning_trades) if winning_trades else 0,
        "average_loss": sum(e.get("pnl", 0) for e in losing_trades) / len(losing_trades) if losing_trades else 0
    }
