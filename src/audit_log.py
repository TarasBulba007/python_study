from enum import Enum
from datetime import datetime

class AuditLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditLog:
    def __init__(self, file_path="audit.log"):
        self.file_path = file_path
        self._records = []

    def add(self, level, message, client_id=None, transaction_id=None):
        if not isinstance(level, AuditLevel):
            message = f"invalid audit level: {level}, {message}"
            level = AuditLevel.ERROR
        record = {
            "time": datetime.now().isoformat(timespec="seconds"),
            "level": level.value,
            "message": message,
            "client_id": client_id,
            "transaction_id": transaction_id,
        }
        self._records.append(record)
        with open(self.file_path, "a", encoding="utf-8") as file:
            file.write(
                f"{record['time']} | {record['level']} | {record['message']} | "
                f"{record['client_id']} | {record['transaction_id']}\n"
            )
        return record

    def filter(self, level=None, client_id=None, transaction_id=None):
        result = self._records
        if level is not None:
            result = [record for record in result if record["level"] == level.value]
        if client_id is not None:
            result = [record for record in result if record["client_id"] == client_id]
        if transaction_id is not None:
            result = [record for record in result if record["transaction_id"] == transaction_id]
        return result

    def all(self):
        return list(self._records)