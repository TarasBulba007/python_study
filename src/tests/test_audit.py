import unittest

from audit.audit_log import AuditLog
from audit.audit_report import AuditReport
from core.bank import Bank
from accounts.bank_account import BankAccount
from core.client import Client
from core.currency import Currency
from audit.risk_analyzer import RiskLevel
from core.status import Status
from transactions.transaction import Transaction, TransactionType, TransactionStatus
from transactions.transaction_processor import TransactionProcessor


class AuditTest(unittest.TestCase):

    def setUp(self):
        self.sender = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        self.receiver = Client(None, "Anna", "Shreder", Status.ACTIVE, [], "anna@mail", 30, "secret")
        self.bank = Bank([])
        self.bank.add_client(self.sender)
        self.bank.add_client(self.receiver)
        self.sender_account = BankAccount(None, self.sender.id, 200000, Status.ACTIVE, Currency.RUB)
        self.receiver_account = BankAccount(None, self.receiver.id, 1000, Status.ACTIVE, Currency.RUB)
        self.bank.open_account(self.sender.id, self.sender_account)
        self.bank.open_account(self.receiver.id, self.receiver_account)
        self.audit_log = AuditLog("../audit_test.log")
        self.processor = TransactionProcessor(
            self.bank,
            {"RUB": 1, "USD": 90, "EUR": 100},
            audit_log=self.audit_log,
        )
        self.report = AuditReport(self.audit_log, self.processor)

    def test_normal_and_suspicious_transactions(self):
        normal = Transaction(
            None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
            self.sender_account.account_id, self.receiver_account.account_id,
        )
        suspicious = Transaction(
            None, TransactionType.TRANSFER, 100000, Currency.RUB, 0,
            self.sender_account.account_id, "missing-account",
        )

        self.processor.process(normal)
        self.processor.process(suspicious)
        self.assertEqual(normal.status, TransactionStatus.COMPLETED)
        self.assertEqual(suspicious.status, TransactionStatus.FAILED)
        self.assertEqual(suspicious.failure_reason, "blocked by risk analyzer")
        self.assertTrue(self.sender.suspicious)
        self.assertGreaterEqual(len(self.report.suspicious_operations()), 1)

        profile = self.report.client_risk_profile(self.sender.id)

        self.assertEqual(profile["level"], RiskLevel.HIGH)
        self.assertGreaterEqual(profile["blocked_count"], 1)
        stats = self.report.error_statistics()
        self.assertGreaterEqual(stats["blocked_operations"], 1)
        self.assertGreaterEqual(stats["processor_errors"], 1)


if __name__ == "__main__":
    unittest.main()
