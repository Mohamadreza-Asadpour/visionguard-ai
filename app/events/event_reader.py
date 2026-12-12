
from app.database.connection import SessionLocal
from app.database.models import SecurityEvent


class EventReader:
    """Read security events from the SQLite database."""

    def get_events(
        self,
        limit=100,
        skip=0,
        event_type=None,
        track_id=None
    ):
        """Return paginated events with optional filters."""

        db = SessionLocal()

        try:
            query = db.query(SecurityEvent)

            if event_type is not None:
                query = query.filter(
                    SecurityEvent.event_type == event_type
                )

            if track_id is not None:
                query = query.filter(
                    SecurityEvent.track_id == track_id
                )

            records = (
                query
                .order_by(SecurityEvent.timestamp.desc(),
                          SecurityEvent.id.desc())
                .offset(skip)
                .limit(limit)
                .all()
            )

            return [
                {
                    "id": record.id,
                    "event_type": record.event_type,
                    "track_id": record.track_id,
                    "label": record.label,
                    "snapshot_path": record.snapshot_path,
                    "timestamp": record.timestamp.isoformat()
                }
                for record in records
            ]

        finally:
            db.close()

    def get_events_page(
        self,
        limit=100,
        skip=0,
        event_type=None,
        track_id=None
    ):
        """Return a page of events and the total matching count."""

        db = SessionLocal()

        try:
            query = db.query(SecurityEvent)

            if event_type is not None:
                query = query.filter(
                    SecurityEvent.event_type == event_type
                )

            if track_id is not None:
                query = query.filter(
                    SecurityEvent.track_id == track_id
                )

            total = query.count()

            records = (
                query
                .order_by(SecurityEvent.timestamp.desc(),
                          SecurityEvent.id.desc())
                .offset(skip)
                .limit(limit)
                .all()
            )

            events = [
                {
                    "id": record.id,
                    "event_type": record.event_type,
                    "track_id": record.track_id,
                    "label": record.label,
                    "snapshot_path": record.snapshot_path,
                    "timestamp": record.timestamp.isoformat()
                }
                for record in records
            ]

            return {
                "total": total,
                "events": events
            }

        finally:
            db.close()
