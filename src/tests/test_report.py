import tempfile
import unittest
from pathlib import Path

from accounts.bank_account import BankAccount
from audit.audit_log import AuditLog
from audit.audit_report import AuditReport
from core.bank import Bank
from core.client import Client
from core.currency import Currency
from core.status import Status
from reports.report_builder import ReportBuilder
from transactions.transaction import Transaction, TransactionType
from transactions.transaction_processor import TransactionProcessor
from transactions.transaction_queue import TransactionQueue


class ReportTest(unittest.TestCase):

    def test_reports_and_charts_are_saved(self):
        sender = Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret")
        receiver = Client(None, "Anna", "Shreder", Status.ACTIVE, [], "anna@mail", 30, "secret")
        bank = Bank([])
        bank.add_client(sender)
        bank.add_client(receiver)

        sender_account = BankAccount(None, sender.id, 1000, Status.ACTIVE, Currency.RUB)
        receiver_account = BankAccount(None, receiver.id, 500, Status.ACTIVE, Currency.RUB)
        bank.open_account(sender.id, sender_account)
        bank.open_account(receiver.id, receiver_account)

        with tempfile.TemporaryDirectory() as tmp:
            audit_log = AuditLog(str(Path(tmp) / "audit.log"))
            queue = TransactionQueue()
            processor = TransactionProcessor(
                bank,
                {"RUB": 1, "USD": 90, "EUR": 100},
                audit_log=audit_log,
            )
            queue.add(Transaction(
                None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
                sender_account.account_id, receiver_account.account_id,
            ))
            processor.process_queue(queue)

            builder = ReportBuilder(
                bank, processor, AuditReport(audit_log, processor), output_dir=tmp
            )
            json_path = builder.export_to_json(builder.client_report(sender.id), "client.json")
            csv_path = builder.export_to_csv(builder.bank_report()["ranking"], "ranking.csv")
            chart_paths = builder.save_charts(sender.id)

            self.assertTrue(json_path.exists())
            self.assertGreater(json_path.stat().st_size, 0)
            self.assertTrue(csv_path.exists())
            self.assertGreater(csv_path.stat().st_size, 0)
            self.assertEqual(len(chart_paths), 3)
            for chart_path in chart_paths:
                self.assertTrue(chart_path.exists())
                self.assertGreater(chart_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()