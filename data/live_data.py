"""Skyfall AI Pro v2 - Live Market Data via Yahoo Finance"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def get_live_ohlc(symbol="EURUSD=X", period="5d", interval="15m"):
    """Fetch real OHLC data from Yahoo Finance. Falls back to simulated data on failure."""
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        if df.empty:
            raise ValueError("Empty data")
        df = df.reset_index()
        if "Datetime" in df.columns:
            df = df.rename(columns={"Datetime": "timestamp"})
        elif "Date" in df.columns:
            df = df.rename(columns={"Date": "timestamp"})
        df = df.rename(columns={"Open": "open", "High": "high", "Low": "low", "Close": "close", "Volume": "volume"})
        df = df[["timestamp", "open", "high", "low", "close", "volume"]]
        return df
    except Exception as e:
        from data.market_data import generate_ohlc
        return generate_ohlc(symbol=symbol.replace("=X", ""), timeframe="M15", bars=200)


def get_live_price(symbol="EURUSD=X"):
    """Get current live price."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return info.get("regularMarketPrice", info.get("previousClose", 1.0850))
    except:
        return 1.0850


def get_live_market_watch():
    """Get live prices for all major pairs."""
    symbols = {
        "EURUSD": "EURUSD=X",
        "GBPUSD": "GBPUSD=X",
        "USDJPY": "USDJPY=X",
        "XAUUSD": "GC=F",
        "AUDUSD": "AUDUSD=X",
        "USDCAD": "USDCAD=X",
        "USDCHF": "USDCHF=X",
        "NZDUSD": "NZDUSD=X",
    }
    results = []
    for name, yf_symbol in symbols.items():
        try:
            ticker = yf.Ticker(yf_symbol)
            hist = ticker.history(period="2d", interval="1h")
            if len(hist) >= 2:
                current = hist["Close"].iloc[-1]
                prev = hist["Close"].iloc[-2]
                change = ((current - prev) / prev) * 100
                spread = 2 if name not in ["XAUUSD"] else 40
                results.append({
                    "symbol": name,
                    "bid": round(current, 5 if name != "XAUUSD" else 2),
                    "ask": round(current + spread * 0.00001 if name != "XAUUSD" else current + 0.4, 5 if name != "XAUUSD" else 2),
                    "spread": spread,
                    "change": round(change, 2),
                })
        except:
            pass
    if not results:
        from data.market_data import get_market_watch
        return get_market_watch()
    return pd.DataFrame(results)


def symbol_to_yahoo(symbol):
    """Convert display symbol to Yahoo Finance ticker."""
    mapping = {
        "EURUSD": "EURUSD=X",
        "GBPUSD": "GBPUSD=X",
        "USDJPY": "USDJPY=X",
        "AUDUSD": "AUDUSD=X",
        "USDCAD": "USDCAD=X",
        "USDCHF": "USDCHF=X",
        "NZDUSD": "NZDUSD=X",
        "XAUUSD": "GC=F",
        "BTCUSD": "BTC-USD",
    }
    return mapping.get(symbol, f"{symbol}=X")


def timeframe_to_yahoo(tf):
    """Convert timeframe to yfinance interval."""
    mapping = {"M1": "1m", "M5": "5m", "M15": "15m", "M30": "30m", "H1": "1h", "H4": "1h", "D1": "1d"}
    return mapping.get(tf, "15m")
