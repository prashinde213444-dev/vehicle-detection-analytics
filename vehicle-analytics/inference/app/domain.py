from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    bbox: tuple[int, int, int, int]
    vehicle_type: str
    confidence: float
    vehicle_color: str = "unknown"
    color_confidence: float | None = None


@dataclass(frozen=True)
class TrackedVehicle:
    track_id: int
    bbox: tuple[int, int, int, int]
    vehicle_type: str
    confidence: float
    vehicle_color: str
    color_confidence: float | None
