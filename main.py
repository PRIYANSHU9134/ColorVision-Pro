#!/usr/bin/env python3
"""
ColorVision Pro - Terminal Version
Professional Color Detection & Learning Platform
"""

import sys
import os

def print_banner():
    print("=" * 60)
    print("           COLORVISION PRO")
    print("    Professional Color Detection Platform")
    print("=" * 60)
    print("Choose your mode:")
    print("1. Color Detection - Basic real-time color detection")
    print("2. Color Sorting - Interactive sorting game")
    print("3. Educational Mode - Learning tool for color-blind users")
    print("4. Exit")
    print("=" * 60)

def main():
    while True:
        print_banner()
        
        try:
            choice = input("Enter your choice (1-4): ").strip()
            
            if choice == '1':
                print("\nStarting Color Detection Mode...")
                from color_detector import ColorDetector
                detector = ColorDetector()
                detector.run()
                
            elif choice == '2':
                print("\nStarting Color Sorting Mode...")
                from color_sorter import ColorSorter
                sorter = ColorSorter()
                sorter.run()
                
            elif choice == '3':
                print("\nStarting Educational Mode...")
                from educational_mode import ColorEducationApp
                app = ColorEducationApp()
                app.run()
                
            elif choice == '4':
                print("Thank you for using ColorVision Pro!")
                sys.exit(0)
                
            else:
                print("Invalid choice. Please enter 1, 2, 3, or 4.")
                input("Press Enter to continue...")
                
        except KeyboardInterrupt:
            print("\n\nExiting application...")
            sys.exit(0)
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Please make sure your camera is connected and try again.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()