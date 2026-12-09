from datetime import datetime, timezone

from app.domain import TrackedVehicle


class LineCrossingCounter:
    def __init__(
        self,
        start: tuple[float, float],
        end: tuple[float, float],
        line_id: str,
        positive_direction: str,
    ) -> None:
        self.start = start
        self.end = end
        self.line_id = line_id
        self.positive_direction = positive_direction
        self._last_point: dict[int, tuple[float, float]] = {}
        self._counted: set[int] = set()

    def update(
        self,
        vehicle: TrackedVehicle,
        frame_width: int,
        frame_height: int,
    ) -> dict | None:
        point = (
            (vehicle.bbox[0] + vehicle.bbox[2]) / 2,
            (vehicle.bbox[1] + vehicle.bbox[3]) / 2,
        )
        line_start = (self.start[0] * frame_width, self.start[1] * frame_height)
        line_end = (self.end[0] * frame_width, self.end[1] * frame_height)
        side_now = self._side(point, line_start, line_end)
        previous = self._last_point.get(vehicle.track_id)
        self._last_point[vehicle.track_id] = point
        if previous is None or vehicle.track_id in self._counted:
            return None

        side_before = self._side(previous, line_start, line_end)
        if side_before == 0 or side_now == 0 or side_before == side_now:
            return None
        intersection = self._intersection(previous, point, line_start, line_end)
        if intersection is None:
            return None

        self._counted.add(vehicle.track_id)
        direction = (
            self.positive_direction if side_before < side_now else self._opposite(self.positive_direction)
        )
        return {
            "track_id": vehicle.track_id,
            "line_id": self.line_id,
            "vehicle_type": vehicle.vehicle_type,
            "vehicle_color": vehicle.vehicle_color,
            "direction": direction,
            "confidence": vehicle.confidence,
            "color_confidence": vehicle.color_confidence,
            "crossed_at": datetime.now(timezone.utc).isoformat(),
        }

    @staticmethod
    def _side(
        point: tuple[float, float],
        start: tuple[float, float],
        end: tuple[float, float],
    ) -> int:
        cross = (end[0] - start[0]) * (point[1] - start[1]) - (end[1] - start[1]) * (
            point[0] - start[0]
        )
        return 1 if cross > 0 else -1 if cross < 0 else 0

    @staticmethod
    def _intersection(
        first: tuple[float, float],
        second: tuple[float, float],
        line_start: tuple[float, float],
        line_end: tuple[float, float],
    ) -> tuple[float, float] | None:
        dx = second[0] - first[0]
        dy = second[1] - first[1]
        line_dx = line_end[0] - line_start[0]
        line_dy = line_end[1] - line_start[1]
        denominator = dx * line_dy - dy * line_dx
        if denominator == 0:
            return None
        offset_x = line_start[0] - first[0]
        offset_y = line_start[1] - first[1]
        along_motion = (offset_x * line_dy - offset_y * line_dx) / denominator
        along_line = (offset_x * dy - offset_y * dx) / denominator
        if 0 <= along_motion <= 1 and 0 <= along_line <= 1:
            return first[0] + along_motion * dx, first[1] + along_motion * dy
        return None

    @staticmethod
    def _opposite(direction: str) -> str:
        return "in" if direction == "out" else "out"
