import cv2
import numpy as np
import pyttsx3
import time
import random

class ColorEducationApp:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera. Please check your camera connection.")
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 120)
        
        # Educational color information
        self.color_info = {
            'red': {
                'description': 'Red is a warm color often associated with fire, love, and energy',
                'examples': ['strawberry', 'fire truck', 'rose', 'apple'],
                'hex': '#FF0000'
            },
            'blue': {
                'description': 'Blue is a cool color representing sky, water, and calmness',
                'examples': ['sky', 'ocean', 'blueberry', 'sapphire'],
                'hex': '#0000FF'
            },
            'green': {
                'description': 'Green represents nature, growth, and harmony',
                'examples': ['grass', 'leaves', 'emerald', 'lime'],
                'hex': '#00FF00'
            },
            'yellow': {
                'description': 'Yellow is bright and cheerful, like sunshine and happiness',
                'examples': ['sun', 'banana', 'lemon', 'sunflower'],
                'hex': '#FFFF00'
            },
            'orange': {
                'description': 'Orange combines the energy of red and happiness of yellow',
                'examples': ['orange fruit', 'pumpkin', 'sunset', 'carrot'],
                'hex': '#FFA500'
            },
            'purple': {
                'description': 'Purple is associated with royalty, mystery, and creativity',
                'examples': ['grape', 'lavender', 'amethyst', 'eggplant'],
                'hex': '#800080'
            }
        }
        
        # Color detection ranges
        self.color_ranges = {
            'red': [(0, 50, 50), (10, 255, 255), (170, 50, 50), (180, 255, 255)],
            'orange': [(10, 50, 50), (25, 255, 255)],
            'yellow': [(25, 50, 50), (35, 255, 255)],
            'green': [(35, 50, 50), (85, 255, 255)],
            'blue': [(85, 50, 50), (125, 255, 255)],
            'purple': [(125, 50, 50), (155, 255, 255)]
        }
        
        self.last_detected_color = None
        self.last_education_time = 0
        self.education_cooldown = 5  # seconds
        self.quiz_mode = False
        self.quiz_target_color = None
        self.quiz_start_time = 0
    
    def detect_color_in_region(self, frame, x, y, w, h):
        """Detect dominant color in specified region"""
        roi = frame[y:y+h, x:x+w]
        hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        
        max_pixels = 0
        detected_color = None
        
        for color_name, ranges in self.color_ranges.items():
            mask = np.zeros(hsv_roi.shape[:2], dtype=np.uint8)
            
            if color_name == 'red':
                mask1 = cv2.inRange(hsv_roi, np.array(ranges[0]), np.array(ranges[1]))
                mask2 = cv2.inRange(hsv_roi, np.array(ranges[2]), np.array(ranges[3]))
                mask = cv2.bitwise_or(mask1, mask2)
            else:
                mask = cv2.inRange(hsv_roi, np.array(ranges[0]), np.array(ranges[1]))
            
            pixel_count = cv2.countNonZero(mask)
            if pixel_count > max_pixels and pixel_count > 200:
                max_pixels = pixel_count
                detected_color = color_name
        
        return detected_color
    
    def speak_color_education(self, color_name):
        """Provide educational information about the color"""
        current_time = time.time()
        if (color_name != self.last_detected_color or 
            current_time - self.last_education_time > self.education_cooldown):
            
            if color_name in self.color_info:
                info = self.color_info[color_name]
                example = random.choice(info['examples'])
                
                message = f"This is {color_name}. {info['description']}. For example, a {example} is {color_name}."
                
                try:
                    self.tts_engine.say(message)
                    self.tts_engine.runAndWait()
                except RuntimeError:
                    # Handle TTS engine conflicts
                    pass
                
                self.last_detected_color = color_name
                self.last_education_time = current_time
    
    def start_quiz(self):
        """Start color identification quiz"""
        self.quiz_mode = True
        self.quiz_target_color = random.choice(list(self.color_info.keys()))
        self.quiz_start_time = time.time()
        
        message = f"Quiz time! Can you find something {self.quiz_target_color}?"
        try:
            self.tts_engine.say(message)
            self.tts_engine.runAndWait()
        except RuntimeError:
            pass
    
    def check_quiz_answer(self, detected_color):
        """Check if the detected color matches quiz target"""
        if detected_color == self.quiz_target_color:
            message = f"Excellent! You found {detected_color}!"
            try:
                self.tts_engine.say(message)
                self.tts_engine.runAndWait()
            except RuntimeError:
                pass
            self.quiz_mode = False
            return True
        return False
    
    def run(self):
        """Main educational app loop"""
        print("ColorVision Pro - Educational Mode for Enhanced Learning")
        print("Controls:")
        print("- 'q': Quit")
        print("- 'e': Toggle education mode")
        print("- 'z': Start quiz")
        print("- 'i': Get color information")
        
        education_mode = True
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            
            # Detection area in center
            detect_x, detect_y = width//2 - 100, height//2 - 100
            detect_w, detect_h = 200, 200
            
            # Draw detection area
            cv2.rectangle(frame, (detect_x, detect_y), 
                         (detect_x + detect_w, detect_y + detect_h), (255, 255, 255), 3)
            
            # Detect color in the area
            detected_color = self.detect_color_in_region(frame, detect_x, detect_y, detect_w, detect_h)
            
            if detected_color:
                # Display color name prominently
                cv2.putText(frame, detected_color.upper(), (detect_x, detect_y - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                
                # Show color information
                if detected_color in self.color_info:
                    info = self.color_info[detected_color]
                    cv2.putText(frame, f"Hex: {info['hex']}", (detect_x, detect_y + detect_h + 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Educational mode
                if education_mode and not self.quiz_mode:
                    self.speak_color_education(detected_color)
                
                # Quiz mode
                if self.quiz_mode:
                    if self.check_quiz_answer(detected_color):
                        time.sleep(2)  # Brief pause before next quiz
                    elif time.time() - self.quiz_start_time > 10:  # 10 second timeout
                        message = f"Time's up! The answer was {self.quiz_target_color}."
                        try:
                            self.tts_engine.say(message)
                            self.tts_engine.runAndWait()
                        except RuntimeError:
                            pass
                        self.quiz_mode = False
            
            # Display UI elements
            cv2.putText(frame, "Color Education Mode", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            mode_text = f"Education: {'ON' if education_mode else 'OFF'}"
            cv2.putText(frame, mode_text, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0) if education_mode else (0, 0, 255), 2)
            
            if self.quiz_mode:
                quiz_text = f"QUIZ: Find {self.quiz_target_color.upper()}!"
                cv2.putText(frame, quiz_text, (10, height - 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                
                time_left = max(0, 10 - int(time.time() - self.quiz_start_time))
                cv2.putText(frame, f"Time: {time_left}s", (10, height - 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Instructions
            cv2.putText(frame, "Place object in white box", (detect_x - 50, height - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('ColorVision Pro - Educational Mode', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('e'):
                education_mode = not education_mode
                print(f"Education mode {'enabled' if education_mode else 'disabled'}")
            elif key == ord('z') and not self.quiz_mode:
                self.start_quiz()
            elif key == ord('i') and detected_color:
                if detected_color in self.color_info:
                    info = self.color_info[detected_color]
                    print(f"\n{detected_color.upper()} Information:")
                    print(f"Description: {info['description']}")
                    print(f"Examples: {', '.join(info['examples'])}")
                    print(f"Hex Code: {info['hex']}\n")
        
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app = ColorEducationApp()
    app.run()