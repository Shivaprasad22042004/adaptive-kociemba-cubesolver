#!/usr/bin/env python3
"""
Launch the CLI Fallback GUI (Grok-3 Solution) - Subprocess Fallback Approach

This launcher starts the GUI with CLI subprocess fallback.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from src.gui.cli_fallback_gui import main
    
    if __name__ == "__main__":
        print("🚀 Starting CLI Fallback GUI (Subprocess Approach)...")
        main()
        
except Exception as e:
    print(f"❌ Error starting CLI Fallback GUI: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure you're in the project root directory")
    print("2. Ensure all dependencies are installed: pip install -r requirements.txt")
    print("3. Check that src/cli.py works: python -m src.cli solve --scramble \"R U R' U'\"")
    sys.exit(1)