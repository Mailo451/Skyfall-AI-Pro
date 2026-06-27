import pandas as pd

# Load indicator data
df = pd.read_csv("data/historical/EURUSD_M15_Indicators.csv")

# Default signal
df["Signal"] = 0

# Buy conditions
buy = (
    (df["EMA20"] > df["EMA50"]) &
    (df["RSI"] > 55) &
    (df["MACD"] > df["MACD_SIGNAL"])
)

# Sell conditions
sell = (
    (df["EMA20"] < df["EMA50"]) &
    (df["RSI"] < 45) &
    (df["MACD"] < df["MACD_SIGNAL"])
)

df.loc[buy, "Signal"] = 1
df.loc[sell, "Signal"] = -1

# Save
output = "data/historical/EURUSD_M15_Signals.csv"
df.to_csv(output, index=False)

print("✅ Trading signals generated!")
print(df[["time", "close", "EMA20", "EMA50", "RSI", "MACD", "MACD_SIGNAL", "Signal"]].tail(20))