import logging
import json
import sys


class StructuredJsonFormatter(logging.Formatter):
    def format(self, record):
        data = {
            "logger": record.name,
            "level": record.levelname,
            "message": record.getMessage(),
        }
        if record.exc_info:
            data["exc_info"] = self.formatException(record.exc_info)
        # include extra fields if present
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            data.update(record.extra)
        return json.dumps(data, default=str)


def configure_structured_logging():
    root = logging.getLogger()
    handler = logging.StreamHandler(stream=sys.stdout)
    formatter = StructuredJsonFormatter()
    handler.setFormatter(formatter)
    # Avoid duplicate handlers
    if not root.handlers:
        root.addHandler(handler)
    root.setLevel(logging.INFO)

