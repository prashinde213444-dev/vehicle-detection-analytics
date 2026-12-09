import logging
import os
import queue
import signal
import threading
import time

import cv2
import requests

from app.crossing import LineCrossingCounter
from app.models import ColorClassifier, VehicleDetector
from app.settings import Settings
from app.tracker import SortTracker


LOG = logging.getLogger("vehicle-inference")
STOP = object()


def _event_writer(events: queue.Queue, event_url: str) -> None:
    with requests.Session() as session:
        while True:
            event = events.get()
            try:
                if event is STOP:
                    return
                for attempt in range(5):
                    try:
                        response = session.post(event_url, json=event, timeout=5)
                    except requests.RequestException:
                        if attempt == 4:
                            LOG.exception("Event persistence failed after retries: %s", event)
                        else:
                            LOG.warning("Event persistence request failed; retry %s/5", attempt + 1)
                            time.sleep(0.5 * (2**attempt))
                        continue
                    if response.status_code >= 500:
                        if attempt == 4:
                            LOG.error(
                                "Event API returned HTTP %s after retries: %s",
                                response.status_code,
                                event,
                            )
                        else:
                            LOG.warning(
                                "Event API returned HTTP %s; retry %s/5",
                                response.status_code,
                                attempt + 1,
                            )
                            time.sleep(0.5 * (2**attempt))
                        continue
                    if not response.ok:
                        LOG.error(
                            "Event API rejected event with HTTP %s: %s",
                            response.status_code,
                            response.text,
                        )
                        break
                    try:
                        result = response.json()
                    except ValueError:
                        LOG.exception("Event API returned invalid JSON: %s", event)
                        break
                    if not result.get("inserted"):
                        LOG.info("Duplicate count event ignored: %s", event)
                    break
            finally:
                events.task_done()


def run() -> None:
    stop = threading.Event()
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    settings = Settings.from_env()
    color_classifier = ColorClassifier(
        settings.color_model, settings.color_labels, settings.color_threshold
    )
    detector = VehicleDetector(
        settings.detector_model,
        settings.input_size,
        settings.confidence_threshold,
        color_classifier,
    )
    tracker = SortTracker()
    counter = LineCrossingCounter(
        settings.line_start,
        settings.line_end,
        settings.line_id,
        settings.positive_direction,
    )
    events: queue.Queue = queue.Queue(maxsize=256)
    writer = threading.Thread(
        target=_event_writer, args=(events, settings.event_url), name="event-writer"
    )
    writer.start()
    capture = cv2.VideoCapture(settings.rtsp_url)
    if not capture.isOpened():
        events.put(STOP)
        writer.join()
        raise RuntimeError(f"Could not open RTSP input: {settings.rtsp_url}")
    LOG.info("CPU inference started for %s", settings.rtsp_url)
    try:
        while not stop.is_set():
            ok, frame = capture.read()
            if not ok:
                LOG.warning("RTSP frame read failed; reconnecting")
                capture.release()
                time.sleep(2)
                capture = cv2.VideoCapture(settings.rtsp_url)
                continue
            height, width = frame.shape[:2]
            detections = detector.predict(frame)
            for vehicle in tracker.update(detections):
                event = counter.update(vehicle, width, height)
                if event is None:
                    continue
                event.update(
                    source_id=settings.source_id,
                    pipeline_session_id=settings.session_id,
                )
                try:
                    events.put_nowait(event)
                except queue.Full:
                    LOG.error("Persistence queue is full; count event was not enqueued: %s", event)
    finally:
        capture.release()
        events.put(STOP)
        writer.join()


if __name__ == "__main__":
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    run()
