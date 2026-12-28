# 🚗 DriveSense AI

An AI-powered real-time Driver Monitoring System that detects drowsiness, yawning, distraction, and unsafe driver behaviour using computer vision.

## 📌 Overview

DriveSense AI is a real-time driver monitoring application designed to improve road safety by continuously analysing the driver's face and behaviour through a webcam or recorded video.

The system uses OpenCV for video processing and MediaPipe Face Mesh for facial landmark detection. These landmarks are used to calculate important driver-monitoring features such as the Eye Aspect Ratio (EAR), Mouth Aspect Ratio (MAR), and head orientation.

When unsafe behaviour is detected, the system updates the dashboard, generates alerts, triggers an audio warning, and records session information for analysis and reporting.


## ✨ Key Features:

-👁️ Real-time face and facial landmark detection
-😴 Driver drowsiness detection
-👀 Eye blink detection and blink counting
-🥱 Yawn detection and yawn counting
-🧭 Head-pose-based distraction detection
-📊 Real-time attention score
-📈 Fatigue monitoring
-🔊 Audio alarm for critical events
-🚨 Alert history with severity levels
-📉 Real-time analytics and monitoring dashboard
-📄 Session report generation
-🎥 Support for live camera and recorded video input

## 🧠 How It Works

```
Camera / Recorded Video
            │
            ▼
        OpenCV
            │
            ▼
MediaPipe Face Mesh
            │
            ▼
Facial Landmarks
            │
            ▼
Feature Extraction
(EAR, MAR, Head Pose)
            │
            ▼
Detection Engine
            │
            ▼
Driver Monitoring Result
            │
     ┌──────┼──────┐
     ▼      ▼      ▼
Dashboard  Alerts  Reports
```

## 🔍 Detection Modules

### 👁️ Blink Detection

DriveSense AI calculates the Eye Aspect Ratio (EAR) using eye landmarks.

EAR decreases when the eyes close and increases when the eyes open. This helps the system detect eye blinks and monitor prolonged eye closure.

### 😴 Drowsiness Detection

The system monitors the EAR value over consecutive video frames.

If the driver's eyes remain closed below the configured EAR threshold for a specified number of frames, the driver is classified as drowsy.

**When drowsiness is detected:**

-The driver status is updated
-A warning is displayed on the dashboard
-An audio alarm is triggered
-A critical alert is recorded

### 🥱 Yawn Detection

The system calculates the Mouth Aspect Ratio (MAR) using facial mouth landmarks.

When the mouth opening exceeds the configured threshold, a yawn is detected and the yawn count is updated.

### 🧭 Distraction Detection

DriveSense AI uses facial landmarks and head-pose estimation to determine whether the driver is looking away from the road.

If the driver's head remains turned away for longer than the configured duration, the system generates a distraction warning.

### 📊 Attention Score

The attention score represents the driver's current attentiveness.

-The score starts at 100
-Unsafe behaviour decreases the score
-Normal behaviour gradually restores the score
-Warning and danger levels are displayed on the dashboard

### 📈 Fatigue Score

The fatigue score provides an estimate of the driver's fatigue level using detected indicators such as:

-Drowsiness
-Yawning

The score is displayed on the dashboard to help monitor the driver's condition during a session.

## 🚨 Alert System

Important safety events are stored with:

-Time
-Severity
-Alert message
-Screenshot information, when available

**Alert severity levels:**

Level Meaning

🟢 INFO	General system information

🟠 WARNING	Potentially unsafe behaviour

🔴 CRITICAL	High-risk driver condition

**Users can also:**

-View alert history
-Clear alerts
-Export alert logs

## 📄 Session Reports

The report page provides a summary of the monitoring session, including:

-Total blink count 
-Total yawn count 
-Average fatigue score 
-Drowsiness events 
-Distraction events 
-Average EAR 
-Average MAR 
-Overall risk level 

## 🖥️ Dashboard

The application provides an interactive desktop dashboard with pages for:

-🏠 Dashboard
-🎥 Live Monitoring
-📊 Analytics
-🚨 Alerts
-📄 Reports
-⚙️ Settings
-❓ Help

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Main programming language |
| OpenCV | Camera handling and video-frame processing |
| MediaPipe Face Mesh | Facial landmark detection |
| NumPy | Numerical calculations |
| CustomTkinter | Desktop dashboard user interface |
| Matplotlib | Graphs and analytics |
| Pygame | Audio alarm system |
| Pandas | Data handling and logging |
| ReportLab | Session report generation |
| SQLite | Database management |


<details>
<summary><strong>📁 Project Structure</strong></summary>

```text
DriveSense-AI/
│
├── app.py
├── dashboard_app.py
├── config.py
├── theme.py
├── requirements.txt
├── README.md
├── LICENSE
├── create_alarm.py
│
├── assets/
│ ├── fonts/
│ ├── icons/
│ ├── images/
│ ├── alarm.wav
│ └── logo.png
│
├── data/
│ ├── drivesense.db
│ ├── ml_features.csv
│ └── settings.json
│
├── src/
│ ├── alerts/
│ │ ├── init.py
│ │ ├── alarm.py
│ │ └── alert_system.py
│ │
│ ├── blink/
│ │ ├── init.py
│ │ └── blink_detector.py
│ │
│ ├── camera/
│ │ ├── init.py
│ │ └── camera.py
│ │
│ ├── components/
│ │ ├── cards/
│ │ │ ├── action_panel.py
│ │ │ ├── alert_card.py
│ │ │ ├── alert_history_card.py
│ │ │ ├── camera_card.py
│ │ │ ├── detection_card.py
│ │ │ ├── driver_card.py
│ │ │ ├── driver_status_card.py
│ │ │ ├── gauge_card.py
│ │ │ ├── graph_card.py
│ │ │ ├── metric_card.py
│ │ │ ├── small_card.py
│ │ │ ├── system_status_card.py
│ │ │ └── trip_card.py
│ │ │
│ │ ├── charts/
│ │ │ └── attention_graph.py
│ │ │
│ │ ├── layout/
│ │ │ ├── init.py
│ │ │ ├── camera_panel.py
│ │ │ ├── content_area.py
│ │ │ ├── gauge_row.py
│ │ │ ├── right_panel.py
│ │ │ └── small_metrics_row.py
│ │ │
│ │ ├── rows/
│ │ │ ├── bottom_row.py
│ │ │ ├── graph_row.py
│ │ │ ├── middle_row.py
│ │ │ └── top_row.py
│ │ │
│ │ ├── widgets/
│ │ │ ├── circular_gauge.py
│ │ │ ├── navbar.py
│ │ │ └── sidebar.py
│ │ │
│ │ └── init.py
│ │
│ ├── database/
│ │ ├── init.py
│ │ ├── database.py
│ │ └── models.py
│ │
│ ├── detection/
│ │ ├── init.py
│ │ ├── face_detector.py
│ │ └── phone_detector.py
│ │
│ ├── distraction/
│ │ ├── init.py
│ │ └── distraction_detector.py
│ │
│ ├── drowsiness/
│ │ ├── init.py
│ │ └── drowsiness_detector.py
│ │
│ ├── engine/
│ │ ├── init.py
│ │ ├── detection_engine.py
│ │ └── detection_result.py
│ │
│ ├── head_pose/
│ │ ├── init.py
│ │ └── head_pose_estimator.py
│ │
│ ├── logger/
│ │ ├── init.py
│ │ └── session_logger.py
│ │
│ ├── ml/
│ │ ├── models/
│ │ ├── init.py
│ │ ├── driver_risk_model.py
│ │ ├── feature_collector.py
│ │ └── train_model.py
│ │
│ ├── pages/
│ │ ├── init.py
│ │ ├── alerts.py
│ │ ├── analytics.py
│ │ ├── dashboard.py
│ │ ├── dashboard_page.py
│ │ ├── help.py
│ │ ├── live_monitoring.py
│ │ ├── reports.py
│ │ └── settings.py
│ │
│ ├── reports/
│ │ ├── init.py
│ │ └── report_generator.py
│ │
│ ├── scoring/
│ │ ├── init.py
│ │ └── fatigue_score.py
│ │
│ ├── settings/
│ │ ├── init.py
│ │ └── settings_manager.py
│ │
│ ├── ui/
│ │
│ ├── utils/
│ │ ├── init.py
│ │ ├── eye_utils.py
│ │ ├── screenshot_manager.py
│ │ └── video_writer.py
│ │
│ ├── yawn/
│ │ ├── init.py
│ │ └── yawn_detector.py
│ │
│ └── init.py
│
├── alerts/
├── logs/
├── outputs/
├── reports/
└── pycache/
```
</details>

## ⚙️ Installation

### Windows 11 and VS Code

Use 64-bit Python 3.12 with Tcl/Tk and pip. The tested interpreter was Python 3.12.4. Open the repository root in VS Code and use its PowerShell terminal. For a new environment, run

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pip check
```

If you already have a working environment, keep it intact. To test a fresh installation alongside it, create a separate folder with `py -3.12 -m venv .venv` and use `.venv\Scripts\python.exe` for the remaining commands. Choose `venv\Scripts\python.exe` in **Python → Select Interpreter**. The explicit commands work without activating PowerShell scripts.

### Required files

- Keep the tracked `src/ml/models/driver_risk_model.pkl` and `assets/alarm.wav`. Only load trusted model files. No training step is required.
- Run `.\venv\Scripts\python.exe setup_weights.py` from the project root to download the official YOLOv8n weights to `assets/models/yolov8n.pt`. The installer checks SHA-256 and leaves existing files intact. Existing installations can also use `..\assets\models\yolov8n.pt`. These weights are outside version control. Supply them before offline use.
- No environment file, API key, Node.js, web server or separate database service is required. The desktop dashboard runs the detection engine in the same Python process.

## ▶️ Run the Project

From the repository root, start the dashboard with

```powershell
.\venv\Scripts\python.exe dashboard_app.py
```

The dashboard tries the camera ID saved in Settings. If it fails, dismiss the warning and open **Live Monitoring**. Select a readable recorded video or retry **Live Camera** after checking Windows camera permissions, closing other camera apps and saving the correct ID. Select `videos/demo.mp4` for a 10-second static playback test made from `phone_test_frame.jpg`. It checks video input and face inference. Use a consented motion recording to test blinks, yawns or changes in pose. **Generate Report** saves a PDF in `reports` once face samples exist.

For the separate OpenCV console monitor, run `.\venv\Scripts\python.exe app.py`. Choose 1 for camera 0 or 2 for a video and enter the path without quotation marks. Press Q in the preview to finish. Check `outputs` for video, `logs` for CSV and `reports` for the PDF. Treat recordings and alert screenshots as private.

### Troubleshooting and smoke tests

- For a missing `mediapipe.solutions` or import failure, verify the selected interpreter and reinstall the requirements in a clean Python 3.12 environment. The Windows setup uses MediaPipe 0.10.21 for FaceMesh with NumPy 1.26.4, SciPy 1.16.3 and OpenCV 4.11. Install these together from the requirements file.
- For mixer initialization errors, enable a working Windows playback device. Test Alarm plays for up to one second.
- From an interactive desktop with the weights installed, run `.\venv\Scripts\python.exe -m unittest discover -s tests -v`. The tests use the bundled demo and temporary clips derived from `phone_test_frame.jpg`, open windows and verify inference, navigation and exports. They do not validate camera hardware, audible output or detection accuracy.

### Tracking and calibration

Start with the camera steady, both eyes visible and your head facing naturally forward. The camera status shows **Tracking** while the default thresholds apply. After 24 stable, near-forward samples with open eyes, **Calibrated** means the monitor has applied a bounded pose offset and personalized eye-closure threshold. Opening a new source restarts calibration. The classifier still receives the original measured ratios, pose and counters.

| Status | Meaning and action |
|---|---|
| Low light | The face detector is trying brightness and local contrast correction. Add diffuse lighting if the image is noisy. |
| No face | Move into view and check camera placement. |
| Check visibility | Check for glare, blocked eyes or a cropped face. |
| Pose unavailable | Return to a near-forward position and adjust the camera angle. |
| Offline | The video has ended or the capture is unavailable. Choose another input. |

When tracking is unavailable, the dashboard clears live facial scores and excludes those frames from history. Phone checks remain independent. The status labels reflect visibility checks. The dashboard averages the last eight probabilities for the same displayed ML class and shows the median of up to five recent eye ratios. Both windows clear on tracking loss. The confidence average restarts on class changes. After a gap, facial readings return after three consecutive valid frames or immediately for a drowsiness or distraction alert. These display filters do not change alarms, predictions or report samples.

### Performance checks

Run `.\venv\Scripts\python.exe -m tests.benchmark_monitoring --cycles 3` to test the bundled clip. Each cycle excludes the first 10 frames and measures the remaining 110. The command reports engine throughput, CPU time per frame across cores, usable face frames, YOLO calls and process memory. It disables sound and screenshots. Dashboard FPS includes display processing and may be lower.

The dashboard processes one frame at a time on a worker and updates widgets on the UI thread. The phone detector can skip one nearly unchanged frame when the last inference exceeded 33 ms and began less than 150 ms ago. A candidate or significant scene change triggers a check. Video distraction timers use playback timestamps derived from the frame count and source FPS.

### Measured changes on Windows

These are engine measurements on one machine with Python 3.12.4, the same weights and the same static demo. The baseline was `f7991a4`. Three separate playback cycles per revision used 10 warm-up frames and 110 measured frames each. Values below are medians. CPU time sums work across cores. Memory is the process working set at the end of a cycle.

| Metric | Baseline | Updated |
|---|---:|---:|
| Throughput, frames/s | 11.32 | 20.82 |
| CPU milliseconds per frame | 701.3 | 381.5 |
| YOLO calls per 110 frames | 110 | 62 |
| Usable face samples per 110 frames | 110 | 110 |
| Working set, MiB | 575.0 | 578.1 |

Throughput varied from 11.07 to 12.55 FPS before and 19.63 to 23.23 FPS after in this comparison. The static clip favors quiet-frame skipping. The gain may be smaller on moving footage. An earlier development run processed 2,400 frames over 20 open/play/close cycles with no failed reads.

FaceMesh returned landmarks at 9 of 11 simulated brightness levels, up from 7 on the same image. At 3% pixel intensity the visibility check rejected the recovered landmarks. At 1% and on black input there was no mesh. On a separate 22-second webcam run, 23 frames used default thresholds, 277 used calibrated thresholds and 130 failed visibility checks. No ground-truth annotations were available to measure false alerts or driving accuracy.

## ⚠️ Current Limitations

- Dim images can still lose details. A visible-light camera cannot recover a face in total darkness.
- Glare, facial accessories and occlusion may invalidate landmarks or pass the checks undetected. This system does not identify glasses.
- Extreme head turns may interrupt tracking. Calibration can compensate for small mounting offsets only.
- Frame-based eye closure and yawn timing vary with throughput. Adaptive phone sampling can delay the first observation by one frame.
- Static-clip tests do not establish accuracy during driving, across drivers or under different lighting.

This project is an academic prototype and is not a replacement for certified vehicle safety systems.

## 🚀 Future Improvements

- Night-time monitoring using infrared cameras
- Validation under varied night-time lighting and glare
- Mobile application integration
- Cloud-based monitoring
- GPS-based safety tracking
- Driver identification
- Vehicle-system integration
- Embedded-device deployment
- Further model optimisation for low-power hardware
- Testing with larger and more diverse datasets


## 👥 Team Contributions

| Team Member | Contribution |
|---|---|
| **FARMAN AHMAD** | Backend development, computer vision modules, detection logic, alerts, reports, and backend–frontend integration |
| **Abida Kulsoom** | Dashboard UI, frontend components, visual design, and interface development |

🎓 Project Information

Developed as an ML Internship Project.

## 🙏 Acknowledgements

OpenCV 
MediaPipe 
CustomTkinter 
Matplotlib 

<div align="center">

🚗 DriveSense AI
Monitor • Detect • Alert • Improve Road Safety

</div>
