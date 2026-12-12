
import cv2


class VideoStream:
    """Read video frames from a file or camera."""

    def __init__(self, source=0):
        self.source = source
        self.capture = None

    def start(self):
        """Open the video source."""
        self.capture = cv2.VideoCapture(self.source)

        if not self.capture.isOpened():
            self.capture.release()
            self.capture = None
            raise RuntimeError(
                f"Unable to open video source: {self.source}"
            )

        return self

    def read(self):
        """Read the next video frame."""
        if self.capture is None:
            raise RuntimeError("Video stream is not started.")

        success, frame = self.capture.read()

        if not success:
            return None

        return frame

    @property
    def fps(self):
        if self.capture is None:
            return 0

        return self.capture.get(cv2.CAP_PROP_FPS)

    @property
    def resolution(self):
        if self.capture is None:
            return (0, 0)

        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

        return width, height

    def release(self):
        """Release video resources."""
        if self.capture is not None:
            self.capture.release()
            self.capture = None
