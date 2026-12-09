import os
from dataclasses import dataclass


def _float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


@dataclass(frozen=True)
class Settings:
    rtsp_url: str
    event_url: str
    source_id: str
    session_id: str
    line_id: str
    line_start: tuple[float, float]
    line_end: tuple[float, float]
    positive_direction: str
    detector_model: str
    color_model: str
    color_labels: tuple[str, ...]
    confidence_threshold: float
    color_threshold: float
    input_size: int

    @classmethod
    def from_env(cls) -> "Settings":
        labels = tuple(
            value.strip()
            for value in os.environ.get(
                "COLOR_LABELS",
                "beige,black,blue,brown,gold,green,grey,orange,pink,purple,red,silver,white,yellow",
            ).split(",")
            if value.strip()
        )
        positive_direction = os.environ.get("LINE_POSITIVE_DIRECTION", "out")
        if positive_direction not in {"in", "out"}:
            raise ValueError("LINE_POSITIVE_DIRECTION must be 'in' or 'out'")
        confidence_threshold = _float("DETECTION_CONFIDENCE_THRESHOLD", 0.35)
        color_threshold = _float("COLOR_CONFIDENCE_THRESHOLD", 0.30)
        if not 0 <= confidence_threshold <= 1 or not 0 <= color_threshold <= 1:
            raise ValueError("Confidence thresholds must be between 0 and 1")
        start = (
            _float("LINE_X1", 0.5),
            _float("LINE_Y1", 0.2),
        )
        end = (
            _float("LINE_X2", 0.5),
            _float("LINE_Y2", 0.9),
        )
        if not all(0 <= coordinate <= 1 for coordinate in (*start, *end)):
            raise ValueError("Line coordinates must be between 0 and 1")
        if start == end:
            raise ValueError("The configured counting line must have non-identical endpoints")
        if not labels:
            raise ValueError("COLOR_LABELS must contain at least one label")
        input_size = int(os.environ.get("DETECTION_INPUT_SIZE", "640"))
        if input_size < 32:
            raise ValueError("DETECTION_INPUT_SIZE must be at least 32")
        return cls(
            rtsp_url=os.environ.get("RTSP_INPUT_URL", "rtsp://127.0.0.1:8554/traffic"),
            event_url=os.environ.get("DATABASE_EVENT_URL", "http://127.0.0.1:8000/api/events"),
            source_id=os.environ.get("SOURCE_ID", "camera-1"),
            session_id=os.environ.get("PIPELINE_SESSION_ID", "local-cpu-dev"),
            line_id=os.environ.get("LINE_ID", "main-line"),
            line_start=start,
            line_end=end,
            positive_direction=positive_direction,
            detector_model=os.environ.get("PRIMARY_MODEL_PATH", "/models/vehicle-detector.onnx"),
            color_model=os.environ.get("COLOR_MODEL_PATH", "/models/vehicle-color.onnx"),
            color_labels=labels,
            confidence_threshold=confidence_threshold,
            color_threshold=color_threshold,
            input_size=input_size,
        )
