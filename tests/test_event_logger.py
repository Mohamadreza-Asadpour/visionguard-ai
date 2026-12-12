

import json

from app.events.event_logger import EventLogger


def test_event_logger_creates_jsonl_file(tmp_path):
    log_file = tmp_path / "events.jsonl"

    logger = EventLogger(log_file)

    event = {
        "event_type": "zone_entry",
        "track_id": 1,
        "label": "person"
    }

    logger.log(event)

    assert log_file.exists()

    with log_file.open(encoding="utf-8") as file:
        record = json.loads(file.readline())

    assert record["event_type"] == "zone_entry"
    assert record["track_id"] == 1
    assert record["label"] == "person"
    assert "timestamp" in record


def test_event_logger_appends_multiple_events(tmp_path):
    log_file = tmp_path / "events.jsonl"

    logger = EventLogger(log_file)

    logger.log({
        "event_type": "zone_entry",
        "track_id": 1
    })

    logger.log({
        "event_type": "zone_exit",
        "track_id": 1
    })

    with log_file.open(encoding="utf-8") as file:
        records = [
            json.loads(line)
            for line in file
        ]

    assert len(records) == 2
    assert records[0]["event_type"] == "zone_entry"
    assert records[1]["event_type"] == "zone_exit"
