import numpy as np
import math

class AdvancedDrone:
    def __init__(self, start_pos, drone_id, sensor_range=20.0):
        self.drone_id = drone_id
        self.start_pos = np.array(start_pos, dtype=np.float64)
        self.current_pos = np.array(start_pos, dtype=np.float64)
        self.velocity = np.zeros(3, dtype=np.float64)
        self.target_detected = False
        self.target_position = None
        self.waypoints = []
        self.current_waypoint_idx = 0
        self.sensor_range = sensor_range
        self.battery = 100.0
        self.obstacles_detected = []
        
        # Advanced detection parameters
        self.detection_confidence = 0.0
        self.last_detection_time = 0
        
    def set_waypoints(self, waypoints):
        self.waypoints = [np.array(wp, dtype=np.float64) for wp in waypoints]
        self.current_waypoint_idx = 0
        
    def update_state(self, aviary):
        try:
            pos, orient = aviary.getBasePositionAndOrientation(self.drone_id)
            self.current_pos = np.array(pos, dtype=np.float64)
            self.battery = max(0, self.battery - 0.05)  # Battery drain
        except:
            pass
            
    def intelligent_detection(self, target_pos, current_time):
        if self.target_detected:
            return True, self.target_position
            
        distance = np.linalg.norm(target_pos - self.current_pos)
        
        # Advanced detection algorithm
        base_prob = max(0, 1.0 - (distance / self.sensor_range)**2)
        
        # Angle factor (facing target)
        to_target = target_pos - self.current_pos
        if np.linalg.norm(to_target) > 0:
            to_target_normalized = to_target / np.linalg.norm(to_target)
            # Assume drone faces forward (simplified)
            angle_factor = 0.5 + 0.5 * np.dot(np.array([1,0,0]), to_target_normalized)
        else:
            angle_factor = 1.0
            
        detection_prob = base_prob * angle_factor
        detection_prob += np.random.normal(0, 0.05)  # Noise
        detection_prob = np.clip(detection_prob, 0, 1)
        
        self.detection_confidence = detection_prob
        
        if detection_prob > 0.7 and distance < self.sensor_range:
            self.target_detected = True
            # Estimate position with error based on distance
            position_error = np.random.normal(0, distance * 0.1, 3)
            self.target_position = target_pos + position_error
            self.last_detection_time = current_time
            return True, self.target_position
            
        return False, None
        
    def avoid_obstacles(self, obstacles, neighbors):
        avoidance_force = np.zeros(3)
        
        # Avoid other drones
        for neighbor in neighbors:
            distance = np.linalg.norm(neighbor['position'] - self.current_pos)
            if distance < 8.0 and distance > 0:
                direction_away = self.current_pos - neighbor['position']
                direction_away_normalized = direction_away / distance
                force_strength = min(2.0, 10.0 / distance)
                avoidance_force += direction_away_normalized * force_strength
                
        return avoidance_force
        
    def get_status(self):
        return {
            'id': self.drone_id,
            'position': self.current_pos.tolist(),
            'battery': self.battery,
            'target_detected': self.target_detected,
            'confidence': self.detection_confidence
        }