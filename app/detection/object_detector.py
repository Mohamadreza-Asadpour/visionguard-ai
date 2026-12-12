
from pathlib import Path

from ultralytics import YOLO


class ObjectDetector:
    """Detect objects in video frames using YOLOv8."""

    def __init__(self, model_name=None, confidence=0.5):
        if model_name is None:
            model_name = (
                Path(__file__).resolve().parents[2] / "yolov8n.pt"
            )

        self.model = YOLO(str(model_name))
        self.confidence = confidence

    def detect(self, frame):
        """Detect objects and return an annotated frame and detections."""

        results = self.model.predict(
            source=frame,
            conf=self.confidence,
            verbose=False
        )

        if not results:
            return frame, []

        result = results[0]
        annotated_frame = result.plot()

        detections = []

        for box in result.boxes:
            class_id = int(box.cls[0].item())
            confidence = float(box.conf[0].item())

            coordinates = [
                int(value)
                for value in box.xyxy[0].tolist()
            ]

            detections.append({
                "class_id": class_id,
                "label": result.names[class_id],
                "confidence": confidence,
                "bbox": coordinates
            })

        return annotated_frame, detections
