from typing import Dict, Any, List
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from ..core.config import settings
import json

class MarketAnalyzerAgent:
    def __init__(self):
        self.llm = ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            temperature=0.3
        )
        
        self.system_prompt = """You are an expert market structure analyst specializing in order flow and institutional trading.
Your role is to analyze market data and identify:
- Trend direction and strength
- Support and resistance levels
- Liquidity zones
- Order flow imbalances
- Market inefficiencies

Provide precise, actionable analysis based on the data."""
    
    async def analyze(self, ocr_data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        prompt = f"""Analyze the following trading data:

OCR Data:
{json.dumps(ocr_data, indent=2)}

Context:
{json.dumps(context or {}, indent=2)}

Provide a detailed market structure analysis including:
1. Current trend (bullish/bearish/neutral) with confidence
2. Key support and resistance levels
3. Liquidity zones
4. Order flow characteristics
5. Market inefficiencies or opportunities

Format as JSON."""
        
        try:
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            
            try:
                analysis = json.loads(response.content)
            except json.JSONDecodeError:
                analysis = {
                    "trend": "neutral",
                    "confidence": 0.5,
                    "support_levels": [],
                    "resistance_levels": [],
                    "liquidity_zones": [],
                    "order_flow": {},
                    "raw_analysis": response.content
                }
            
            return {
                "agent": "market_analyzer",
                "analysis": analysis,
                "confidence": analysis.get("confidence", 0.5)
            }
            
        except Exception as e:
            return {
                "agent": "market_analyzer",
                "error": str(e),
                "analysis": {},
                "confidence": 0.0
            }

market_analyzer_agent = MarketAnalyzerAgent()
