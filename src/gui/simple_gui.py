"""
Simple GUI for Kociemba Cube Solver - Lazy Initialization Approach

This implements the Grok-4 solution with lazy solver initialization to avoid
the infinite loop problem during GUI startup.
"""

import tkinter as tk
from tkinter import ttk
from threading import Thread
import time
from typing import Optional

# Import solver components
from src.solver import KociembaSolver
from src.cube_state import CubeState


class SimpleCubeSolverGUI:
    """Simple GUI with lazy solver initialization."""
    
    def __init__(self):
        """Initialize GUI without creating solver instance."""
        self.root = tk.Tk()
        self.root.title("Kociemba Rubik's Cube Solver")
        self.root.geometry("600x400")
        
        # Solver will be created only when needed
        self.solver: Optional[KociembaSolver] = None
        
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
        
        self.scramble_entry = tk.Entry(input_frame, width=60, font=("Arial", 11))
        self.scramble_entry.pack(fill=tk.X, pady=5)
        self.scramble_entry.insert(0, "R U R' U'")
        
        # Solve button
        self.solve_button = tk.Button(
            self.root, 
            text="Solve Cube", 
            command=self.start_solve_thread,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=5
        )
        self.solve_button.pack(pady=10)
        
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
        
        self.output_text = tk.Text(
            text_frame, 
            height=10, 
            wrap=tk.WORD,
            font=("Courier", 10)
        )
        scrollbar = tk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        self.output_text.configure(yscrollcommand=scrollbar.set)
        
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def start_solve_thread(self):
        """Start solving in a background thread to keep GUI responsive."""
        scramble = self.scramble_entry.get().strip()
        
        if not scramble:
            self.update_output("Please enter a scramble sequence.")
            return
            
        # Disable button and show status
        self.solve_button.config(state="disabled", text="Solving...")
        self.status_label.config(text="Solving...", fg="orange")
        self.update_output("Solving cube, please wait...")
        
        # Run in background thread
        thread = Thread(target=self.solve_scramble, args=(scramble,))
        thread.daemon = True
        thread.start()
        
    def solve_scramble(self, scramble: str):
        """Solve the scramble with progressive depth and fallback strategies."""
        start_time = time.time()
        
        try:
            # Initialize solver here (lazy initialization)
            if self.solver is None:
                self.update_status("Initializing solver...")
                self.solver = KociembaSolver()
                self.update_status("Solver initialized. Solving...")
            
            # Parse scramble moves
            moves = scramble.strip().split()
            if not moves:
                self.update_output("Error: Empty scramble sequence")
                self.reset_button()
                return
                
            # Create cube and apply moves
            cube = CubeState()
            for move in moves:
                try:
                    cube.apply_move(move)
                except ValueError as e:
                    self.update_output(f"Error: Invalid move '{move}': {str(e)}")
                    self.reset_button()
                    return
            
            # Try solving with progressive depth increases
            depth_attempts = [
                (12, 18),   # Default
                (15, 20),   # Slightly higher
                (18, 22),   # Higher
                (20, 24),   # Even higher
                (22, 26),   # Maximum reasonable
            ]
            
            for i, (phase1_depth, phase2_depth) in enumerate(depth_attempts):
                self.update_status(f"Trying depth limits: Phase1={phase1_depth}, Phase2={phase2_depth}")
                
                try:
                    result = self.solver.solve(cube, phase1_depth, phase2_depth)
                    
                    if result.success:
                        elapsed = time.time() - start_time
                        self.display_success(result, scramble, elapsed, f"Attempt {i+1}")
                        return
                        
                except Exception as e:
                    # Continue to next depth attempt
                    continue
            
            # If all attempts failed, try fallback
            self.try_fallback_solve(scramble, moves, start_time)
            
        except Exception as e:
            elapsed = time.time() - start_time
            self.update_output(f"Error during solve: {str(e)}\nTime: {elapsed:.2f} seconds")
            self.reset_button()
            
    def try_fallback_solve(self, scramble: str, moves: list, start_time: float):
        """Try fallback solving strategies."""
        self.update_status("Trying fallback strategies...")
        
        try:
            # Try magiccube if available
            import magiccube
            
            self.update_status("Using magiccube fallback...")
            
            # Create cube and apply scramble
            cube = magiccube.Cube(3)
            for move in moves:
                cube.rotate(move)
            
            # Solve
            solver = magiccube.BasicSolver(cube)
            solution_moves = solver.solve()
            
            if solution_moves:
                elapsed = time.time() - start_time
                solution_str = ' '.join([str(move) for move in solution_moves])
                
                output = f"Scramble: {scramble}\n\n"
                output += f"✅ Solution found using Magiccube fallback!\n"
                output += f"Solution: {solution_str}\n"
                output += f"Total moves: {len(solution_moves)}\n"
                output += f"Solve time: {elapsed:.3f}s\n"
                output += f"Solver: Magiccube Fallback\n"
                
                self.update_output(output)
                self.update_status(f"Solved with fallback in {elapsed:.2f}s", "green")
                self.reset_button()
                return
                
        except ImportError:
            pass
        except Exception as e:
            pass
        
        # If all fallbacks failed
        elapsed = time.time() - start_time
        output = f"Scramble: {scramble}\n\n"
        output += f"❌ All solving attempts failed\n"
        output += f"Search time: {elapsed:.3f}s\n"
        output += f"\n💡 Suggestions:\n"
        output += f"• This scramble may be very complex\n"
        output += f"• Try a simpler scramble to test the solver\n"
        output += f"• Check that the scramble is valid\n"
        
        self.update_output(output)
        self.update_status("All solve attempts failed", "red")
        self.reset_button()
        
    def display_success(self, result, scramble: str, elapsed: float, method: str):
        """Display successful solve result."""
        output = f"Scramble: {scramble}\n\n"
        output += f"✅ Solution found!\n"
        output += f"Solution: {' '.join(result.solution)}\n"
        output += f"Total moves: {result.total_moves}\n"
        output += f"Solve time: {elapsed:.3f}s\n"
        output += f"Method: {method}\n"
        output += f"Optimal: {'Yes' if result.is_optimal else 'No'}\n\n"
        output += f"Phase breakdown:\n"
        output += f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s\n"
        output += f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s\n"
        output += f"  Nodes searched: {result.nodes_searched}\n"
        
        self.update_output(output)
        self.update_status(f"Solved in {elapsed:.2f}s - {result.total_moves} moves", "green")
        self.reset_button()
        
    def update_output(self, text: str):
        """Update output text area (thread-safe)."""
        self.root.after(0, lambda: [
            self.output_text.delete(1.0, tk.END),
            self.output_text.insert(tk.END, text)
        ])
        
    def update_status(self, text: str, color: str = "blue"):
        """Update status label (thread-safe)."""
        self.root.after(0, lambda: self.status_label.config(text=text, fg=color))
        
    def reset_button(self):
        """Reset solve button to normal state (thread-safe)."""
        self.root.after(0, lambda: [
            self.solve_button.config(state="normal", text="Solve Cube"),
            self.status_label.config(text="Ready to solve", fg="blue")
        ])
        
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    app = SimpleCubeSolverGUI()
    app.run()


if __name__ == "__main__":
    main()