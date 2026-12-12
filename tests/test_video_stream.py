
import pytest

from app.processing.video_stream import VideoStream


def test_stream_requires_start():
    stream = VideoStream()

    with pytest.raises(RuntimeError):
        stream.read()


def test_release_without_start():
    stream = VideoStream()

    stream.release()

    assert stream.capture is None
