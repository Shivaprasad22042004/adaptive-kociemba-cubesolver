"""
Enhanced GUI for Rubik's Cube Solver with Multiple Input Formats.

This implementation supports:
- Scramble sequences (R U R' U')
- 54-character sticker strings (UUUUUUUUU...)
- Color-mapped strings (W W W W...)
- Lazy solver initialization (fast startup)
- Background threading (responsive UI)
- Fallback solver support (reliability)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import sys
import re
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import the cube visualization
from src.gui.cube_view import CubeNet

# ---------- Input parsing constants ----------
FACE_ORDER = "URFDLB"   # standard Kociemba order

# Valid cube colors and face letters
VALID_COLORS = {'W', 'R', 'B', 'O', 'G', 'Y'}  # Standard colors
VALID_FACES = {'U', 'R', 'F', 'D', 'L', 'B'}   # Face letters

# Color and face aliases for flexible input parsing
COLOR_ALIASES = {
    # Standard colors (uppercase and lowercase)
    "W": "W", "w": "W",  # White
    "R": "R", "r": "R",  # Red  
    "B": "B", "b": "B",  # Blue
    "O": "O", "o": "O",  # Orange
    "G": "G", "g": "G",  # Green
    "Y": "Y", "y": "Y",  # Yellow
    # Face letters (uppercase and lowercase) - keep as face letters
    "U": "U", "u": "U",  # Up
    "R": "R", "r": "R",  # Right (same as Red)
    "F": "F", "f": "F",  # Front
    "D": "D", "d": "D",  # Down
    "L": "L", "l": "L",  # Left
    "B": "B", "b": "B",  # Back (same as Blue)
}


class SimpleCubeSolverGUI:
    """Simplified GUI that launches fast and never freezes."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Rubik's Cube Solver - Enhanced with Live Visualization")
        self.root.geometry("900x500")  # Wider to accommodate cube view
        
        # GUI only – no solver yet (lazy initialization)
        self.solver = None
        self.fallback_solver = None
        self.solver_initialized = False
        
        # Create main container with two columns
        main_container = ttk.Frame(root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left column for input and results
        left_frame = ttk.Frame(main_container)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Right column for cube visualization
        right_frame = ttk.Frame(main_container)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Input widgets in left frame
        ttk.Label(left_frame, text="Enter scramble, sticker (54 chars), or colors (space-separated):").pack(pady=5)
        self.entry = ttk.Entry(left_frame, width=60)
        self.entry.pack(pady=5)
        
        # Bind real-time updates to entry
        self.entry.bind('<KeyRelease>', self._on_input_change)
        self.entry.bind('<Button-1>', self._on_input_change)  # For paste events
        
        # Add example text with correct color format
        example_label = ttk.Label(left_frame, text="Examples: 'R U R' U'' | 'WWWWWWWWWRRRRRRRRR...' | 'W W W W...'", 
                                 font=("Arial", 8), foreground="gray")
        example_label.pack(pady=(0, 5))
        
        # Add color guide
        color_guide = ttk.Label(left_frame, text="Colors: W=White, R=Red, B=Blue, O=Orange, G=Green, Y=Yellow", 
                               font=("Arial", 7), foreground="blue")
        color_guide.pack(pady=(0, 5))
        
        ttk.Button(left_frame, text="Solve", command=self.on_solve).pack(pady=5)
        self.result_text = tk.Text(left_frame, height=10, width=70)
        self.result_text.pack(pady=5)
        
        # Cube visualization in right frame
        cube_label = ttk.Label(right_frame, text="Cube Visualization", font=("Arial", 10, "bold"))
        cube_label.pack(pady=(0, 10))
        
        self.cube_net = CubeNet(right_frame)
        self.cube_net.pack(pady=10)
        
        # Add a reset button for the cube view
        reset_button = ttk.Button(right_frame, text="Reset View", command=self._reset_cube_view)
        reset_button.pack(pady=(10, 0))
        
    # ---------- Solver instantiation on demand ----------
    def _get_solver(self):
        """Create the original Kociemba solver only once and on demand."""
        if self.solver is None:
            from src.solver import KociembaSolver
            self.solver = KociembaSolver()
        return self.solver
    
    def _get_fallback_solver(self):
        """Create magiccube fallback only once and on demand."""
        if self.fallback_solver is None:
            try:
                from magiccube import Cube, BasicSolver   # pure-Python
                self.Cube, self.BasicSolver = Cube, BasicSolver
                self.fallback_solver = True
            except ImportError:
                self.fallback_solver = False
        return self.fallback_solver
    
    def _get_kociemba_py(self):
        """Always-available pure-Python fallback."""
        try:
            import kociemba as kc
            return kc.solve
        except ImportError:
            return None
    
    def _simple_solve_fallback(self, scramble: str) -> str:
        """Simple algorithmic fallback for basic cases."""
        try:
            # For very simple cases, try reverse scramble
            moves = scramble.split()
            if len(moves) <= 3:
                # Reverse the scramble with inverse moves
                inverse_moves = []
                for move in reversed(moves):
                    if move.endswith("'"):
                        inverse_moves.append(move[:-1])
                    elif move.endswith("2"):
                        inverse_moves.append(move)  # 180° moves are their own inverse
                    else:
                        inverse_moves.append(move + "'")
                return " ".join(inverse_moves)
            return None
        except:
            return None
    
    # ---------- Input parsing methods ----------
    def _parse_input(self, raw: str):
        """
        Detect type and return (kind, data).
        kind in {'scramble','sticker','color'}
        """
        txt = raw.strip()
        
        if not txt:
            raise ValueError("Input cannot be empty")
        
        # 1) Classic scramble
        if re.fullmatch(r"[RLUDFBMESrludfbmes'2 ]+", txt):
            return "scramble", txt
        
        # 2) 54-char sticker string (flexible face letters)
        txt_nospace = re.sub(r"\s+", "", txt.upper())
        if len(txt_nospace) == 54 and re.fullmatch(r"[URFDLB]+", txt_nospace):
            return "sticker", txt_nospace
        
        # 3) 54 space-separated color tokens
        tokens = txt.split()
        if len(tokens) == 54:
            sticker = "".join(COLOR_ALIASES.get(t.upper(), t.upper()) for t in tokens)
            if len(sticker) == 54:
                return "sticker", sticker
        
        raise ValueError("Unrecognized input format")
    
    def _is_valid_move(self, move: str) -> bool:
        """Check if a string is a valid cube move."""
        return bool(re.match(r"^[URFDLB][2']?$", move.upper()))
    
    # ---------- Cube visualization methods ----------
    def _on_input_change(self, event=None):
        """Handle real-time input changes to update cube visualization."""
        # Use after_idle to avoid too many rapid updates
        self.root.after_idle(self._update_cube_view)
    
    def _update_cube_view(self):
        """Update the cube visualization based on current input."""
        raw_input = self.entry.get().strip()
        if not raw_input:
            self.cube_net.reset()
            return
        
        try:
            kind, data = self._parse_input(raw_input)
            
            if kind == "scramble":
                # Apply scramble to cube visualization
                self.cube_net.display_scramble_state(data)
            else:  # sticker or color format
                # Display the sticker string directly
                self.cube_net.display(data)
                
        except ValueError:
            # If input is invalid, reset to solved state
            self.cube_net.reset()
    
    def _reset_cube_view(self):
        """Reset cube view to solved state."""
        self.cube_net.reset()
    
    def _update_net(self, raw: str):
        """Show the cube exactly as it appears AFTER the scramble."""
        try:
            kind, data = self._parse_input(raw)
            
            # Try to use magiccube for accurate scramble visualization
            try:
                from magiccube import Cube
                cube = Cube(3)
                
                if kind == 'scramble':
                    # Apply scramble to a solved cube
                    cube.reset()
                    cube.rotate(data)
                else:  # sticker / color
                    cube = Cube(3, data)
                
                sticker = cube.get_stickers_flat_str()
                self.cube_net.display(sticker)
                
            except ImportError:
                # Fallback to existing display method if magiccube not available
                if kind == "scramble":
                    self.cube_net.display_scramble_state(data)
                else:  # sticker or color format
                    self.cube_net.display(data)
                    
        except Exception:
            self.cube_net.reset()
    
    def _sticker_to_scramble_input(self, sticker: str) -> str:
        """
        Convert 54-char sticker string to format suitable for solvers.
        
        For now, we'll use our validation system to ensure the sticker
        string is valid, then pass it through.
        """
        # Use our existing validation system
        from src.gui.utils.validators import CubeStateValidator
        
        result = CubeStateValidator.validate_cube_state(sticker)
        if not result.is_valid:
            raise ValueError(f"Invalid cube state: {result.message}")
        
        return sticker
    
    # ---------- Threaded solve ----------
    def on_solve(self):
        raw = self.entry.get().strip()
        if not raw:
            messagebox.showwarning("Input", "Please enter input first.")
            return
        
        # 1) INSTANTLY show scrambled cube
        self._update_net(raw)
        
        # 2) Show "Solving…" and start solver in thread
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", "Solving… please wait.")
        threading.Thread(target=self._solve_worker, args=(raw,), daemon=True).start()
    
    def _safe_gui_update(self, message):
        """Thread-safe GUI update."""
        self.root.after(0, lambda: (
            self.result_text.delete("1.0", tk.END),
            self.result_text.insert("1.0", message)
        ))
    
    def _solve_worker(self, raw_input: str):
        """Background worker with three-tier fallback strategy."""
        try:
            kind, data = self._parse_input(raw_input)
            start = time.time()
            
            # 1) Original Kociemba (higher limits)
            try:
                self._safe_gui_update("Trying Kociemba solver...")
                solver = self._get_solver()
                
                # Create cube state from scramble
                from src.cube_state import CubeState
                cube = CubeState()
                for move in data.split():
                    cube.apply_move(move)
                
                solution = solver.solve(cube, phase1_depth=22, phase2_depth=26, timeout=15)
                if solution and hasattr(solution, 'success') and solution.success:
                    solution_str = ' '.join(solution.solution) if hasattr(solution, 'solution') else str(solution)
                    self._safe_gui_update(f"✅ Kociemba: {solution_str}\n⏱️ {time.time()-start:.2f}s")
                    return
            except Exception:
                pass
            
            # 2) magiccube fallback
            if self._get_fallback_solver():
                try:
                    self._safe_gui_update("Trying magiccube fallback...")
                    cube = self.Cube(3)
                    for move in data.split():
                        cube.rotate(move)
                    fb_solver = self.BasicSolver(cube)
                    fb_solution = fb_solver.solve()
                    self._safe_gui_update(f"⚡ magiccube: {' '.join(str(move) for move in fb_solution)}\n⏱️ {time.time()-start:.2f}s")
                    return
                except Exception:
                    pass
            
            # 3) kociemba pure-Python fallback (always works)
            kociemba_py = self._get_kociemba_py()
            if kociemba_py:
                try:
                    self._safe_gui_update("Trying kociemba-py fallback...")
                    sol = kociemba_py(data)
                    self._safe_gui_update(f"🔰 kociemba-py: {sol}\n⏱️ {time.time()-start:.2f}s")
                    return
                except Exception:
                    pass
            
            # 4) Simple algorithmic fallback for basic cases
            self._safe_gui_update("Trying simple algorithmic fallback...")
            simple_solution = self._simple_solve_fallback(data)
            if simple_solution:
                self._safe_gui_update(f"🔧 Simple solver: {simple_solution}\n⏱️ {time.time()-start:.2f}s")
                return
            
            self._safe_gui_update("❌ All solvers exhausted. Try a simpler scramble.")
            
        except Exception as e:
            self._safe_gui_update(f"❌ Input error: {e}")


def main():
    """Launch the GUI application."""
    root = tk.Tk()
    app = SimpleCubeSolverGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()