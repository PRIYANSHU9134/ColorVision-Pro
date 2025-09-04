import cv2
import numpy as np
import pyttsx3
import webcolors
import threading
import time
from collections import Counter

class ColorDetector:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera. Please check your camera connection.")
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        self.last_spoken_color = None
        self.last_speak_time = 0
        self.speak_cooldown = 2  # seconds
        
        # Color ranges in HSV
        self.color_ranges = {
            'red': [(0, 50, 50), (10, 255, 255), (170, 50, 50), (180, 255, 255)],
            'orange': [(10, 50, 50), (25, 255, 255)],
            'yellow': [(25, 50, 50), (35, 255, 255)],
            'green': [(35, 50, 50), (85, 255, 255)],
            'blue': [(85, 50, 50), (125, 255, 255)],
            'purple': [(125, 50, 50), (155, 255, 255)],
            'pink': [(155, 50, 50), (170, 255, 255)],
            'white': [(0, 0, 200), (180, 30, 255)],
            'black': [(0, 0, 0), (180, 255, 50)]
        }
    
    def get_dominant_color(self, frame, x, y, w, h):
        """Extract dominant color from a region of interest"""
        roi = frame[y:y+h, x:x+w]
        hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        detected_colors = []
        
        for color_name, ranges in self.color_ranges.items():
            mask = np.zeros(hsv_roi.shape[:2], dtype=np.uint8)
            
            if color_name == 'red':  # Red wraps around in HSV
                mask1 = cv2.inRange(hsv_roi, np.array(ranges[0]), np.array(ranges[1]))
                mask2 = cv2.inRange(hsv_roi, np.array(ranges[2]), np.array(ranges[3]))
                mask = cv2.bitwise_or(mask1, mask2)
            else:
                mask = cv2.inRange(hsv_roi, np.array(ranges[0]), np.array(ranges[1]))
            
            pixel_count = cv2.countNonZero(mask)
            if pixel_count > 100:  # Minimum pixels for detection
                detected_colors.append((color_name, pixel_count))
        
        if detected_colors:
            return max(detected_colors, key=lambda x: x[1])[0]
        return None
    
    def speak_color(self, color_name):
        """Speak color name with cooldown to avoid spam"""
        current_time = time.time()
        if (color_name != self.last_spoken_color or 
            current_time - self.last_speak_time > self.speak_cooldown):
            
            try:
                self.tts_engine.say(f"Detected {color_name}")
                self.tts_engine.runAndWait()
            except RuntimeError:
                # Handle TTS engine conflicts
                pass
            
            self.last_spoken_color = color_name
            self.last_speak_time = current_time
    
    def run(self):
        """Main detection loop"""
        print("ColorVision Pro - Detection Mode Started!")
        print("Press 'q' to quit, 's' to toggle speech")
        
        speech_enabled = True
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            
            # Create detection zones
            zones = [
                (width//4, height//4, width//2, height//2),  # Center zone
                (50, 50, 100, 100),  # Top-left
                (width-150, 50, 100, 100),  # Top-right
                (50, height-150, 100, 100),  # Bottom-left
                (width-150, height-150, 100, 100)  # Bottom-right
            ]
            
            for i, (x, y, w, h) in enumerate(zones):
                # Draw detection rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 255, 255), 2)
                
                # Detect color in this zone
                color = self.get_dominant_color(frame, x, y, w, h)
                
                if color:
                    # Display color name
                    cv2.putText(frame, color.upper(), (x, y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # Speak color for center zone only
                    if i == 0 and speech_enabled:
                        self.speak_color(color)
            
            # Add instructions
            cv2.putText(frame, "Place objects in detection zones", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Speech: {'ON' if speech_enabled else 'OFF'} (Press 's' to toggle)", 
                       (10, height-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Real-Time Color Detection', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                speech_enabled = not speech_enabled
                print(f"Speech {'enabled' if speech_enabled else 'disabled'}")
        
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    detector = ColorDetector()
    detector.run()