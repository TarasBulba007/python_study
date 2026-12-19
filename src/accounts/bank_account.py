from accounts.abstract_account import AbstractAccount
from core.exceptions import AccountClosedError, InsufficientFundsError
from core.exceptions import AccountFrozenError
from core.status import Status
from core.currency import Currency
from core.exceptions import InvalidOperationError


def validate(self):
    if self.status == Status.HOLD:
        raise AccountFrozenError(
            f"account of client {self.client_id} is frozen"
        )
    if self.status == Status.CLOSED:
        raise AccountClosedError(
            f"account of client {self.client_id} is closed"
        )


class BankAccount(AbstractAccount):

    def __init__(self, account_id, client_id, balance, status, currency):
        super().__init__(account_id, client_id, balance, status)
        if not isinstance(currency, Currency):
            raise InvalidOperationError("currency must by RUB, USD, EUR, KZT or CNY")
        self.currency = currency

    def get_account_info(self):
        return (self.client_id, self._balance)


    def deposit(self, amount):
        validate(self)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError(
                f"insert amount should be a positive number"
            )
        self._balance += amount
        return self._balance


    def withdraw(self, amount):
        validate(self)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError(
                f"insert amount should be a positive number"
            )
        if self._balance < amount:
            raise InsufficientFundsError(
                f"not enough funds to withdraw {amount}"
            )
        self._balance -= amount
        return self._balance

    def __str__(self):
        tail = self.account_id[-4:]
        return (
            f"Bank account | {self.client_id} | ****{tail} | "
            f"{self.status.name} | {self._balance} {self.currency.value}"
        )
