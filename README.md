<h1 align="center">🚁 Voice, Gesture & QR Based Intelligent Drone Control System</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python">
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-green?style=for-the-badge&logo=opencv">
  <img src="https://img.shields.io/badge/MediaPipe-Hand%20Tracking-orange?style=for-the-badge">
  <img src="https://img.shields.io/badge/MAVLink-Drone%20Communication-red?style=for-the-badge">
  <img src="https://img.shields.io/badge/Mission%20Planner-ArduPilot-blueviolet?style=for-the-badge">
</p>

---

# 🚀 Project Overview

An intelligent drone control system that combines:

🎤 Voice Commands

✋ Hand Gesture Recognition

📱 QR Code Mission Planning

🛰️ MAVLink Communication

🔊 Text-to-Speech Feedback

🌍 Autonomous Navigation

📊 Environmental Monitoring

This project enables users to control drones using natural human interactions while supporting autonomous mission execution.

---

# 🌟 Key Features

### 🎤 Voice Controlled Drone

Control the drone using simple voice commands.

Examples:

- Action
- Manual
- Mission
- Stop
- Complete
- Land

---

### ✋ Gesture Controlled Flight

Control movement using hand gestures detected through MediaPipe.

| Gesture | Action |
|----------|----------|
| Closed Fist | Hover |
| 1 Finger | Move Up |
| 2 Fingers | Move Down |
| 3 Fingers | Move Forward |
| 4 Fingers | Move Backward |
| 5 Fingers | Move Left |

---

### 📱 QR Mission Planning

Show a QR code containing:

```text
Latitude,Longitude,Altitude
```

Example:

```text
28.6139,77.2090,30
```

The drone automatically:

- Reads waypoint
- Navigates autonomously
- Generates environmental report
- Waits for next command

---

### 🌍 Environmental Monitoring

At every waypoint the system reports:

- Temperature
- CO₂ Levels
- Heat Index
- Sound Levels

---

### 🔊 Voice Feedback

The drone speaks:

- Mission Status
- Waypoint Reached
- Environmental Report
- Return Home Status
- Landing Status

---

# 🏗️ System Architecture

```text
                User
                  │
     ┌────────────┼────────────┐
     │            │            │
 Voice       Gestures       QR Code
     │            │            │
     └────────────┼────────────┘
                  │
                  ▼
         Python Controller
                  │
                  ▼
            MAVLink API
                  │
                  ▼
      Mission Planner / SITL
                  │
                  ▼
               Drone
```

---

# 📦 Technologies Used

### Programming

- Python

### Computer Vision

- OpenCV
- MediaPipe

### Speech Processing

- SpeechRecognition
- PyAudio
- pyttsx3

### Drone Communication

- MAVLink
- PyMAVLink

### Simulation

- Mission Planner
- ArduPilot SITL

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/drone-project.git

cd drone-project
```

---

## Install Dependencies

```bash
pip install pymavlink

pip install opencv-python

pip install mediapipe

pip install SpeechRecognition

pip install pyttsx3

pip install keyboard

pip install pyaudio
```

---

# 🚁 Running With Mission Planner

## Step 1

Install Mission Planner.

Download:

https://missionplanner.org

---

## Step 2

Launch SITL.

Mission Planner →

```text
Simulation
      ↓
Multirotor
      ↓
Quadcopter
      ↓
Start
```

---

## Step 3

Verify MAVLink Connection

Default connection:

```python
127.0.0.1:5762
```

---

## Step 4

Run Python Program

```bash
python drone_controller.py
```

---

## Step 5

Automatic Startup

Drone will:

```text
Connect
↓
Arm
↓
Takeoff
↓
Wait For Commands
```

---

# 🎤 Voice Commands

| Command | Function |
|----------|----------|
| action | Start Gesture Mode |
| manual | Start Manual Mode |
| mission | Start QR Mission Mode |
| stop | Stop Current Mode |
| complete | Return Home |
| land | Land Drone |

---

# ✋ Gesture Commands

| Gesture | Action |
|----------|----------|
| Fist | Hover |
| 1 Finger | Ascend |
| 2 Fingers | Descend |
| 3 Fingers | Forward |
| 4 Fingers | Backward |
| 5 Fingers | Left |

---

# ⌨️ Manual Keyboard Commands

| Key | Action |
|------|---------|
| U | Up |
| D | Down |
| L | Left |
| R | Right |
| F | Forward |
| B | Backward |

---

# 📱 Mission Workflow

```text
User Says Mission
        ↓
QR Scanner Opens
        ↓
Waypoint Read
        ↓
Drone Navigates
        ↓
Environment Analysis
        ↓
Voice Report
        ↓
Wait For:
Complete / Land
```

---

# 🐍 How Python Controls The Drone

The Python application:

### Connects

```python
master = mavutil.mavlink_connection(...)
```

### Arms

```python
master.arducopter_arm()
```

### Takes Off

```python
MAV_CMD_NAV_TAKEOFF
```

### Navigates

```python
set_position_target_global_int_send()
```

### Lands

```python
MAV_CMD_NAV_LAND
```

All communication happens through MAVLink.

---

# 🌎 Real World Applications

## Smart Agriculture

- Crop Monitoring
- Irrigation Analysis
- Disease Detection

---

## Disaster Management

- Search & Rescue
- Flood Assessment
- Earthquake Survey

---

## Defense & Security

- Border Surveillance
- Reconnaissance
- Area Monitoring

---

## Environmental Research

- Air Quality Monitoring
- Noise Analysis
- Heat Mapping

---

## Industrial Inspection

- Solar Farms
- Wind Turbines
- Pipelines
- Power Lines

---

# 🚁 Deploying On A Real Drone

### Flight Controller

- Pixhawk 6C
- Cube Orange

### Companion Computer

- Raspberry Pi 5
- NVIDIA Jetson Nano

### GPS

- Here3 GPS

### Telemetry

- 433 MHz Telemetry

### Camera

- Raspberry Pi Camera
- USB Camera

---

# Real Drone Architecture

```text
Camera
   │
   ▼
Raspberry Pi
   │
Python Program
   │
MAVLink
   │
Pixhawk
   │
ESC
   │
Motors
```

---

# 🔮 Future Improvements

### AI Object Detection

- YOLOv8
- Human Detection
- Vehicle Detection

### Obstacle Avoidance

- LiDAR
- Ultrasonic Sensors
- Depth Cameras

### Real Sensors

Replace simulated data with:

- DHT22
- MQ135
- Sound Sensors

### Cloud Dashboard

- Real-Time Monitoring
- Drone Analytics
- Mission History

---

# 📸 Screenshots

Add screenshots here:

```text
screenshots/
├── mission_mode.png
├── gesture_control.png
├── qr_scan.png
├── mission_planner.png
```

---

# 🎥 Demo Video

Add project demo video here.

Example:

https://youtube.com/your-demo-video

---



## 🚁 Running With Mission Planner

### Step 1: Install Mission Planner

Download and install Mission Planner:

```html
https://missionplanner.org
```

---

### Step 2: Launch ArduPilot SITL Simulation

Open Mission Planner and start the simulator:

```text
SIMULATION
      ↓
Multirotor
      ↓
Quadcopter
      ↓
Start
```

Wait for the simulation environment to load completely.

---

### Step 3: Connect Mission Planner

Select:

```text
Connection Type : TCP
Port            : 5760
```

Click:

```text
CONNECT
```

---

### Step 4: Wait For Complete Initialization ⚠️

Do NOT start the Python controller immediately.

Before running the code, verify:

✅ Mission Planner is connected successfully

✅ GPS data is available

✅ HUD values are updating

✅ MAVLink communication is stable

✅ Vehicle status displays:

```text
Ready To Arm
```

or

```text
GPS: 3D Fix
```

✅ No critical red warning messages remain on the control screen

---

### Example

❌ Do NOT run the Python code when:

```text
DISARMED
EKF ERROR
GPS INITIALIZING
COMPASS NOT READY
```

These messages indicate the simulator is still initializing.

Wait until initialization is complete.

---

### Step 5: Verify MAVLink Port

The Python program connects using:

```python
SITL_ADDR = "127.0.0.1"
SITL_PORT = 5762
```

Ensure the simulator is exposing:

```text
127.0.0.1:5762
```

for external MAVLink clients.

---

### Step 6: Start The Python Controller

After all initialization checks pass:

```bash
python voice_gesture_qr_drone_controller.py
```

---

### Step 7: Automatic Startup Sequence

The system will automatically:

```text
Connect To MAVLink
        ↓
Wait For Heartbeat
        ↓
Switch To GUIDED Mode
        ↓
Arm Drone
        ↓
Takeoff
        ↓
Initialize Voice Control
        ↓
Wait For User Commands
```

---

### Step 8: Verify Successful Connection

Expected output:

```text
[DRONE] Connecting tcp:127.0.0.1:5762

[DRONE] Connected

Drone armed and ready for your commands.

Voice control ready.

===== VOICE DRONE CONTROLLER READY =====
```

---

### Correct Workflow

```text
Install Mission Planner
        ↓
Launch SITL
        ↓
Connect Mission Planner
        ↓
Wait Until Ready To Arm
        ↓
Ensure No Critical Red Warnings
        ↓
Run Python Controller
        ↓
Automatic Takeoff
        ↓
Voice / Gesture / QR Control
```

⚠️ Starting the Python controller before Mission Planner has completed initialization may result in:

* Heartbeat Timeout
* GPS Errors
* Arming Failures
* GUIDED Mode Errors
* MAVLink Connection Issues
# 👨‍💻 Author

### Krish Jhunjhunwala

AI Enthusiast • Drone Developer • Software Engineer

GitHub:
https://github.com/krishjhunjhunwala

LinkedIn:
https://www.linkedin.com/in/krish-jhunjhunwala-69524b351/

Instagram:
https://www.instagram.com/jjwal_akrish/

---
<h3 align="center"> ⭐ If you like this project, don't forget to star the repository ⭐ </h3>
