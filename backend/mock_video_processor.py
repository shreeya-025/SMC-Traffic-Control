import time
import numpy as np
import cv2

class MockVideoProcessor:
    def __init__(self, source=0, cam_id="JUNCTION_1"):
        self.cam_id = cam_id
        self.density = 20
        self.alerts = []
        self.frame_count = 0
        self.emergency_active = False
        self.emergency_pos = -100
        self.hawker_active = False
        self.hawker_pos = (50, 420)
        
        # Pre-generate some background "cars"
        self.cars = []
        for _ in range(12):
            self.cars.append({
                'x': np.random.randint(0, 640),
                'y': np.random.randint(100, 400),
                'speed': np.random.randint(2, 6),
                'color': (np.random.randint(100, 255), np.random.randint(100, 255), np.random.randint(100, 255))
            })

    def draw_car(self, img, x, y, color, scale=1.0):
        # Draw a simple car shape
        w, h = int(40 * scale), int(20 * scale)
        # Body
        cv2.rectangle(img, (x, y), (x + w, y + h), color, -1)
        # Roof
        cv2.rectangle(img, (x + 10, y - 10), (x + w - 10, y), color, -1)
        # Wheels
        cv2.circle(img, (x + 10, y + h), 5, (50, 50, 50), -1)
        cv2.circle(img, (x + w - 10, y + h), 5, (50, 50, 50), -1)

    def draw_ambulance(self, img, x, y):
        w, h = 60, 35
        # Main body (White)
        cv2.rectangle(img, (x, y), (x + w, y + h), (240, 240, 240), -1)
        # Red Cross or Stripe
        cv2.rectangle(img, (x + 25, y + 5), (x + 35, y + 30), (0, 0, 255), -1)
        cv2.rectangle(img, (x + 10, y + 15), (x + 50, y + 25), (0, 0, 255), -1)
        # Flashing Light
        light_color = (0, 0, 255) if (self.frame_count // 5) % 2 == 0 else (255, 255, 0)
        cv2.circle(img, (x + 10, y), 8, light_color, -1)
        cv2.putText(img, "AMBULANCE", (x, y + h + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

    def draw_hawker(self, img, x, y):
        # Draw a hawker with a cart
        # Cart
        cv2.rectangle(img, (x, y), (x+50, y+25), (100, 70, 50), -1)
        # Person
        cv2.circle(img, (x+25, y-15), 8, (200, 180, 150), -1)
        cv2.line(img, (x+25, y-7), (x+25, y+5), (0, 0, 0), 2)
        # Umbrella
        cv2.line(img, (x+10, y+5), (x+10, y-30), (0, 0, 0), 2)
        cv2.ellipse(img, (x+10, y-30), (30, 15), 0, 180, 360, (0, 100, 255), -1)

    def process_frame(self):
        # Background: Asphalt road
        frame = np.full((480, 640, 3), (40, 40, 40), dtype=np.uint8)
        # Pavement
        cv2.rectangle(frame, (0, 400), (640, 480), (60, 60, 60), -1)
        # Road lines
        for i in range(10):
            cv2.line(frame, (0, 240), (640, 240), (100, 100, 100), 2)
            cv2.line(frame, (i * 80 + (self.frame_count % 80), 240), (i * 80 + 40 + (self.frame_count % 80), 240), (255, 255, 255), 2)

        self.frame_count += 1
        
        # Draw and move normal cars
        for car in self.cars:
            car['x'] = (car['x'] + car['speed']) % 700
            self.draw_car(frame, car['x'] - 50, car['y'], car['color'])
            
        # Hawker Logic (Approx 1 in 100 frames)
        if not self.hawker_active and np.random.rand() > 0.99:
            self.hawker_active = True
            # New alert
            self.alerts.append({
                "type": "hawker",
                "message": f"VIOLATION: Hawker encroachment at {self.cam_id.replace('_', ' ')}",
                "time": time.strftime("%I:%M %p")
            })
        
        if self.hawker_active:
            self.draw_hawker(frame, self.hawker_pos[0], self.hawker_pos[1])
            if np.random.rand() > 0.999: # Hawker leaves
                self.hawker_active = False
                self.alerts = [a for a in self.alerts if a['type'] != 'hawker']

        # Emergency Vehicle Logic (Approx 1 in 100 frames)
        if not self.emergency_active and np.random.rand() > 0.99:
            self.emergency_active = True
            self.emergency_pos = -100
            self.alerts.append({
                "type": "emergency",
                "message": f"PRIORITY: Ambulance detected on {self.cam_id.replace('_', ' ')}",
                "time": time.strftime("%I:%M %p")
            })

        if self.emergency_active:
            self.emergency_pos += 12 # It's fast
            self.draw_ambulance(frame, self.emergency_pos, 250)
            if self.emergency_pos > 700:
                self.emergency_active = False
                # Remove emergency alert once passed
                self.alerts = [a for a in self.alerts if a['type'] != 'emergency']

        # Update density
        self.density = min(100, len(self.cars) * 5 + (15 if self.emergency_active else 0))
        
        # UI overlays on frame
        cv2.putText(frame, f"{self.cam_id.replace('_', ' ')}", (20, 40), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2)
        cv2.putText(frame, f"Density: {self.density}%", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if self.emergency_active:
            cv2.putText(frame, "EMERGENCY OVERRIDE", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        _, buffer = cv2.imencode('.jpg', frame)
        return buffer.tobytes(), {
            "cam_id": self.cam_id,
            "density": self.density,
            "alerts": self.alerts,
            "vehicle_count": len(self.cars) + (1 if self.emergency_active else 0)
        }

    def release(self):
        pass
