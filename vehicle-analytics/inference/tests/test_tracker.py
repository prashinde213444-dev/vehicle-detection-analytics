import unittest

from app.domain import Detection
from app.tracker import SortTracker


class TrackerTests(unittest.TestCase):
    def test_retains_id_for_overlapping_detections(self) -> None:
        tracker = SortTracker()
        first = tracker.update([Detection((0, 0, 20, 20), "car", 0.8)])
        second = tracker.update([Detection((1, 0, 21, 20), "car", 0.9)])
        self.assertEqual(first[0].track_id, second[0].track_id)

    def test_retains_highest_confidence_color_for_track(self) -> None:
        tracker = SortTracker()
        first = Detection((0, 0, 20, 20), "car", 0.8, "grey", 0.42)
        lower = Detection((1, 0, 21, 20), "car", 0.8, "black", 0.31)
        unknown = Detection((2, 0, 22, 20), "car", 0.8, "unknown", 0.29)
        stronger = Detection((3, 0, 23, 20), "car", 0.8, "black", 0.51)

        self.assertEqual(tracker.update([first])[0].vehicle_color, "grey")
        retained = tracker.update([lower])[0]
        self.assertEqual((retained.vehicle_color, retained.color_confidence), ("grey", 0.42))
        retained = tracker.update([unknown])[0]
        self.assertEqual((retained.vehicle_color, retained.color_confidence), ("grey", 0.42))
        improved = tracker.update([stronger])[0]
        self.assertEqual((improved.vehicle_color, improved.color_confidence), ("black", 0.51))

    def test_ages_out_missing_track_and_assigns_new_id(self) -> None:
        tracker = SortTracker(max_age=1)
        first = tracker.update([Detection((0, 0, 20, 20), "car", 0.8)])[0]
        tracker.update([])
        tracker.update([])
        replacement = tracker.update([Detection((0, 0, 20, 20), "car", 0.8)])[0]
        self.assertNotEqual(first.track_id, replacement.track_id)


if __name__ == "__main__":
    unittest.main()
