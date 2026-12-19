from accounts.bank_account import BankAccount, validate
from core.exceptions import InvalidOperationError, InsufficientFundsError


class SavingsAccount(BankAccount):

    def __init__(self, account_id, client_id, balance, status, currency, min_balance, month_rate):
        super().__init__(account_id, client_id, balance, status, currency)
        if min_balance < 0:
            raise InvalidOperationError("min_balance cannot be negative")
        if month_rate < 0:
            raise InvalidOperationError("month_rate cannot be negative")
        self.min_balance = min_balance
        self.month_rate = month_rate

    def apply_monthly_interest(self):
        validate(self)
        self._balance += self._balance * (self.month_rate / 100)

    def withdraw(self, amount):
        validate(self)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError(
                f"insert amount should be a positive number"
            )
        if self._balance - amount < self.min_balance or amount > self._balance:
            raise InsufficientFundsError(
                f"not enough funds to withdraw {amount}"
            )
        self._balance -= amount
        return self._balance

    def get_account_info(self):
        return super().get_account_info() + (self.min_balance, self.month_rate)

    def __str__(self):
        tail = self.account_id[-4:]
        return (
            f"SavingsAccount | {self.client_id} | ****{tail} | "
            f"{self.status.name} | {self._balance} {self.currency.value} | "
            f" min {self.min_balance} | rate {self.month_rate}"
        )