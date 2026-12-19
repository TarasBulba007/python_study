from audit.audit_log import AuditLog
from audit.audit_report import AuditReport
from core.bank import Bank
from accounts.bank_account import BankAccount
from core.client import Client
from core.currency import Currency
from accounts.premium_account import PremiumAccount
from accounts.saving_account import SavingsAccount
from core.status import Status
from reports.report_builder import ReportBuilder
from transactions.transaction import Transaction, TransactionStatus, TransactionType
from transactions.transaction_processor import TransactionProcessor
from transactions.transaction_queue import TransactionQueue


def build_bank():
    clients = [
        Client(None, "Ivan", "Petrov", Status.ACTIVE, [], "ivan@mail", 25, "secret"),
        Client(None, "Anna", "Shreder", Status.ACTIVE, [], "anna@mail", 30, "secret"),
        Client(None, "Oleg", "Sidorov", Status.ACTIVE, [], "oleg@mail", 41, "secret"),
        Client(None, "Maria", "Kozlova", Status.ACTIVE, [], "maria@mail", 28, "secret"),
        Client(None, "Pavel", "Orlov", Status.ACTIVE, [], "pavel@mail", 35, "secret"),
    ]
    bank = Bank([])
    for client in clients:
        bank.add_client(client)

    accounts = [
        BankAccount(None, clients[0].id, 5000, Status.ACTIVE, Currency.RUB),
        SavingsAccount(None, clients[0].id, 3000, Status.ACTIVE, Currency.RUB, 200, 5),
        PremiumAccount(None, clients[1].id, 8000, Status.ACTIVE, Currency.RUB, 5000, 1000, 10),
        BankAccount(None, clients[1].id, 2500, Status.ACTIVE, Currency.RUB),
        BankAccount(None, clients[2].id, 4000, Status.ACTIVE, Currency.RUB),
        SavingsAccount(None, clients[2].id, 1500, Status.ACTIVE, Currency.RUB, 100, 3),
        BankAccount(None, clients[3].id, 6000, Status.ACTIVE, Currency.RUB),
        PremiumAccount(None, clients[3].id, 2000, Status.ACTIVE, Currency.RUB, 3000, 500, 15),
        BankAccount(None, clients[4].id, 3500, Status.ACTIVE, Currency.RUB),
        BankAccount(None, clients[4].id, 900, Status.HOLD, Currency.RUB),
    ]
    for account in accounts:
        bank.open_account(account.client_id, account)
    return bank, clients, accounts


def main():
    bank, clients, accounts = build_bank()
    audit_log = AuditLog("demo_audit.log")
    queue = TransactionQueue()
    processor = TransactionProcessor(
        bank,
        {"RUB": 1, "USD": 90, "EUR": 100},
        audit_log=audit_log,
    )
    report = AuditReport(audit_log, processor)

    transactions = []
    for index in range(24):
        sender = accounts[index % 9]
        receiver = accounts[(index + 1) % 9]
        transactions.append(Transaction(
            None, TransactionType.TRANSFER, 50, Currency.RUB, 0,
            sender.account_id, receiver.account_id,
        ))

    transactions.append(Transaction(
        None, TransactionType.TRANSFER, 100000, Currency.RUB, 0,
        accounts[0].account_id, accounts[2].account_id,
    ))
    transactions.append(Transaction(
        None, TransactionType.TRANSFER, 100000, Currency.RUB, 0,
        accounts[2].account_id, "missing-account",
    ))
    transactions.append(Transaction(
        None, TransactionType.TRANSFER, 100, Currency.RUB, 0,
        accounts[9].account_id, accounts[0].account_id,
    ))
    transactions.append(Transaction(
        None, TransactionType.EXTERNAL, 40, Currency.RUB, 0,
        accounts[4].account_id, accounts[6].account_id,
    ))
    transactions.append(Transaction(
        None, TransactionType.TRANSFER, 50000, Currency.RUB, 0,
        accounts[8].account_id, accounts[1].account_id,
    ))
    transactions.append(Transaction(
        None, TransactionType.TRANSFER, 20, Currency.RUB, 0,
        accounts[1].account_id, accounts[3].account_id,
    ))

    print("QUEUE")
    for index, transaction in enumerate(transactions):
        queue.add(transaction, priority=index % 3)
        print(f"queued {transaction.transaction_id} amount={transaction.amount}")

    print("PROCESS")
    processed = processor.process_queue(queue)
    for transaction in processed:
        print(
            f"{transaction.transaction_id} | {transaction.status.value} | "
            f"{transaction.failure_reason}"
        )

    client = clients[0]
    print("CLIENT ACCOUNTS")
    for account in bank.search_accounts(client.id):
        print(account)

    print("HISTORY")
    for transaction in processor.history:
        if transaction.sender in {account.account_id for account in client.accounts}:
            print(transaction.transaction_id, transaction.status.value, transaction.amount)

    print("SUSPICIOUS")
    for record in report.suspicious_operations():
        print(record)

    print("TOP-3")
    for client, total in bank.get_clients_ranking()[:3]:
        print(client.name, client.last_name, total)

    completed = [item for item in processed if item.status == TransactionStatus.COMPLETED]
    failed = [item for item in processed if item.status == TransactionStatus.FAILED]
    print("STATS", {"completed": len(completed), "failed": len(failed)})
    print("TOTAL", bank.get_total_balance())

    builder = ReportBuilder(bank, processor, report)
    print(builder.to_text(builder.bank_report()))
    builder.export_to_json(builder.client_report(clients[0].id), "client.json")
    builder.export_to_json(builder.risk_report(), "risk.json")
    builder.export_to_csv(builder.bank_report()["ranking"], "ranking.csv")
    print(builder.save_charts(clients[0].id))

if __name__ == "__main__":
    main()