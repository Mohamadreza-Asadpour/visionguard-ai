
import cv2
from datetime import datetime, timezone
from pathlib import Path


class SnapshotManager:
    """Save image evidence for confirmed security events."""

    def __init__(self, snapshot_dir="snapshots"):
        self.snapshot_dir = Path(snapshot_dir)
        self.snapshot_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def save(self, frame, event):
        """Save a snapshot for a confirmed zone-entry event."""

        if event.get("event_type") != "zone_entry":
            return None

        timestamp = datetime.now(timezone.utc)

        filename = (
            f"intrusion_{event['track_id']}_"
            f"{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        )

        snapshot_path = self.snapshot_dir / filename

        success = cv2.imwrite(
            str(snapshot_path),
            frame
        )

        if not success:
            raise OSError(
                f"Failed to save snapshot: {snapshot_path}"
            )

        return str(snapshot_path)
