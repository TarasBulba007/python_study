import uuid
from abc import ABC, abstractmethod

class AbstractAccount(ABC):

    def __init__(self, account_id, user, balance, status):
        if account_id is None or str(account_id).strip() == "":
            self.account_id = uuid.uuid4().hex[:8]
        else:
            self.account_id = str(account_id).strip()
        self.user = user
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


