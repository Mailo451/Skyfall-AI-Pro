import pandas as pd
import ta

# Load historical data
df = pd.read_csv("data/historical/EURUSD_M15.csv")

# Convert time column
df["time"] = pd.to_datetime(df["time"])

# Moving Averages
df["EMA20"] = ta.trend.ema_indicator(df["close"], window=20)
df["EMA50"] = ta.trend.ema_indicator(df["close"], window=50)

# RSI
df["RSI"] = ta.momentum.rsi(df["close"], window=14)

# MACD
macd = ta.trend.MACD(df["close"])
df["MACD"] = macd.macd()
df["MACD_SIGNAL"] = macd.macd_signal()

# Bollinger Bands
bb = ta.volatility.BollingerBands(df["close"])
df["BB_UPPER"] = bb.bollinger_hband()
df["BB_MIDDLE"] = bb.bollinger_mavg()
df["BB_LOWER"] = bb.bollinger_lband()

# ATR
df["ATR"] = ta.volatility.average_true_range(
    df["high"],
    df["low"],
    df["close"]
)

# Save enriched dataset
output = "data/historical/EURUSD_M15_Indicators.csv"
df.to_csv(output, index=False)

print(f"✅ Indicators calculated.")
print(f"💾 Saved to {output}")

print(df.tail())