import logging
import os

import cv2
import numpy as np

from app.domain import Detection

LOG = logging.getLogger(__name__)
VEHICLE_CLASSES = {2: "car", 3: "motorcycle", 5: "bus", 7: "truck"}


class ColorClassifier:
    def __init__(self, path: str, labels: tuple[str, ...], threshold: float) -> None:
        self.labels = labels
        self.threshold = threshold
        self.net = None
        if os.path.isfile(path):
            self.net = cv2.dnn.readNetFromONNX(path)
            self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
            self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
        else:
            LOG.warning("Color model %s is missing; vehicle colors will be reported as unknown", path)

    def classify(self, crop: np.ndarray) -> tuple[str, float | None]:
        if self.net is None or crop.size == 0:
            return "unknown", None
        blob = cv2.dnn.blobFromImage(
            crop, scalefactor=1 / 255.0, size=(224, 224), swapRB=True, crop=False
        )
        self.net.setInput(blob)
        scores = np.asarray(self.net.forward()).reshape(-1)
        if scores.size != len(self.labels):
            raise ValueError(
                f"Color model returns {scores.size} scores, but COLOR_LABELS has {len(self.labels)} labels"
            )
        if np.all(scores >= 0) and np.all(scores <= 1) and np.isclose(scores.sum(), 1, atol=1e-3):
            probabilities = scores
        else:
            shifted = scores - scores.max()
            probabilities = np.exp(shifted) / np.exp(shifted).sum()
        index = int(np.argmax(probabilities))
        confidence = float(probabilities[index])
        if confidence < self.threshold:
            return "unknown", confidence
        return self.labels[index], confidence


class VehicleDetector:
    def __init__(
        self,
        model_path: str,
        input_size: int,
        confidence_threshold: float,
        color_classifier: ColorClassifier,
    ) -> None:
        if not os.path.isfile(model_path):
            raise FileNotFoundError(
                f"Vehicle detector model not found at {model_path}. "
                "Provide a compatible COCO YOLOv8 ONNX model in the mounted models directory."
            )
        self.net = cv2.dnn.readNetFromONNX(model_path)
        self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
        self.input_size = input_size
        self.confidence_threshold = confidence_threshold
        self.color_classifier = color_classifier

    def predict(self, frame: np.ndarray) -> list[Detection]:
        height, width = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(
            frame,
            scalefactor=1 / 255.0,
            size=(self.input_size, self.input_size),
            swapRB=True,
            crop=False,
        )
        self.net.setInput(blob)
        output = np.asarray(self.net.forward()).squeeze()
        if output.ndim != 2:
            raise ValueError(f"Expected a two-dimensional YOLOv8 output, received shape {output.shape}")
        if output.shape[0] < output.shape[1]:
            output = output.T
        boxes: list[list[int]] = []
        scores: list[float] = []
        labels: list[str] = []
        for row in output:
            if row.size < 5:
                continue
            class_scores = row[4:]
            class_id = int(np.argmax(class_scores))
            confidence = float(class_scores[class_id])
            if class_id not in VEHICLE_CLASSES or confidence < self.confidence_threshold:
                continue
            center_x, center_y, box_width, box_height = row[:4]
            scale_x = width / self.input_size
            scale_y = height / self.input_size
            x = int((center_x - box_width / 2) * scale_x)
            y = int((center_y - box_height / 2) * scale_y)
            w = int(box_width * scale_x)
            h = int(box_height * scale_y)
            x = max(0, min(x, width - 1))
            y = max(0, min(y, height - 1))
            w = max(1, min(w, width - x))
            h = max(1, min(h, height - y))
            boxes.append([x, y, w, h])
            scores.append(confidence)
            labels.append(VEHICLE_CLASSES[class_id])

        indices = cv2.dnn.NMSBoxes(
            boxes, scores, self.confidence_threshold, 0.45
        )
        detections = []
        for index in np.asarray(indices).reshape(-1):
            x, y, box_width, box_height = boxes[int(index)]
            crop = frame[y : y + box_height, x : x + box_width]
            color, color_confidence = self.color_classifier.classify(crop)
            detections.append(
                Detection(
                    bbox=(x, y, x + box_width, y + box_height),
                    vehicle_type=labels[int(index)],
                    confidence=scores[int(index)],
                    vehicle_color=color,
                    color_confidence=color_confidence,
                )
            )
        return detections
