import unittest

from app.crossing import LineCrossingCounter
from app.domain import TrackedVehicle


def vehicle(track_id: int, y: int) -> TrackedVehicle:
    return TrackedVehicle(
        track_id=track_id,
        bbox=(45, y - 5, 55, y + 5),
        vehicle_type="car",
        confidence=0.9,
        vehicle_color="unknown",
        color_confidence=None,
    )


class CrossingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.counter = LineCrossingCounter((0.1, 0.5), (0.9, 0.5), "main", "out")

    def test_counts_both_directions_once(self) -> None:
        self.assertIsNone(self.counter.update(vehicle(1, 40), 100, 100))
        outgoing = self.counter.update(vehicle(1, 60), 100, 100)
        self.assertEqual(outgoing["direction"], "out")
        self.assertIsNone(self.counter.update(vehicle(1, 70), 100, 100))

        self.assertIsNone(self.counter.update(vehicle(2, 60), 100, 100))
        incoming = self.counter.update(vehicle(2, 40), 100, 100)
        self.assertEqual(incoming["direction"], "in")

    def test_does_not_count_crossing_outside_finite_line(self) -> None:
        outside_before = TrackedVehicle(3, (0, 35, 10, 45), "car", 0.9, "unknown", None)
        self.assertIsNone(self.counter.update(outside_before, 100, 100))
        outside = TrackedVehicle(3, (0, 55, 10, 65), "car", 0.9, "unknown", None)
        self.assertIsNone(self.counter.update(outside, 100, 100))

    def test_event_has_configured_line_and_unknown_color(self) -> None:
        self.counter.update(vehicle(4, 40), 100, 100)
        event = self.counter.update(vehicle(4, 60), 100, 100)
        self.assertEqual(event["line_id"], "main")
        self.assertEqual(event["vehicle_color"], "unknown")
        self.assertIsNotNone(event["crossed_at"])


if __name__ == "__main__":
    unittest.main()
