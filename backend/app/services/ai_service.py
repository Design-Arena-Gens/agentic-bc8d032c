from anthropic import Anthropic
from openai import OpenAI
from typing import Dict, List, Any, Optional
from ..core.config import settings
import json

class AIService:
    def __init__(self):
        self.anthropic_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def analyze_order_flow(self, ocr_data: Dict[str, Any], market_context: Optional[Dict] = None) -> Dict[str, Any]:
        prompt = f"""You are an expert institutional trader analyzing order flow data from a trading platform.

OCR Extracted Data:
{json.dumps(ocr_data, indent=2)}

Market Context:
{json.dumps(market_context or {}, indent=2)}

Analyze the order flow and provide:
1. Current market structure (trend, support/resistance)
2. Order flow imbalances (bid/ask delta)
3. Liquidity zones and absorption areas
4. Volume profile analysis
5. Potential entry/exit points
6. Risk assessment

Provide your analysis in JSON format with the following structure:
{{
    "market_structure": {{
        "trend": "bullish/bearish/neutral",
        "strength": 0-100,
        "key_levels": []
    }},
    "order_flow": {{
        "bid_ask_delta": 0,
        "imbalance_direction": "buy/sell/neutral",
        "absorption_detected": true/false
    }},
    "liquidity_zones": [],
    "volume_analysis": {{}},
    "trading_opportunities": [],
    "risk_factors": []
}}
"""
        
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            
            try:
                analysis = json.loads(content)
            except json.JSONDecodeError:
                analysis = {
                    "raw_analysis": content,
                    "market_structure": {"trend": "neutral", "strength": 50, "key_levels": []},
                    "order_flow": {"bid_ask_delta": 0, "imbalance_direction": "neutral", "absorption_detected": False},
                    "liquidity_zones": [],
                    "volume_analysis": {},
                    "trading_opportunities": [],
                    "risk_factors": []
                }
            
            return analysis
            
        except Exception as e:
            return {
                "error": str(e),
                "market_structure": {"trend": "neutral", "strength": 50, "key_levels": []},
                "order_flow": {"bid_ask_delta": 0, "imbalance_direction": "neutral", "absorption_detected": False}
            }
    
    async def generate_trading_signal(self, analysis: Dict[str, Any], confidence_threshold: float = 0.7) -> Optional[Dict[str, Any]]:
        prompt = f"""Based on the following market analysis, generate a specific trading signal.

Analysis:
{json.dumps(analysis, indent=2)}

Generate a trading signal with:
1. Signal type (BUY/SELL/HOLD)
2. Entry price
3. Stop loss level
4. Take profit target(s)
5. Position sizing recommendation
6. Confidence score (0-1)
7. Detailed reasoning

Provide response in JSON format:
{{
    "signal_type": "BUY/SELL/HOLD",
    "entry_price": 0,
    "stop_loss": 0,
    "take_profit": 0,
    "position_size": 0,
    "confidence": 0.0,
    "reasoning": "",
    "risk_reward_ratio": 0.0
}}
"""
        
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.content[0].text
            
            try:
                signal = json.loads(content)
                if signal.get('confidence', 0) >= confidence_threshold:
                    return signal
                return None
            except json.JSONDecodeError:
                return None
                
        except Exception as e:
            return None

ai_service = AIService()
