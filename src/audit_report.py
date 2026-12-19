from risk_analyzer import RiskAnalyzer, RiskLevel


class AuditReport:
    def __init__(self, audit_log, processor):
        self.audit_log = audit_log
        self.processor = processor


    def suspicious_operations(self):
        return [
            record for record in self.audit_log.all()
            if record["level"] in ("warning", "critical")
        ]

    def client_risk_profile(self, client_id):
        records = self.audit_log.filter(client_id=client_id)
        blocked = [record for record in records if record["level"] == "critical"]
        suspicious = [record for record in records if record["level"] == "warning"]
        if blocked:
            level = RiskLevel.HIGH
        elif suspicious:
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW
        return {
            "client_id": client_id,
            "level": level,
            "suspicious_count": len(suspicious),
            "blocked_count": len(blocked),
        }

    def error_statistics(self):
        failed = [record for record in self.audit_log.all() if record["level"] == "error"]
        blocked = [record for record in self.audit_log.all() if record["level"] == "critical"]
        return {
            "failed_operations": len(failed),
            "blocked_operations": len(blocked),
            "processor_errors": len(self.processor.errors),
        }