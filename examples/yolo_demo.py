
import cv2

from app.processing.video_stream import VideoStream
from app.detection.object_detector import ObjectDetector


def main():
    stream = VideoStream(source=0)
    detector = ObjectDetector(confidence=0.5)

    try:
        stream.start()

        print("VisionGuard YOLO Detection Started")
        print("Press Q to exit")

        while True:
            frame = stream.read()

            if frame is None:
                break

            annotated_frame, detections = detector.detect(frame)

            for detection in detections:
                print(
                    f"{detection['label']} "
                    f"- Confidence: {detection['confidence']:.2f}"
                )

            cv2.imshow("VisionGuard - YOLOv8 Detection", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except RuntimeError as error:
        print(f"Error: {error}")

    finally:
        stream.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
