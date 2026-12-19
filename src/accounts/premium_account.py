from accounts.bank_account import BankAccount, validate
from core.exceptions import InvalidOperationError


class PremiumAccount(BankAccount):

    def __init__(self, account_id, client_id, balance, status, currency, increased_limit, overdraft_limit, fixed_commission):
        super().__init__(account_id, client_id, balance, status, currency)
        if increased_limit < 0:
            raise InvalidOperationError("Increased limit cannot be negative")
        if overdraft_limit < 0:
            raise InvalidOperationError("Overdraft limit cannot be negative")
        if fixed_commission < 0:
            raise InvalidOperationError("Fixed commission cannot be negative")
        self.overdraft_limit = overdraft_limit
        self.fixed_commission = fixed_commission
        self.increased_limit = increased_limit


    def withdraw(self, amount):
        validate(self)
        if isinstance(amount, bool) or not isinstance(amount, (int,float)) or amount <= 0:
            raise InvalidOperationError("Amount cannot be negative")
        if amount > self.increased_limit:
            raise InvalidOperationError("Increased limit exceeded")
        total = amount + self.fixed_commission
        if total > self.overdraft_limit + self._balance:
            raise InvalidOperationError("Overdraft limit exceeded")
        self._balance -= total
        return self._balance

    def get_account_info(self):
        return super().get_account_info() + (self.overdraft_limit, self.fixed_commission, self.increased_limit)

    def __str__(self):
        tail = self.account_id[-4:]
        return (
            f"Premium Account | {self.client_id} | ****{tail} | "
            f"{self.status.name} | {self._balance} {self.currency.value} | "
            f"limit {self.increased_limit} | overdraft {self.overdraft_limit} | fee {self.fixed_commission}"
        )