from accounts.bank_account import BankAccount, validate
from core.exceptions import InvalidOperationError, InsufficientFundsError


class InvestmentAccount(BankAccount):

    def __init__(self, account_id, client_id, balance, status, currency):
        super().__init__(account_id, client_id, balance, status, currency)
        self.portfolio = {"stocks": 0, "bonds": 0, "etf": 0}


    def invest(self, asset_type, amount):
        validate(self)
        if asset_type not in self.portfolio:
            raise InvalidOperationError("Invalid asset type")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError("Invalid amount")
        if amount > self._balance:
            raise InsufficientFundsError("insufficient funds")
        self._balance -= amount
        self.portfolio[asset_type] += amount

    def project_yearly_growth(self, growth_rates):
        growth = 0
        for asset, amount in self.portfolio.items():
            if asset not in growth_rates:
                raise InvalidOperationError("missing growth rate")
            rate = growth_rates[asset]
            growth += amount * (rate / 100)
        return growth

    def __str__(self):
        tail = self.account_id[-4:]
        return (
            f"Investment account: {self.client_id} | ****{tail} | "
            f"{self.status.name} | {self._balance} {self.currency.value} | "
            f"stocks: {self.portfolio['stocks']} | bonds: {self.portfolio['bonds']} | etf: {self.portfolio['etf']}"
        )

    def get_account_info(self):
        return super().get_account_info() + (self.portfolio,)

    def withdraw(self, amount):
        return super().withdraw(amount)
