from dataclasses import dataclass, field
from math import sqrt

import numpy as np
from scipy.optimize import linear_sum_assignment

from app.domain import Detection, TrackedVehicle


def _bbox_to_state(bbox: tuple[int, int, int, int]) -> np.ndarray:
    x1, y1, x2, y2 = bbox
    width = max(1.0, x2 - x1)
    height = max(1.0, y2 - y1)
    return np.array(
        [
            (x1 + x2) / 2,
            (y1 + y2) / 2,
            width * height,
            width / height,
        ],
        dtype=float,
    )


def _state_to_bbox(state: np.ndarray) -> tuple[int, int, int, int]:
    center_x, center_y, area, ratio = state[:4]
    width = sqrt(max(1.0, area * ratio))
    height = max(1.0, area / width)
    return (
        round(center_x - width / 2),
        round(center_y - height / 2),
        round(center_x + width / 2),
        round(center_y + height / 2),
    )


def _iou(first: tuple[int, int, int, int], second: tuple[int, int, int, int]) -> float:
    left = max(first[0], second[0])
    top = max(first[1], second[1])
    right = min(first[2], second[2])
    bottom = min(first[3], second[3])
    intersection = max(0, right - left) * max(0, bottom - top)
    first_area = max(0, first[2] - first[0]) * max(0, first[3] - first[1])
    second_area = max(0, second[2] - second[0]) * max(0, second[3] - second[1])
    union = first_area + second_area - intersection
    return intersection / union if union else 0.0


@dataclass
class _Track:
    track_id: int
    state: np.ndarray
    covariance: np.ndarray
    vehicle: TrackedVehicle
    age: int = 0

    @classmethod
    def create(cls, track_id: int, detection: Detection) -> "_Track":
        transition = np.eye(7)
        transition[0, 4] = transition[1, 5] = transition[2, 6] = 1
        measurement = np.zeros((4, 7))
        measurement[:4, :4] = np.eye(4)
        covariance = np.eye(7)
        covariance[4:, 4:] *= 1000
        covariance *= 10
        track = cls(
            track_id=track_id,
            state=np.concatenate((_bbox_to_state(detection.bbox), np.zeros(3))),
            covariance=covariance,
            vehicle=TrackedVehicle(
                track_id,
                detection.bbox,
                detection.vehicle_type,
                detection.confidence,
                detection.vehicle_color,
                detection.color_confidence,
            ),
        )
        track._transition = transition
        track._measurement = measurement
        track._measurement_noise = np.eye(4) * 10
        track._process_noise = np.eye(7)
        track._process_noise[4:, 4:] *= 0.01
        return track

    def predict(self) -> tuple[int, int, int, int]:
        self.state = self._transition @ self.state
        self.covariance = (
            self._transition @ self.covariance @ self._transition.T + self._process_noise
        )
        self.age += 1
        return _state_to_bbox(self.state)

    def update(self, detection: Detection) -> TrackedVehicle:
        measurement = _bbox_to_state(detection.bbox)
        residual = measurement - self._measurement @ self.state
        covariance = (
            self._measurement @ self.covariance @ self._measurement.T
            + self._measurement_noise
        )
        gain = self.covariance @ self._measurement.T @ np.linalg.inv(covariance)
        self.state = self.state + gain @ residual
        self.covariance = (
            np.eye(7) - gain @ self._measurement
        ) @ self.covariance
        self.age = 0
        color = detection.vehicle_color
        color_confidence = detection.color_confidence
        if self.vehicle.vehicle_color != "unknown" and (
            color == "unknown"
            or color_confidence is None
            or (
                self.vehicle.color_confidence is not None
                and self.vehicle.color_confidence >= color_confidence
            )
        ):
            color = self.vehicle.vehicle_color
            color_confidence = self.vehicle.color_confidence
        self.vehicle = TrackedVehicle(
            self.track_id,
            detection.bbox,
            detection.vehicle_type,
            detection.confidence,
            color,
            color_confidence,
        )
        return self.vehicle

    _transition: np.ndarray = field(init=False, repr=False)
    _measurement: np.ndarray = field(init=False, repr=False)
    _measurement_noise: np.ndarray = field(init=False, repr=False)
    _process_noise: np.ndarray = field(init=False, repr=False)


class SortTracker:
    """SORT tracker using Kalman prediction and Hungarian IoU association."""

    def __init__(self, max_age: int = 15, iou_threshold: float = 0.25) -> None:
        self.max_age = max_age
        self.iou_threshold = iou_threshold
        self._tracks: list[_Track] = []
        self._next_id = 1

    def update(self, detections: list[Detection]) -> list[TrackedVehicle]:
        predicted = [track.predict() for track in self._tracks]
        matched_detections: set[int] = set()
        current: list[TrackedVehicle] = []

        if predicted and detections:
            costs = np.full((len(predicted), len(detections)), 1.0)
            for track_index, bbox in enumerate(predicted):
                for detection_index, detection in enumerate(detections):
                    if self._tracks[track_index].vehicle.vehicle_type == detection.vehicle_type:
                        costs[track_index, detection_index] = 1 - _iou(bbox, detection.bbox)
            rows, columns = linear_sum_assignment(costs)
            for track_index, detection_index in zip(rows, columns):
                if 1 - costs[track_index, detection_index] < self.iou_threshold:
                    continue
                vehicle = self._tracks[track_index].update(detections[detection_index])
                matched_detections.add(int(detection_index))
                current.append(vehicle)

        survivors = []
        for track in self._tracks:
            if track.age <= self.max_age:
                survivors.append(track)
        self._tracks = survivors

        for index, detection in enumerate(detections):
            if index in matched_detections:
                continue
            track = _Track.create(self._next_id, detection)
            self._next_id += 1
            self._tracks.append(track)
            current.append(track.vehicle)
        return current
