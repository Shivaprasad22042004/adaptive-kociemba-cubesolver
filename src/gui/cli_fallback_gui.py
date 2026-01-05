"""
CLI Fallback GUI for Kociemba Cube Solver - Grok-3 Solution

This implements the Grok-3 solution using the CLI solver as a reliable fallback
via subprocess calls.
"""

import tkinter as tk
from tkinter import ttk
import threading
import subprocess
import time
from typing import Optional

# Import solver components
from src.solver import KociembaSolver
from src.cube_state import CubeState


class CLIFallbackGUI:
    """GUI with CLI subprocess fallback for reliability."""
    
    def __init__(self):
        """Initialize GUI with single solver instance."""
        self.root = tk.Tk()
        self.root.title("Kociemba Cube Solver - CLI Fallback")
        self.root.geometry("700x500")
        
        # Initialize solver once
        self.solver = None  # Will be initialized on first use
        
        self.setup_ui()
        
    def setup_ui(self):
        """Create the user interface."""
        # Title
        title_label = tk.Label(
            self.root, 
            text="Kociemba Two-Phase Rubik's Cube Solver",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)
        
        # Input section
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(input_frame, text="Enter Scramble:", font=("Arial", 12)).pack(anchor=tk.W)
        
        self.scramble_entry = tk.Entry(input_frame, width=70, font=("Arial", 11))
        self.scramble_entry.pack(fill=tk.X, pady=5)
        self.scramble_entry.insert(0, "R U R' U'")
        
        # Button frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.solve_button = tk.Button(
            button_frame, 
            text="Solve Cube", 
            command=self.start_solve,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        )
        self.solve_button.pack(side=tk.LEFT, padx=5)
        
        self.test_complex_button = tk.Button(
            button_frame, 
            text="Test Complex Scramble", 
            command=self.test_complex_scramble,
            font=("Arial", 10),
            bg="#FF9800",
            fg="white",
            padx=15,
            pady=5
        )
        self.test_complex_button.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(
            self.root, 
            text="Ready to solve", 
            font=("Arial", 10),
            fg="blue"
        )
        self.status_label.pack()
        
        # Output section
        output_frame = tk.Frame(self.root)
        output_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(output_frame, text="Solution:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        # Text area with scrollbar
        text_frame = tk.Frame(output_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.solution_text = tk.Text(
            text_frame, 
            height=15, 
            wrap=tk.WORD,
            font=("Courier", 10)
        )
        scrollbar = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.solution_text.yview)
        self.solution_text.configure(yscrollcommand=scrollbar.set)
        
        self.solution_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def test_complex_scramble(self):
        """Insert the complex test scramble."""
        complex_scramble = "U' F2 L2 B2 U2 F2 U F2 L2 F2 U2 B' U B' D R' F2 U B2 D2"
        self.scramble_entry.delete(0, tk.END)
        self.scramble_entry.insert(0, complex_scramble)
        
    def start_solve(self):
        """Start solving in background thread."""
        scramble = self.scramble_entry.get().strip()
        
        if not scramble:
            self.update_output("Please enter a scramble sequence.")
            return
            
        # Disable button and show status
        self.solve_button.config(state="disabled")
        self.test_complex_button.config(state="disabled")
        self.status_label.config(text="Solving...", fg="orange")
        self.update_output("Solving... (please wait)")
        
        # Run in background thread
        threading.Thread(target=self.solve, args=(scramble,), daemon=True).start()
        
    def solve(self, scramble: str):
        """Main solve method with multiple fallback strategies."""
        start_time = time.time()
        
        try:
            # Attempt 1: Try original solver with default depths
            self.update_status("Trying original solver (default depths)...")
            result = self.try_original_solver(scramble, 12, 18)
            
            if result:
                elapsed_time = time.time() - start_time
                self.display_result(result, scramble, elapsed_time, "Original Solver (Default)")
                return
                
            # Attempt 2: Try original solver with higher depths
            self.update_status("Trying original solver (higher depths)...")
            result = self.try_original_solver(scramble, 20, 24)
            
            if result:
                elapsed_time = time.time() - start_time
                self.display_result(result, scramble, elapsed_time, "Original Solver (Higher Depths)")
                return
                
            # Attempt 3: CLI Fallback
            self.update_status("Trying CLI fallback...")
            solution, elapsed_time = self.fallback_solve_cli(scramble, start_time)
            self.display_cli_result(solution, scramble, elapsed_time)
            
        except Exception as e:
            elapsed_time = time.time() - start_time
            self.update_output(f"Error: {str(e)}\nTime: {elapsed_time:.2f} seconds")
        finally:
            self.reset_buttons()
            
    def try_original_solver(self, scramble: str, phase1_depth: int, phase2_depth: int):
        """Try the original solver with specified depths."""
        try:
            # Initialize solver if needed
            if self.solver is None:
                self.solver = KociembaSolver()
            
            # Parse scramble
            moves = scramble.strip().split()
            cube = CubeState()
            
            for move in moves:
                cube.apply_move(move)
            
            # Solve with specified depths
            result = self.solver.solve(cube, phase1_depth, phase2_depth)
            
            if result.success:
                return result
            else:
                return None
                
        except Exception:
            return None
            
    def fallback_solve_cli(self, scramble: str, start_time: float):
        """Use CLI solver as fallback via subprocess."""
        try:
            # Run CLI solver
            result = subprocess.run(
                ['python', '-m', 'src.cli', 'solve', '--scramble', scramble],
                capture_output=True, 
                text=True, 
                timeout=60,  # 60 second timeout
                cwd='.'  # Run from project root
            )
            
            elapsed_time = time.time() - start_time
            
            if result.returncode == 0:
                return result.stdout.strip(), elapsed_time
            else:
                return f"CLI Error: {result.stderr.strip()}", elapsed_time
                
        except subprocess.TimeoutExpired:
            elapsed_time = time.time() - start_time
            return "Error: CLI solver timeout (60s)", elapsed_time
        except Exception as e:
            elapsed_time = time.time() - start_time
            return f"Error: CLI fallback failed - {str(e)}", elapsed_time
            
    def display_result(self, result, scramble: str, elapsed_time: float, method: str):
        """Display successful result from original solver."""
        output = f"Scramble: {scramble}\n"
        output += f"Method: {method}\n\n"
        output += f"✅ Solution found!\n"
        output += f"Solution: {' '.join(result.solution)}\n"
        output += f"Total moves: {result.total_moves}\n"
        output += f"Solve time: {elapsed_time:.3f}s\n"
        output += f"Optimal: {'Yes' if result.is_optimal else 'No'}\n\n"
        output += f"Phase breakdown:\n"
        output += f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s\n"
        output += f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s\n"
        output += f"  Nodes searched: {result.nodes_searched}\n"
        
        self.update_output(output)
        self.update_status(f"Solved in {elapsed_time:.2f}s - {result.total_moves} moves", "green")
        
    def display_cli_result(self, solution: str, scramble: str, elapsed_time: float):
        """Display result from CLI fallback."""
        output = f"Scramble: {scramble}\n"
        output += f"Method: CLI Fallback\n\n"
        
        if "Error:" in solution:
            output += f"❌ {solution}\n"
            output += f"Time: {elapsed_time:.3f}s\n"
            self.update_status("All solve attempts failed", "red")
        else:
            output += f"✅ Solution found using CLI fallback!\n"
            output += f"CLI Output:\n{solution}\n"
            output += f"Total time: {elapsed_time:.3f}s\n"
            self.update_status(f"Solved with CLI fallback in {elapsed_time:.2f}s", "green")
        
        self.update_output(output)
        
    def update_output(self, text: str):
        """Update output text area (thread-safe)."""
        self.root.after(0, lambda: [
            self.solution_text.delete(1.0, tk.END),
            self.solution_text.insert(tk.END, text)
        ])
        
    def update_status(self, text: str, color: str = "blue"):
        """Update status label (thread-safe)."""
        self.root.after(0, lambda: self.status_label.config(text=text, fg=color))
        
    def reset_buttons(self):
        """Reset buttons to normal state (thread-safe)."""
        self.root.after(0, lambda: [
            self.solve_button.config(state="normal"),
            self.test_complex_button.config(state="normal"),
            self.status_label.config(text="Ready to solve", fg="blue")
        ])
        
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    app = CLIFallbackGUI()
    app.run()


if __name__ == "__main__":
    main()