"""Standalone backtest runner"""
import pandas as pd
import numpy as np
from datetime import datetime
from data.market_data import generate_ohlc
from strategies.engine import ma_crossover

def run_backtest(symbol="EURUSD", timeframe="H1", days=90, initial_balance=10000):
    """Run a simple backtest and print results."""
    print(f"Running backtest: {symbol} {timeframe} for {days} days")
    
    # Generate data
    df = generate_ohlc(symbol, timeframe, bars=days*24)
    
    # Run strategy
    signals = []
    for i in range(50, len(df)):
        window = df.iloc[:i+1]
        signal = ma_crossover(window)
        if signal != "HOLD":
            signals.append({
                "time": df.iloc[i]["timestamp"],
                "signal": signal,
                "price": df.iloc[i]["close"]
            })
    
    print(f"Generated {len(signals)} signals")
    for s in signals[:5]:
        print(f"  {s['time']}: {s['signal']} @ {s['price']:.5f}")
    
    return signals

if __name__ == "__main__":
    run_backtest()