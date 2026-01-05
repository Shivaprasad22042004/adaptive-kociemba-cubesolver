#!/usr/bin/env python3
"""
Simple launcher for the Rubik's Cube Solver GUI.

This script launches the simplified GUI that starts fast and never freezes.
"""

import sys
import tkinter as tk
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """Main entry point for the GUI application."""
    try:
        # Import the GUI class
        from src.gui.main_app import SimpleCubeSolverGUI
        
        # Launch the GUI
        root = tk.Tk()
        app = SimpleCubeSolverGUI(root)
        
        print("✅ GUI launched successfully!")
        print("Enter a scramble and click 'Solve' to test the solver.")
        
        root.mainloop()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required files are present.")
        input("Press Enter to exit...")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error launching GUI: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()