import socket
import threading
import json
import time
import numpy as np
from collections import deque

class AdvancedCommunication:
    def __init__(self, port=5005, comm_range=60.0):
        self.port = port
        self.comm_range = comm_range
        
        # Network setup
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(("", self.port))
        self.sock.settimeout(0.01)
        
        self.received_messages = {}
        self.running = True
        self.message_history = deque(maxlen=100)
        
        # Reliability tracking
        self.messages_sent = 0
        self.messages_received = 0
        
    def broadcast_state(self, drone_id, position, velocity, target_detected, target_pos, battery, confidence):
        message = {
            "drone_id": drone_id,
            "position": position.tolist(),
            "velocity": velocity.tolist(),
            "target_detected": target_detected,
            "target_position": target_pos.tolist() if target_detected else None,
            "battery": battery,
            "confidence": confidence,
            "timestamp": time.time(),
            "sequence": self.messages_sent
        }
        
        try:
            message_str = json.dumps(message)
            self.sock.sendto(message_str.encode(), ("127.0.0.1", self.port))
            self.messages_sent += 1
            self.message_history.append(("sent", drone_id, time.time()))
            return True
        except Exception as e:
            return False
            
    def receive_messages(self):
        while self.running:
            try:
                data, addr = self.sock.recvfrom(1024)
                message = json.loads(data.decode())
                
                # Validate message
                if self.validate_message(message):
                    self.received_messages[message["drone_id"]] = message
                    self.messages_received += 1
                    self.message_history.append(("received", message["drone_id"], time.time()))
                    
            except socket.timeout:
                continue
            except:
                continue
                
    def validate_message(self, message):
        required = ["drone_id", "position", "timestamp"]
        if not all(field in message for field in required):
            return False
            
        if time.time() - message["timestamp"] > 3.0:  # Too old
            return False
            
        return True
        
    def get_neighbors(self, current_position):
        neighbors = []
        current_time = time.time()
        
        for drone_id, message in self.received_messages.items():
            if current_time - message["timestamp"] < 2.0:
                neighbor_pos = np.array(message["position"])
                distance = np.linalg.norm(neighbor_pos - current_position)
                
                if distance <= self.comm_range:
                    neighbors.append(message)
                    
        return neighbors
        
    def get_reliability(self):
        if self.messages_sent == 0:
            return 1.0
        return self.messages_received / (self.messages_sent * 3)  # 3 other drones
        
    def start_receiving(self):
        self.thread = threading.Thread(target=self.receive_messages)
        self.thread.daemon = True
        self.thread.start()
        
    def stop(self):
        self.running = False
        if hasattr(self, 'sock'):
            self.sock.close()