class RiskManager:
    def __init__(self, balance, risk_percent=1.0):
        self.balance = balance
        self.risk_percent = risk_percent

    def risk_amount(self):
        """Amount of money to risk on one trade."""
        return self.balance * (self.risk_percent / 100)

    def position_size(self, stop_loss_pips, pip_value=10):
        """
        Calculate lot size.

        stop_loss_pips: stop loss distance in pips
        pip_value: value of one pip per standard lot
        """
        if stop_loss_pips <= 0:
            return 0

        risk = self.risk_amount()
        lots = risk / (stop_loss_pips * pip_value)
        return round(lots, 2)


if __name__ == "__main__":
    rm = RiskManager(balance=10000, risk_percent=1)

    print("Balance:", rm.balance)
    print("Risk per trade: $", rm.risk_amount())
    print("Lot size for 20 pip stop:", rm.position_size(20))