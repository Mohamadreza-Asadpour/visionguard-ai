
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import SecurityEvent
from app.events.event_reader import EventReader


@pytest.fixture
def test_db(monkeypatch):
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

    monkeypatch.setattr(
        "app.events.event_reader.SessionLocal",
        test_session
    )

    yield test_session

    engine.dispose()


def add_events(test_db, events):
    db = test_db()

    try:
        base_time = datetime(2026, 1, 1, tzinfo=timezone.utc)

        for index, event in enumerate(events):
            db.add(
                SecurityEvent(
                    event_type=event["event_type"],
                    track_id=event["track_id"],
                    label=event.get("label", "person"),
                    timestamp=base_time + timedelta(minutes=index)
                )
            )

        db.commit()
    finally:
        db.close()


def test_read_events(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 1},
    ])

    reader = EventReader()
    result = reader.get_events()

    assert len(result) == 2
    assert result[0]["event_type"] == "zone_exit"
    assert result[1]["event_type"] == "zone_entry"


def test_read_events_with_limit(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 1},
        {"event_type": "track_lost", "track_id": 2},
    ])

    reader = EventReader()
    result = reader.get_events(limit=2)

    assert len(result) == 2
    assert result[0]["event_type"] == "track_lost"
    assert result[1]["event_type"] == "zone_exit"


def test_empty_database_returns_empty_list(test_db):
    reader = EventReader()

    assert reader.get_events() == []


def test_filter_events_by_type(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 1},
        {"event_type": "zone_entry", "track_id": 2},
        {"event_type": "track_lost", "track_id": 3},
    ])

    reader = EventReader()
    result = reader.get_events(event_type="zone_entry")

    assert len(result) == 2
    assert all(
        event["event_type"] == "zone_entry"
        for event in result
    )
    assert result[0]["track_id"] == 2
    assert result[1]["track_id"] == 1


def test_filter_events_by_track_id(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 2},
        {"event_type": "zone_entry", "track_id": 12},
        {"event_type": "zone_exit", "track_id": 12},
    ])

    reader = EventReader()
    result = reader.get_events(track_id=12)

    assert len(result) == 2
    assert all(event["track_id"] == 12 for event in result)
    assert result[0]["event_type"] == "zone_exit"
    assert result[1]["event_type"] == "zone_entry"


def test_event_pagination(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 2},
        {"event_type": "zone_entry", "track_id": 3},
        {"event_type": "zone_exit", "track_id": 4},
        {"event_type": "zone_entry", "track_id": 5},
    ])

    reader = EventReader()

    page_one = reader.get_events(limit=2, skip=0)
    page_two = reader.get_events(limit=2, skip=2)
    page_three = reader.get_events(limit=2, skip=4)

    assert [event["track_id"] for event in page_one] == [5, 4]
    assert [event["track_id"] for event in page_two] == [3, 2]
    assert [event["track_id"] for event in page_three] == [1]


def test_event_pagination_with_filters(test_db):
    add_events(test_db, [
        {"event_type": "zone_entry", "track_id": 1},
        {"event_type": "zone_exit", "track_id": 12},
        {"event_type": "zone_entry", "track_id": 12},
        {"event_type": "zone_entry", "track_id": 12},
    ])

    reader = EventReader()

    result = reader.get_events(
        limit=1,
        skip=1,
        event_type="zone_entry",
        track_id=12
    )

    assert len(result) == 1
    assert result[0]["track_id"] == 12
    assert result[0]["event_type"] == "zone_entry"
