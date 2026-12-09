# Model files

The ONNX files in this directory are local binary assets and are excluded from
Git.

- `vehicle-detector.onnx` is exported from Ultralytics' pretrained
  `yolov8n.pt` COCO model. It takes 640x640 input and produces the standard
  80-class YOLOv8 output (`[1, 84, 8400]`). The inference code uses COCO IDs 2
  (`car`), 3 (`motorcycle`), 5 (`bus`), and 7 (`truck`). The Ultralytics
  project is AGPL-3.0 licensed; review its terms for your use.
- `vehicle-color.onnx` is exported from the MIT-licensed
  [EfficientNet-B4 vehicle-color checkpoint](https://huggingface.co/piotreksl/vehicle-color-recognition)
  at revision `24be6da63533445f89b0cafefcd7ee2ae1dbbb92`. The source checkpoint
  reports a validation accuracy of 86.45%; this has not been independently
  evaluated on this project's video.

The color ONNX adapter matches the existing inference interface: it accepts a
224x224 RGB crop scaled to `[0, 1]`, applies an OpenCV-compatible bilinear
resize, center-crop, and ImageNet normalization internally, and outputs 14
logits in this exact `COLOR_LABELS` order. Bilinear resize is used because
OpenCV 4.11 cannot import the cubic `Resize` node from the source export:

`beige, black, blue, brown, gold, green, grey, orange, pink, purple, red, silver, white, yellow`

`COLOR_CONFIDENCE_THRESHOLD` defaults to `0.30`; predictions below it remain
`unknown`. If the color model is absent, the pipeline reports `unknown`; it
does not guess. For each tracked vehicle, the strongest above-threshold color
observation is retained so a later low-confidence frame cannot erase it. For a
fresh checkout, place both ONNX files here and keep them out of Git. The
configured paths are in `.env`.
