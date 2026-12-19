from datetime import datetime

from exceptions import InvalidOperationError
from premium_account import PremiumAccount
from transaction import TransactionStatus, TransactionType


class TransactionProcessor:
    def __init__(self, bank, rates, external_commission=10, max_retries=3):
        self.bank = bank
        self.rates = rates
        self.external_commission = external_commission
        self.max_retries = max_retries
        self.errors = []

    def process_queue(self, queue):
        processed = []
        while True:
            transaction = queue.pop_ready()
            if transaction is None:
                break
            processed.append(self.process(transaction))
        return processed

    def process(self, transaction):
        last_error = None
        for _ in range(self.max_retries):
            try:
                self._execute(transaction)
                transaction.status = TransactionStatus.COMPLETED
                transaction.failure_reason = None
                transaction.updated_at = datetime.now()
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
        return transaction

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

