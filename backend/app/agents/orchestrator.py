from typing import Dict, Any, List, Optional
from .market_analyzer import market_analyzer_agent
from .risk_manager import risk_manager_agent
from .signal_generator import signal_generator_agent
from datetime import datetime
import uuid

class AgentOrchestrator:
    """Multi-agent orchestrator that coordinates analysis, risk management, and signal generation"""
    
    def __init__(self):
        self.market_analyzer = market_analyzer_agent
        self.risk_manager = risk_manager_agent
        self.signal_generator = signal_generator_agent
    
    async def process_trading_data(self, ocr_data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Orchestrates the multi-agent workflow:
        1. Market Analyzer analyzes the data
        2. Risk Manager evaluates risk
        3. Signal Generator creates trading signal
        """
        
        results = {
            "orchestration_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "agents": [],
            "final_signal": None,
            "confidence": 0.0
        }
        
        market_analysis = await self.market_analyzer.analyze(ocr_data, context)
        results["agents"].append({
            "name": "market_analyzer",
            "output": market_analysis,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        account_balance = context.get("account_balance", 100000) if context else 100000
        risk_evaluation = await self.risk_manager.evaluate_risk(
            signal=market_analysis.get("analysis", {}),
            market_analysis=market_analysis,
            account_balance=account_balance
        )
        results["agents"].append({
            "name": "risk_manager",
            "output": risk_evaluation,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        if risk_evaluation.get("approved", False):
            signal = await self.signal_generator.generate_signal(
                market_analysis=market_analysis,
                risk_evaluation=risk_evaluation
            )
            
            if signal:
                results["final_signal"] = signal
                results["confidence"] = signal.get("confidence", 0.0)
                results["agents"].append({
                    "name": "signal_generator",
                    "output": signal,
                    "timestamp": datetime.utcnow().isoformat()
                })
        
        return results

agent_orchestrator = AgentOrchestrator()
