import logging
import json
from datetime import datetime

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "time": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
        }
        # Добавляем поля из extra, если есть
        if hasattr(record, "job_id"):
            log_record["job_id"] = record.job_id
        if hasattr(record, "operation"):
            log_record["operation"] = record.operation
        if hasattr(record, "outcome"):
            log_record["outcome"] = record.outcome
        if hasattr(record, "error_code"):
            log_record["error_code"] = record.error_code
        if hasattr(record, "correlation_id"):
            log_record["correlation_id"] = record.correlation_id
        return json.dumps(log_record, ensure_ascii=False)

def setup_logging():
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root.addHandler(handler)