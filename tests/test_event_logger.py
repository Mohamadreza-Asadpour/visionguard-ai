
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import SecurityEvent
from app.events.event_logger import EventLogger


def create_test_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    test_session = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    return engine, test_session


def test_event_logger_saves_event(monkeypatch):
    engine, test_session = create_test_database()

    monkeypatch.setattr(
        "app.events.event_logger.SessionLocal",
        test_session
    )

    logger = EventLogger()

    result = logger.log({
        "event_type": "zone_entry",
        "track_id": 1,
        "label": "person"
    })

    assert result["id"] == 1
    assert result["event_type"] == "zone_entry"
    assert result["track_id"] == 1
    assert result["label"] == "person"
    assert result["timestamp"] is not None

    db = test_session()
    try:
        record = db.query(SecurityEvent).first()

        assert record is not None
        assert record.event_type == "zone_entry"
        assert record.track_id == 1
    finally:
        db.close()
        engine.dispose()


def test_event_logger_saves_multiple_events(monkeypatch):
    engine, test_session = create_test_database()

    monkeypatch.setattr(
        "app.events.event_logger.SessionLocal",
        test_session
    )

    logger = EventLogger()

    logger.log({
        "event_type": "zone_entry",
        "track_id": 1,
        "label": "person"
    })

    logger.log({
        "event_type": "zone_exit",
        "track_id": 1,
        "label": "person"
    })

    db = test_session()
    try:
        records = (
            db.query(SecurityEvent)
            .order_by(SecurityEvent.id)
            .all()
        )

        assert len(records) == 2
        assert records[0].event_type == "zone_entry"
        assert records[1].event_type == "zone_exit"
    finally:
        db.close()
        engine.dispose()
