import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

from transactions.transaction import TransactionStatus


class ReportBuilder:
    def __init__(self, bank, processor, audit_report, output_dir="reports_out"):
        self.bank = bank
        self.processor = processor
        self.audit_report = audit_report
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def client_report(self, client_id):
        client = self.bank._find_client(client_id)
        accounts = []
        for account in self.bank.search_accounts(client_id):
            accounts.append({
                "account_id": account.account_id,
                "balance": account.get_balance(),
                "status": account.status,
            })
        history = []
        account_ids = {account["account_id"] for account in accounts}
        for transaction in self.processor.history:
            if transaction.sender in account_ids or transaction.receiver in account_ids:
                history.append({
                    "transaction_id": transaction.transaction_id,
                    "amount": transaction.amount,
                    "status": transaction.status,
                })
        return {
            "client_id": client_id,
            "name": f"{client.name} {client.last_name}",
            "accounts": accounts,
            "history": history,
            "risk": self.audit_report.client_risk_profile(client_id),
        }

    def bank_report(self):
        ranking = []
        for client, total in self.bank.get_clients_ranking():
            ranking.append({
                "client_id": client.id,
                "name": f"{client.name} {client.last_name}",
                "total": total,
            })
        completed = 0
        failed = 0
        for transaction in self.processor.history:
            if transaction.status == TransactionStatus.COMPLETED:
                completed += 1
            if transaction.status == TransactionStatus.FAILED:
                failed += 1
        return {
            "clients": len(self.bank.clients),
            "total_balance": self.bank.get_total_balance(),
            "completed": completed,
            "failed": failed,
            "ranking": ranking,
        }

    def risk_report(self):
        return {
            "suspicious": self.audit_report.suspicious_operations(),
            "errors": self.audit_report.error_statistics(),
        }

    def to_text(self, data):
        return json.dumps(data, ensure_ascii=False, indent=2, default=str)

    def export_to_json(self, data, filename):
        path = self.output_dir / filename
        path.write_text(self.to_text(data), encoding="utf-8")
        return path

    def export_to_csv(self, rows, filename):
        path = self.output_dir / filename
        if not rows:
            path.write_text("", encoding="utf-8")
            return path
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def save_charts(self, client_id):
        bank_data = self.bank_report()
        client_data = self.client_report(client_id)

        plt.figure()
        plt.pie(
            [bank_data["completed"], bank_data["failed"]],
            labels=["completed", "failed"],
        )
        pie_path = self.output_dir / "transaction_pie.png"
        plt.savefig(pie_path)
        plt.close()

        names = [item["name"] for item in bank_data["ranking"]]
        totals = [item["total"] for item in bank_data["ranking"]]
        plt.figure()
        plt.bar(names, totals)
        plt.xticks(rotation=30, ha="right")
        bar_path = self.output_dir / "balances_bar.png"
        plt.tight_layout()
        plt.savefig(bar_path)
        plt.close()

        movement = []
        balance = 0
        account_ids = {account.account_id for account in self.bank.search_accounts(client_id)}
        for transaction in self.processor.history:
            if transaction.status != TransactionStatus.COMPLETED:
                continue
            if transaction.sender in account_ids:
                balance -= transaction.amount
            elif transaction.receiver in account_ids:
                balance += transaction.amount
            else:
                continue
            movement.append(balance)
        plt.figure()
        plt.plot(range(1, len(movement) + 1), movement, marker="o")
        line_path = self.output_dir / "balances_movement.png"
        plt.savefig(line_path)
        plt.close()

        return [pie_path, bar_path, line_path]