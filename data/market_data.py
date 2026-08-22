"""Skyfall AI Pro v2 - Simulated Data Layer"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# ── Simulated Account ──────────────────────────────────────
def get_account_data():
    return {
        "balance": 10423.56,
        "equity": 10456.78,
        "margin": 1250.00,
        "free_margin": 9206.78,
        "margin_level": 836.54,
        "profit": 456.78,
        "profit_pct": 4.57,
    }


# ── Simulated Performance Stats ────────────────────────────
def get_performance_stats():
    return {
        "total_trades": 142,
        "winning_trades": 78,
        "losing_trades": 64,
        "win_rate": 54.9,
        "profit_factor": 1.42,
        "avg_profit": 45.23,
        "avg_loss": -28.15,
        "best_trade": 312.45,
        "worst_trade": -187.30,
        "max_drawdown": 8.3,
        "sharpe_ratio": 1.18,
    }


# ── Simulated Open Positions ───────────────────────────────
def get_open_positions():
    symbols = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"]
    types = ["BUY", "SELL"]
    positions = []
    np.random.seed(42)
    for i in range(5):
        symbol = symbols[i]
        type_ = types[i % 2]
        volume = round(np.random.uniform(0.1, 2.0), 2)
        open_price = round(np.random.uniform(1.08, 1.12), 5)
        current_price = open_price + (np.random.uniform(-0.005, 0.005) if type_ == "BUY" else np.random.uniform(-0.005, 0.005))
        profit = round((current_price - open_price) * volume * 100000 * (1 if type_ == "BUY" else -1), 2)
        positions.append({
            "ticket": 100000 + i,
            "symbol": symbol,
            "type": type_,
            "volume": volume,
            "open_price": open_price,
            "current_price": round(current_price, 5),
            "profit": profit,
            "swap": round(np.random.uniform(-2, 2), 2),
        })
    return pd.DataFrame(positions)


# ── Simulated Trade History ────────────────────────────────
def get_trade_history(days=30):
    np.random.seed(123)
    n = 50
    symbols = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"]
    types = ["BUY", "SELL"]
    trades = []
    for i in range(n):
        symbol = np.random.choice(symbols)
        type_ = np.random.choice(types)
        volume = round(np.random.uniform(0.1, 1.5), 2)
        profit = round(np.random.normal(15, 40), 2)
        if np.random.random() > 0.55:
            profit = abs(profit)
        else:
            profit = -abs(profit)
        open_time = datetime.now() - timedelta(days=np.random.randint(0, days), hours=np.random.randint(0, 24))
        duration_hours = np.random.randint(1, 48)
        close_time = open_time + timedelta(hours=duration_hours)
        trades.append({
            "ticket": 200000 + i,
            "symbol": symbol,
            "type": type_,
            "volume": volume,
            "profit": profit,
            "open_time": open_time,
            "close_time": close_time,
            "duration": f"{duration_hours}h",
        })
    df = pd.DataFrame(trades)
    df = df.sort_values("close_time", ascending=False).reset_index(drop=True)
    return df


# ── Simulated Equity Curve ─────────────────────────────────
def get_equity_curve(days=30):
    np.random.seed(456)
    dates = pd.date_range(end=datetime.now(), periods=days, freq="D")
    returns = np.random.normal(0.15, 1.5, days)
    equity = 10000 * np.exp(np.cumsum(returns / 100))
    balance = equity - np.random.uniform(0, 200, days)
    return pd.DataFrame({"date": dates, "equity": equity, "balance": balance})


# ── Simulated OHLC Data ────────────────────────────────────
def generate_ohlc(symbol="EURUSD", timeframe="M15", bars=200):
    np.random.seed(hash(symbol + timeframe) % 2**32)
    base = 1.0850
    if "JPY" in symbol:
        base = 150.0
    elif "XAU" in symbol or "GOLD" in symbol:
        base = 2350.0

    timestamps = pd.date_range(end=datetime.now(), periods=bars, freq="15min" if timeframe == "M15" else "1h" if timeframe == "H1" else "4h" if timeframe == "H4" else "1D")
    opens = [base]
    for _ in range(bars - 1):
        opens.append(opens[-1] + np.random.normal(0, 0.0015))

    df = pd.DataFrame({"timestamp": timestamps})
    df["open"] = opens
    df["high"] = df["open"] + np.abs(np.random.normal(0.001, 0.0005, bars))
    df["low"] = df["open"] - np.abs(np.random.normal(0.001, 0.0005, bars))
    df["close"] = df["open"] + np.random.normal(0, 0.001, bars)
    df["volume"] = np.random.randint(1000, 10000, bars)
    return df


# ── Simulated AI Signals ───────────────────────────────────
def get_ai_signals():
    return {
        "overall_confidence": 78,
        "signal": "BUY",
        "trend": "Bullish",
        "strength": "Strong",
        "risk_level": "Low",
        "recommended_symbol": "EURUSD",
        "recommended_timeframe": "M15",
        "analysis": "EURUSD is showing a strong bullish setup on the M15 timeframe. Price has broken above the 50-period EMA with increasing volume. RSI is at 62, indicating room for further upside before overbought conditions. Support at 1.0840 held firm during the London session. A retest of the 1.0900 resistance level is likely.",
        "key_levels": {
            "support": [1.0840, 1.0825, 1.0800],
            "resistance": [1.0900, 1.0925, 1.0950],
        },
    }


# ── Simulated Market Watch ─────────────────────────────────
def get_market_watch():
    symbols = [
        {"symbol": "EURUSD", "bid": 1.0856, "ask": 1.0858, "spread": 2, "change": 0.12},
        {"symbol": "GBPUSD", "bid": 1.2745, "ask": 1.2748, "spread": 3, "change": -0.05},
        {"symbol": "USDJPY", "bid": 151.23, "ask": 151.25, "spread": 2, "change": 0.08},
        {"symbol": "XAUUSD", "bid": 2354.80, "ask": 2355.20, "spread": 40, "change": 0.45},
        {"symbol": "AUDUSD", "bid": 0.6645, "ask": 0.6647, "spread": 2, "change": -0.12},
        {"symbol": "USDCAD", "bid": 1.3560, "ask": 1.3563, "spread": 3, "change": 0.03},
        {"symbol": "USDCHF", "bid": 0.9020, "ask": 0.9023, "spread": 3, "change": -0.08},
        {"symbol": "NZDUSD", "bid": 0.6120, "ask": 0.6123, "spread": 3, "change": 0.15},
    ]
    return pd.DataFrame(symbols)
