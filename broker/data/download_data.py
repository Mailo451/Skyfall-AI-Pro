import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
from pathlib import Path

# Connect to MT5
if not mt5.initialize():
    print("❌ Failed to initialize MT5")
    print(mt5.last_error())
    quit()

symbol = "EURUSD"
timeframe = mt5.TIMEFRAME_M15

# Download the last 10,000 candles
rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 10000)

if rates is None:
    print("❌ Failed to download data")
    mt5.shutdown()
    quit()

# Convert to DataFrame
df = pd.DataFrame(rates)

# Convert timestamps
df["time"] = pd.to_datetime(df["time"], unit="s")

# Create output folder if needed
output_dir = Path("data/historical")
output_dir.mkdir(parents=True, exist_ok=True)

# Save to CSV
csv_file = output_dir / "EURUSD_M15.csv"
df.to_csv(csv_file, index=False)

print(f"✅ Downloaded {len(df)} candles")
print(f"💾 Saved to: {csv_file}")

mt5.shutdown()