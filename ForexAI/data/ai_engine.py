"""Skyfall AI Pro v2 - Ollama AI Engine (TinyLlama Optimized)

Local AI powered by Ollama -- optimized for small models like TinyLlama.
"""

import os
import json
from datetime import datetime

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from data.market_data import get_ai_signals as sim_ai_signals


# Configuration
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "tinyllama")


def get_ollama_models():
    if not REQUESTS_AVAILABLE:
        return []
    try:
        resp = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        pass
    return []


def is_ollama_running():
    if not REQUESTS_AVAILABLE:
        return False
    try:
        resp = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=3)
        return resp.status_code == 200
    except Exception:
        return False


def is_ai_enabled():
    return is_ollama_running()


def ollama_chat(model, messages, temperature=0.7, max_tokens=400):
    if not REQUESTS_AVAILABLE:
        return None

    prompt_parts = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "system":
            prompt_parts.append(f"System: {content}")
        elif role == "user":
            prompt_parts.append(f"User: {content}")
        elif role == "assistant":
            prompt_parts.append(f"Assistant: {content}")

    prompt = "\n\n".join(prompt_parts)

    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_p": 0.9,
                    "top_k": 40,
                }
            },
            timeout=60
        )

        if resp.status_code == 200:
            data = resp.json()
            return data.get("response", "").strip()
        else:
            return None
    except Exception:
        return None


def build_market_summary_prompt(ohlc_data, symbol, timeframe):
    latest = ohlc_data.iloc[-1]
    prev = ohlc_data.iloc[-5] if len(ohlc_data) >= 5 else ohlc_data.iloc[0]
    change = ((latest["close"] - prev["close"]) / prev["close"]) * 100

    return f"Analyze {symbol} {timeframe}. Price: {latest['close']:.5f} ({change:+.2f}%). Trend? Support? Resistance? Outlook? Answer in 3 sentences."


def build_trade_idea_prompt(ohlc_data, symbol, timeframe):
    latest = ohlc_data.iloc[-1]

    delta = ohlc_data["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1] if not rsi.empty else 50

    ma20 = ohlc_data["close"].rolling(20).mean().iloc[-1]

    return f"Trade idea for {symbol} {timeframe}. Price: {latest['close']:.5f}, RSI: {current_rsi:.0f}, MA20: {ma20:.5f}. Reply ONLY as JSON: {{\"signal\":\"BUY or SELL\",\"confidence\":70,\"entry\":\"1.0850\",\"stop_loss\":\"1.0820\",\"take_profit\":\"1.0900\",\"risk_reward\":\"1:1.5\",\"reasoning\":\"short reason\"}}"


def build_risk_analysis_prompt(positions_df, account_data):
    total_pl = positions_df["profit"].sum() if not positions_df.empty else 0
    open_count = len(positions_df)

    return f"Risk check: Balance ${account_data.get('balance', 0):,.0f}, {open_count} positions, P/L ${total_pl:+.0f}. Risk level? 2 warnings? Keep short."


def generate_market_summary(ohlc_data, symbol="EURUSD", timeframe="H1"):
    if not is_ollama_running():
        return {
            "summary": sim_ai_signals()["analysis"],
            "source": "simulated",
            "timestamp": datetime.now().isoformat()
        }

    try:
        prompt = build_market_summary_prompt(ohlc_data, symbol, timeframe)
        response = ollama_chat(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": "You are a forex analyst. Be brief."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.6,
            max_tokens=200
        )

        if response:
            return {
                "summary": response,
                "source": f"ollama-{DEFAULT_MODEL}",
                "timestamp": datetime.now().isoformat(),
                "model": DEFAULT_MODEL
            }
    except Exception:
        pass

    return {
        "summary": sim_ai_signals()["analysis"],
        "source": "simulated",
        "timestamp": datetime.now().isoformat()
    }


def generate_trade_idea(ohlc_data, symbol="EURUSD", timeframe="H1"):
    if not is_ollama_running():
        return {
            "signal": "BUY",
            "confidence": 78,
            "entry": "1.0850",
            "stop_loss": "1.0820",
            "take_profit": "1.0900",
            "risk_reward": "1:1.67",
            "reasoning": "Bullish momentum with RSI confirming strength above 50.",
            "source": "simulated"
        }

    try:
        prompt = build_trade_idea_prompt(ohlc_data, symbol, timeframe)
        response = ollama_chat(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": "Reply only in JSON. No extra text."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=300
        )

        if response:
            content = response.strip()
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                content = content[start:end]

            idea = json.loads(content)
            idea["source"] = f"ollama-{DEFAULT_MODEL}"
            return idea
    except Exception:
        pass

    return {
        "signal": "NEUTRAL",
        "confidence": 50,
        "entry": "--",
        "stop_loss": "--",
        "take_profit": "--",
        "risk_reward": "--",
        "reasoning": "Ollama analysis unavailable.",
        "source": "error"
    }


def generate_risk_analysis(positions_df, account_data):
    if not is_ollama_running():
        return {
            "risk_level": "MEDIUM",
            "warnings": ["Ollama not running."],
            "recommendations": ["Check position sizes"],
            "source": "simulated"
        }

    try:
        prompt = build_risk_analysis_prompt(positions_df, account_data)
        response = ollama_chat(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=200
        )

        if response:
            return {
                "risk_level": "MEDIUM",
                "analysis": response,
                "source": f"ollama-{DEFAULT_MODEL}",
                "timestamp": datetime.now().isoformat()
            }
    except Exception:
        pass

    return {
        "risk_level": "UNKNOWN",
        "analysis": "Analysis failed.",
        "source": "error"
    }


def explain_chart_pattern(ohlc_data, symbol="EURUSD"):
    if not is_ollama_running():
        return "Price consolidating. Watch for breakout direction."

    latest = ohlc_data.iloc[-1]
    high = ohlc_data["high"].max()
    low = ohlc_data["low"].min()

    prompt = f"{symbol} chart: price {latest['close']:.5f}, range {low:.5f}-{high:.5f}. Pattern? 2 sentences, simple words."

    try:
        response = ollama_chat(
            model=DEFAULT_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
            max_tokens=150
        )
        if response:
            return response
    except Exception:
        pass

    return "Chart analysis unavailable."
