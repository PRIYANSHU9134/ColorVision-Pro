#!/usr/bin/env python3
"""
Real-Time Color Detection & Sorting App - GUI Version
Main GUI interface with all features integrated
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import numpy as np
import pyttsx3
import threading
import time
from PIL import Image, ImageTk
import random

class ColorDetectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Color Detection & Sorting App")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Initialize camera and TTS
        self.cap = None
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        
        # App state
        self.current_mode = "detection"
        self.is_running = False
        self.speech_enabled = True
        self.education_mode = True
        self.quiz_mode = False
        self.quiz_target_color = None
        self.quiz_start_time = 0
        
        # Color detection variables
        self.last_spoken_color = None
        self.last_speak_time = 0
        self.speak_cooldown = 2
        self.last_detected_color = None
        self.last_education_time = 0
        self.education_cooldown = 5
        
        # Color ranges and info
        self.setup_color_data()
        
        # Create GUI
        self.create_gui()
        
        # Start video loop
        self.video_loop()
    
    def setup_color_data(self):
        """Setup color detection ranges and educational information"""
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
    
    def create_gui(self):
        """Create the main GUI interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="Real-Time Color Detection & Sorting App", 
                              font=('Arial', 20, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # Control panel
        self.create_control_panel(main_frame)
        
        # Video and info panel
        content_frame = tk.Frame(main_frame, bg='#2c3e50')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Video display
        self.create_video_panel(content_frame)
        
        # Information panel
        self.create_info_panel(content_frame)
    
    def create_control_panel(self, parent):
        """Create control buttons and mode selection"""
        control_frame = tk.Frame(parent, bg='#34495e', relief=tk.RAISED, bd=2)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Mode selection
        mode_frame = tk.Frame(control_frame, bg='#34495e')
        mode_frame.pack(side=tk.LEFT, padx=10, pady=10)
        
        tk.Label(mode_frame, text="Mode:", font=('Arial', 12, 'bold'), 
                fg='white', bg='#34495e').pack(anchor=tk.W)
        
        self.mode_var = tk.StringVar(value="detection")
        modes = [("Color Detection", "detection"), ("Color Sorting", "sorting"), ("Educational", "educational")]
        
        for text, value in modes:
            tk.Radiobutton(mode_frame, text=text, variable=self.mode_var, value=value,
                          font=('Arial', 10), fg='white', bg='#34495e', 
                          selectcolor='#3498db', command=self.change_mode).pack(anchor=tk.W)
        
        # Control buttons
        button_frame = tk.Frame(control_frame, bg='#34495e')
        button_frame.pack(side=tk.RIGHT, padx=10, pady=10)
        
        self.start_btn = tk.Button(button_frame, text="Start Camera", command=self.toggle_camera,
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  width=12, height=2)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.speech_btn = tk.Button(button_frame, text="Speech: ON", command=self.toggle_speech,
                                   font=('Arial', 12), bg='#3498db', fg='white',
                                   width=12, height=2)
        self.speech_btn.pack(side=tk.LEFT, padx=5)
        
        self.quiz_btn = tk.Button(button_frame, text="Start Quiz", command=self.start_quiz,
                                 font=('Arial', 12), bg='#e74c3c', fg='white',
                                 width=12, height=2)
        self.quiz_btn.pack(side=tk.LEFT, padx=5)
    
    def create_video_panel(self, parent):
        """Create video display panel"""
        video_frame = tk.Frame(parent, bg='#34495e', relief=tk.RAISED, bd=2)
        video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(video_frame, text="Camera Feed", font=('Arial', 14, 'bold'),
                fg='white', bg='#34495e').pack(pady=10)
        
        self.video_label = tk.Label(video_frame, bg='black', width=80, height=30)
        self.video_label.pack(padx=10, pady=10, expand=True)
        
        # Status bar
        self.status_label = tk.Label(video_frame, text="Camera: Stopped", 
                                    font=('Arial', 10), fg='white', bg='#34495e')
        self.status_label.pack(pady=(0, 10))
    
    def create_info_panel(self, parent):
        """Create information display panel"""
        info_frame = tk.Frame(parent, bg='#34495e', relief=tk.RAISED, bd=2, width=300)
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)
        
        tk.Label(info_frame, text="Color Information", font=('Arial', 14, 'bold'),
                fg='white', bg='#34495e').pack(pady=10)
        
        # Detected color display
        self.color_display_frame = tk.Frame(info_frame, bg='#2c3e50', relief=tk.SUNKEN, bd=2)
        self.color_display_frame.pack(padx=10, pady=10, fill=tk.X)
        
        self.detected_color_label = tk.Label(self.color_display_frame, text="No Color Detected",
                                           font=('Arial', 16, 'bold'), fg='white', bg='#2c3e50')
        self.detected_color_label.pack(pady=20)
        
        # Color information text
        self.info_text = tk.Text(info_frame, height=15, width=35, font=('Arial', 10),
                                bg='#ecf0f1', fg='#2c3e50', wrap=tk.WORD)
        self.info_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Quiz information
        self.quiz_frame = tk.Frame(info_frame, bg='#e74c3c', relief=tk.RAISED, bd=2)
        self.quiz_label = tk.Label(self.quiz_frame, text="", font=('Arial', 12, 'bold'),
                                  fg='white', bg='#e74c3c')
        self.quiz_label.pack(pady=10)
        
        # Statistics
        stats_frame = tk.Frame(info_frame, bg='#34495e')
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(stats_frame, text="Statistics", font=('Arial', 12, 'bold'),
                fg='white', bg='#34495e').pack()
        
        self.stats_text = tk.Text(stats_frame, height=4, width=35, font=('Arial', 9),
                                 bg='#ecf0f1', fg='#2c3e50')
        self.stats_text.pack(fill=tk.X)
    
    def change_mode(self):
        """Handle mode change"""
        self.current_mode = self.mode_var.get()
        self.update_info_display(f"Mode changed to: {self.current_mode.title()}")
        
        # Show/hide quiz button based on mode
        if self.current_mode == "educational":
            self.quiz_btn.pack(side=tk.LEFT, padx=5)
        else:
            self.quiz_btn.pack_forget()
    
    def toggle_camera(self):
        """Start or stop camera"""
        if not self.is_running:
            try:
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened():
                    messagebox.showerror("Error", "Could not open camera. Please check your camera connection.")
                    return
                
                self.is_running = True
                self.start_btn.config(text="Stop Camera", bg='#e74c3c')
                self.status_label.config(text="Camera: Running")
                self.update_info_display("Camera started successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to start camera: {str(e)}")
        else:
            self.is_running = False
            if self.cap:
                self.cap.release()
            self.start_btn.config(text="Start Camera", bg='#27ae60')
            self.status_label.config(text="Camera: Stopped")
            self.video_label.config(image='', bg='black')
            self.update_info_display("Camera stopped.")
    
    def toggle_speech(self):
        """Toggle text-to-speech"""
        self.speech_enabled = not self.speech_enabled
        status = "ON" if self.speech_enabled else "OFF"
        self.speech_btn.config(text=f"Speech: {status}")
        self.update_info_display(f"Speech {status.lower()}")
    
    def start_quiz(self):
        """Start color identification quiz"""
        if not self.quiz_mode and self.current_mode == "educational":
            self.quiz_mode = True
            self.quiz_target_color = random.choice(list(self.color_info.keys()))
            self.quiz_start_time = time.time()
            
            self.quiz_frame.pack(fill=tk.X, padx=10, pady=5)
            self.quiz_label.config(text=f"QUIZ: Find something {self.quiz_target_color.upper()}!")
            
            message = f"Quiz time! Can you find something {self.quiz_target_color}?"
            self.speak_text(message)
            self.update_info_display(f"Quiz started! Find something {self.quiz_target_color}.")
    
    def speak_text(self, text):
        """Speak text using TTS"""
        if self.speech_enabled:
            def speak():
                try:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                except RuntimeError:
                    pass
            threading.Thread(target=speak, daemon=True).start()
    
    def update_info_display(self, message):
        """Update information display"""
        self.info_text.insert(tk.END, f"{time.strftime('%H:%M:%S')} - {message}\n")
        self.info_text.see(tk.END)
    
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
    
    def process_frame(self, frame):
        """Process frame based on current mode"""
        height, width = frame.shape[:2]
        
        if self.current_mode == "detection":
            return self.process_detection_mode(frame, width, height)
        elif self.current_mode == "sorting":
            return self.process_sorting_mode(frame, width, height)
        elif self.current_mode == "educational":
            return self.process_educational_mode(frame, width, height)
        
        return frame
    
    def process_detection_mode(self, frame, width, height):
        """Process frame for detection mode"""
        # Create detection zones
        zones = [
            (width//4, height//4, width//2, height//2),  # Center zone
            (50, 50, 100, 100),  # Top-left
            (width-150, 50, 100, 100),  # Top-right
            (50, height-150, 100, 100),  # Bottom-left
            (width-150, height-150, 100, 100)  # Bottom-right
        ]
        
        for i, (x, y, w, h) in enumerate(zones):
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 255, 255), 2)
            
            color = self.detect_color_in_region(frame, x, y, w, h)
            
            if color:
                cv2.putText(frame, color.upper(), (x, y-10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Speak color for center zone only
                if i == 0:
                    self.handle_color_detection(color)
        
        # Add instructions
        cv2.putText(frame, "Place objects in detection zones", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    def process_sorting_mode(self, frame, width, height):
        """Process frame for sorting mode"""
        # Define sorting zones
        zone_width, zone_height = 120, 80
        sorting_zones = {
            'red_bin': (50, 50, zone_width, zone_height),
            'blue_bin': (200, 50, zone_width, zone_height),
            'green_bin': (350, 50, zone_width, zone_height),
            'yellow_bin': (500, 50, zone_width, zone_height),
        }
        
        zone_colors = {
            'red_bin': (0, 0, 255),
            'blue_bin': (255, 0, 0),
            'green_bin': (0, 255, 0),
            'yellow_bin': (0, 255, 255),
        }
        
        # Draw sorting zones
        for zone_name, (x, y, w, h) in sorting_zones.items():
            color = zone_colors[zone_name]
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 3)
            cv2.putText(frame, zone_name.replace('_', ' ').upper(), 
                       (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Detect objects and check sorting
        objects = self.detect_objects(frame)
        
        for obj in objects:
            x, y, w, h = obj['bbox']
            color_name = obj['color']
            
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, color_name.upper(), (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Check if object is in correct sorting zone
            sorted_zone = self.check_sorting(obj, sorting_zones)
            if sorted_zone:
                expected_zone = f"{color_name}_bin"
                if sorted_zone == expected_zone:
                    cv2.putText(frame, "CORRECT!", (x, y+h+20), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "WRONG BIN!", (x, y+h+20), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        cv2.putText(frame, "Color Sorting Game - Place objects in matching bins", (10, height-30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def process_educational_mode(self, frame, width, height):
        """Process frame for educational mode"""
        # Detection area in center
        detect_x, detect_y = width//2 - 100, height//2 - 100
        detect_w, detect_h = 200, 200
        
        cv2.rectangle(frame, (detect_x, detect_y), 
                     (detect_x + detect_w, detect_y + detect_h), (255, 255, 255), 3)
        
        detected_color = self.detect_color_in_region(frame, detect_x, detect_y, detect_w, detect_h)
        
        if detected_color:
            cv2.putText(frame, detected_color.upper(), (detect_x, detect_y - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            
            self.handle_educational_detection(detected_color)
            
            # Quiz mode handling
            if self.quiz_mode:
                if detected_color == self.quiz_target_color:
                    cv2.putText(frame, "CORRECT! QUIZ COMPLETE!", (detect_x-50, detect_y + detect_h + 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    self.complete_quiz(True)
                elif time.time() - self.quiz_start_time > 15:  # 15 second timeout
                    cv2.putText(frame, "TIME'S UP!", (detect_x, detect_y + detect_h + 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    self.complete_quiz(False)
        
        cv2.putText(frame, "Educational Mode - Place object in white box", (10, height-30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def handle_color_detection(self, color_name):
        """Handle color detection for basic mode"""
        current_time = time.time()
        if (color_name != self.last_spoken_color or 
            current_time - self.last_speak_time > self.speak_cooldown):
            
            self.detected_color_label.config(text=color_name.upper(), 
                                           bg=self.color_info.get(color_name, {}).get('hex', '#2c3e50'))
            
            self.speak_text(f"Detected {color_name}")
            self.update_info_display(f"Detected color: {color_name}")
            
            self.last_spoken_color = color_name
            self.last_speak_time = current_time
    
    def handle_educational_detection(self, color_name):
        """Handle color detection for educational mode"""
        current_time = time.time()
        
        self.detected_color_label.config(text=color_name.upper(), 
                                       bg=self.color_info.get(color_name, {}).get('hex', '#2c3e50'))
        
        if (color_name != self.last_detected_color or 
            current_time - self.last_education_time > self.education_cooldown):
            
            if color_name in self.color_info:
                info = self.color_info[color_name]
                example = random.choice(info['examples'])
                
                # Update info display
                info_text = f"Color: {color_name.upper()}\n"
                info_text += f"Hex: {info['hex']}\n\n"
                info_text += f"Description: {info['description']}\n\n"
                info_text += f"Examples: {', '.join(info['examples'])}\n"
                
                self.info_text.delete(1.0, tk.END)
                self.info_text.insert(1.0, info_text)
                
                message = f"This is {color_name}. {info['description']}. For example, a {example} is {color_name}."
                self.speak_text(message)
                
                self.last_detected_color = color_name
                self.last_education_time = current_time
    
    def complete_quiz(self, success):
        """Complete the quiz"""
        if success:
            message = f"Excellent! You found {self.quiz_target_color}!"
            self.update_info_display(f"Quiz completed successfully! Found {self.quiz_target_color}")
        else:
            message = f"Time's up! The answer was {self.quiz_target_color}."
            self.update_info_display(f"Quiz timed out. Answer was {self.quiz_target_color}")
        
        self.speak_text(message)
        self.quiz_mode = False
        self.quiz_frame.pack_forget()
    
    def detect_objects(self, frame):
        """Detect colored objects for sorting mode"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        objects = []
        
        for color_name in ['red', 'blue', 'green', 'yellow']:
            ranges = self.color_ranges[color_name]
            mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            
            if color_name == 'red':
                mask1 = cv2.inRange(hsv, np.array(ranges[0]), np.array(ranges[1]))
                mask2 = cv2.inRange(hsv, np.array(ranges[2]), np.array(ranges[3]))
                mask = cv2.bitwise_or(mask1, mask2)
            else:
                mask = cv2.inRange(hsv, np.array(ranges[0]), np.array(ranges[1]))
            
            kernel = np.ones((5,5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:
                    x, y, w, h = cv2.boundingRect(contour)
                    center_x, center_y = x + w//2, y + h//2
                    objects.append({
                        'color': color_name,
                        'center': (center_x, center_y),
                        'bbox': (x, y, w, h),
                        'area': area
                    })
        
        return objects
    
    def check_sorting(self, obj, sorting_zones):
        """Check which sorting zone an object is in"""
        center_x, center_y = obj['center']
        
        for zone_name, (zx, zy, zw, zh) in sorting_zones.items():
            if zx <= center_x <= zx + zw and zy <= center_y <= zy + zh:
                return zone_name
        
        return None
    
    def video_loop(self):
        """Main video processing loop"""
        if self.is_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Process frame based on current mode
                processed_frame = self.process_frame(frame)
                
                # Convert frame to display in tkinter
                frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
                frame_tk = ImageTk.PhotoImage(frame_pil)
                
                self.video_label.config(image=frame_tk)
                self.video_label.image = frame_tk
        
        # Schedule next frame
        self.root.after(30, self.video_loop)
    
    def on_closing(self):
        """Handle application closing"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = ColorDetectionGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()