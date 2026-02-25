# Project Name: RoadGuard AI (Civic Infrastructure Auditor)

## 1. Project Overview

RoadGuard AI is an automated, computer-vision-based system designed to continuously monitor and map road infrastructure health. By mounting a mobile device on municipal or regular vehicles, the system captures real-time video, detects surface defects (potholes, severe cracks, waterlogging) using an AI model, and maps their exact GPS coordinates on a centralized web dashboard for civic authorities to prioritize repairs.

## 2. System Architecture

The system follows a distributed edge-to-cloud architecture consisting of three main tiers:

1. **Edge Data Collection (Mobile):** Captures video frames and GPS coordinates.
2. **Inference & API Layer (Backend):** Processes images through the object detection model and stores results.
3. **Visualization Layer (Web):** Displays aggregated data on an interactive map.

## 3. Technology Stack

* **Mobile Application:** React Native (Android targeting)
* **Backend Server:** Python, FastAPI, Uvicorn
* **Machine Learning Model:** Ultralytics YOLOv8
* **Web Dashboard:** React (Web), React-Leaflet (Mapping)
* **Database:** PostgreSQL with PostGIS (via Supabase or Neon free tier)
* **Model Training:** Google Colab (Free T4 GPU), Roboflow (Dataset formatting)

## 4. Module Breakdown

### Module 1: The AI Inference Engine (YOLOv8)

* **Objective:** Detect and classify road anomalies in variable lighting and weather conditions.
* **Classes:** `pothole`, `longitudinal_crack`, `alligator_crack`, `faded_zebra_crossing`.
* **Input:** Compressed `.jpg` frames.
* **Output:** JSON array containing bounding box coordinates `[x_min, y_min, x_max, y_max]`, class labels, and confidence scores.

### Module 2: The Mobile Agent (React Native)

* **Objective:** Run continuously in a vehicle dash-mount, capturing data without user intervention.
* **Key Features:**
* Accesses the native Android camera for continuous frame capture (e.g., 1 frame per second to save bandwidth).
* Accesses native GPS to tag each captured frame with precise Latitude and Longitude.
* Sends `POST` requests with multipart/form-data (image + GPS JSON) to the backend.

### Module 3: The Backend API (Python / FastAPI)

* **Objective:** Serve the YOLOv8 model efficiently and handle incoming data streams from mobile agents.
* **Deployment:** Runs via Uvicorn for high-performance, asynchronous request handling.
* **Core Endpoints:**
* `POST /api/v1/analyze`: Receives the image and GPS data. Passes the image to YOLOv8 in memory. If a defect confidence score is > 60%, it saves the data to the PostgreSQL database.
* `GET /api/v1/defects`: Returns a GeoJSON payload of all confirmed defects for the web dashboard to render.

### Module 4: The Command Center (React Web)

* **Objective:** Visualize the data for civic planners.
* **Key Features:**
* Fetches data from the `GET /api/v1/defects` endpoint.
* Uses Leaflet.js to plot interactive markers on a city map.
* Color-codes markers by severity (e.g., Red = high-confidence, large pothole; Yellow = minor crack).
* Clicking a marker displays the actual image captured by the mobile app.
