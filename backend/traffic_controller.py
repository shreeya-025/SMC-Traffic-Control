import time

class TrafficController:
    def __init__(self):
        # Junctions being controlled
        self.junctions = ["JUNCTION_1", "JUNCTION_2"]
        self.active_green = "JUNCTION_1"
        self.green_time_remaining = 30 # seconds
        self.last_update = time.time()
        
        self.min_green_time = 15
        self.max_green_time = 60
        self.override = None
        
    def execute_logic(self, sensors_data):
        now = time.time()
        dt = now - self.last_update
        self.last_update = now
        
        self.green_time_remaining -= dt
        
        # Emergency Override Logic
        for cam_id, data in sensors_data.items():
            for alert in data.get("alerts", []):
                if alert["type"] == "emergency":
                    self.override = cam_id
                    break
        
        if self.override:
            if self.active_green != self.override:
                self.active_green = self.override
                self.green_time_remaining = self.max_green_time # give max time to emergency
            # Clear override once emergency alert is gone (handled externally or timed out)
            # For simplicity, we just keep it green until time runs out, then switch back to normal logic
            
        # Normal Density Logic
        if self.green_time_remaining <= 0:
            # Force switch if min time is up and other side has traffic, OR max time reached
            densities = {cam_id: data.get("density", 0) for cam_id, data in sensors_data.items()}
            
            # Find junction with max density
            max_density_cam = max(densities, key=densities.get)
            
            if max_density_cam != self.active_green and densities[max_density_cam] > 10:
                self.active_green = max_density_cam
                # Time assigned is proportional to density, bounded by min and max
                calculated_time = (densities[self.active_green] / 100.0) * self.max_green_time
                self.green_time_remaining = max(self.min_green_time, calculated_time)
            else:
                # If no other traffic, keep green on current or switch to a baseline
                self.green_time_remaining = self.min_green_time
                
        return {
            "active_green": self.active_green,
            "time_remaining": int(self.green_time_remaining)
        }
