from typing import Dict, Any, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from ..core.config import settings
import json
from datetime import datetime
import uuid

class SignalGeneratorAgent:
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            temperature=0.4
        )
        
        self.system_prompt = """You are an expert trading signal generator with institutional-level expertise.
Your role is to synthesize market analysis and generate precise trading signals with:
- Clear entry points
- Stop loss levels
- Take profit targets
- Position sizing
- Confidence scores
- Detailed reasoning

Only generate signals when there is a clear edge and favorable risk/reward."""
    
    async def generate_signal(self, market_analysis: Dict[str, Any], risk_evaluation: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        prompt = f"""Based on the following analysis, generate a trading signal:

Market Analysis:
{json.dumps(market_analysis, indent=2)}

Risk Evaluation:
{json.dumps(risk_evaluation, indent=2)}

Generate a trading signal with:
1. Signal type (BUY/SELL/HOLD)
2. Entry price
3. Stop loss
4. Take profit target(s)
5. Position size
6. Confidence (0-1)
7. Reasoning
8. Risk/reward ratio

Only generate BUY/SELL signals if confidence > 0.65 and risk/reward > 1.5

Format as JSON."""
        
        try:
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            
            try:
                signal_data = json.loads(response.content)
            except json.JSONDecodeError:
                return None
            
            if signal_data.get("signal_type") == "HOLD":
                return None
            
            confidence = signal_data.get("confidence", 0)
            risk_reward = signal_data.get("risk_reward_ratio", 0)
            
            if confidence < 0.65 or risk_reward < 1.5:
                return None
            
            signal = {
                "signal_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "signal_type": signal_data.get("signal_type"),
                "entry_price": signal_data.get("entry_price"),
                "stop_loss": signal_data.get("stop_loss"),
                "take_profit": signal_data.get("take_profit"),
                "position_size": signal_data.get("position_size"),
                "confidence": confidence,
                "reasoning": signal_data.get("reasoning", ""),
                "risk_reward_ratio": risk_reward,
                "agent": "signal_generator"
            }
            
            return signal
            
        except Exception as e:
            return None

signal_generator_agent = SignalGeneratorAgent()
