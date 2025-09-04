import cv2
import numpy as np
import pyttsx3
from collections import defaultdict
import time

class ColorSorter:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera. Please check your camera connection.")
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        
        # Color sorting bins
        self.color_bins = {
            'red': [],
            'blue': [],
            'green': [],
            'yellow': [],
            'other': []
        }
        
        # Color detection ranges (HSV)
        self.color_ranges = {
            'red': [(0, 50, 50), (10, 255, 255), (170, 50, 50), (180, 255, 255)],
            'blue': [(100, 50, 50), (130, 255, 255)],
            'green': [(40, 50, 50), (80, 255, 255)],
            'yellow': [(20, 50, 50), (40, 255, 255)]
        }
        
        self.object_tracker = {}
        self.next_object_id = 0
    
    def detect_objects(self, frame):
        """Detect colored objects using contour detection"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        objects = []
        
        for color_name, ranges in self.color_ranges.items():
            mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            
            if color_name == 'red':  # Handle red wrap-around
                mask1 = cv2.inRange(hsv, np.array(ranges[0]), np.array(ranges[1]))
                mask2 = cv2.inRange(hsv, np.array(ranges[2]), np.array(ranges[3]))
                mask = cv2.bitwise_or(mask1, mask2)
            else:
                mask = cv2.inRange(hsv, np.array(ranges[0]), np.array(ranges[1]))
            
            # Morphological operations to clean up mask
            kernel = np.ones((5,5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Minimum area threshold
                    x, y, w, h = cv2.boundingRect(contour)
                    center_x, center_y = x + w//2, y + h//2
                    objects.append({
                        'color': color_name,
                        'center': (center_x, center_y),
                        'bbox': (x, y, w, h),
                        'area': area
                    })
        
        return objects
    
    def sort_object(self, obj, sorting_zones):
        """Determine which sorting zone an object belongs to"""
        center_x, center_y = obj['center']
        
        for zone_name, (zx, zy, zw, zh) in sorting_zones.items():
            if zx <= center_x <= zx + zw and zy <= center_y <= zy + zh:
                return zone_name
        
        return None
    
    def speak_sorting_action(self, color, zone):
        """Announce sorting action"""
        message = f"{color} object sorted to {zone} bin"
        try:
            self.tts_engine.say(message)
            self.tts_engine.runAndWait()
        except RuntimeError:
            pass
    
    def run(self):
        """Main sorting application loop"""
        print("ColorVision Pro - Sorting Mode Started!")
        print("Move colored objects to sorting zones")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            
            # Define sorting zones
            zone_width, zone_height = 120, 80
            sorting_zones = {
                'red_bin': (50, 50, zone_width, zone_height),
                'blue_bin': (200, 50, zone_width, zone_height),
                'green_bin': (350, 50, zone_width, zone_height),
                'yellow_bin': (500, 50, zone_width, zone_height),
                'other_bin': (width-170, 50, zone_width, zone_height)
            }
            
            # Draw sorting zones
            zone_colors = {
                'red_bin': (0, 0, 255),
                'blue_bin': (255, 0, 0),
                'green_bin': (0, 255, 0),
                'yellow_bin': (0, 255, 255),
                'other_bin': (128, 128, 128)
            }
            
            for zone_name, (x, y, w, h) in sorting_zones.items():
                color = zone_colors[zone_name]
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 3)
                cv2.putText(frame, zone_name.replace('_', ' ').upper(), 
                           (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Detect objects
            objects = self.detect_objects(frame)
            
            # Draw detected objects and check sorting
            for obj in objects:
                x, y, w, h = obj['bbox']
                color_name = obj['color']
                
                # Draw bounding box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, color_name.upper(), (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Check if object is in sorting zone
                sorted_zone = self.sort_object(obj, sorting_zones)
                if sorted_zone:
                    expected_zone = f"{color_name}_bin"
                    if sorted_zone == expected_zone:
                        cv2.putText(frame, "CORRECT!", (x, y+h+20), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    else:
                        cv2.putText(frame, "WRONG BIN!", (x, y+h+20), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            
            # Display statistics
            cv2.putText(frame, "Color Sorting Game", (10, height-60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(frame, "Place objects in matching color bins", (10, height-30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.putText(frame, "Press 'q' to quit", (10, height-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('ColorVision Pro - Sorting Mode', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    sorter = ColorSorter()
    sorter.run()