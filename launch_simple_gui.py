#!/usr/bin/env python3
"""
Launch the Simple GUI (Grok-4 Solution) - Lazy Initialization Approach

This launcher starts the simple GUI with lazy solver initialization.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from src.gui.simple_gui import main
    
    if __name__ == "__main__":
        print("🚀 Starting Simple GUI (Lazy Initialization)...")
        main()
        
except Exception as e:
    print(f"❌ Error starting Simple GUI: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure you're in the project root directory")
    print("2. Ensure all dependencies are installed: pip install -r requirements.txt")
    print("3. Check that src/solver.py and src/cube_state.py exist")
    sys.exit(1)