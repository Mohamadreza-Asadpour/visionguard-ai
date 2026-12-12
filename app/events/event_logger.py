
from datetime import datetime, timezone

from app.database.connection import SessionLocal
from app.database.models import SecurityEvent


class EventLogger:
    """Persist security events in the SQLite database."""

    def log(self, event):
        """Save a security event and return the stored record."""

        timestamp = datetime.now(timezone.utc)

        db = SessionLocal()

        try:
            record = SecurityEvent(
                event_type=event["event_type"],
                track_id=event["track_id"],
                label=event["label"],
                snapshot_path=event.get("snapshot_path"),
                timestamp=timestamp
            )

            db.add(record)
            db.commit()
            db.refresh(record)

            return {
                "id": record.id,
                "event_type": record.event_type,
                "track_id": record.track_id,
                "label": record.label,
                "snapshot_path": record.snapshot_path,
                "timestamp": record.timestamp.isoformat()
            }

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()
