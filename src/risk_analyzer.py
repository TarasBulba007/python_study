from datetime import datetime, timedelta
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class RiskAnalyzer:
    def __init__(self, large_amount = 100000, frequent_limit = 3, frequent_minutes = 10):
        self.large_amount = large_amount
        self.frequent_limit = frequent_limit
        self.frequent_minutes = frequent_minutes

    def analyze(self, transaction, known_account_ids, recent_transactions, now = None):
        now = now or datetime.now()
        reasons = []

        if transaction.amount >= self.large_amount:
            reasons.append("Large amount")

        window_start = now - timedelta(minutes=self.frequent_minutes)
        recent_count = 0
        for item in recent_transactions:
            if item.sender == transaction.sender and item.created_at >= window_start:
                recent_count += 1
        if recent_count >= self.frequent_limit:
            reasons.append("frequent operations")

        if transaction.receiver not in known_account_ids:
            reasons.append("transfer to new account")

        if 0 <= now.hour < 5:
            reasons.append("night operation")

        if len(reasons) >= 2:
            level = RiskLevel.HIGH
        elif len(reasons) == 1:
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW

        return {
            "level": level,
            "reasons": reasons,
        }