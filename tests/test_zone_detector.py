
import pytest

from app.events.zone_detector import ZoneDetector


@pytest.fixture
def detector():
    polygon = [
        (10, 10),
        (100, 10),
        (100, 100),
        (10, 100)
    ]

    return ZoneDetector(
        polygon=polygon,
        entry_frames=3,
        exit_frames=10,
        max_missing_frames=15
    )


def make_track(track_id=1, class_id=0, inside=True):
    if inside:
        bbox = [20, 20, 40, 40]
    else:
        bbox = [120, 120, 150, 150]

    return {
        "track_id": track_id,
        "class_id": class_id,
        "bbox": bbox
    }


def test_person_entry_requires_three_frames(detector):
    track = make_track()

    assert detector.check([track]) == []
    assert detector.check([track]) == []

    events = detector.check([track])

    assert len(events) == 1
    assert events[0]["event_type"] == "zone_entry"
    assert events[0]["track_id"] == 1


def test_no_duplicate_entry_while_inside(detector):
    track = make_track()

    for _ in range(3):
        detector.check([track])

    events = []

    for _ in range(20):
        events.extend(detector.check([track]))

    assert events == []
    assert 1 in detector.active_ids


def test_exit_requires_ten_frames(detector):
    inside_track = make_track()
    outside_track = make_track(inside=False)

    for _ in range(3):
        detector.check([inside_track])

    for _ in range(9):
        events = detector.check([outside_track])
        assert events == []

    events = detector.check([outside_track])

    assert len(events) == 1
    assert events[0]["event_type"] == "zone_exit"
    assert events[0]["track_id"] == 1
    assert 1 not in detector.active_ids


def test_non_person_does_not_trigger_events(detector):
    car_track = make_track(class_id=2)

    for _ in range(10):
        events = detector.check([car_track])
        assert events == []

    assert detector.active_ids == set()


def test_temporary_tracking_loss_does_not_exit(detector):
    track = make_track()

    for _ in range(3):
        detector.check([track])

    assert 1 in detector.active_ids

    # Simulate temporary tracking loss.
    for _ in range(10):
        events = detector.check([])

        assert events == []
        assert 1 in detector.active_ids

    # The same ID returns inside the zone.
    events = detector.check([track])

    assert events == []
    assert 1 in detector.active_ids


def test_long_tracking_loss_generates_warning(detector):
    track = make_track()

    for _ in range(3):
        detector.check([track])

    events = []

    # Simulate more than 15 missing frames.
    for _ in range(16):
        events.extend(detector.check([]))

    assert len(events) == 1
    assert events[0]["event_type"] == "track_lost"
    assert events[0]["track_id"] == 1

    assert 1 not in detector.active_ids
