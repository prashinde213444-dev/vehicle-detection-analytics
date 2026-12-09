# 🚗 Real-Time Vehicle Detection & Analytics Pipeline

## 📌 Project Overview

The **Vehicle Detection & Analytics Pipeline** is a computer vision-based project designed to detect vehicles from traffic video streams and analyze their characteristics.

The system uses ONNX-based machine learning models to perform vehicle detection and vehicle colour classification. It integrates video streaming, an inference worker, backend API, dashboard, and PostgreSQL database using Docker Compose.

The project processes traffic video streams, identifies vehicles, classifies their colours, and stores detection events for monitoring and analysis.

## 🎯 Project Objectives

- Detect vehicles from traffic video streams.
- Identify vehicle types and colours.
- Process video streams through an inference pipeline.
- Store vehicle detection events in PostgreSQL.
- Monitor vehicle activity through a dashboard.
- Integrate multiple services using Docker Compose.

## ✨ Key Features

- **Vehicle Detection:** Detects vehicles from traffic video streams using ONNX-based models.
- **Vehicle Colour Classification:** Identifies the predicted colour of detected vehicles.
- **Video Streaming:** Uses MediaMTX for video streaming integration.
- **Inference Processing:** Processes video frames through an inference worker.
- **Event Storage:** Stores vehicle detection events in PostgreSQL.
- **Backend API:** Connects the detection pipeline with the database and dashboard.
- **Dashboard Monitoring:** Displays vehicle detection events and analytics.
- **Docker Integration:** Runs project services using Docker Compose.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend and inference processing |
| ONNX | Machine learning model inference |
| Docker | Application containerization |
| Docker Compose | Managing multiple services |
| PostgreSQL | Database management |
| MediaMTX | Video streaming |
| REST API | Backend communication |
| Dashboard | Vehicle event monitoring |

## 🏗️ System Architecture

The project consists of multiple integrated services:

1. **Video Publisher:** Provides traffic video input to the streaming pipeline.
2. **MediaMTX:** Handles video streaming.
3. **Inference Worker:** Processes video frames and performs vehicle detection and colour classification using ONNX models.
4. **Backend API:** Handles communication between the inference pipeline, database, and dashboard.
5. **PostgreSQL Database:** Stores vehicle detection events and related information.
6. **Dashboard:** Displays vehicle detection results for monitoring and analysis.
7. **Docker Compose:** Manages the different project services.

## ⚙️ How the Project Works

1. Traffic video is provided to the video streaming pipeline.
2. MediaMTX handles the video stream.
3. The inference worker processes the video frames.
4. ONNX-based models detect vehicles and predict their colours.
5. Detection information and confidence values are sent to the backend API.
6. The API stores vehicle event information in PostgreSQL.
7. The dashboard displays the incoming and outgoing vehicle detection events.

## 🚀 Installation & Setup

### Prerequisites

Make sure the following tools are installed:

- Python
- Docker Desktop
- Docker Compose
- PostgreSQL
- Visual Studio Code
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/prashinde213444-dev/vehicle-detection-analytics.git
```

### Step 2: Navigate to Project Folder

```bash
cd vehicle-detection-analytics
```

### Step 3: Open the Project

```bash
code .
```

### Step 4: Configure Environment

Configure the required environment variables and database settings according to the project configuration.

Do not upload passwords, API keys, or other sensitive credentials to GitHub.

### Step 5: Run the Project

If the project includes a Docker Compose configuration file, start the services using:

```bash
docker compose up -d --build
```

### Step 6: Check Running Containers

```bash
docker compose ps
```

### Step 7: View Container Logs

```bash
docker compose logs -f
```

**Note:** Follow the project's configuration files for the exact environment variables, service ports, and setup requirements.

## 📊 Project Output

The system provides:

- Vehicle detection results.
- Predicted vehicle colours.
- Detection confidence values.
- Vehicle event records.
- Incoming and outgoing vehicle event monitoring through the dashboard.

## 💡 Applications

- Traffic monitoring systems.
- Smart city applications.
- Vehicle analytics.
- Intelligent transportation systems.
- Computer vision-based traffic analysis.

## 🔮 Future Scope

- Vehicle number plate recognition (ANPR).
- Vehicle speed estimation.
- Vehicle counting and traffic density analysis.
- Advanced traffic analytics.
- Real-time alert and notification system.
- Improved detection accuracy.

## 👨‍💻 Author

**Prasad Shinde**

- GitHub: https://github.com/prashinde213444-dev
- LinkedIn: https://www.linkedin.com/in/prasad-shinde-744ab53a4/

## ⭐ Conclusion

This project demonstrates the practical implementation of computer vision and machine learning inference in a vehicle analytics pipeline.

By integrating Python, ONNX, Docker Compose, PostgreSQL, and video streaming, the system provides a structured approach to vehicle detection, colour classification, event storage, and dashboard-based monitoring.
