import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
try:
    from video_processor import VideoProcessor
    HAS_AI = True
except ImportError:
    from mock_video_processor import MockVideoProcessor as VideoProcessor
    HAS_AI = False

from traffic_controller import TrafficController

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize modules
print(f"Starting System. Mode: {'AI-Powered' if HAS_AI else 'Mock (No Space)'}")
cam1 = VideoProcessor(source=0, cam_id="JUNCTION_1")
cam2 = VideoProcessor(source=0, cam_id="JUNCTION_2")

processors = {"JUNCTION_1": cam1, "JUNCTION_2": cam2}
controller = TrafficController()

# Main state dictionary holding latest stats
system_state = {
    "sensordata": {"JUNCTION_1": {}, "JUNCTION_2": {}},
    "signal": {}
}


async def process_feeds():
    while True:
        for cam_id, processor in processors.items():
            if processor:
                frame_bytes, stats = processor.process_frame()
                if stats:
                    system_state["sensordata"][cam_id] = stats
                    # For video stream clients
                    system_state[f"frame_{cam_id}"] = frame_bytes
        
        # Calculate traffic logic
        signal_state = controller.execute_logic(system_state["sensordata"])
        system_state["signal"] = signal_state
        
        # Adjust processing speed
        await asyncio.sleep(0.1)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(process_feeds())

@app.websocket("/ws/stats")
async def websocket_stats(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Send latest stats (omitting heavy frames)
            payload = {
                "signal": system_state["signal"],
                "data": system_state["sensordata"]
            }
            await websocket.send_json(payload)
            await asyncio.sleep(1) # send updates every second
    except WebSocketDisconnect:
        print("Stats Client disconnected")

@app.websocket("/ws/video/{cam_id}")
async def websocket_video(websocket: WebSocket, cam_id: str):
    await websocket.accept()
    try:
        while True:
            frame_key = f"frame_{cam_id}"
            if frame_key in system_state and system_state[frame_key]:
                await websocket.send_bytes(system_state[frame_key])
            await asyncio.sleep(0.05) # ~20 FPS
    except WebSocketDisconnect:
        print(f"Video {cam_id} Client disconnected")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
