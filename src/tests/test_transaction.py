import unittest

from core.bank import Bank
from accounts.bank_account import BankAccount
from core.client import Client
from core.currency import Currency
from core.status import Status
from transactions.transaction import Transaction, TransactionType, TransactionStatus
from transactions.transaction_processor import TransactionProcessor
from transactions.transaction_queue import TransactionQueue


class TestTransaction(unittest.TestCase):
    def setUp(self):
        self.sender = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        self.receiver = Client(None, "Anna", "Shreder", Status.ACTIVE, [], "anna@mail", 30, "secret")
        self.bank = Bank([])
        self.bank.add_client(self.sender)
        self.bank.add_client(self.receiver)
        self.sender_account = BankAccount(None, self.sender.id, 5000, Status.ACTIVE, Currency.RUB)
        self.receiver_account = BankAccount(None, self.receiver.id, 1000, Status.ACTIVE, Currency.RUB)
        self.frozen_account = BankAccount(None, self.sender.id, 1000, Status.HOLD, Currency.RUB)
        self.bank.open_account(self.sender.id, self.sender_account)
        self.bank.open_account(self.receiver.id, self.receiver_account)
        self.bank.open_account(self.sender.id, self.frozen_account)
        self.queue = TransactionQueue()
        self.processor = TransactionProcessor(
            self.bank,
            {"RUB": 1, "USD": 90, "EUR": 100},
        )

    def test_ten_transactions_are_queued_and_processed(self):
        transactions = []
        for _ in range(6):
            transactions.append(Transaction(
                None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
                self.sender_account.account_id, self.receiver_account.account_id,
            ))
        transactions.append(Transaction(
            None, TransactionType.EXTERNAL, 50, Currency.RUB, 0,
            self.sender_account.account_id, self.receiver_account.account_id,
        ))
        transactions.append(Transaction(
            None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
            self.frozen_account.account_id, self.receiver_account.account_id,
        ))
        transactions.append(Transaction(
            None, TransactionType.TRANSFER, 100000, Currency.RUB, 0,
            self.sender_account.account_id, self.receiver_account.account_id,
        ))
        canceled = Transaction(
            None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
            self.sender_account.account_id, self.receiver_account.account_id,
        )
        transactions.append(canceled)
        for index, transaction in enumerate(transactions):
            self.queue.add(transaction, priority=index)

        self.queue.cancel(canceled.transaction_id)
        processed = self.processor.process_queue(self.queue)

        self.assertEqual(len(transactions), 10)
        self.assertEqual(canceled.status, TransactionStatus.CANCELED)
        self.assertEqual(len(processed), 9)

        completed = [item for item in processed if item.status == TransactionStatus.COMPLETED]
        failed = [item for item in processed if item.status == TransactionStatus.FAILED]

        self.assertEqual(len(completed), 7)
        self.assertEqual(len(failed), 2)
        self.assertEqual(self.sender_account.get_balance(), 5000 - 600 - 50 - 10)
        self.assertEqual(self.receiver_account.get_balance(), 1000 + 600 + 50)


if __name__ == "__main__":
    unittest.main()
