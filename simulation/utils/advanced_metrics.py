import numpy as np
import time

class AdvancedMetrics:
    def __init__(self):
        self.start_time = time.time()
        self.detection_time = None
        self.coverage_history = []
        self.collisions = 0
        self.communication_reliability = []
        self.battery_history = []
        self.detection_history = []
        
    def record_detection(self, drone_id, position, confidence):
        current_time = time.time() - self.start_time
        detection_data = {
            'time': current_time,
            'drone_id': drone_id,
            'position': position,
            'confidence': confidence
        }
        self.detection_history.append(detection_data)
        
        if self.detection_time is None:
            self.detection_time = current_time
            print(f"🎯 TARGET DETECTED by Drone {drone_id} at {current_time:.2f}s")
            
    def record_coverage(self, coverage_percent):
        self.coverage_history.append({
            'time': time.time() - self.start_time,
            'coverage': coverage_percent
        })
        
    def record_collision(self, drone1, drone2):
        self.collisions += 1
        print(f"⚠️  Collision between Drone {drone1} and Drone {drone2}")
        
    def record_communication(self, reliability):
        self.communication_reliability.append(reliability)
        
    def record_battery(self, batteries):
        self.battery_history.append(batteries)
        
    def calculate_efficiency(self):
        if not self.coverage_history:
            return 0
            
        avg_coverage = np.mean([c['coverage'] for c in self.coverage_history])
        time_elapsed = time.time() - self.start_time
        
        if time_elapsed == 0:
            return 0
            
        efficiency = (avg_coverage / 100) / (time_elapsed / 60)
        return efficiency
        
    def generate_report(self):
        efficiency = self.calculate_efficiency()
        
        report = {
            'detection_time': self.detection_time,
            'final_coverage': self.coverage_history[-1]['coverage'] if self.coverage_history else 0,
            'average_coverage': np.mean([c['coverage'] for c in self.coverage_history]) if self.coverage_history else 0,
            'collisions': self.collisions,
            'communication_reliability': np.mean(self.communication_reliability) if self.communication_reliability else 1.0,
            'search_efficiency': efficiency,
            'total_time': time.time() - self.start_time
        }
        
        return report
    