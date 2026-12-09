import tempfile
import unittest

import numpy as np

from app.models import ColorClassifier, VehicleDetector


class ModelIntegrationTests(unittest.TestCase):
    def test_missing_color_model_returns_unknown_instead_of_guessing(self) -> None:
        classifier = ColorClassifier(
            "missing-color-model.onnx",
            ("black", "white"),
            0.5,
        )
        color, confidence = classifier.classify(np.zeros((10, 10, 3), dtype=np.uint8))
        self.assertEqual(color, "unknown")
        self.assertIsNone(confidence)

    def test_missing_detector_fails_with_actionable_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing_path = f"{directory}/missing.onnx"
            classifier = ColorClassifier(f"{directory}/missing-color.onnx", ("black",), 0.5)
            with self.assertRaisesRegex(FileNotFoundError, "compatible COCO YOLOv8 ONNX model"):
                VehicleDetector(missing_path, 640, 0.35, classifier)


if __name__ == "__main__":
    unittest.main()
