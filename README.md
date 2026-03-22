# SMC Traffic Management System

A prototype density-based traffic management system powered by AI and WebSockets.

## Architecture

- **Backend**: Python, FastAPI, OpenCV, YOLOv8
- **Frontend**: React, Vite, TailwindCSS

## Features

- **Density-Based Signal Control**: Dynamically adjusts green light time based on YOLOv8 vehicle density detection.
- **Emergency Vehicle Override**: Simulates emergency vehicle detection to override normal traffic flow.
- **Anomaly Detection**:
  - Detects illegal parking in specific camera zones.
  - Detects hawker/encroachment if persons are detected in roadside zones.
- **Real-Time Dashboard**: React dashboard connected via WebSockets to stream annotated video frames and alerts.

## Running the System

### 1. Start the Backend

Open a terminal in the `backend` directory:
```bash
cd backend
.\venv\Scripts\Activate
python main.py
```
> The backend server will start on `http://localhost:8000` (API & WebSockets)

### 2. Start the Frontend

Open a terminal in the `frontend` directory:
```bash
cd frontend
npm run dev
```
> The frontend dashboard will start on `http://localhost:5173`

Open `http://localhost:5173` in your browser. The system will automatically connect, start processing the webcam (or mock videos), and display the analytics and alerts in real-time.

### Stopping the System

To stop all background processes (FastAPI and Vite) at once:
1. Double-click the `stop_servers.bat` file in the project root.
2. Or run `taskkill /f /im python.exe /t` and `taskkill /f /im node.exe /t` in your terminal.
