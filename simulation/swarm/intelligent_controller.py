import numpy as np
import math

class IntelligentController:
    def __init__(self, num_drones, search_area):
        self.num_drones = num_drones
        self.search_area = np.array(search_area)
        self.min_separation = 5.0
        self.comfortable_separation = 12.0
        self.max_speed = 4.0
        
        # Adaptive parameters
        self.search_intensity = 1.0
        self.cohesion = 0.3
        self.separation = 1.2
        self.alignment = 0.4
        
    def generate_spiral_search_pattern(self, center, max_radius, points=50):
        waypoints = []
        for i in range(points):
            radius = max_radius * (i + 1) / points
            angle = 2 * math.pi * i * 0.3  # Spiral
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            z = 15  # Altitude
            waypoints.append([x, y, z])
        return waypoints
        
    def assign_search_sectors(self, drones):
        center = np.array([0, 0, 15])
        max_radius = 45
        all_waypoints = self.generate_spiral_search_pattern(center, max_radius, 60)
        
        # Divide waypoints among drones
        sector_size = len(all_waypoints) // self.num_drones
        
        for i, drone in enumerate(drones):
            start_idx = i * sector_size
            end_idx = (i + 1) * sector_size if i < self.num_drones - 1 else len(all_waypoints)
            drone.set_waypoints(all_waypoints[start_idx:end_idx])
            
    def boids_algorithm(self, drone, neighbors):
        if not neighbors:
            return drone.velocity
            
        # Cohesion: move toward average position
        avg_pos = np.zeros(3)
        for neighbor in neighbors:
            avg_pos += np.array(neighbor['position'])
        avg_pos /= len(neighbors)
        cohesion_force = (avg_pos - drone.current_pos) * self.cohesion
        
        # Separation: avoid crowding
        separation_force = np.zeros(3)
        for neighbor in neighbors:
            diff = drone.current_pos - np.array(neighbor['position'])
            distance = np.linalg.norm(diff)
            if distance < self.min_separation:
                separation_force += diff / (distance + 0.1) * self.separation
                
        # Alignment: match velocity
        avg_vel = np.zeros(3)
        for neighbor in neighbors:
            avg_vel += np.array(neighbor['velocity'])
        avg_vel /= len(neighbors)
        alignment_force = (avg_vel - drone.velocity) * self.alignment
        
        return cohesion_force + separation_force + alignment_force
        
    def waypoint_navigation(self, drone):
        if not drone.waypoints:
            return np.zeros(3)
            
        target = drone.waypoints[0]
        direction = target - drone.current_pos
        distance = np.linalg.norm(direction)
        
        if distance < 3.0:
            drone.waypoints = drone.waypoints[1:]
            if not drone.waypoints:
                return np.zeros(3)
            target = drone.waypoints[0]
            direction = target - drone.current_pos
            distance = np.linalg.norm(direction)
            
        if distance > 0:
            direction_normalized = direction / distance
            desired_speed = min(self.max_speed, distance * 0.3)
            return direction_normalized * desired_speed
            
        return np.zeros(3)
        
    def update_swarm(self, drones, communication_system, target_detected=False, target_info=None):
        if target_detected and target_info:
            self.target_response(drones, target_info)
            return
            
        for drone in drones:
            neighbors = communication_system.get_neighbors(drone.current_pos)
            
            # Base navigation
            waypoint_force = self.waypoint_navigation(drone)
            
            # Swarm intelligence
            boids_force = self.boids_algorithm(drone, neighbors)
            
            # Obstacle avoidance
            avoidance_force = drone.avoid_obstacles([], neighbors)
            
            # Combine forces
            total_force = waypoint_force + boids_force + avoidance_force
            
            # Limit speed
            speed = np.linalg.norm(total_force)
            if speed > self.max_speed:
                total_force = total_force / speed * self.max_speed
                
            drone.velocity = total_force
            
    def target_response(self, drones, target_info):
        target_pos = target_info['position']
        detector_id = target_info['detector_id']
        
        for drone in drones:
            if drone.drone_id == detector_id:
                # Close surveillance
                offset = np.array([0, 0, -3])
                drone.set_waypoints([target_pos + offset])
            else:
                # Form perimeter
                angle = 2 * math.pi * drone.drone_id / (self.num_drones - 1)
                radius = 8.0
                perimeter_pos = target_pos + np.array([
                    radius * math.cos(angle),
                    radius * math.sin(angle),
                    5
                ])
                drone.set_waypoints([perimeter_pos])