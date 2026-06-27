from config.settings import RISK_PERCENT


class PositionSizer:
    """
    Calculates position size based on account balance
    and stop-loss distance.
    """

    def __init__(self, risk_percent=RISK_PERCENT):
        self.risk_percent = risk_percent

    def calculate(self, balance, stop_distance_pips, pip_value=10):
        """
        balance: Account balance
        stop_distance_pips: Stop-loss distance in pips
        pip_value: Value of one pip per standard lot
        """

        if stop_distance_pips <= 0:
            return 0.0

        risk_amount = balance * (self.risk_percent / 100)

        lot_size = risk_amount / (stop_distance_pips * pip_value)

        return round(max(lot_size, 0.01), 2)
if __name__ == "__main__":
    sizer = PositionSizer()

    lot = sizer.calculate(
        balance=10000,
        stop_distance_pips=25
    )

    print(f"Lot Size: {lot}")