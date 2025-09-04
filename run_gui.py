#!/usr/bin/env python3
"""
ColorVision Pro - Main Launcher
Professional Color Detection & Learning Platform
"""

import sys
import os

def main():
    try:
        print("Starting ColorVision Pro...")
        from enhanced_gui import main as enhanced_gui_main
        enhanced_gui_main()
    except ImportError as e:
        print(f"Import error: {e}")
        print("Please install required dependencies:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()