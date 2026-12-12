
from ultralytics import YOLO
from pathlib import Path


class ObjectTracker:
    """Track objects in video frames using YOLO and ByteTrack."""

    def __init__(
        self,
        model_name=None,
        confidence=0.5,
        tracker="bytetrack.yaml"
    ):
        if model_name is None:
            model_name = (
                Path(__file__).resolve().parents[2] / "yolov8n.pt"
            )

        self.model = YOLO(str(model_name))
        self.confidence = confidence
        self.tracker = tracker

    def track(self, frame):
        """Track objects and return annotated frame and tracking data."""

        results = self.model.track(
            source=frame,
            conf=self.confidence,
            persist=True,
            tracker=self.tracker,
            verbose=False
        )

        if not results:
            return frame, []

        result = results[0]
        annotated_frame = result.plot()

        tracks = []

        if result.boxes is None or result.boxes.id is None:
            return annotated_frame, tracks

        boxes = result.boxes

        for box, track_id in zip(
            boxes,
            boxes.id.int().cpu().tolist()
        ):
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())

            coordinates = [
                int(value)
                for value in box.xyxy[0].tolist()
            ]

            tracks.append({
                "track_id": track_id,
                "class_id": class_id,
                "label": result.names[class_id],
                "confidence": confidence,
                "bbox": coordinates
            })

        return annotated_frame, tracks
