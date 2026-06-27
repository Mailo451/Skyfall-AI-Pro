import pandas as pd

# Load signal data
df = pd.read_csv("data/historical/EURUSD_M15_Signals.csv")

# Starting balance
balance = 10000
position = None
entry_price = 0

wins = 0
losses = 0
total_profit = 0

trade_log = []

for i in range(len(df)):

    signal = df.loc[i, "Signal"]
    close = df.loc[i, "close"]

    # Open Buy
    if signal == 1 and position is None:
        position = "BUY"
        entry_price = close

    # Open Sell
    elif signal == -1 and position is None:
        position = "SELL"
        entry_price = close

    # Close Buy
    elif position == "BUY" and signal == -1:
        profit = close - entry_price
        balance += profit
        total_profit += profit

        if profit > 0:
            wins += 1
        else:
            losses += 1

        trade_log.append({
            "Type": "BUY",
            "Entry": entry_price,
            "Exit": close,
            "Profit": profit
        })

        position = None

    # Close Sell
    elif position == "SELL" and signal == 1:
        profit = entry_price - close
        balance += profit
        total_profit += profit

        if profit > 0:
            wins += 1
        else:
            losses += 1

        trade_log.append({
            "Type": "SELL",
            "Entry": entry_price,
            "Exit": close,
            "Profit": profit
        })

        position = None

total_trades = wins + losses
win_rate = (wins / total_trades * 100) if total_trades else 0

print("\n========== RESULTS ==========")
print(f"Trades      : {total_trades}")
print(f"Wins        : {wins}")
print(f"Losses      : {losses}")
print(f"Win Rate    : {win_rate:.2f}%")
print(f"Profit      : {total_profit:.5f}")
print(f"Balance     : {balance:.5f}")

# Save trade log
trade_df = pd.DataFrame(trade_log)
trade_df.to_csv("backtesting/trade_log.csv", index=False)

print("\n✅ Trade log saved to backtesting/trade_log.csv")