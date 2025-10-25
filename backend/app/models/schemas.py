from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class SignalType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"

class OrderFlowType(str, Enum):
    BID = "bid"
    ASK = "ask"
    DELTA = "delta"

class TradingSession(BaseModel):
    session_id: str
    user_id: str
    created_at: datetime
    status: str = "active"

class ImageUploadRequest(BaseModel):
    image_base64: str
    session_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class OCRResult(BaseModel):
    text: str
    confidence: float
    bounding_boxes: List[Dict[str, Any]]
    extracted_data: Dict[str, Any]

class OrderFlowData(BaseModel):
    timestamp: datetime
    price: float
    volume: int
    order_type: OrderFlowType
    delta: Optional[float] = None
    imbalance: Optional[float] = None

class MarketAnalysis(BaseModel):
    timestamp: datetime
    symbol: str
    price: float
    volume: int
    order_flow: List[OrderFlowData]
    support_levels: List[float]
    resistance_levels: List[float]
    liquidity_zones: List[Dict[str, Any]]
    volatility: float
    trend: str

class TradingSignal(BaseModel):
    signal_id: str
    timestamp: datetime
    signal_type: SignalType
    entry_price: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    confidence: float
    reasoning: str
    risk_reward_ratio: Optional[float] = None
    position_size: Optional[float] = None

class AgentDecision(BaseModel):
    decision_id: str
    timestamp: datetime
    agent_name: str
    analysis: str
    recommendation: str
    confidence: float
    supporting_data: Dict[str, Any]

class TradeExecution(BaseModel):
    trade_id: str
    signal_id: str
    timestamp: datetime
    execution_type: str
    price: float
    quantity: float
    status: str
    notes: Optional[str] = None

class AnalysisResponse(BaseModel):
    session_id: str
    ocr_result: OCRResult
    market_analysis: MarketAnalysis
    agent_decisions: List[AgentDecision]
    trading_signal: Optional[TradingSignal] = None
    execution: Optional[TradeExecution] = None
    processing_time: float

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class WebSocketMessage(BaseModel):
    type: str
    data: Dict[str, Any]
    timestamp: datetime
