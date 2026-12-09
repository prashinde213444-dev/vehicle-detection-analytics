# CPU Vehicle Analytics

This repository is a **CPU-only alternative** for vehicle analytics in
Docker: FFmpeg publishes an MP4 through MediaMTX, OpenCV DNN runs a vehicle
detector on CPU, a Kalman/Hungarian SORT tracker assigns track IDs, line
crossings become PostgreSQL events, FastAPI serves analytics, and React
displays the results.

> **Important assignment limitation:** this project does not use NVIDIA
> DeepStream, CUDA, or a GPU. It cannot satisfy a requirement for a real
> DeepStream pipeline. Use it only if a CPU replacement is acceptable.

## Status and required assets

Application code and Docker configuration are provided. Video and model
weights are local binary assets and are excluded from Git. This workspace has
a traffic MP4 at `ingestion/sample_videos/traffic.mp4` and two ONNX models:
`models/vehicle-detector.onnx` for COCO vehicle detection and
`models/vehicle-color.onnx` for 14-class vehicle color classification. A fresh
checkout must obtain these assets separately.

Read [models/README.md](models/README.md) for model sources, licenses, and
input/output contracts. If the detector file is absent, inference cannot
start; if the color model is absent, color is reported as `unknown`.

## Architecture

```text
MP4 -> FFmpeg publisher -> MediaMTX RTSP -> OpenCV DNN (CPU)
                                        -> Kalman/Hungarian SORT
                                        -> configurable line crossing
                                        -> bounded event queue -> FastAPI -> PostgreSQL
                                                              -> React dashboard
```

Inference is a separate Docker service and uses no GPU runtime. Event HTTP
writes are performed on a worker thread instead of the video processing
thread. PostgreSQL also enforces event uniqueness by source, pipeline session,
track, and line.

## Prerequisites

- Windows 10/11 with **Docker Desktop using the WSL 2 backend**, or Linux with
  Docker Engine and the Compose plugin.
- PostgreSQL reachable from the API container. For PostgreSQL on the Windows
  host, use `host.docker.internal` in `DATABASE_URL`.
- Enough disk space for container images, database volume, and local video/model
  files.
- A traffic video and compatible model files as described above.

The inference image contains its own CPU OpenCV dependencies. No host Python,
Node.js, FFmpeg, CUDA, or NVIDIA GPU is required for the Compose stack.
See the [official Docker Desktop for Windows installation guide](https://docs.docker.com/desktop/setup/install/windows-install/).

## Configure and run (Windows PowerShell)

From the repository root:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set `DATABASE_URL` to your existing PostgreSQL database, for
example `postgresql://postgres:<password>@host.docker.internal:5432/new_db`.
URL-encode special characters in the password. Keep the real credential only
in `.env`; `.env.example` contains a placeholder. Put the video and models in
the paths described above, and keep `.env`, weights, and video files private
and out of Git.

For an existing database, create the application table without deleting data:

```powershell
psql -h localhost -p 5432 -U postgres -d new_db -v ON_ERROR_STOP=1 -f .\backend\sql\schema.sql
```

The Compose-managed PostgreSQL service is optional and is enabled only with
`--profile docker-db`. To use it, point `DATABASE_URL` at
`postgresql://<POSTGRES_USER>:<password>@db:5432/<POSTGRES_DB>`. Its existing
`postgres_data` volume is preserved; by default the application uses the host
PostgreSQL server.

Build and start all services:

```powershell
docker compose --profile ingestion --profile vision up --build
```

Open the dashboard at <http://localhost:3000>. Other local endpoints:

- API health: <http://localhost:8000/api/health>
- Analytics summary: <http://localhost:8000/api/analytics/summary>
- Recent events: <http://localhost:8000/api/events>
- RTSP stream: `rtsp://localhost:8554/traffic`
- HLS stream: <http://localhost:8888/traffic/>

To stop the services, press `Ctrl+C`, then run:

```powershell
docker compose --profile ingestion --profile vision down
```

To stop and remove the local database volume as well (this deletes stored
events), explicitly run:

```powershell
docker compose down --volumes
```

## Model expectations

The installed detector is an Ultralytics YOLOv8n COCO ONNX model exported for
640x640 input. It emits the standard 80 class scores; the implementation uses
COCO IDs 2 (`car`), 3 (`motorcycle`), 5 (`bus`), and 7 (`truck`).

The installed color classifier is an EfficientNet-B4 ONNX adapter. It accepts
the inference code's 224x224 RGB crop scaled to `[0, 1]`, performs the source
checkpoint's preprocessing internally, and returns 14 logits in the order
configured by `COLOR_LABELS`. Set the model path, exact label order, and
confidence threshold in `.env`. Low-confidence predictions are reported as
`unknown`.

The local ONNX model files are ignored by Git. A fresh checkout needs both
files before enabling the `vision` profile. The detector is required; the
color classifier is optional and missing color weights result in `unknown`.

## Configuration

The example `.env` contains all supported settings:

| Variable | Purpose |
| --- | --- |
| `RTSP_INPUT_URL` | Stream read by the CPU inference service |
| `VIDEO_FILE` | MP4 path inside the publisher container |
| `SOURCE_ID`, `PIPELINE_SESSION_ID` | Event source and run identity |
| `LINE_ID` | Configured counting boundary identifier |
| `LINE_X1`, `LINE_Y1`, `LINE_X2`, `LINE_Y2` | Normalized line endpoints (0–1) |
| `LINE_POSITIVE_DIRECTION` | Direction for negative-to-positive crossing (`in` or `out`) |
| `PRIMARY_MODEL_PATH` | Mounted detector ONNX path |
| `COLOR_MODEL_PATH`, `COLOR_LABELS` | Color model path and its 14 output labels |
| `DETECTION_CONFIDENCE_THRESHOLD` | Minimum vehicle detection confidence |
| `COLOR_CONFIDENCE_THRESHOLD` | Minimum classifier confidence (default `0.30`); otherwise `unknown` |
| `DASHBOARD_REFRESH_MS` | Frontend polling interval (milliseconds) |

Coordinates are normalized against each decoded frame. Direction is derived
from the sign of the track center relative to the configured line; a crossing
outside the finite line segment is ignored. The tracker assigns monotonically
increasing IDs during a process run. The pipeline session ID distinguishes
events across restarts.

## API

- `GET /api/health` — database health.
- `GET /api/analytics/summary` — total events and type/color/direction counts.
- `GET /api/analytics/timeseries?interval=hour|day` — counts from midnight UTC
  or a supplied ISO-8601 `since`.
- `GET /api/events?limit=50&offset=0` — newest persisted records.
- `POST /api/events` — validated event ingestion endpoint for the inference
  service; SQL values are parameterized and duplicate events are ignored.

## Tests and verification

With Docker installed, build the API and inference images and run their unit
tests:

```powershell
docker compose build api
docker compose run --rm --no-deps api python -m unittest discover -s tests -v
docker compose --profile vision build inference
docker compose --profile vision run --rm --no-deps inference python -m unittest discover -s tests -v
```

The tests cover API event validation and summary response mapping, line
crossing direction, duplicate prevention, finite-line boundary checks, tracker
ID association/expiry, and explicit handling of missing model files. They do
not prove database behavior against a live PostgreSQL server, model accuracy,
RTSP playback, Docker image compatibility, or end-to-end video inference.
Those require Docker and the actual video/model assets and must be checked on
the running stack. No end-to-end result is claimed until those checks have
been performed.

## Known limitations

- This CPU pipeline is not DeepStream and is not equivalent to an NVIDIA
  DeepStream deliverable.
- No video or trained model weights are bundled. Actual vehicle inference
  requires a compatible detector file; accurate color classification requires
  a separately supplied color model.
- The SORT tracker is frame-rate and detector dependent. Crowded scenes,
  occlusion, dropped frames, and camera motion can cause ID switches.
- A full inference/event queue logs a persistence error; the dropped event
  cannot be recovered automatically.
- The Compose setup is intended for local development, not an internet-facing
  production deployment. Add authentication, TLS, restricted network access,
  secret management, and operational monitoring before production use.
