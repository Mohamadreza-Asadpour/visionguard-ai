
import cv2

from app.processing.video_stream import VideoStream
from app.detection.object_tracker import ObjectTracker


def main():
    stream = VideoStream(source=0)
    tracker = ObjectTracker(confidence=0.5)

    try:
        stream.start()

        print("VisionGuard Object Tracking Started")
        print("Tracker: ByteTrack")
        print("Press Q to exit")

        while True:
            frame = stream.read()

            if frame is None:
                break

            annotated_frame, tracks = tracker.track(frame)

            for item in tracks:
                print(
                    f"ID: {item['track_id']} | "
                    f"{item['label']} | "
                    f"Confidence: {item['confidence']:.2f}"
                )

            cv2.imshow(
                "VisionGuard - Object Tracking",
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
