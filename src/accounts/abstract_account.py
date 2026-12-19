import uuid
from abc import ABC, abstractmethod

from core.exceptions import InvalidOperationError


class AbstractAccount(ABC):

    def __init__(self, account_id, client_id, balance, status):
        if account_id is None or str(account_id).strip() == "":
            self.account_id = uuid.uuid4().hex[:8]
        else:
            self.account_id = str(account_id).strip()
        if client_id is None or str(client_id).strip() == "":
            raise InvalidOperationError("client_id is required")
        self.client_id = str(client_id).strip()
        self._balance = balance
        self.status = status


    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    @abstractmethod
    def get_account_info(self):
        pass

    def get_balance(self):
        return self._balance

