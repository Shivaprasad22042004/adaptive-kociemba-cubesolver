#!/usr/bin/env python3
"""
Cross-platform launcher for Rubik's Cube Solver GUI.

This script automatically installs dependencies and launches the GUI.
Works on Windows, macOS, and Linux.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQ = ROOT / "requirements.txt"
LAUNCHER = ROOT / "gui_launcher.py"

if __name__ == "__main__":
    print("🎲 Rubik's Cube Solver - Starting...")
    
    try:
        # 1. Ensure dependencies
        print("📦 Installing dependencies...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q", "-r", str(REQ)
        ])
        print("✅ Dependencies installed successfully!")
        
        # 2. Launch GUI
        print("🚀 Launching GUI...")
        subprocess.call([sys.executable, str(LAUNCHER)])
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        print("Please make sure you have Python and pip installed.")
        input("Press Enter to exit...")
        sys.exit(1)
    except FileNotFoundError:
        print("❌ Python not found. Please install Python 3.7+ and try again.")
        input("Press Enter to exit...")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        input("Press Enter to exit...")
        sys.exit(1)