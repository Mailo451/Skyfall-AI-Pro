"""Skyfall AI Pro v2 - Ollama AI Client"""

import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def ollama_chat(prompt, system_prompt=None, model=None):
    """Send a prompt to Ollama and return the response."""
    url = f"{OLLAMA_URL}/api/generate"

    payload = {
        "model": model or OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }

    if system_prompt:
        payload["system"] = system_prompt

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "No response from Ollama")
    except requests.exceptions.ConnectionError:
        return "❌ Ollama not running. Start it with: ollama serve"
    except Exception as e:
        return f"❌ Error: {str(e)}"


def analyze_market(symbol, price_data, timeframe="M15", model=None):
    """Generate AI market analysis for a symbol."""
    system_prompt = """You are an expert forex trading analyst. Analyze the provided market data and give:
1. Overall trend direction (Bullish/Bearish/Neutral)
2. Key support and resistance levels
3. A clear BUY, SELL, or WAIT recommendation with confidence level (0-100%)
4. Risk assessment (Low/Medium/High)
5. Brief reasoning (2-3 sentences)

Respond in this exact format:
TREND: [Bullish/Bearish/Neutral]
CONFIDENCE: [0-100]
SIGNAL: [BUY/SELL/WAIT]
RISK: [Low/Medium/High]
SUPPORT: [level1, level2, level3]
RESISTANCE: [level1, level2, level3]
REASONING: [your analysis]"""

    prompt = f"""Analyze {symbol} on the {timeframe} timeframe.
Current price data summary:
- Latest close: {price_data.get('close', 'N/A')}
- High: {price_data.get('high', 'N/A')}
- Low: {price_data.get('low', 'N/A')}
- Volume trend: {price_data.get('volume_trend', 'N/A')}

Provide your analysis."""

    return ollama_chat(prompt, system_prompt=system_prompt, model=model)


def explain_chart_pattern(ohlc_summary, model=None):
    """Explain what the chart is showing in natural language."""
    prompt = f"""Explain this forex price action in simple terms:
{ohlc_summary}

Describe the trend, any patterns forming, and what traders might be watching for. Keep it to 3-4 sentences."""

    return ollama_chat(prompt, model=model)


def generate_trade_idea(symbol, account_balance, risk_tolerance="medium", model=None):
    """Generate a trade idea based on market conditions."""
    prompt = f"""Generate a trade idea for {symbol}.
Account balance: ${account_balance}
Risk tolerance: {risk_tolerance}

Provide:
- Direction (Long/Short)
- Entry price range
- Stop loss
- Take profit
- Position size suggestion (in lots)
- Brief rationale"""

    return ollama_chat(prompt, model=model)
