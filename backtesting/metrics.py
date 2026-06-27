from statistics import mean


class Metrics:
    def __init__(self, portfolio):
        self.portfolio = portfolio
        self.trades = portfolio.closed_trades

    @property
    def total_trades(self):
        return len(self.trades)

    @property
    def wins(self):
        return len([t for t in self.trades if t.profit > 0])

    @property
    def losses(self):
        return len([t for t in self.trades if t.profit <= 0])

    @property
    def win_rate(self):
        if self.total_trades == 0:
            return 0
        return self.wins / self.total_trades * 100

    @property
    def gross_profit(self):
        return sum(t.profit for t in self.trades if t.profit > 0)

    @property
    def gross_loss(self):
        return abs(sum(t.profit for t in self.trades if t.profit < 0))

    @property
    def profit_factor(self):
        if self.gross_loss == 0:
            return 0
        return self.gross_profit / self.gross_loss

    @property
    def average_win(self):
        wins = [t.profit for t in self.trades if t.profit > 0]
        return mean(wins) if wins else 0

    @property
    def average_loss(self):
        losses = [abs(t.profit) for t in self.trades if t.profit < 0]
        return mean(losses) if losses else 0

    def report(self):
        print("\n==============================")
        print("FOREX AI PERFORMANCE REPORT")
        print("==============================")
        print(f"Balance       : {self.portfolio.balance:.2f}")
        print(f"Trades        : {self.total_trades}")
        print(f"Wins          : {self.wins}")
        print(f"Losses        : {self.losses}")
        print(f"Win Rate      : {self.win_rate:.2f}%")
        print(f"Profit Factor : {self.profit_factor:.2f}")
        print(f"Average Win   : {self.average_win:.5f}")
        print(f"Average Loss  : {self.average_loss:.5f}")