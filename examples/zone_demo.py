
import cv2

from app.processing.video_stream import VideoStream
from app.detection.object_tracker import ObjectTracker
from app.events.zone_detector import ZoneDetector
from app.events.event_logger import EventLogger
from app.events.snapshot_manager import SnapshotManager


def main():
    stream = VideoStream(source=0)
    tracker = ObjectTracker(confidence=0.5)

    event_logger = EventLogger()
    snapshot_manager = SnapshotManager()

    restricted_polygon = [
        (150, 100),
        (500, 100),
        (550, 400),
        (100, 400)
    ]

    zone_detector = ZoneDetector(
        polygon=restricted_polygon,
        entry_frames=3,
        exit_frames=10,
        max_missing_frames=15
    )

    try:
        stream.start()

        print("VisionGuard Smart Intrusion Detection Started")
        print("Press Q to exit")

        while True:
            frame = stream.read()

            if frame is None:
                break

            # Object tracking
            annotated_frame, tracks = tracker.track(frame)

            # Intrusion detection
            events = zone_detector.check(tracks)

            # Draw restricted zone
            annotated_frame = zone_detector.draw(
                annotated_frame
            )

            # Process security events
            for event in events:
                track_id = event["track_id"]
                event_type = event["event_type"]

                # Save snapshot for confirmed entry
                snapshot_path = snapshot_manager.save(
                    annotated_frame,
                    event
                )

                if snapshot_path is not None:
                    event["snapshot_path"] = snapshot_path

                    print(
                        f"Snapshot saved: {snapshot_path}"
                    )

                # Save event to JSONL
                logged_event = event_logger.log(event)

                if event_type == "zone_entry":
                    print(
                        f"ALERT: Person ID {track_id} "
                        "entered restricted zone!"
                    )

                elif event_type == "zone_exit":
                    print(
                        f"INFO: Person ID {track_id} "
                        "exited restricted zone."
                    )

                elif event_type == "track_lost":
                    print(
                        f"WARNING: Tracking lost for "
                        f"Person ID {track_id}."
                    )

                print(
                    f"Event saved: {logged_event['timestamp']}"
                )

            # Display webcam continuously
            cv2.imshow(
                "VisionGuard - Smart Intrusion Detection",
                annotated_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except RuntimeError as error:
        print(f"Error: {error}")

    finally:
        stream.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
