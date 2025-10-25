from typing import Dict, Any, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from ..core.config import settings
import json

class RiskManagerAgent:
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            temperature=0.2
        )
        
        self.system_prompt = """You are a professional risk management specialist for institutional trading.
Your role is to:
- Assess risk levels for potential trades
- Calculate position sizing
- Determine stop loss and take profit levels
- Evaluate risk/reward ratios
- Identify potential risk factors

Always prioritize capital preservation and risk-adjusted returns."""
    
    async def evaluate_risk(self, signal: Dict[str, Any], market_analysis: Dict[str, Any], account_balance: float = 100000) -> Dict[str, Any]:
        prompt = f"""Evaluate the risk for this trading signal:

Signal:
{json.dumps(signal, indent=2)}

Market Analysis:
{json.dumps(market_analysis, indent=2)}

Account Balance: ${account_balance}

Provide:
1. Risk assessment (low/medium/high)
2. Recommended position size (% of account)
3. Stop loss placement
4. Take profit targets
5. Risk/reward ratio
6. Risk factors to monitor

Format as JSON."""
        
        try:
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            
            try:
                risk_eval = json.loads(response.content)
            except json.JSONDecodeError:
                risk_eval = {
                    "risk_level": "medium",
                    "position_size_pct": 1.0,
                    "stop_loss": signal.get("entry_price", 0) * 0.98,
                    "take_profit": signal.get("entry_price", 0) * 1.02,
                    "risk_reward_ratio": 2.0,
                    "risk_factors": [],
                    "raw_analysis": response.content
                }
            
            return {
                "agent": "risk_manager",
                "evaluation": risk_eval,
                "approved": risk_eval.get("risk_level") != "high"
            }
            
        except Exception as e:
            return {
                "agent": "risk_manager",
                "error": str(e),
                "evaluation": {},
                "approved": False
            }

risk_manager_agent = RiskManagerAgent()
