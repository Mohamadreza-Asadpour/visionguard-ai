
import json
from datetime import datetime, timezone
from pathlib import Path


class EventLogger:
    """Persist security events as JSON Lines."""

    def __init__(self, log_file="logs/events.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def log(self, event):
        """Add a timestamp and persist an event."""

        record = {
            **event,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        with self.log_file.open(
            "a",
            encoding="utf-8"
        ) as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

        return record
