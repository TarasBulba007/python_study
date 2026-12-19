from core.exceptions import InvalidOperationError
from transactions.transaction import Transaction, TransactionStatus
from datetime import datetime

class TransactionQueue:
    def __init__(self):
        self._items = []

    def add(self, transaction, priority=0, execute_at=None):
        if not isinstance(transaction, Transaction):
            raise InvalidOperationError("queue accepts only transactions")
        if transaction.status != TransactionStatus.PENDING:
            raise InvalidOperationError("only pending transactions can be queued")
        if isinstance(priority, bool) or not isinstance(priority, int) or priority < 0:
            raise InvalidOperationError("priority should be a non-negative integer")
        if execute_at is not None and not isinstance(execute_at, datetime):
            raise InvalidOperationError("execute_at should be a datetime")
        self._items.append((priority, execute_at, transaction))
        self._items.sort(key= lambda item: item[0], reverse=True)

    def cancel(self, transaction_id):
        for index, (_, _, transaction) in enumerate(self._items):
            if transaction.transaction_id == transaction_id:
                if transaction.status != TransactionStatus.PENDING:
                    raise InvalidOperationError("only pending transactions can be cancelled")
                transaction.status = TransactionStatus.CANCELED
                transaction.updated_at = datetime.now()
                self._items.pop(index)
                return transaction
        raise InvalidOperationError("transaction not found in queue")

    def pop_ready(self):
        now = datetime.now()
        for index, (_, execute_at, transaction) in enumerate(self._items):
            if execute_at is None or execute_at <= now:
                self._items.pop(index)
                return transaction
        return None

    def __len__(self):
        return len(self._items)