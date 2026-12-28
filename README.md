# 🚗 DriveSense AI

An AI-powered real-time Driver Monitoring System that detects drowsiness, yawning, distraction, and unsafe driver behaviour using computer vision.

## 📌 Overview

DriveSense AI is a real-time driver monitoring application designed to improve road safety by continuously analysing the driver's face and behaviour through a webcam or recorded video.

The system uses OpenCV for video processing and MediaPipe Face Mesh for facial landmark detection. These landmarks are used to calculate important driver-monitoring features such as the Eye Aspect Ratio (EAR), Mouth Aspect Ratio (MAR), and head orientation.

When unsafe behaviour is detected, the system updates the dashboard, generates alerts, triggers an audio warning, and records session information for analysis and reporting.


## ✨ Key Features

- 👁️ Real-time face and facial landmark detection
- 😴 Driver drowsiness detection
- 👀 Eye blink detection and blink counting
- 🥱 Yawn detection and yawn counting
- 🧭 Head-pose-based distraction detection
- Mobile phone detection with YOLOv8n
- 📊 Real-time attention score
- 📈 Fatigue monitoring
- 🔊 Audio alarm for critical events
- 🚨 Alert history with severity levels
- 📉 Real-time analytics and monitoring dashboard
- 📄 Session report generation
- 🎥 Support for live camera and recorded video input

## 🧠 How It Works

```
Camera or recorded video
  OpenCV reads each frame
    |-- MediaPipe Face Mesh -> EAR, MAR and head pose -> event detectors
    |                        -> facial metrics and counts -> risk model
    |-- YOLOv8n -> phone detection
  Detection engine -> dashboard, alerts and session reports
```

## Detection Modules

### 👁️ Blink Detection

DriveSense AI calculates the Eye Aspect Ratio (EAR) using eye landmarks.

EAR decreases when the eyes close and increases when the eyes open. This helps the system detect eye blinks and monitor prolonged eye closure.

### 😴 Drowsiness Detection

The system monitors the EAR value over consecutive video frames.

If the driver's eyes remain closed below the configured EAR threshold for a specified number of frames, the driver is classified as drowsy.

**When drowsiness is detected:**

- The driver status is updated
- A warning is displayed on the dashboard
- An audio alarm is triggered
- A critical alert is recorded

### 🥱 Yawn Detection

The system calculates the Mouth Aspect Ratio (MAR) using facial mouth landmarks.

The detector counts one yawn when MAR stays above its threshold for the required number of consecutive frames. MAR must return to or below the threshold before another yawn can count.

### 🧭 Distraction Detection

The detector uses head orientation as a proxy for attention. Looking left or right triggers a warning after 3 seconds. Looking up or down triggers one after 1.5 seconds. Facing forward resets the timer. The timer uses elapsed processing time, so results on recorded video can vary with playback speed.

### Phone detection

YOLOv8n checks the entire frame for a cell phone using `PHONE_CONFIDENCE` in `config.py` (default 0.50). Three consecutive positive frames trigger a phone warning and alarm. A visible passenger phone can also trigger the warning.

### Fatigue, attention and driver risk

The dashboard calculates **attention as 100 minus fatigue**. Active drowsiness adds 70 fatigue points. Each recorded yawn adds 10 points, up to 30 points from yawns. For example, after two yawns, attention is 80 while alert and 10 while drowsy.

The separate driver risk model uses EAR, MAR, head angles, blink count and yawn count to predict a driver state and confidence.

## 🚨 Alert System

Important safety events are stored with:

- Time
- Severity
- Alert message
- Screenshot information, when available

**Alert severity levels:**

| Level | Meaning |
| --- | --- |
| INFO | General system information |
| WARNING | Potentially unsafe behaviour |
| CRITICAL | High-risk driver condition |

**Users can also:**

- View alert history
- Clear alerts
- Export alert logs

## 📄 Session Reports

The report page provides a summary of the monitoring session, including:

- Total blink count
- Total yawn count
- Average fatigue score
- Drowsiness events
- Distraction events
- Average EAR
- Average MAR
- Overall risk level

## 🖥️ Dashboard

The application provides an interactive desktop dashboard with pages for:

- 🏠 Dashboard
- 🎥 Live Monitoring
- 📊 Analytics
- 🚨 Alerts
- 📄 Reports
- ⚙️ Settings
- ❓ Help

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Main programming language |
| OpenCV | Camera handling and video-frame processing |
| MediaPipe Face Mesh | Facial landmark detection |
| Ultralytics YOLOv8n | Phone detection |
| scikit-learn and joblib | Driver risk classification and model loading |
| NumPy | Numerical calculations |
| CustomTkinter | Desktop dashboard user interface |
| Matplotlib | Graphs and analytics |
| Pygame | Audio alarm system |
| Pandas | Data handling and logging |
| ReportLab | Session report generation |
| SQLite | Database management |


## Project structure

| Path | Purpose |
| --- | --- |
| `dashboard_app.py` / `app.py` | Desktop dashboard and OpenCV console entry points |
| `config.py` / `theme.py` | Configuration and dashboard styling |
| `setup_weights.py` | Download or verify YOLOv8n weights |
| `src/engine/` / `src/detection/` | Frame processing, face landmarks and phone detection |
| `src/ml/` | Driver risk model, feature collection and training |
| `src/pages/` / `src/components/` | Dashboard screens and widgets |
| `assets/` / `videos/` | Alarm, local phone detection weights and demo video |
| `tests/` | Console and dashboard smoke tests |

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

## ⚠️ Current Limitations

The current prototype may be affected by:

- Low-light conditions
- Face occlusion
- Extreme head rotation
- Camera position and angle
- Glasses or facial accessories
- Limited system hardware

This project is an academic prototype and is not a replacement for certified vehicle safety systems.

## 🚀 Future Improvements

- Night-time monitoring using infrared cameras
- Improved detection under low-light conditions
- Mobile application integration
- Cloud-based monitoring
- GPS-based safety tracking
- Driver identification
- Vehicle-system integration
- Embedded-device deployment
- Improved model optimisation
- Testing with larger and more diverse datasets


## 👥 Team Contributions

| Team Member | Contribution |
|---|---|
| **FARMAN AHMAD** | Backend development, computer vision modules, detection logic, alerts, reports, and backend–frontend integration |
| **Abida Kulsoom** | Dashboard UI, frontend components, visual design, and interface development |

## 🎓 Project Information

Developed as an ML Internship Project.

## 🙏 Acknowledgements

OpenCV, MediaPipe, Ultralytics, scikit-learn, CustomTkinter and Matplotlib.

<div align="center">

🚗 DriveSense AI
Monitor • Detect • Alert • Improve Road Safety

</div>
