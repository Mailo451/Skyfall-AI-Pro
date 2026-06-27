import pandas as pd
from datetime import datetime

from backtesting.trade import Trade
from backtesting.portfolio import Portfolio
from backtesting.metrics import Metrics

class BacktestEngine:

    def __init__(self, csv_file):

        self.df = pd.read_csv(csv_file)

        self.portfolio = Portfolio()

    def run(self):

        print("Starting Backtest...\n")

        for _, row in self.df.iterrows():

            signal = row["Signal"]

            price = row["close"]

            time = pd.to_datetime(row["time"])

            # --------------------
            # No trade open
            # --------------------

            if self.portfolio.open_trade is None:

                if signal == 1:

                    trade = Trade(
                        symbol="EURUSD",
                        direction="BUY",
                        entry_time=time,
                        entry_price=price,
                        stop_loss=price - row["ATR"] * 1.5,
                        take_profit=price + row["ATR"] * 3,
                        lot_size=0.10
                    )

                    self.portfolio.open_position(trade)

                elif signal == -1:

                    trade = Trade(
                        symbol="EURUSD",
                        direction="SELL",
                        entry_time=time,
                        entry_price=price,
                        stop_loss=price + row["ATR"] * 1.5,
                        take_profit=price - row["ATR"] * 3,
                        lot_size=0.10
                    )

                    self.portfolio.open_position(trade)

            # --------------------
            # Trade open
            # --------------------

            else:

                trade = self.portfolio.open_trade

                if trade.direction == "BUY":

                    if row["low"] <= trade.stop_loss:

                        self.portfolio.close_position(
                            trade.stop_loss,
                            time,
                            "Stop Loss"
                        )

                    elif row["high"] >= trade.take_profit:

                        self.portfolio.close_position(
                            trade.take_profit,
                            time,
                            "Take Profit"
                        )

                else:

                    if row["high"] >= trade.stop_loss:

                        self.portfolio.close_position(
                            trade.stop_loss,
                            time,
                            "Stop Loss"
                        )

                    elif row["low"] <= trade.take_profit:

                        self.portfolio.close_position(
                            trade.take_profit,
                            time,
                            "Take Profit"
                        )

            self.portfolio.update_equity()

        print("Backtest Complete!")
if __name__ == "__main__":

    engine = BacktestEngine(
        "data/historical/EURUSD_M15_Signals.csv"
    )

    engine.run()

    metrics = Metrics(engine.portfolio)

    metrics.report()