#!/usr/bin/env python3
"""
ColorVision Pro - Advanced Color Detection & Learning Platform
Professional color recognition system with educational features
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

class ModeSelectionScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("ColorVision Pro - Mode Selection")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        self.selected_mode = None
        
        self.create_selection_screen()
    
    def create_selection_screen(self):
        """Create the mode selection screen"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, 
                              text="ColorVision Pro", 
                              font=('Arial', 24, 'bold'), 
                              fg='white', bg='#2c3e50')
        title_label.pack(pady=(20, 40))
        
        # Subtitle
        subtitle_label = tk.Label(main_frame, 
                                 text="Choose your mode:", 
                                 font=('Arial', 16), 
                                 fg='#ecf0f1', bg='#2c3e50')
        subtitle_label.pack(pady=(0, 30))
        
        # Mode buttons
        button_frame = tk.Frame(main_frame, bg='#2c3e50')
        button_frame.pack(expand=True)
        
        # Mode 1: Color Detection
        mode1_frame = tk.Frame(button_frame, bg='#34495e', relief=tk.RAISED, bd=3)
        mode1_frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(mode1_frame, text="1. Color Detection", 
                font=('Arial', 18, 'bold'), fg='#3498db', bg='#34495e').pack(pady=10)
        tk.Label(mode1_frame, text="Basic real-time color detection with speech", 
                font=('Arial', 12), fg='white', bg='#34495e').pack(pady=(0, 10))
        
        tk.Button(mode1_frame, text="START COLOR DETECTION", 
                 command=lambda: self.start_mode("detection"),
                 font=('Arial', 14, 'bold'), bg='#3498db', fg='white',
                 width=25, height=2).pack(pady=10)
        
        # Mode 2: Color Sorting
        mode2_frame = tk.Frame(button_frame, bg='#34495e', relief=tk.RAISED, bd=3)
        mode2_frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(mode2_frame, text="2. Color Sorting", 
                font=('Arial', 18, 'bold'), fg='#e74c3c', bg='#34495e').pack(pady=10)
        tk.Label(mode2_frame, text="Interactive sorting game with visual feedback", 
                font=('Arial', 12), fg='white', bg='#34495e').pack(pady=(0, 10))
        
        tk.Button(mode2_frame, text="START COLOR SORTING", 
                 command=lambda: self.start_mode("sorting"),
                 font=('Arial', 14, 'bold'), bg='#e74c3c', fg='white',
                 width=25, height=2).pack(pady=10)
        
        # Mode 3: Educational
        mode3_frame = tk.Frame(button_frame, bg='#34495e', relief=tk.RAISED, bd=3)
        mode3_frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(mode3_frame, text="3. Educational Mode", 
                font=('Arial', 18, 'bold'), fg='#27ae60', bg='#34495e').pack(pady=10)
        tk.Label(mode3_frame, text="Learning tool for color-blind users with quiz", 
                font=('Arial', 12), fg='white', bg='#34495e').pack(pady=(0, 10))
        
        tk.Button(mode3_frame, text="START EDUCATIONAL MODE", 
                 command=lambda: self.start_mode("educational"),
                 font=('Arial', 14, 'bold'), bg='#27ae60', fg='white',
                 width=25, height=2).pack(pady=10)
        
        # Exit button
        tk.Button(main_frame, text="EXIT", 
                 command=self.root.quit,
                 font=('Arial', 12, 'bold'), bg='#95a5a6', fg='white',
                 width=15, height=2).pack(pady=30)
    
    def start_mode(self, mode):
        """Start the selected mode"""
        self.selected_mode = mode
        self.root.destroy()

class ColorDetectionGUI:
    def __init__(self, root, mode):
        self.root = root
        self.mode = mode
        self.root.title(f"ColorVision Pro - {mode.title()} Mode")
        
        # Make window fullscreen capable
        self.root.state('zoomed')  # Windows fullscreen
        self.root.configure(bg='#2c3e50')
        
        # Initialize camera and TTS
        self.cap = None
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        
        # App state
        self.is_running = False
        self.speech_enabled = True
        self.education_mode = True
        self.quiz_mode = False
        self.quiz_target_color = None
        self.quiz_start_time = 0
        self.fullscreen = False
        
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
                'examples': ['strawberry', 'fire truck', 'rose', 'apple', 'tomato', 'cherry'],
                'surroundings': ['stop signs', 'brick walls', 'red cars', 'fire hydrants', 'roses in gardens', 'red clothing'],
                'emotions': ['passion', 'love', 'anger', 'excitement', 'energy'],
                'meanings': ['danger', 'warning', 'importance', 'celebration'],
                'quiz_questions': [
                    "What emotion is red commonly associated with?",
                    "Name a traffic sign that is red",
                    "What fruit is naturally red?",
                    "What does a red light mean?"
                ],
                'hex': '#FF0000'
            },
            'blue': {
                'description': 'Blue is a cool color representing sky, water, and calmness',
                'examples': ['sky', 'ocean', 'blueberry', 'sapphire', 'jeans', 'police uniform'],
                'surroundings': ['clear sky', 'swimming pools', 'blue cars', 'denim clothing', 'blue signs', 'water bottles'],
                'emotions': ['calmness', 'peace', 'trust', 'sadness', 'serenity'],
                'meanings': ['stability', 'loyalty', 'wisdom', 'confidence'],
                'quiz_questions': [
                    "What natural element is blue?",
                    "What feeling does blue represent?",
                    "What clothing item is commonly blue?",
                    "What precious stone is blue?"
                ],
                'hex': '#0000FF'
            },
            'green': {
                'description': 'Green represents nature, growth, and harmony',
                'examples': ['grass', 'leaves', 'emerald', 'lime', 'broccoli', 'cucumber'],
                'surroundings': ['trees and plants', 'grass lawns', 'green vegetables', 'traffic lights (go)', 'dollar bills', 'recycling bins'],
                'emotions': ['harmony', 'growth', 'freshness', 'peace', 'balance'],
                'meanings': ['nature', 'money', 'go/proceed', 'environmental'],
                'quiz_questions': [
                    "What does green mean on a traffic light?",
                    "Name a green vegetable",
                    "What grows from the ground that is green?",
                    "What does green represent in nature?"
                ],
                'hex': '#00FF00'
            },
            'yellow': {
                'description': 'Yellow is bright and cheerful, like sunshine and happiness',
                'examples': ['sun', 'banana', 'lemon', 'sunflower', 'corn', 'butter'],
                'surroundings': ['school buses', 'taxi cabs', 'yellow flowers', 'caution signs', 'highlighters', 'yellow clothing'],
                'emotions': ['happiness', 'joy', 'optimism', 'energy', 'cheerfulness'],
                'meanings': ['caution', 'attention', 'brightness', 'warmth'],
                'quiz_questions': [
                    "What fruit is yellow and curved?",
                    "What emotion does yellow represent?",
                    "What vehicle is typically yellow?",
                    "What flower follows the sun and is yellow?"
                ],
                'hex': '#FFFF00'
            },
            'orange': {
                'description': 'Orange combines the energy of red and happiness of yellow',
                'examples': ['orange fruit', 'pumpkin', 'sunset', 'carrot', 'basketball', 'tiger'],
                'surroundings': ['construction cones', 'autumn leaves', 'orange flowers', 'safety vests', 'basketballs', 'orange cars'],
                'emotions': ['enthusiasm', 'creativity', 'warmth', 'excitement', 'adventure'],
                'meanings': ['creativity', 'enthusiasm', 'success', 'encouragement'],
                'quiz_questions': [
                    "What fruit shares its name with this color?",
                    "What season are leaves often orange?",
                    "What vegetable is orange and good for eyes?",
                    "What safety equipment is often orange?"
                ],
                'hex': '#FFA500'
            },
            'purple': {
                'description': 'Purple is associated with royalty, mystery, and creativity',
                'examples': ['grape', 'lavender', 'amethyst', 'eggplant', 'violet', 'plum'],
                'surroundings': ['purple flowers', 'grape vines', 'purple clothing', 'amethyst jewelry', 'lavender fields', 'purple cars'],
                'emotions': ['mystery', 'creativity', 'luxury', 'spirituality', 'imagination'],
                'meanings': ['royalty', 'nobility', 'luxury', 'magic'],
                'quiz_questions': [
                    "What fruit grows in bunches and is purple?",
                    "What does purple traditionally represent?",
                    "What flower is purple and smells nice?",
                    "What gemstone is purple?"
                ],
                'hex': '#800080'
            },
            'pink': {
                'description': 'Pink is a gentle color representing love, care, and femininity',
                'examples': ['flamingo', 'cherry blossom', 'cotton candy', 'rose', 'pig', 'bubble gum'],
                'surroundings': ['pink flowers', 'pink clothing', 'flamingos', 'pink cars', 'cotton candy', 'pink toys'],
                'emotions': ['love', 'care', 'gentleness', 'compassion', 'nurturing'],
                'meanings': ['femininity', 'romance', 'playfulness', 'youth'],
                'quiz_questions': [
                    "What bird is naturally pink?",
                    "What sweet treat is pink and fluffy?",
                    "What flower can be pink?",
                    "What emotion does pink represent?"
                ],
                'hex': '#FFC0CB'
            },
            'white': {
                'description': 'White represents purity, cleanliness, and peace',
                'examples': ['snow', 'clouds', 'milk', 'paper', 'swan', 'wedding dress'],
                'surroundings': ['white walls', 'white cars', 'snow', 'white clothing', 'white flowers', 'white appliances'],
                'emotions': ['purity', 'peace', 'cleanliness', 'innocence', 'simplicity'],
                'meanings': ['purity', 'peace', 'surrender', 'new beginnings'],
                'quiz_questions': [
                    "What falls from the sky and is white?",
                    "What do we write on that is white?",
                    "What bird is graceful and white?",
                    "What does white represent at weddings?"
                ],
                'hex': '#FFFFFF'
            },
            'black': {
                'description': 'Black represents elegance, power, and mystery',
                'examples': ['night sky', 'coal', 'raven', 'panther', 'tire', 'formal suit'],
                'surroundings': ['black cars', 'night sky', 'black clothing', 'black appliances', 'ravens', 'black cats'],
                'emotions': ['mystery', 'elegance', 'power', 'sophistication', 'formality'],
                'meanings': ['elegance', 'formality', 'mystery', 'authority'],
                'quiz_questions': [
                    "What time of day is black?",
                    "What bird is completely black?",
                    "What do people wear to formal events?",
                    "What animal is known for being black and unlucky?"
                ],
                'hex': '#000000'
            }
        }
    
    def create_gui(self):
        """Create the main GUI interface"""
        # Main container
        self.main_frame = tk.Frame(self.root, bg='#2c3e50')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create control panel (initially visible)
        self.create_control_panel()
        
        # Create video panel
        self.create_video_panel()
        
        # Create info panel (initially visible)
        self.create_info_panel()
        
        # Bind keys for fullscreen toggle
        self.root.bind('<F11>', self.toggle_fullscreen)
        self.root.bind('<Escape>', self.exit_fullscreen)
        self.root.bind('<KeyPress>', self.on_key_press)  # Handle all key presses
        self.root.focus_set()  # Ensure window can receive key events
        
        # Bind mouse events
        self.root.bind('<Motion>', self.on_mouse_motion)
        self.root.bind('<Button-3>', self.show_context_menu)  # Right-click menu
    
    def create_control_panel(self):
        """Create control buttons and mode info"""
        self.control_frame = tk.Frame(self.main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        self.control_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Mode info
        mode_info_frame = tk.Frame(self.control_frame, bg='#34495e')
        mode_info_frame.pack(side=tk.LEFT, padx=10, pady=10)
        
        mode_colors = {'detection': '#3498db', 'sorting': '#e74c3c', 'educational': '#27ae60'}
        mode_color = mode_colors.get(self.mode, '#3498db')
        
        tk.Label(mode_info_frame, text=f"ColorVision Pro - {self.mode.title()}", 
                font=('Arial', 14, 'bold'), fg=mode_color, bg='#34495e').pack(anchor=tk.W)
        
        mode_descriptions = {
            'detection': 'Basic real-time color detection with speech',
            'sorting': 'Interactive sorting game with visual feedback', 
            'educational': 'Learning tool for color-blind users with quiz'
        }
        
        tk.Label(mode_info_frame, text=mode_descriptions[self.mode], 
                font=('Arial', 10), fg='white', bg='#34495e').pack(anchor=tk.W)
        
        # Control buttons
        button_frame = tk.Frame(self.control_frame, bg='#34495e')
        button_frame.pack(side=tk.RIGHT, padx=10, pady=10)
        
        self.start_btn = tk.Button(button_frame, text="Start Camera", command=self.toggle_camera,
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  width=12, height=2)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.speech_btn = tk.Button(button_frame, text="Speech: ON", command=self.toggle_speech,
                                   font=('Arial', 12), bg='#3498db', fg='white',
                                   width=12, height=2)
        self.speech_btn.pack(side=tk.LEFT, padx=5)
        
        if self.mode == "educational":
            self.quiz_btn = tk.Button(button_frame, text="Random Quiz", command=self.start_quiz,
                                     font=('Arial', 12), bg='#e74c3c', fg='white',
                                     width=12, height=2)
            self.quiz_btn.pack(side=tk.LEFT, padx=5)
        
        self.fullscreen_btn = tk.Button(button_frame, text="Fullscreen (F11)", command=self.toggle_fullscreen,
                                       font=('Arial', 12), bg='#9b59b6', fg='white',
                                       width=15, height=2)
        self.fullscreen_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Back to Menu", command=self.back_to_menu,
                 font=('Arial', 12), bg='#95a5a6', fg='white',
                 width=12, height=2).pack(side=tk.LEFT, padx=5)
    
    def create_video_panel(self):
        """Create video display panel"""
        self.video_frame = tk.Frame(self.main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        self.video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Video title
        self.video_title = tk.Label(self.video_frame, text="Camera Feed", 
                                   font=('Arial', 14, 'bold'), fg='white', bg='#34495e')
        self.video_title.pack(pady=10)
        
        # Video display
        self.video_label = tk.Label(self.video_frame, bg='black')
        self.video_label.pack(padx=10, pady=10, expand=True, fill=tk.BOTH)
        
        # Status bar
        self.status_label = tk.Label(self.video_frame, text="Camera: Stopped", 
                                    font=('Arial', 10), fg='white', bg='#34495e')
        self.status_label.pack(pady=(0, 10))
    
    def create_info_panel(self):
        """Create information display panel"""
        self.info_frame = tk.Frame(self.main_frame, bg='#34495e', relief=tk.RAISED, bd=2, width=350)
        self.info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_frame.pack_propagate(False)
        
        tk.Label(self.info_frame, text="ColorVision Pro - Analysis", font=('Arial', 14, 'bold'),
                fg='white', bg='#34495e').pack(pady=10)
        
        # Detected color display
        self.color_display_frame = tk.Frame(self.info_frame, bg='#2c3e50', relief=tk.SUNKEN, bd=2)
        self.color_display_frame.pack(padx=10, pady=10, fill=tk.X)
        
        self.detected_color_label = tk.Label(self.color_display_frame, text="No Color Detected",
                                           font=('Arial', 16, 'bold'), fg='white', bg='#2c3e50')
        self.detected_color_label.pack(pady=20)
        
        # Color information text
        self.info_text = tk.Text(self.info_frame, height=15, width=40, font=('Arial', 10),
                                bg='#ecf0f1', fg='#2c3e50', wrap=tk.WORD)
        self.info_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Quiz information
        self.quiz_frame = tk.Frame(self.info_frame, bg='#e74c3c', relief=tk.RAISED, bd=2)
        self.quiz_label = tk.Label(self.quiz_frame, text="", font=('Arial', 12, 'bold'),
                                  fg='white', bg='#e74c3c')
        self.quiz_label.pack(pady=10)
        
        # Instructions
        instructions_frame = tk.Frame(self.info_frame, bg='#34495e')
        instructions_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(instructions_frame, text="Instructions", font=('Arial', 12, 'bold'),
                fg='white', bg='#34495e').pack()
        
        instructions = {
            'detection': "Place objects in detection zones\nF11: Fullscreen | ESC: Exit fullscreen\nRight-click: Menu",
            'sorting': "Place objects in matching color bins\nF11: Fullscreen | ESC: Exit fullscreen\nRight-click: Menu",
            'educational': "Place object in white box for detailed learning\nAuto-quiz after detection | Manual quiz available\nF11: Fullscreen | ESC: Exit | Right-click: Menu"
        }
        
        tk.Label(instructions_frame, text=instructions[self.mode], 
                font=('Arial', 9), fg='#ecf0f1', bg='#34495e', justify=tk.LEFT).pack()
    
    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode"""
        self.fullscreen = not self.fullscreen
        
        if self.fullscreen:
            # Store current layout state
            self.stored_layout = True
            
            # Hide control and info panels
            self.control_frame.pack_forget()
            self.info_frame.pack_forget()
            self.video_title.pack_forget()
            self.status_label.pack_forget()
            
            # Reconfigure video frame for fullscreen
            self.video_frame.pack_forget()
            self.video_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
            self.video_label.pack_forget()
            self.video_label.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
            
            # Add fullscreen instructions overlay
            self.create_fullscreen_overlay()
            
            self.root.attributes('-fullscreen', True)
            self.root.focus_set()  # Ensure key events work
            
        else:
            self.exit_fullscreen()
    
    def exit_fullscreen(self, event=None):
        """Exit fullscreen mode"""
        self.fullscreen = False
        self.root.attributes('-fullscreen', False)
        
        # Remove fullscreen overlay if it exists
        if hasattr(self, 'fullscreen_overlay'):
            self.fullscreen_overlay.destroy()
            delattr(self, 'fullscreen_overlay')
        
        # Clear and reset main frame
        for widget in self.main_frame.winfo_children():
            widget.pack_forget()
        
        # Restore all panels in correct order
        self.control_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Create content frame for video and info
        content_frame = tk.Frame(self.main_frame, bg='#2c3e50')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Restore video frame
        self.video_frame.pack_forget()
        self.video_frame = tk.Frame(content_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        self.video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Restore video components
        self.video_title.pack(pady=10)
        self.video_label.pack(padx=10, pady=10, expand=True, fill=tk.BOTH)
        self.status_label.pack(pady=(0, 10))
        
        # Restore info frame
        self.info_frame.pack_forget()
        self.info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Update button text
        self.fullscreen_btn.config(text="Fullscreen (F11)")
        
        # Ensure focus for key events
        self.root.focus_set()
    
    def create_fullscreen_overlay(self):
        """Create overlay with instructions for fullscreen mode"""
        self.fullscreen_overlay = tk.Frame(self.video_frame, bg='black')
        self.fullscreen_overlay.place(relx=0, rely=0, relwidth=1, relheight=0.1)
        
        instructions = tk.Label(self.fullscreen_overlay, 
                               text="FULLSCREEN MODE - Press ESC or F11 to exit | Double-click to toggle",
                               font=('Arial', 14, 'bold'), fg='white', bg='black')
        instructions.pack(expand=True)
        
        # Auto-hide overlay after 3 seconds
        self.root.after(3000, self.hide_fullscreen_overlay)
    
    def hide_fullscreen_overlay(self):
        """Hide the fullscreen overlay"""
        if hasattr(self, 'fullscreen_overlay'):
            self.fullscreen_overlay.place_forget()
    
    def show_fullscreen_overlay(self):
        """Show the fullscreen overlay temporarily"""
        if hasattr(self, 'fullscreen_overlay') and self.fullscreen:
            self.fullscreen_overlay.place(relx=0, rely=0, relwidth=1, relheight=0.1)
            self.root.after(3000, self.hide_fullscreen_overlay)
    
    def on_key_press(self, event):
        """Handle key press events"""
        if self.fullscreen:
            if event.keysym == 'Escape' or event.keysym == 'F11':
                self.exit_fullscreen()
            else:
                # Show overlay on any key press in fullscreen
                self.show_fullscreen_overlay()
    
    def on_mouse_motion(self, event):
        """Handle mouse motion in fullscreen"""
        if self.fullscreen:
            # Show overlay when mouse moves to top of screen
            if event.y < 50:
                self.show_fullscreen_overlay()
    
    def show_context_menu(self, event):
        """Show right-click context menu"""
        if self.fullscreen:
            context_menu = tk.Menu(self.root, tearoff=0)
            context_menu.add_command(label="Exit Fullscreen", command=self.exit_fullscreen)
            context_menu.add_separator()
            context_menu.add_command(label="Toggle Speech", command=self.toggle_speech)
            if self.mode == "educational":
                context_menu.add_command(label="Start Quiz", command=self.start_quiz)
            
            try:
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()

    def back_to_menu(self):
        """Return to mode selection menu"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()
        
        # Restart the application
        root = tk.Tk()
        selection_screen = ModeSelectionScreen(root)
        root.mainloop()
        
        if selection_screen.selected_mode:
            root = tk.Tk()
            app = ColorDetectionGUI(root, selection_screen.selected_mode)
            root.mainloop()
    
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
        """Start manual color identification quiz"""
        if not self.quiz_mode and self.mode == "educational":
            self.generate_random_quiz()
    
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
        
        if self.mode == "detection":
            return self.process_detection_mode(frame, width, height)
        elif self.mode == "sorting":
            return self.process_sorting_mode(frame, width, height)
        elif self.mode == "educational":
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
            
            # Enhanced quiz mode handling
            if self.quiz_mode:
                time_elapsed = time.time() - self.quiz_start_time
                time_left = max(0, 20 - int(time_elapsed))  # 20 second timeout
                
                # Show quiz question and timer on video
                if hasattr(self, 'current_quiz_question'):
                    cv2.putText(frame, f"Q: {self.current_quiz_question}", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                
                cv2.putText(frame, f"Time: {time_left}s", (detect_x + detect_w - 100, detect_y - 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                if detected_color == self.quiz_target_color:
                    cv2.putText(frame, "CORRECT! EXCELLENT!", (detect_x-80, detect_y + detect_h + 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 3)
                    cv2.putText(frame, f"You found {detected_color.upper()}!", (detect_x-60, detect_y + detect_h + 80), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    self.complete_quiz(True)
                elif time_elapsed > 20:  # 20 second timeout
                    cv2.putText(frame, "TIME'S UP!", (detect_x-20, detect_y + detect_h + 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    cv2.putText(frame, f"Answer: {self.quiz_target_color.upper()}", (detect_x-40, detect_y + detect_h + 80), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    self.complete_quiz(False)
                else:
                    # Show encouragement
                    cv2.putText(frame, f"Find {self.quiz_target_color.upper()}!", (detect_x-40, detect_y + detect_h + 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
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
        """Handle color detection for educational mode with enhanced information"""
        current_time = time.time()
        
        self.detected_color_label.config(text=color_name.upper(), 
                                       bg=self.color_info.get(color_name, {}).get('hex', '#2c3e50'))
        
        if (color_name != self.last_detected_color or 
            current_time - self.last_education_time > self.education_cooldown):
            
            if color_name in self.color_info:
                info = self.color_info[color_name]
                
                # Provide comprehensive color education
                self.provide_color_education(color_name, info)
                
                # Auto-generate quiz after education
                self.root.after(8000, lambda: self.auto_generate_quiz(color_name))
                
                self.last_detected_color = color_name
                self.last_education_time = current_time
    
    def provide_color_education(self, color_name, info):
        """Provide comprehensive education about the detected color"""
        # Update detailed info display
        info_text = f"🎨 COLOR: {color_name.upper()}\n"
        info_text += f"Hex Code: {info['hex']}\n"
        info_text += "=" * 30 + "\n\n"
        
        info_text += f"📝 DESCRIPTION:\n{info['description']}\n\n"
        
        info_text += f"🌟 EXAMPLES:\n"
        for i, example in enumerate(info['examples'][:4], 1):
            info_text += f"{i}. {example.title()}\n"
        info_text += "\n"
        
        info_text += f"🏠 LOOK AROUND YOU:\n"
        surroundings = random.sample(info['surroundings'], min(4, len(info['surroundings'])))
        for i, item in enumerate(surroundings, 1):
            info_text += f"{i}. {item.title()}\n"
        info_text += "\n"
        
        info_text += f"💭 EMOTIONS & FEELINGS:\n"
        emotions = random.sample(info['emotions'], min(3, len(info['emotions'])))
        info_text += f"{', '.join(emotions).title()}\n\n"
        
        info_text += f"🎯 MEANINGS:\n"
        meanings = random.sample(info['meanings'], min(3, len(info['meanings'])))
        info_text += f"{', '.join(meanings).title()}\n"
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        
        # Comprehensive speech message
        example = random.choice(info['examples'])
        surrounding = random.choice(info['surroundings'])
        emotion = random.choice(info['emotions'])
        
        message = f"This is {color_name}. {info['description']}. "
        message += f"You can find {color_name} in {example} and {surrounding}. "
        message += f"{color_name.title()} makes people feel {emotion}. "
        message += f"Look around you for more {color_name} objects!"
        
        self.speak_text(message)
        self.update_info_display(f"Detected {color_name} - Comprehensive education provided")
    
    def auto_generate_quiz(self, color_name):
        """Automatically generate a quiz question based on detected color"""
        if not self.quiz_mode and color_name in self.color_info:
            info = self.color_info[color_name]
            
            # Select a random quiz question for this color
            if 'quiz_questions' in info and info['quiz_questions']:
                question = random.choice(info['quiz_questions'])
                
                # Start automatic quiz
                self.quiz_mode = True
                self.quiz_target_color = color_name
                self.quiz_start_time = time.time()
                self.current_quiz_question = question
                
                self.quiz_frame.pack(fill=tk.X, padx=10, pady=5)
                self.quiz_label.config(text=f"QUIZ: {question}")
                
                message = f"Quiz time! {question} Show me the answer by placing a {color_name} object in the box!"
                self.speak_text(message)
                self.update_info_display(f"Auto-quiz started: {question}")
    
    def generate_random_quiz(self):
        """Generate a random quiz from any color"""
        available_colors = list(self.color_info.keys())
        color_name = random.choice(available_colors)
        info = self.color_info[color_name]
        
        if 'quiz_questions' in info and info['quiz_questions']:
            question = random.choice(info['quiz_questions'])
            
            self.quiz_mode = True
            self.quiz_target_color = color_name
            self.quiz_start_time = time.time()
            self.current_quiz_question = question
            
            self.quiz_frame.pack(fill=tk.X, padx=10, pady=5)
            self.quiz_label.config(text=f"QUIZ: {question}")
            
            message = f"Random quiz! {question} Find and show me a {color_name} object!"
            self.speak_text(message)
            self.update_info_display(f"Random quiz: {question}")
    
    def complete_quiz(self, success):
        """Complete the quiz with detailed feedback"""
        if success:
            # Provide positive reinforcement and additional learning
            info = self.color_info.get(self.quiz_target_color, {})
            example = random.choice(info.get('examples', [self.quiz_target_color]))
            
            message = f"Excellent! You found {self.quiz_target_color}! "
            message += f"Great job! {self.quiz_target_color.title()} is also found in {example}. "
            message += f"You're learning colors very well!"
            
            self.update_info_display(f"✅ Quiz SUCCESS! Found {self.quiz_target_color}")
            
            # Schedule next random quiz
            self.root.after(10000, self.generate_random_quiz)
            
        else:
            # Provide educational feedback even on timeout
            info = self.color_info.get(self.quiz_target_color, {})
            examples = info.get('examples', [])
            
            message = f"Time's up! The answer was {self.quiz_target_color}. "
            if examples:
                example = random.choice(examples)
                message += f"Remember, you can find {self.quiz_target_color} in things like {example}. "
            message += f"Keep practicing!"
            
            self.update_info_display(f"⏰ Quiz timeout - Answer: {self.quiz_target_color}")
        
        self.speak_text(message)
        self.quiz_mode = False
        self.quiz_frame.pack_forget()
        
        # Clear quiz question
        if hasattr(self, 'current_quiz_question'):
            delattr(self, 'current_quiz_question')
    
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
                
                # Get current video label size for dynamic resizing
                label_width = self.video_label.winfo_width()
                label_height = self.video_label.winfo_height()
                
                if label_width > 1 and label_height > 1:  # Valid dimensions
                    frame_pil = frame_pil.resize((label_width, label_height), Image.Resampling.LANCZOS)
                else:
                    frame_pil = frame_pil.resize((800, 600), Image.Resampling.LANCZOS)
                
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
    # Start with mode selection screen
    root = tk.Tk()
    selection_screen = ModeSelectionScreen(root)
    root.mainloop()
    
    # If a mode was selected, start the main app
    if selection_screen.selected_mode:
        root = tk.Tk()
        app = ColorDetectionGUI(root, selection_screen.selected_mode)
        root.protocol("WM_DELETE_WINDOW", app.on_closing)
        root.mainloop()

if __name__ == "__main__":
    main()