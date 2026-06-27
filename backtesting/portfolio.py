from backtesting.trade import Trade


class Portfolio:

    def __init__(self, starting_balance=10000):

        self.starting_balance = starting_balance
        self.balance = starting_balance

        self.open_trade = None

        self.closed_trades = []

        self.equity_history = []

    def open_position(self, trade: Trade):

        if self.open_trade is None:

            self.open_trade = trade

            return True

        return False

    def close_position(self, exit_price, exit_time, reason):

        if self.open_trade is None:
            return

        self.open_trade.close(
            exit_price,
            exit_time,
            reason
        )

        self.balance += self.open_trade.profit

        self.closed_trades.append(self.open_trade)

        self.open_trade = None

    def update_equity(self):self.equity_history.append(self.balance)
    @property
    def total_trades(self):

        return len(self.closed_trades)

    @property
    def wins(self):

        return len(
            [t for t in self.closed_trades if t.profit > 0]
        )

    @property
    def losses(self):

        return len(
            [t for t in self.closed_trades if t.profit <= 0]
        )

    @property
    def win_rate(self):

        if self.total_trades == 0:
            return 0

        return self.wins / self.total_trades * 100
from datetime import datetime



if __name__ == "__main__":

    portfolio = Portfolio()

    trade = Trade(
        symbol="EURUSD",
        direction="BUY",
        entry_time=datetime.now(),
        entry_price=1.15000,
        stop_loss=1.14800,
        take_profit=1.15400,
        lot_size=0.50
    )

    portfolio.open_position(trade)

    portfolio.close_position(
        1.15300,
        datetime.now(),
        "Take Profit"
    )

    print("\nPortfolio Summary")
    print("------------------")
    print("Balance:", portfolio.balance)
    print("Trades:", portfolio.total_trades)
    print("Wins:", portfolio.wins)
    print("Losses:", portfolio.losses)
    print("Win Rate:", round(portfolio.win_rate, 2))