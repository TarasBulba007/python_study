from datetime import datetime

from audit.audit_log import AuditLevel
from core.exceptions import InvalidOperationError
from accounts.premium_account import PremiumAccount
from audit.risk_analyzer import RiskLevel, RiskAnalyzer
from transactions.transaction import TransactionStatus, TransactionType


class TransactionProcessor:
    def __init__(self, bank, rates, external_commission=10, max_retries=3,
                 audit_log=None, risk_analyzer=None):
        self.bank = bank
        self.rates = rates
        self.external_commission = external_commission
        self.max_retries = max_retries
        self.errors = []
        self.audit_log = audit_log
        self.risk_analyzer = risk_analyzer or RiskAnalyzer()
        self.history = []

    def process(self, transaction):
        risk = self.risk_analyzer.analyze(
            transaction,
            self._known_account_ids(),
            self.history,
        )
        if risk["level"] != RiskLevel.LOW:
            client = self._find_client_by_account(transaction.sender)
            if client is not None:
                client.suspicious = True
            self._audit(
                AuditLevel.WARNING,
                f"suspicious operation: {', '.join(risk['reasons'])}",
                transaction,
            )
        if risk["level"] == RiskLevel.HIGH:
            transaction.status = TransactionStatus.FAILED
            transaction.failure_reason = "blocked by risk analyzer"
            transaction.updated_at = datetime.now()
            self.errors.append({
                "transaction_id": transaction.transaction_id,
                "reason": transaction.failure_reason,
            })
            self._audit(AuditLevel.CRITICAL, "operation blocked", transaction)
            self.history.append(transaction)
            return transaction

        last_error = None
        for _ in range(self.max_retries):
            try:
                self._execute(transaction)
                transaction.status = TransactionStatus.COMPLETED
                transaction.failure_reason = None
                transaction.updated_at = datetime.now()
                self.history.append(transaction)
                self._audit(AuditLevel.INFO, "operation completed", transaction)
                return transaction
            except Exception as e:
                last_error = e
                transaction.failure_reason = str(e)
                transaction.updated_at = datetime.now()
        transaction.status = TransactionStatus.FAILED
        self.errors.append({
            "transaction_id": transaction.transaction_id,
            "reason": transaction.failure_reason,
        })
        self.history.append(transaction)
        self._audit(AuditLevel.ERROR, transaction.failure_reason, transaction)
        return transaction

    def process_queue(self, queue):
        processed = []
        while True:
            transaction = queue.pop_ready()
            if transaction is None:
                break
            processed.append(self.process(transaction))
        return processed

    def _execute(self, transaction):
        sender = self._find_account(transaction.sender)
        receiver = self._find_account(transaction.receiver)
        commission = self._commission_for(transaction)
        credit_amount = self._convert(
            transaction.amount, sender.currency, receiver.currency
        )
        debit_amount = transaction.amount + commission
        if not isinstance(sender, PremiumAccount) and sender.get_balance() < debit_amount:
            raise InvalidOperationError("insufficient funds")
        sender.withdraw(debit_amount)
        try:
            receiver.deposit(credit_amount)
        except Exception:
            sender.deposit(debit_amount)
            raise
        transaction.commission = commission

    def _commission_for(self, transaction):
        if transaction.transaction_type == TransactionType.EXTERNAL:
            if transaction.commission and transaction.commission > 0:
                return transaction.commission
            return self.external_commission
        return transaction.commission or 0

    def _convert(self, amount, from_currency, to_currency):
        if from_currency == to_currency:
            return amount
        if from_currency.value not in self.rates or to_currency.value not in self.rates:
            raise InvalidOperationError("missing exchange rate")
        return amount * self.rates[from_currency.value] / self.rates[to_currency.value]

    def _find_account(self, account_id):
        for client in self.bank.clients.values():
            for account in client.accounts:
                if account.account_id == account_id:
                    return account
        raise InvalidOperationError("account not found")



    def _known_account_ids(self):
        account_ids = set()
        for client in self.bank.clients.values():
            for account in client.accounts:
                account_ids.add(account.account_id)
        return account_ids

    def _find_client_by_account(self, account_id):
        for client in self.bank.clients.values():
            for account in client.accounts:
                if account.account_id == account_id:
                    return client
        return None

    def _audit(self, level, message, transaction):
        if self.audit_log is None:
            return
        client = self._find_client_by_account(transaction.sender)
        client_id = None if client is None else client.id
        self.audit_log.add(level, message, client_id, transaction.transaction_id)
