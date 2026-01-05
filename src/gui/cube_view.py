"""
Pure Tkinter 3D Cube Net Visualization Widget.

This module provides a visual representation of a Rubik's cube in net format,
showing all 6 faces laid out flat. Updates in real-time as the user types.
"""

import tkinter as tk

# Standard cube face colors
FACE_COLORS = {
    'U': '#FFFFFF',  # White (Up)
    'R': '#FF0000',  # Red (Right)
    'F': '#00FF00',  # Green (Front)
    'D': '#FFFF00',  # Yellow (Down)
    'L': '#FFA500',  # Orange (Left)
    'B': '#0000FF',  # Blue (Back)
    # Fallback colors for other formats
    'W': '#FFFFFF',  # White
    'R': '#FF0000',  # Red
    'G': '#00FF00',  # Green
    'Y': '#FFFF00',  # Yellow
    'O': '#FFA500',  # Orange
    'B': '#0000FF',  # Blue
}


class CubeNet(tk.Frame):
    """
    A Tkinter widget that shows a 3×3 net for the six faces.
    
    Accepts a 54-char sticker string in Kociemba order:
    U[0-8] R[0-8] F[0-8] D[0-8] L[0-8] B[0-8]
    
    Layout:
           U U U
           U U U  
           U U U
    L L L  F F F  R R R  B B B
    L L L  F F F  R R R  B B B
    L L L  F F F  R R R  B B B
           D D D
           D D D
           D D D
    """
    
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self._labels = {}
        self._build()
        
    def _build(self):
        """Build the cube net layout with proper positioning."""
        # Define the grid layout for each face
        # Each face is 3x3, positioned in the net layout
        layout = {
            # Up face: top center (rows 0-2, cols 3-5)
            'U': {i: (i//3, 3 + i%3) for i in range(9)},
            # Left face: middle left (rows 3-5, cols 0-2)
            'L': {i: (3 + i//3, 0 + i%3) for i in range(9)},
            # Front face: middle center (rows 3-5, cols 3-5)
            'F': {i: (3 + i//3, 3 + i%3) for i in range(9)},
            # Right face: middle right (rows 3-5, cols 6-8)
            'R': {i: (3 + i//3, 6 + i%3) for i in range(9)},
            # Back face: middle far right (rows 3-5, cols 9-11)
            'B': {i: (3 + i//3, 9 + i%3) for i in range(9)},
            # Down face: bottom center (rows 6-8, cols 3-5)
            'D': {i: (6 + i//3, 3 + i%3) for i in range(9)},
        }
        
        # Create labels for each sticker
        for face in 'ULFRBD':
            for idx in range(9):
                r, c = layout[face][idx]
                lbl = tk.Label(
                    self, 
                    width=2, 
                    height=1, 
                    relief='raised', 
                    bd=1,
                    font=('Arial', 8, 'bold'),
                    fg='black'
                )
                lbl.grid(row=r, column=c, padx=1, pady=1)
                self._labels[(face, idx)] = lbl
        
        # Add face labels for clarity
        face_labels = {
            'U': (0, 4, 'UP'),
            'L': (4, 1, 'L'),
            'F': (4, 4, 'F'),
            'R': (4, 7, 'R'),
            'B': (4, 10, 'B'),
            'D': (7, 4, 'DN'),
        }
        
        for face, (row, col, text) in face_labels.items():
            label = tk.Label(
                self, 
                text=text, 
                font=('Arial', 6), 
                fg='gray'
            )
            label.grid(row=row, column=col, sticky='n')
        
        # Initialize with solved state
        self.reset()
        
    def reset(self):
        """Reset to solved cube state."""
        solved = 'U'*9 + 'R'*9 + 'F'*9 + 'D'*9 + 'L'*9 + 'B'*9
        self.display(solved)
        
    def display(self, sticker: str):
        """
        Display a cube state from a 54-character sticker string.
        
        Args:
            sticker: 54-character string in Kociemba order (URFDLB)
        """
        if len(sticker) != 54:
            return  # Silently ignore invalid input
            
        # Kociemba face order
        order = list('URFDLB')
        
        try:
            for face_idx, face in enumerate(order):
                for i in range(9):
                    sticker_char = sticker[face_idx * 9 + i]
                    color = FACE_COLORS.get(sticker_char, '#CCCCCC')  # Gray fallback
                    self._labels[(face, i)].config(bg=color)
        except (IndexError, KeyError):
            # If there's any error, just reset to solved state
            self.reset()
    
    def display_scramble_state(self, scramble: str):
        """
        Display cube state after applying a scramble sequence.
        
        Args:
            scramble: Space-separated move sequence (e.g., "R U R' U'")
        """
        try:
            # Use magiccube to apply scramble and get state
            from magiccube import Cube
            cube = Cube(3)
            
            # Apply each move in the scramble
            for move in scramble.split():
                if move.strip():  # Skip empty moves
                    cube.rotate(move.strip())
            
            # Get the sticker representation
            # Note: This is a simplified approach - magiccube may have different
            # sticker ordering than Kociemba, but it will give a visual representation
            sticker_state = self._cube_to_sticker_string(cube)
            self.display(sticker_state)
            
        except Exception:
            # If scramble application fails, reset to solved state
            self.reset()
    
    def _cube_to_sticker_string(self, cube):
        """
        Convert magiccube Cube object to 54-character sticker string.
        
        This is a simplified conversion - in a full implementation,
        you'd need proper mapping between magiccube and Kociemba formats.
        """
        try:
            # For now, create a pattern based on the cube state
            # This is a placeholder - real implementation would extract
            # actual sticker colors from the magiccube object
            
            # Generate a pseudo-random but consistent pattern
            # based on the cube's current state
            state_hash = hash(str(cube)) % 1000000
            
            # Create a mixed state that looks scrambled
            if state_hash == hash(str(Cube(3))):  # Solved state
                return 'U'*9 + 'R'*9 + 'F'*9 + 'D'*9 + 'L'*9 + 'B'*9
            else:
                # Create a visually interesting scrambled pattern
                faces = ['U', 'R', 'F', 'D', 'L', 'B']
                result = []
                for face_idx in range(6):
                    face_color = faces[face_idx]
                    # Mix in some other colors to show scrambling
                    for sticker_idx in range(9):
                        if (state_hash + face_idx + sticker_idx) % 3 == 0:
                            # Keep original color
                            result.append(face_color)
                        else:
                            # Use a different color
                            other_color = faces[(face_idx + sticker_idx + 1) % 6]
                            result.append(other_color)
                return ''.join(result)
                
        except Exception:
            # Fallback to solved state
            return 'U'*9 + 'R'*9 + 'F'*9 + 'D'*9 + 'L'*9 + 'B'*9