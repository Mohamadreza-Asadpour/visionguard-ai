
import argparse
import cv2

from app.processing.video_stream import VideoStream


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source",
        default="0",
        help="Video file path or camera index"
    )

    args = parser.parse_args()

    source = int(args.source) if args.source.isdigit() else args.source

    stream = VideoStream(source)

    try:
        stream.start()

        print("VisionGuard Video Processor Started")
        print(f"FPS: {stream.fps}")
        print(f"Resolution: {stream.resolution}")

        while True:
            frame = stream.read()

            if frame is None:
                break

            cv2.imshow("VisionGuard AI", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except RuntimeError as error:
        print(f"Error: {error}")

    finally:
        stream.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
