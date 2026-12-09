# Real-Time Vehicle Analytics Pipeline

## Computer Vision Intern Assignment --- Elansol Technologies

> **Project goal:** Build an end-to-end computer-vision application that
> ingests a live RTSP video stream, detects and tracks vehicles,
> classifies vehicle color, counts vehicles crossing a configured
> boundary, stores each count event in PostgreSQL, and presents live and
> historical analytics in a React dashboard.

This README is the project specification and implementation guide for
GitHub Copilot in VS Code. Follow it in small, testable phases. Do not
generate the entire application in one step.

------------------------------------------------------------------------

## 1. Assignment requirements

The implementation must satisfy the following requirements from the
assignment PDF.

### Core objectives

1.  **Video ingestion:** Capture and distribute live RTSP streams using
    MediaMTX.
2.  **Computer vision:** Use an NVIDIA DeepStream pipeline to:
    -   Detect vehicles with a primary detector (for example, YOLO or
        TrafficCamNet).
    -   Classify vehicle color with a secondary classifier operating on
        cropped vehicle bounding boxes.
    -   Track vehicles using NvDCF or SORT.
    -   Count a vehicle when it crosses a configured boundary.
3.  **Persistence:** Log every vehicle-count event with timestamps and
    attributes in a relational database.
4.  **Visualization:** Provide a responsive frontend showing live stream
    analytics and historical records.

### Required technology stack

  -----------------------------------------------------------------------
  Layer                               Required / suggested technology
  ----------------------------------- -----------------------------------
  Video broker                        MediaMTX (RTSP/HLS stream
                                      multiplexing)

  Video publishing                    FFmpeg

  Computer vision engine              NVIDIA DeepStream SDK
                                      (GStreamer-based), Python or C++

  Primary detector                    YOLO or TrafficCamNet

  Tracker                             NvDCF or SORT

  Secondary classifier                Vehicle color classifier on vehicle
                                      crops

  Database                            PostgreSQL

  Frontend                            React.js (or native application;
                                      this implementation uses React.js)

  Version control                     Git and GitHub
  -----------------------------------------------------------------------

### Required milestones

-   **Phase 1 --- Video ingestion:** Deploy MediaMTX locally or with
    Docker; publish a camera feed or looping MP4 to an RTSP endpoint
    using FFmpeg; verify the stream with VLC or another media player.
-   **Phase 2 --- DeepStream:** Configure `nvstreammux`, primary
    `nvinfer`, `nvtracker`, secondary `nvinfer`, and line-crossing logic
    using `nvdsanalytics` or a custom probe.
-   **Phase 3 --- Persistence:** Create a PostgreSQL analytics schema.
    Insert records asynchronously from a DeepStream Python/C++ probe for
    each line-crossing event, using a direct connector or ZeroMQ.
-   **Phase 4 --- Dashboard:** Build a React interface with total
    vehicle count, color breakdown, recent database records, and
    optionally a WebRTC/HLS player with bounding boxes.

### Final deliverables

-   A clean, well-commented GitHub repository.
-   A comprehensive README with prerequisites, installation, execution
    commands, and pipeline configuration.
-   A walkthrough recording with camera on, covering introduction,
    architecture, core DeepStream logic, and a live end-to-end
    demonstration.

------------------------------------------------------------------------

## 2. Expected system architecture

``` text
Traffic camera / MP4 file
          |
          | FFmpeg publishes video
          v
      MediaMTX
       RTSP URL
          |
          v
 NVIDIA DeepStream / GStreamer
          |
          +--> nvstreammux
          |
          +--> Primary detector (nvinfer: vehicle detection)
          |
          +--> nvtracker (NvDCF or SORT: persistent object IDs)
          |
          +--> Secondary classifier (nvinfer: vehicle color)
          |
          +--> Line-crossing analytics (nvdsanalytics or custom probe)
          |
          +--> Asynchronous event publisher / database writer
                         |
                         v
                    PostgreSQL
                         |
                         v
               Backend API (recommended)
                         |
                         v
                 React dashboard
                  |           |
                  v           v
             Live metrics   Recent events
```

The backend API is an implementation recommendation to separate database
access from the browser. The assignment explicitly requires the React
dashboard to read database-backed analytics; it does not prescribe a
backend framework. A small Python FastAPI service is a reasonable
choice, but keep it simple and document the choice.

**Important:** A detection frame is not automatically a count event. The
same tracked vehicle must be counted only once for the configured
boundary and direction. Use the tracker ID plus crossing state/event
logic to prevent duplicate counts.

------------------------------------------------------------------------

## 3. Functional requirements

### FR-01: Video source and streaming

-   Support an MP4 traffic video loop as the initial development source.
-   Allow configuration of the MediaMTX RTSP publish URL.
-   Document how to replace the test video with a live camera.
-   Verify that the RTSP stream can be opened in VLC.

### FR-02: Vehicle detection

-   Detect the vehicle classes supported by the selected model.
-   Extract class ID/name, confidence, and bounding-box coordinates.
-   Make model configuration and class mappings explicit.
-   Do not claim that a model detects a class unless its model
    configuration supports that class.

### FR-03: Vehicle tracking

-   Assign and maintain a track ID across video frames.
-   Use NvDCF or SORT as required by the assignment.
-   Handle tracker-ID changes or lost tracks safely.
-   Do not count every frame in which a vehicle is visible.

### FR-04: Vehicle color classification

-   Run a secondary classifier on the cropped vehicle bounding box.
-   Return a normalized color label and, where available, confidence.
-   Define the supported color classes in configuration and
    documentation.
-   Handle unknown/low-confidence classifications with `unknown`; do not
    fabricate a color.

### FR-05: Line crossing and event generation

-   Configure a virtual counting line using normalized or pixel
    coordinates.
-   Detect crossing direction (for example, `in` and `out`) from a
    track's movement across the line.
-   Emit one count event per track per configured line/direction policy.
-   Include event timestamp, track ID, vehicle type, color, direction,
    and confidence where available.
-   Make line coordinates configurable rather than hard-coded throughout
    the code.

### FR-06: Database persistence

-   Persist each line-crossing event in PostgreSQL.
-   Use parameterized SQL or a safe ORM; never build SQL by
    concatenating untrusted strings.
-   Use database transactions and handle connection failures.
-   Keep database credentials in environment variables, not source code.
-   Use asynchronous or queued persistence so a slow database insert
    does not block video inference.

### FR-07: Dashboard

-   Show total counted vehicles.
-   Show vehicle counts by type if the detector provides the classes.
-   Show a vehicle-color breakdown.
-   Show incoming/outgoing counts when direction is available.
-   Show the most recent event records with timestamps and attributes.
-   Refresh metrics and records periodically or through a documented
    real-time mechanism.
-   Provide loading, empty, and error states.
-   Make the UI responsive.

### FR-08: Documentation and reproducibility

-   Include prerequisites, environment setup, configuration, database
    migrations/schema, run commands, troubleshooting, and a system
    architecture explanation.
-   Include sample environment configuration without real secrets.
-   Clearly distinguish a simulated/demo mode from actual DeepStream
    inference.

------------------------------------------------------------------------

## 4. Non-functional requirements

-   **Reliability:** A database or dashboard failure should not silently
    corrupt inference state.
-   **Performance:** Avoid blocking the DeepStream streaming thread with
    slow database/network operations.
-   **Maintainability:** Separate streaming, inference, event
    processing, persistence, API, and UI concerns.
-   **Configurability:** RTSP URL, database URL, model paths,
    counting-line coordinates, and refresh interval should be
    configurable.
-   **Security:** Do not commit credentials; validate API inputs;
    restrict database access.
-   **Observability:** Use structured logs and useful error messages.
-   **Accuracy:** Avoid duplicate counts and clearly report unknown
    classifications.
-   **Portability:** Document OS, CUDA, GPU, driver, DeepStream, and
    Python compatibility requirements.

------------------------------------------------------------------------

## 5. Recommended repository structure

Use this structure unless a technical constraint requires a documented
change.

``` text
vehicle-analytics/
├── README.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── docs/
│   ├── architecture.md
│   ├── setup-deepstream.md
│   ├── database-schema.md
│   ├── testing.md
│   └── walkthrough-checklist.md
├── config/
│   ├── app.yaml
│   ├── mediamtx.yml
│   ├── deepstream/
│   │   ├── primary-infer.txt
│   │   ├── secondary-infer.txt
│   │   └── tracker.yml
│   └── analytics/
│       └── line-crossing.yaml
├── scripts/
│   ├── publish-video.ps1
│   ├── publish-video.sh
│   ├── check-rtsp.sh
│   └── setup-database.sh
├── database/
│   ├── migrations/
│   └── seed/
├── inference/
│   ├── README.md
│   ├── deepstream_app.py
│   ├── probes/
│   │   ├── metadata_probe.py
│   │   └── line_crossing.py
│   ├── event_publisher.py
│   └── model_configs/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── db/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── ...
└── tests/
    ├── test_line_crossing.py
    ├── test_event_validation.py
    └── test_api/
```

Do not create empty placeholder modules just to match the tree. Create
files when implementing the corresponding phase.

------------------------------------------------------------------------

## 6. Database design

Create a PostgreSQL database, for example `vehicle_analytics`.

A practical initial event table:

``` sql
CREATE TABLE IF NOT EXISTS vehicle_events (
    id BIGSERIAL PRIMARY KEY,
    source_id VARCHAR(100) NOT NULL DEFAULT 'camera-1',
    track_id BIGINT NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    vehicle_color VARCHAR(50) NOT NULL DEFAULT 'unknown',
    direction VARCHAR(10) NOT NULL CHECK (direction IN ('in', 'out', 'unknown')),
    confidence REAL,
    color_confidence REAL,
    crossed_at TIMESTAMPTZ NOT NULL,
    line_id VARCHAR(100) NOT NULL DEFAULT 'main-line',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_vehicle_events_crossed_at
    ON vehicle_events (crossed_at DESC);

CREATE INDEX IF NOT EXISTS idx_vehicle_events_type
    ON vehicle_events (vehicle_type);

CREATE INDEX IF NOT EXISTS idx_vehicle_events_color
    ON vehicle_events (vehicle_color);
```

Consider an idempotency strategy so a repeated event from the same
source/track/line is not inserted twice. Track IDs may be reused after a
pipeline restart, so include a source/session identifier or pipeline run
ID if needed. Do not assume a tracker ID is globally unique forever.

Suggested API endpoints:

  -----------------------------------------------------------------------------
  Method                  Endpoint                      Purpose
  ----------------------- ----------------------------- -----------------------
  GET                     `/api/health`                 Health check

  GET                     `/api/analytics/summary`      Total count, direction
                                                        totals, type and color
                                                        breakdown

  GET                     `/api/events`                 Latest events with
                                                        pagination

  GET                     `/api/analytics/timeseries`   Counts grouped by time
                                                        interval
  -----------------------------------------------------------------------------

Validate query parameters and return consistent JSON response shapes.
Add CORS configuration for the local React development origin.

------------------------------------------------------------------------

## 7. Configuration and environment variables

Create `.env.example` (never commit a real `.env`):

``` dotenv
APP_ENV=development
DATABASE_URL=postgresql://vehicle_user:change_me@localhost:5432/vehicle_analytics
API_HOST=127.0.0.1
API_PORT=8000
FRONTEND_ORIGIN=http://localhost:5173

RTSP_INPUT_URL=rtsp://127.0.0.1:8554/traffic
MEDIAMTX_RTSP_PORT=8554

VIDEO_SOURCE=rtsp
SOURCE_ID=camera-1
PIPELINE_SESSION_ID=local-dev
LINE_ID=main-line
LINE_X1=0.50
LINE_Y1=0.20
LINE_X2=0.50
LINE_Y2=0.90
DASHBOARD_REFRESH_MS=3000

DEEPSTREAM_CONFIG=config/deepstream/primary-infer.txt
SECONDARY_CLASSIFIER_CONFIG=config/deepstream/secondary-infer.txt
TRACKER_CONFIG=config/deepstream/tracker.yml
```

These are example development values. Adjust configuration to the actual
camera, model, deployment, and coordinate system. Do not put passwords,
API keys, or private URLs in Git.

------------------------------------------------------------------------

## 8. Development prerequisites and platform warning

### General tools

-   Git and GitHub account.
-   VS Code and GitHub Copilot.
-   Node.js LTS and npm.
-   Python version compatible with the chosen backend and DeepStream
    installation.
-   PostgreSQL.
-   FFmpeg.
-   MediaMTX.
-   VLC for RTSP verification.

### NVIDIA DeepStream requirements

DeepStream is not a normal cross-platform Python package. Its
installation and supported versions depend on the NVIDIA GPU/Jetson
platform, driver, CUDA, TensorRT, operating system, and DeepStream
release.

Before writing installation commands, establish: 1. Development machine
OS and version. 2. NVIDIA GPU model (or Jetson model). 3. NVIDIA driver
version. 4. CUDA/TensorRT compatibility. 5. DeepStream version and its
supported Python bindings.

**Do not assume DeepStream runs natively on Windows.** A Windows
development machine may need a supported Linux machine or a correctly
configured Linux environment with compatible NVIDIA GPU access. Confirm
NVIDIA's official compatibility matrix and installation documentation
for the target hardware before selecting versions.

Copilot must not invent compatible version numbers or claim the
DeepStream pipeline works if the SDK/runtime is unavailable.

------------------------------------------------------------------------

## 9. Implementation plan --- complete one phase at a time

### Phase 0 --- Inspect the environment and plan

1.  Inspect the operating system, available GPU, driver, Python,
    Node.js, PostgreSQL, FFmpeg, and Docker versions.
2.  Determine whether the target environment can run the selected
    DeepStream version.
3.  Record exact installation prerequisites in
    `docs/setup-deepstream.md`.
4.  Create the repository structure and `.gitignore`.
5.  Do not begin DeepStream implementation until compatibility is
    established.

**Acceptance criteria:** Environment report and a realistic setup plan
are documented. No guessed GPU or SDK capability.

### Phase 1 --- MediaMTX and RTSP video ingestion

1.  Configure MediaMTX locally or using Docker.
2.  Use a supplied MP4 traffic video as the initial source.
3.  Use FFmpeg to publish/loop the MP4 to the MediaMTX RTSP path.
4.  Open the RTSP URL in VLC and confirm video is visible.
5.  Document start/stop commands for Windows PowerShell and Linux where
    practical.

Example command pattern (adapt input path and MediaMTX configuration):

``` bash
ffmpeg -re -stream_loop -1 -i traffic.mp4 \
  -c:v libx264 -preset veryfast -tune zerolatency \
  -pix_fmt yuv420p -an \
  -f rtsp rtsp://127.0.0.1:8554/traffic
```

**Acceptance criteria:** MediaMTX starts, FFmpeg publishes the test
clip, and VLC plays `rtsp://127.0.0.1:8554/traffic`.

### Phase 2 --- DeepStream inference and analytics

Implement the real DeepStream pipeline: 1. Configure `nvstreammux` for
the RTSP input. 2. Configure primary `nvinfer` for vehicle detection. 3.
Configure `nvtracker` with NvDCF or the documented SORT integration. 4.
Configure secondary `nvinfer` to classify color from vehicle crops. 5.
Extract frame/object metadata, bounding boxes, class IDs, confidence,
track IDs, and color metadata. 6. Implement line-crossing detection
using `nvdsanalytics` or a custom probe. 7. Emit one event when a
tracked vehicle crosses the line, with direction. 8. Add logs and a
small test procedure.

**Acceptance criteria:** On a test traffic stream, the real DeepStream
pipeline detects vehicles, assigns track IDs, classifies color, and
produces one crossing event per vehicle according to the configured
policy.

**Important implementation detail:** A secondary classifier needs a real
compatible model and matching DeepStream configuration. If no suitable
color model is provided, document the missing model and provide a
clearly labelled integration point. Do not pretend a placeholder or
simple arbitrary color guess satisfies the classifier requirement.

### Phase 3 --- PostgreSQL persistence

1.  Create the database and table/migration.
2.  Implement a database connection layer.
3.  Add a queue or ZeroMQ-based event handoff so database writes do not
    block inference.
4.  Validate and insert each crossing event.
5.  Add retry/error logging and graceful shutdown.
6.  Add indexes and an idempotency strategy.

**Acceptance criteria:** Each generated crossing event appears in
PostgreSQL with correct attributes and timestamp. A database outage is
logged and does not crash the inference loop.

### Phase 4 --- Backend API

1.  Implement the documented REST endpoints.
2.  Query PostgreSQL using safe parameterized queries.
3.  Add response schemas, pagination, validation, and error handling.
4.  Add CORS for the local frontend.
5.  Add API tests using a test database or controlled fixtures.

**Acceptance criteria:** API health, summary, timeseries, and recent
events endpoints return correct database-backed data.

### Phase 5 --- React dashboard

1.  Build a responsive dashboard.
2.  Add total vehicle count.
3.  Add vehicle type and color breakdowns.
4.  Add incoming/outgoing counts.
5.  Add a recent events table with timestamp, track ID, type, color, and
    direction.
6.  Refresh data at a configurable interval and show loading/error/empty
    states.
7.  Optionally embed an HLS/WebRTC player if the streaming setup
    supports it.

**Acceptance criteria:** Dashboard metrics and recent events update from
the API as new database events arrive. Do not use hard-coded sample
values in the real-data view.

### Phase 6 --- Testing, documentation, and final walkthrough

1.  Test line-crossing logic for both directions and duplicate
    prevention.
2.  Test event persistence and API aggregation.
3.  Test frontend loading, empty, error, and populated states.
4.  Document all prerequisites, commands, model files, configuration,
    and known limitations.
5.  Add screenshots only from the actual running application.
6.  Prepare the walkthrough described in Section 12.

**Acceptance criteria:** A reviewer can follow the README on a
compatible machine and reproduce the pipeline, database events, and
dashboard.

------------------------------------------------------------------------

## 10. Testing checklist

-   [ ] MediaMTX starts successfully.
-   [ ] FFmpeg publishes the MP4 loop to the RTSP endpoint.
-   [ ] VLC can play the RTSP stream.
-   [ ] DeepStream connects to the RTSP stream.
-   [ ] Primary detector identifies configured vehicle classes.
-   [ ] Bounding boxes and confidence values are extracted.
-   [ ] Tracker assigns stable IDs while vehicles remain in view.
-   [ ] Secondary classifier returns a supported color or `unknown`.
-   [ ] A vehicle crossing the line generates an event.
-   [ ] The same vehicle is not counted repeatedly while remaining
    across the line.
-   [ ] Direction is correct for both crossing directions.
-   [ ] PostgreSQL stores event timestamp and attributes.
-   [ ] API summary matches database query results.
-   [ ] Recent event table displays persisted records.
-   [ ] Dashboard updates when new events are inserted.
-   [ ] Missing configuration and database failures produce
    understandable errors.
-   [ ] Secrets are excluded from Git.
-   [ ] README commands have been tested on the target environment.

------------------------------------------------------------------------

## 11. Git and GitHub deliverable

Use meaningful commits, for example:

``` text
chore: initialize project structure
feat: configure MediaMTX RTSP ingestion
feat: add DeepStream vehicle detection pipeline
feat: integrate vehicle tracking and color classifier
feat: implement line crossing events
feat: persist analytics events in PostgreSQL
feat: add analytics REST API
feat: build React dashboard
test: add event and API tests
docs: complete setup and walkthrough guide
```

Before publishing: - Check `.gitignore`. - Remove credentials and local
machine paths. - Do not commit large model weights or traffic videos
unless permitted; document how to obtain them. - Include model licenses
and attribution where applicable. - Add a clear setup guide and known
limitations.

------------------------------------------------------------------------

## 12. Walkthrough recording checklist

Keep the camera switched on throughout the recording, as required by the
assignment.

1.  **Introduction:** Introduce yourself and explain the project goals.
2.  **Architecture review:** Explain the flow from camera/MP4 to
    MediaMTX, DeepStream, PostgreSQL, API, and React.
3.  **Code walkthrough:** Show bounding-box extraction, tracking IDs,
    secondary color classification, line-crossing logic, and database
    insertion.
4.  **Live demonstration:**
    -   Show FFmpeg publishing the video to MediaMTX.
    -   Open the RTSP stream in VLC.
    -   Show the DeepStream pipeline running.
    -   Show PostgreSQL records being inserted.
    -   Show the React dashboard updating dynamically.

Do not present screenshots, mock data, or a simulated pipeline as proof
that the real DeepStream pipeline is working. If any part is simulated
during development, label it clearly.

------------------------------------------------------------------------

# 13. Instructions for GitHub Copilot in VS Code

Paste the following into Copilot Chat after opening this repository.

## Copilot master instruction

You are a senior NVIDIA DeepStream, GStreamer, computer-vision, Python
backend, PostgreSQL, and React engineer. Build this repository according
to this README and the attached internship assignment requirements.

### Rules you must follow

1.  Read this entire README before making changes.
2.  Work in small phases. Do not attempt to generate the complete
    application in one response.
3.  Start by inspecting the current workspace and the actual development
    environment. Report OS, GPU, driver, CUDA/TensorRT if available,
    DeepStream availability, Python, Node.js, PostgreSQL, FFmpeg, and
    Docker versions.
4.  Do not assume that NVIDIA DeepStream is supported on the current
    machine. Identify compatibility constraints and ask for missing
    hardware/environment details before prescribing installation
    commands.
5.  Do not invent model files, model weights, TensorRT engines,
    DeepStream plugins, SDK APIs, or successful test results.
6.  Keep the primary vehicle detector, tracker, secondary vehicle-color
    classifier, and line-crossing analytics as separate, understandable
    pipeline components.
7.  The secondary color classifier must operate on detected vehicle
    crops. If a real compatible model is not available, create a
    documented integration point and explain exactly what
    model/configuration is needed. Never silently replace this
    requirement with a guessed color.
8.  Use NvDCF or SORT for tracking. Explain the actual integration
    chosen and its limitations.
9.  Count each tracked vehicle only once per configured line-crossing
    event policy. Include direction and prevent repeated counts across
    adjacent frames.
10. Keep inference callbacks lightweight. Send events to a queue or
    ZeroMQ and perform database writes outside the streaming callback.
11. Use PostgreSQL, parameterized SQL, environment variables,
    migrations/schema, indexes, error handling, and safe shutdown.
12. Implement a backend API for the React dashboard. Keep the API and
    database logic separate from frontend code.
13. Build a responsive React dashboard with database-backed metrics and
    recent events. Do not leave hard-coded demo values in the production
    data path.
14. Add tests for line crossing, duplicate prevention, event validation,
    database operations, and API aggregation. Clearly identify tests
    that require DeepStream hardware.
15. Provide Windows PowerShell and Linux commands when practical, but do
    not claim a Windows-only setup can run DeepStream if it cannot.
16. Keep `.env` and secrets out of Git. Maintain `.env.example`.
17. Update the README and relevant documentation whenever configuration,
    commands, or architecture change.
18. After each phase, report files created/changed, commands to run,
    expected output, tests performed, known issues, and the exact next
    step.
19. Never say a phase is complete unless its acceptance criteria have
    actually been verified.
20. Ask before making major architecture changes or adding unnecessary
    services.

### Required workflow

**First task:** Do not write application code yet. Inspect the workspace
and environment, compare it with the prerequisites in this README, and
provide: - A concise environment report. - Whether real DeepStream
development is possible on this machine. - Missing prerequisites and
compatibility risks. - The recommended development/deployment
arrangement. - A phase-by-phase implementation plan. - Any information
you need from me.

Then wait for approval before proceeding to Phase 1.

### Phase completion format

At the end of each phase, provide:

-   **Implemented:** What actually works.
-   **Files changed:** Exact paths.
-   **Run commands:** Exact commands for this environment.
-   **Verification:** Tests and observed results.
-   **Limitations:** Anything not implemented or not verified.
-   **Next phase:** The next small task.

------------------------------------------------------------------------

## 14. Suggested Copilot prompts for each phase

Use these one at a time after Copilot has inspected the environment and
you approve the plan.

### Prompt 0 --- Environment audit

"Inspect my machine and repository against the prerequisites in
README.md. Do not modify files. Check OS, NVIDIA GPU and driver,
CUDA/TensorRT, DeepStream, Python, Node.js, PostgreSQL, FFmpeg, Docker,
and VLC availability. Identify supported installation paths and
blockers. Do not guess version compatibility."

### Prompt 1 --- Project foundation

"Implement only the repository foundation and Phase 1 prerequisites that
are valid for my environment. Create the folder structure, `.gitignore`,
`.env.example`, configuration templates, and documentation. Do not
implement fake DeepStream inference. Explain every command and verify
the MediaMTX + FFmpeg RTSP workflow."

### Prompt 2 --- RTSP ingestion

"Implement and test Phase 1. Configure MediaMTX and scripts to publish a
looping MP4 using FFmpeg. Include PowerShell and Linux instructions
where practical. Give me the RTSP URL and exact VLC verification steps.
Do not proceed to DeepStream."

### Prompt 3 --- DeepStream pipeline design

"Before coding Phase 2, inspect the installed DeepStream version and
available sample applications/plugins. Propose the exact pipeline and
compatible model/configuration requirements for `nvstreammux`, primary
`nvinfer`, `nvtracker`, secondary `nvinfer`, and line-crossing
analytics. Identify missing model artifacts. Do not invent model paths
or claim untested compatibility."

### Prompt 4 --- DeepStream implementation

"Implement Phase 2 using the verified DeepStream environment. Add
vehicle detection, NvDCF or SORT tracking, secondary color
classification on vehicle crops, metadata extraction, and line-crossing
event generation. Make configuration external. Add tests for crossing
logic and duplicate prevention. Clearly separate hardware-dependent
tests from unit tests."

### Prompt 5 --- PostgreSQL persistence

"Implement Phase 3. Create PostgreSQL schema/migrations and an
asynchronous event writer. Persist only valid line-crossing events. Add
parameterized database operations, indexes, idempotency protection,
retries/logging, environment-based credentials, and tests. Do not block
the DeepStream streaming callback."

### Prompt 6 --- Backend API

"Implement Phase 4 with the REST endpoints specified in README.md. Add
health, summary, timeseries, and paginated recent-event endpoints. Use
PostgreSQL, validation, safe queries, CORS, consistent response schemas,
and API tests."

### Prompt 7 --- React dashboard

"Implement Phase 5. Build a responsive React dashboard using the backend
API. Display total count, type breakdown, color breakdown, direction
totals, and recent event records. Add loading, empty, and error states
and configurable refresh. Do not use hard-coded values for real
analytics."

### Prompt 8 --- Integration testing and documentation

"Complete Phase 6. Review the whole application against every functional
requirement and acceptance criterion in README.md. Run all tests
possible in this environment, identify hardware-dependent tests, fix
defects, update setup/troubleshooting documentation, and prepare the
walkthrough checklist. Do not claim unverified functionality works."

------------------------------------------------------------------------

## 15. Important scope boundaries and assumptions

-   The assignment does not provide a traffic video, trained
    vehicle-color model, model weights, TensorRT engine, camera
    credentials, or a GPU specification. These must be supplied or
    selected and verified.
-   The assignment names YOLO or TrafficCamNet as examples for the
    primary detector; select a model that is compatible with the
    installed DeepStream release and document its classes and licensing.
-   The assignment requires NvDCF or SORT tracking. Explain which one is
    actually used.
-   The assignment permits `nvdsanalytics` or custom probe functions for
    line crossing.
-   The assignment permits direct database access or ZeroMQ for event
    transfer. A queue-based writer is recommended to keep inference
    callbacks responsive.
-   A FastAPI backend is a recommended design choice for this
    implementation, not an explicit requirement in the assignment.
-   HLS/WebRTC video embedding with bounding boxes is a bonus, not a
    core acceptance requirement.
-   Do not substitute OpenCV-only detection, a mocked detector, or
    static dashboard data for the required real DeepStream pipeline in
    the final submission. Such tools may be used for isolated
    development tests only if clearly labelled.

------------------------------------------------------------------------

## 16. Definition of done

The project is ready for submission only when:

1.  A real RTSP stream is available through MediaMTX.
2.  The DeepStream pipeline performs vehicle detection.
3.  The tracker maintains IDs and prevents duplicate line-crossing
    counts.
4.  A secondary classifier classifies vehicle colors from vehicle crops.
5.  Crossing events include timestamp, vehicle attributes, and
    direction.
6.  PostgreSQL persists the events.
7.  The API returns database-backed analytics.
8.  The React dashboard displays live-updating metrics and recent
    events.
9.  Tests and documentation are complete.
10. The GitHub repository and walkthrough demonstrate the actual working
    system.

**Build incrementally, verify each milestone, and be honest about
anything that is not yet working.**
