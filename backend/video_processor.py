import cv2
import time
import numpy as np
from ultralytics import YOLO

class VideoProcessor:
    def __init__(self, source=0, cam_id="CAM_01"):
        # Load the YOLOv8 model - using 'yolov8n.pt' for fast inference
        self.model = YOLO('yolov8n.pt')
        self.source = source
        self.cam_id = cam_id
        self.cap = cv2.VideoCapture(self.source)
        
        # Traffic classes based on COCO dataset
        # 2: car, 3: motorcycle, 5: bus, 7: truck
        self.vehicle_classes = [2, 3, 5, 7]
        self.person_class = [0]
        
        self.density = 0
        self.alerts = []
        
        # Define regions for illegal parking and encrochment (dummy logic for prototype)
        self.parking_zone = (100, 100, 300, 300) # x1, y1, x2, y2
        self.encroachment_zone = (400, 100, 600, 300)
        
        # Track stationary vehicles for parking
        self.tracked_vehicles = {}
    
    def calculate_density(self, detections):
        count = sum(1 for d in detections if int(d.cls) in self.vehicle_classes)
        # Assuming max capacity is 50 for density calculation
        self.density = min(100, int((count / 50) * 100))
        return count

    def detect_emergency_vehicles(self, frame):
        # In a real system, you'd train YOLO on emergency vehicles or use color/siren detection.
        # For prototype, we'll occasionally simulate an emergency vehicle randomly, or if a specific object is seen.
        # Here we just inject a dummy check.
        if np.random.rand() > 0.995:
            self.alerts.append({
                "type": "emergency",
                "message": f"Emergency vehicle detected on {self.cam_id}",
                "time": time.strftime("%I:%M %p")
            })

    def process_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            # Loop video if it's a file
            if isinstance(self.source, str):
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
            if not ret:
                return None, None
            
        # Resize for faster processing
        frame = cv2.resize(frame, (640, 480))
        
        # Run YOLO inference
        results = self.model(frame, verbose=False)
        boxes = results[0].boxes
        
        # Calculate Density
        vehicle_count = self.calculate_density(boxes)
        
        # Draw Zones
        cv2.rectangle(frame, (self.parking_zone[0], self.parking_zone[1]), (self.parking_zone[2], self.parking_zone[3]), (0, 0, 255), 2)
        cv2.putText(frame, "No Parking", (self.parking_zone[0], self.parking_zone[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
        
        cv2.rectangle(frame, (self.encroachment_zone[0], self.encroachment_zone[1]), (self.encroachment_zone[2], self.encroachment_zone[3]), (0, 165, 255), 2)
        cv2.putText(frame, "No Hawkers", (self.encroachment_zone[0], self.encroachment_zone[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 1)

        people_in_encroachment = 0
        
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            
            if conf > 0.5:
                # Draw vehicle boxes
                if cls_id in self.vehicle_classes:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                    
                    # Check illegal parking (center of box inside zone)
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    if self.parking_zone[0] < cx < self.parking_zone[2] and self.parking_zone[1] < cy < self.parking_zone[3]:
                        if np.random.rand() > 0.95:  # Simulate violation if vehicle stays in zone (simplified)
                            self.alerts.append({
                                "type": "parking",
                                "message": f"Illegal parking detected on {self.cam_id}",
                                "time": time.strftime("%I:%M %p")
                            })

                # Draw people boxes & check encroachment
                elif cls_id in self.person_class:
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    if self.encroachment_zone[0] < cx < self.encroachment_zone[2] and self.encroachment_zone[1] < cy < self.encroachment_zone[3]:
                        people_in_encroachment += 1
                        
        if people_in_encroachment > 2:
            self.alerts.append({
                "type": "hawker",
                "message": f"Encroachment detected on {self.cam_id}",
                "time": time.strftime("%I:%M %p")
            })

        self.detect_emergency_vehicles(frame)

        # Clear old alerts (keep only recent 5)
        self.alerts = self.alerts[-5:]
        
        # Overlay stats
        cv2.putText(frame, f"Density: {self.density}%", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Encode frame for streaming
        _, buffer = cv2.imencode('.jpg', frame)
        return buffer.tobytes(), {
            "cam_id": self.cam_id,
            "density": self.density,
            "alerts": self.alerts,
            "vehicle_count": vehicle_count
        }

    def release(self):
        self.cap.release()
