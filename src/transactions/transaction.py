from datetime import datetime
from enum import Enum
import uuid

from core.currency import Currency
from core.exceptions import InvalidOperationError



class TransactionType(Enum):
    TRANSFER = "transfer"
    EXTERNAL = "external"

class TransactionStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"

class Transaction:
    def __init__(self, transaction_id, transaction_type, amount, currency, commission, sender, receiver):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            raise InvalidOperationError("amount should be a positive number")
        if not isinstance(currency, Currency):
            raise InvalidOperationError("Invalid currency")
        if not isinstance(transaction_type, TransactionType):
            raise InvalidOperationError("Invalid transaction type")

        if transaction_id is None or str(transaction_id).strip() == "":
            self.transaction_id = uuid.uuid4().hex[:8]
        else:
            self.transaction_id = str(transaction_id).strip()

        self.transaction_type = transaction_type
        self.amount = amount
        self.currency = currency
        self.commission = commission
        self.sender = sender
        self.receiver = receiver
        self.status = TransactionStatus.PENDING
        self.failure_reason = None
        self.created_at = datetime.now()
        self.updated_at = self.created_at