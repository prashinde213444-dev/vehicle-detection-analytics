import os
import unittest
from unittest.mock import patch

from app.settings import Settings


class SettingsTests(unittest.TestCase):
    def test_default_color_labels_match_vehicle_color_model(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.from_env()
        self.assertEqual(
            settings.color_labels,
            (
                "beige",
                "black",
                "blue",
                "brown",
                "gold",
                "green",
                "grey",
                "orange",
                "pink",
                "purple",
                "red",
                "silver",
                "white",
                "yellow",
            ),
        )

    def test_reads_normalized_line_endpoints(self) -> None:
        with patch.dict(
            os.environ,
            {"LINE_X1": "0.2", "LINE_Y1": "0.3", "LINE_X2": "0.8", "LINE_Y2": "0.9"},
            clear=True,
        ):
            settings = Settings.from_env()
        self.assertEqual(settings.line_start, (0.2, 0.3))
        self.assertEqual(settings.line_end, (0.8, 0.9))

    def test_rejects_out_of_range_line(self) -> None:
        with patch.dict(os.environ, {"LINE_X1": "1.1"}, clear=True):
            with self.assertRaisesRegex(ValueError, "between 0 and 1"):
                Settings.from_env()

    def test_rejects_degenerate_line(self) -> None:
        with patch.dict(
            os.environ,
            {"LINE_X1": "0.5", "LINE_Y1": "0.5", "LINE_X2": "0.5", "LINE_Y2": "0.5"},
            clear=True,
        ):
            with self.assertRaisesRegex(ValueError, "non-identical"):
                Settings.from_env()


if __name__ == "__main__":
    unittest.main()
