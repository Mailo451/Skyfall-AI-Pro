from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Trade:
    symbol: str

    direction: str

    entry_time: datetime

    entry_price: float

    stop_loss: float

    take_profit: float

    lot_size: float

    exit_time: Optional[datetime] = None

    exit_price: Optional[float] = None

    profit: float = 0.0

    result: str = "OPEN"

    close_reason: str = ""

    def close(self, exit_price, exit_time, reason):

        self.exit_price = exit_price

        self.exit_time = exit_time

        self.close_reason = reason

        if self.direction == "BUY":
            self.profit = exit_price - self.entry_price
        else:
            self.profit = self.entry_price - exit_price

        self.result = "WIN" if self.profit > 0 else "LOSS"

    def is_open(self):

        return self.result == "OPEN"

    def __str__(self):

        return (
            f"{self.direction} | "
            f"Entry={self.entry_price:.5f} | "
            f"Exit={self.exit_price} | "
            f"Profit={self.profit:.5f} | "
            f"{self.result}"
        )
if __name__ == "__main__":

    trade = Trade(
        symbol="EURUSD",
        direction="BUY",
        entry_time=datetime.now(),
        entry_price=1.15000,
        stop_loss=1.14800,
        take_profit=1.15400,
        lot_size=0.50
    )

    print("Trade created:")
    print(trade)

    trade.close(
        exit_price=1.15300,
        exit_time=datetime.now(),
        reason="Take Profit"
    )

    print("\nAfter closing:")
    print(trade)