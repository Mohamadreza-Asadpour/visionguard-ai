
import cv2
import numpy as np


class ZoneDetector:
    """Manage person intrusion detection and tracking states."""

    PERSON_CLASS_ID = 0

    def __init__(
        self,
        polygon,
        entry_frames=3,
        exit_frames=10,
        max_missing_frames=15
    ):
        if len(polygon) < 3:
            raise ValueError("A polygon requires at least 3 points.")

        if min(entry_frames, exit_frames, max_missing_frames) < 1:
            raise ValueError("Frame thresholds must be positive.")

        self.polygon = np.asarray(
            polygon,
            dtype=np.int32
        ).reshape((-1, 1, 2))

        self.entry_frames = entry_frames
        self.exit_frames = exit_frames
        self.max_missing_frames = max_missing_frames

        self.states = {}

    @property
    def active_ids(self):
        """Return IDs with confirmed active intrusions."""
        return {
            track_id
            for track_id, state in self.states.items()
            if state["active"]
        }

    def check(self, tracks):
        """Process tracks and generate intrusion lifecycle events."""

        current_tracks = {}

        for track in tracks:
            if track["class_id"] != self.PERSON_CLASS_ID:
                continue

            track_id = track["track_id"]
            x1, y1, x2, y2 = track["bbox"]

            foot_point = (
                int((x1 + x2) / 2),
                int(y2)
            )

            is_inside = cv2.pointPolygonTest(
                self.polygon,
                foot_point,
                False
            ) >= 0

            current_tracks[track_id] = is_inside

            if track_id not in self.states:
                self.states[track_id] = {
                    "active": False,
                    "inside_frames": 0,
                    "outside_frames": 0,
                    "missing_frames": 0,
                    "status": "OUTSIDE"
                }

        events = []

        # Process detected people.
        for track_id, is_inside in current_tracks.items():
            state = self.states[track_id]
            state["missing_frames"] = 0

            if is_inside:
                state["inside_frames"] += 1
                state["outside_frames"] = 0

                if not state["active"]:
                    state["status"] = "ENTERING"

                    if state["inside_frames"] >= self.entry_frames:
                        state["active"] = True
                        state["status"] = "INTRUSION"

                        events.append({
                            "event_type": "zone_entry",
                            "track_id": track_id,
                            "label": "person"
                        })
                else:
                    state["status"] = "INTRUSION"

            else:
                state["inside_frames"] = 0

                if state["active"]:
                    state["outside_frames"] += 1
                    state["status"] = "EXITING"

                    if state["outside_frames"] >= self.exit_frames:
                        state["active"] = False
                        state["status"] = "OUTSIDE"

                        events.append({
                            "event_type": "zone_exit",
                            "track_id": track_id,
                            "label": "person"
                        })
                else:
                    state["outside_frames"] = 0
                    state["status"] = "OUTSIDE"

        # Handle temporarily missing tracks.
        for track_id in list(self.states):
            if track_id in current_tracks:
                continue

            state = self.states[track_id]
            state["missing_frames"] += 1

            if state["missing_frames"] <= self.max_missing_frames:
                state["status"] = "TRACK_LOST"
                continue

            if state["active"]:
                events.append({
                    "event_type": "track_lost",
                    "track_id": track_id,
                    "label": "person"
                })

            del self.states[track_id]

        return events

    def draw(self, frame):
        """Draw the zone and live intrusion status panel."""

        overlay = frame.copy()

        cv2.fillPoly(
            overlay,
            [self.polygon],
            color=(0, 0, 255)
        )

        cv2.addWeighted(
            overlay,
            0.15,
            frame,
            0.85,
            0,
            frame
        )

        cv2.polylines(
            frame,
            [self.polygon],
            isClosed=True,
            color=(0, 0, 255),
            thickness=2
        )

        cv2.putText(
            frame,
            "RESTRICTED ZONE",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

        active = [
            (track_id, state)
            for track_id, state in self.states.items()
            if state["active"] or state["status"] == "TRACK_LOST"
        ]

        cv2.rectangle(
            frame,
            (10, 45),
            (300, 65 + max(len(active), 1) * 30),
            (25, 25, 25),
            -1
        )

        cv2.putText(
            frame,
            f"ACTIVE INTRUSIONS: {len(self.active_ids)}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )

        for index, (track_id, state) in enumerate(active):
            status = state["status"]

            cv2.putText(
                frame,
                f"ID {track_id}: {status}",
                (20, 100 + index * 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 165, 255),
                2
            )

        return frame
