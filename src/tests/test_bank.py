import unittest

from core.bank import Bank
from accounts.bank_account import BankAccount
from core.client import Client
from core.currency import Currency
from core.exceptions import InvalidOperationError, AccountFrozenError
from core.status import Status


class BankTest(unittest.TestCase):

    def test_open_account(self):
        active = BankAccount(None, "ivan-id", 1000, Status.ACTIVE, Currency.RUB)
        frozen = BankAccount(None, "mary-id", 500, Status.HOLD, Currency.USD)

        print(active)
        print(frozen)

        try:
            frozen.withdraw(100)
        except AccountFrozenError as e:
            print(e)

        try:
            frozen.deposit(100)
        except AccountFrozenError as e:
            print(e)

        active.deposit(250)
        active.withdraw(100)
        print(active.get_account_info())
        print(active)

    def test_open_account_and_search(self):
        client = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        bank = Bank([])
        bank.add_client(client)

        account = BankAccount(None, client.id, 1000, Status.ACTIVE, Currency.RUB)
        bank.open_account(client.id, account)

        accounts = bank.search_accounts(client.id)
        self.assertEqual(1, len(accounts))
        self.assertEqual(accounts[0].account_id, account.account_id)

    def test_freeze_account(self):
        client = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        bank = Bank([])
        bank.add_client(client)

        account = BankAccount(None, client.id, 1000, Status.ACTIVE, Currency.RUB)
        bank.open_account(client.id, account)
        bank.freeze_account(client.id, account.account_id)

        self.assertEqual(account.status, Status.HOLD)

    def test_three_failed_logins_block_client(self):
        client = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        bank = Bank([])
        bank.add_client(client)
        for _ in range(3):
            with self.assertRaises(InvalidOperationError):
                bank.authenticate_client(client.id, "wrong")

        self.assertEqual(client.status, Status.HOLD)
        self.assertEqual(client.suspicious, True)

    def test_clients_ranking(self):
        rich = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        poor = Client(None, "Anna", "Shreder", Status.ACTIVE, [], "ivan@mail", 20, "secret")
        bank = Bank([])
        bank.add_client(rich)
        bank.add_client(poor)

        bank.open_account(rich.id, BankAccount(None, rich.id, 2000, Status.ACTIVE, Currency.RUB))
        bank.open_account(poor.id, BankAccount(None, poor.id, 500, Status.ACTIVE, Currency.RUB))

        ranking = bank.get_clients_ranking()

        self.assertEqual(ranking[0][0].id, rich.id)
        self.assertEqual(ranking[1][0].id, poor.id)

    def test_total_balance(self):
        first = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        second = Client(None, "Anna", "Shreder", Status.ACTIVE, [], "ivan@mail", 20, "secret")
        bank = Bank([])
        bank.add_client(first)
        bank.add_client(second)

        bank.open_account(first.id, BankAccount(None, first.id, 1000, Status.ACTIVE, Currency.RUB))
        bank.open_account(first.id, BankAccount(None, first.id, 700, Status.ACTIVE, Currency.RUB))
        bank.open_account(second.id, BankAccount(None, second.id, 500, Status.ACTIVE, Currency.RUB))

        self.assertEqual(bank.get_total_balance(), 2200)

if __name__ == '__main__':
    unittest.main()