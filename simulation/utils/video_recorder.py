import cv2
import numpy as np
import pybullet as p
import time

class VideoRecorder:
    def __init__(self, filename="hackathon_demo.mp4", fps=20):
        self.filename = filename
        self.fps = fps
        self.frames = []
        self.recording = False
        self.width, self.height = 1280, 720
        
    def start_recording(self):
        self.recording = True
        self.frames = []
        print(f"🎥 Started recording: {self.filename}")
        
    def capture_frame(self, aviary, drones, target_pos, metrics):
        if not self.recording:
            return
            
        try:
            # Setup camera view
            view_matrix = p.computeViewMatrixFromYawPitchRoll(
                cameraTargetPosition=[0, 0, 10],
                distance=80,
                yaw=45,
                pitch=-45,
                roll=0,
                upAxisIndex=2
            )
            
            projection_matrix = p.computeProjectionMatrixFOV(
                fov=60, aspect=self.width/self.height, nearVal=0.1, farVal=200.0
            )
            
            # Get camera image
            images = p.getCameraImage(self.width, self.height, view_matrix, projection_matrix)
            rgb_array = np.reshape(images[2], (self.height, self.width, 4))
            rgb_array = rgb_array[:,:,:3]  # Remove alpha channel
            
            # Add overlay with metrics
            frame = self.add_overlay(rgb_array, drones, target_pos, metrics)
            self.frames.append(frame)
        except Exception as e:
            print(f"Video capture error: {e}")
        
    def add_overlay(self, frame, drones, target_pos, metrics):
        try:
            # Convert to BGR for OpenCV
            frame_bgr = cv2.cvtColor(frame.astype(np.uint8), cv2.COLOR_RGB2BGR)
            
            # Add text overlay
            font = cv2.FONT_HERSHEY_SIMPLEX
            scale = 0.6
            color = (255, 255, 255)  # White
            thickness = 2
            
            y_offset = 30
            lines = [
                f"Time: {time.time() - metrics.start_time:.1f}s",
                f"Coverage: {metrics.coverage_history[-1]['coverage']:.1f}%" if metrics.coverage_history else "Coverage: 0%",
                f"Target: {'DETECTED' if metrics.detection_time else 'SEARCHING'}",
                f"Collisions: {metrics.collisions}",
                f"Drones: {len(drones)}"
            ]
            
            for line in lines:
                cv2.putText(frame_bgr, line, (10, y_offset), font, scale, color, thickness)
                y_offset += 25
                
            return frame_bgr
        except Exception as e:
            print(f"Overlay error: {e}")
            return frame
            
    def stop_recording(self):
        self.recording = False
        
    def save_video(self):
        if not self.frames:
            print("No frames to save")
            return False
            
        try:
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video = cv2.VideoWriter(self.filename, fourcc, self.fps, (self.width, self.height))
            
            for frame in self.frames:
                video.write(frame)
                
            video.release()
            print(f"✅ Video saved: {self.filename} ({len(self.frames)} frames)")
            return True
        except Exception as e:
            print(f"Video save error: {e}")
            return False
        
    def save_final_video(self):
        self.stop_recording()
        return self.save_video()