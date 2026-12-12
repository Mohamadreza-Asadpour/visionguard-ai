

import cv2
from pathlib import Path
import numpy as np

from app.events.snapshot_manager import SnapshotManager


def test_snapshot_is_saved_for_zone_entry(tmp_path):
    manager = SnapshotManager(tmp_path)

    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    event = {
        "event_type": "zone_entry",
        "track_id": 1,
        "label": "person"
    }

    snapshot_path = manager.save(frame, event)

    assert snapshot_path is not None

    image_path = tmp_path / snapshot_path.split("\\")[-1]

    assert image_path.exists()

    saved_image = cv2.imread(str(image_path))

    assert saved_image is not None
    assert saved_image.shape == frame.shape


def test_snapshot_is_not_saved_for_zone_exit(tmp_path):
    manager = SnapshotManager(tmp_path)

    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    event = {
        "event_type": "zone_exit",
        "track_id": 1,
        "label": "person"
    }

    result = manager.save(frame, event)

    assert result is None
    assert list(tmp_path.iterdir()) == []
