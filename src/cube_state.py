"""
CubeState class for representing and manipulating 3x3 Rubik's cube state.

This module provides the core CubeState class that uses a numpy array to represent
the cube's state with a 6x9 array structure for efficient manipulation.
"""

import numpy as np
from typing import Optional, List


class CubeState:
    """
    Represents the state of a 3x3 Rubik's cube using a 6x9 numpy array.

    The cube is represented with 6 faces, each having 9 stickers arranged as:
    Face order: U(p), R(ight), F(ront), D(own), L(eft), B(ack)

    Each face is stored as a 1D array of 9 elements in row-major order:
    [0, 1, 2]
    [3, 4, 5]  -> [0, 1, 2, 3, 4, 5, 6, 7, 8]
    [6, 7, 8]
    """

    # Face indices
    U, R, F, D, L, B = 0, 1, 2, 3, 4, 5

    # Color constants (using integers for efficiency)
    WHITE, RED, GREEN, YELLOW, ORANGE, BLUE = 0, 1, 2, 3, 4, 5

    # Color names for display
    COLOR_NAMES = ["W", "R", "G", "Y", "O", "B"]

    def __init__(self, state: Optional[np.ndarray] = None):
        """
        Initialize cube state.

        Args:
            state: Optional 6x9 numpy array representing cube state.
                  If None, initializes to solved state.
        """
        if state is not None:
            if not isinstance(state, np.ndarray) or state.shape != (6, 9):
                raise ValueError("State must be a 6x9 numpy array")
            self.state = state.copy()
        else:
            # Initialize to solved state
            self.state = np.array(
                [
                    [self.WHITE] * 9,  # U face - all white
                    [self.RED] * 9,  # R face - all red
                    [self.GREEN] * 9,  # F face - all green
                    [self.YELLOW] * 9,  # D face - all yellow
                    [self.ORANGE] * 9,  # L face - all orange
                    [self.BLUE] * 9,  # B face - all blue
                ],
                dtype=np.int8,
            )

    def __eq__(self, other) -> bool:
        """
        Check if two cube states are equal.

        Args:
            other: Another CubeState instance

        Returns:
            True if cube states are identical, False otherwise
        """
        if not isinstance(other, CubeState):
            return False
        return np.array_equal(self.state, other.state)

    def is_solved(self) -> bool:
        """
        Check if the cube is in solved state.

        Returns:
            True if cube is solved, False otherwise
        """
        solved_state = CubeState()
        return self == solved_state

    def copy(self) -> "CubeState":
        """
        Create a deep copy of the cube state.

        Returns:
            New CubeState instance with identical state
        """
        return CubeState(self.state.copy())

    def __str__(self) -> str:
        """
        String representation of cube state for debugging.

        Returns:
            Formatted string showing all faces
        """
        face_names = ["U", "R", "F", "D", "L", "B"]
        result = []

        for i, face_name in enumerate(face_names):
            face = self.state[i]
            colors = [self.COLOR_NAMES[color] for color in face]
            result.append(f"{face_name}: {colors[0:3]} {colors[3:6]} {colors[6:9]}")

        return "\n".join(result)

    def __repr__(self) -> str:
        """
        Detailed representation for debugging.

        Returns:
            String representation suitable for debugging
        """
        return f"CubeState(solved={self.is_solved()})"

    def validate(self) -> bool:
        """
        Validate cube state integrity.

        Checks that:
        - State array has correct shape (6x9)
        - All values are valid colors (0-5)
        - Each color appears exactly 9 times

        Returns:
            True if cube state is valid, False otherwise
        """
        # Check shape
        if self.state.shape != (6, 9):
            return False

        # Check all values are valid colors
        if not np.all((self.state >= 0) & (self.state <= 5)):
            return False

        # Check each color appears exactly 9 times
        flat_state = self.state.flatten()
        for color in range(6):
            if np.sum(flat_state == color) != 9:
                return False

        return True

    def _rotate_face_clockwise(self, face_index: int) -> None:
        """
        Rotate a face 90 degrees clockwise.
        
        Face layout (indices):
        [0, 1, 2]
        [3, 4, 5]  -> After 90° CW -> [6, 3, 0]
        [6, 7, 8]                     [7, 4, 1]
                                      [8, 5, 2]
        
        Args:
            face_index: Index of the face to rotate (0-5)
        """
        face = self.state[face_index]
        # Store original values
        temp = face.copy()
        
        # Apply 90-degree clockwise rotation mapping
        face[0] = temp[6]  # top-left <- bottom-left
        face[1] = temp[3]  # top-center <- middle-left
        face[2] = temp[0]  # top-right <- top-left
        face[3] = temp[7]  # middle-left <- bottom-center
        face[4] = temp[4]  # center stays same
        face[5] = temp[1]  # middle-right <- top-center
        face[6] = temp[8]  # bottom-left <- bottom-right
        face[7] = temp[5]  # bottom-center <- middle-right
        face[8] = temp[2]  # bottom-right <- top-right

    def _rotate_face_counterclockwise(self, face_index: int) -> None:
        """
        Rotate a face 90 degrees counterclockwise.
        
        This is equivalent to 3 clockwise rotations.
        
        Args:
            face_index: Index of the face to rotate (0-5)
        """
        # 3 clockwise rotations = 1 counterclockwise rotation
        for _ in range(3):
            self._rotate_face_clockwise(face_index)

    def _rotate_face_180(self, face_index: int) -> None:
        """
        Rotate a face 180 degrees.
        
        This is equivalent to 2 clockwise rotations.
        
        Args:
            face_index: Index of the face to rotate (0-5)
        """
        # 2 clockwise rotations = 180 degree rotation
        for _ in range(2):
            self._rotate_face_clockwise(face_index)

    def _cycle_adjacent_pieces_clockwise(self, face_index: int) -> None:
        """
        Cycle the adjacent pieces around a face clockwise.
        
        This handles the movement of edge pieces that are adjacent to the
        face being rotated. Each face has 4 adjacent edges that need to
        be cycled when the face is rotated.
        
        Args:
            face_index: Index of the face being rotated (0-5)
        """
        if face_index == self.U:  # Up face
            # U face adjacent pieces: F[0,1,2] -> R[0,1,2] -> B[0,1,2] -> L[0,1,2] -> F[0,1,2]
            temp = self.state[self.F, [0, 1, 2]].copy()
            self.state[self.F, [0, 1, 2]] = self.state[self.L, [0, 1, 2]]
            self.state[self.L, [0, 1, 2]] = self.state[self.B, [0, 1, 2]]
            self.state[self.B, [0, 1, 2]] = self.state[self.R, [0, 1, 2]]
            self.state[self.R, [0, 1, 2]] = temp
            
        elif face_index == self.R:  # Right face
            # R face adjacent pieces: U[2,5,8] -> B[6,3,0] -> D[2,5,8] -> F[2,5,8] -> U[2,5,8]
            temp = self.state[self.U, [2, 5, 8]].copy()
            self.state[self.U, [2, 5, 8]] = self.state[self.F, [2, 5, 8]]
            self.state[self.F, [2, 5, 8]] = self.state[self.D, [2, 5, 8]]
            self.state[self.D, [2, 5, 8]] = self.state[self.B, [6, 3, 0]]
            self.state[self.B, [6, 3, 0]] = temp
            
        elif face_index == self.F:  # Front face
            # F face adjacent pieces: U[6,7,8] -> R[0,3,6] -> D[2,1,0] -> L[8,5,2] -> U[6,7,8]
            temp = self.state[self.U, [6, 7, 8]].copy()
            self.state[self.U, [6, 7, 8]] = self.state[self.L, [8, 5, 2]]
            self.state[self.L, [8, 5, 2]] = self.state[self.D, [2, 1, 0]]
            self.state[self.D, [2, 1, 0]] = self.state[self.R, [0, 3, 6]]
            self.state[self.R, [0, 3, 6]] = temp
            
        elif face_index == self.D:  # Down face
            # D face adjacent pieces: F[6,7,8] -> L[6,7,8] -> B[6,7,8] -> R[6,7,8] -> F[6,7,8]
            temp = self.state[self.F, [6, 7, 8]].copy()
            self.state[self.F, [6, 7, 8]] = self.state[self.R, [6, 7, 8]]
            self.state[self.R, [6, 7, 8]] = self.state[self.B, [6, 7, 8]]
            self.state[self.B, [6, 7, 8]] = self.state[self.L, [6, 7, 8]]
            self.state[self.L, [6, 7, 8]] = temp
            
        elif face_index == self.L:  # Left face
            # L face adjacent pieces: U[0,3,6] -> F[0,3,6] -> D[0,3,6] -> B[8,5,2] -> U[0,3,6]
            temp = self.state[self.U, [0, 3, 6]].copy()
            self.state[self.U, [0, 3, 6]] = self.state[self.B, [8, 5, 2]]
            self.state[self.B, [8, 5, 2]] = self.state[self.D, [0, 3, 6]]
            self.state[self.D, [0, 3, 6]] = self.state[self.F, [0, 3, 6]]
            self.state[self.F, [0, 3, 6]] = temp
            
        elif face_index == self.B:  # Back face
            # B face adjacent pieces: U[2,1,0] -> L[0,3,6] -> D[6,7,8] -> R[8,5,2] -> U[2,1,0]
            temp = self.state[self.U, [2, 1, 0]].copy()
            self.state[self.U, [2, 1, 0]] = self.state[self.R, [8, 5, 2]]
            self.state[self.R, [8, 5, 2]] = self.state[self.D, [6, 7, 8]]
            self.state[self.D, [6, 7, 8]] = self.state[self.L, [0, 3, 6]]
            self.state[self.L, [0, 3, 6]] = temp

    def _cycle_adjacent_pieces_counterclockwise(self, face_index: int) -> None:
        """
        Cycle the adjacent pieces around a face counterclockwise.
        
        This is equivalent to 3 clockwise cycles.
        
        Args:
            face_index: Index of the face being rotated (0-5)
        """
        # 3 clockwise cycles = 1 counterclockwise cycle
        for _ in range(3):
            self._cycle_adjacent_pieces_clockwise(face_index)

    def _cycle_adjacent_pieces_180(self, face_index: int) -> None:
        """
        Cycle the adjacent pieces around a face 180 degrees.
        
        This is equivalent to 2 clockwise cycles.
        
        Args:
            face_index: Index of the face being rotated (0-5)
        """
        # 2 clockwise cycles = 180 degree cycle
        for _ in range(2):
            self._cycle_adjacent_pieces_clockwise(face_index)

    # Individual move methods for all 18 moves
    
    def u(self) -> None:
        """Apply U move (Up face 90° clockwise)."""
        self._rotate_face_clockwise(self.U)
        self._cycle_adjacent_pieces_clockwise(self.U)
    
    def u2(self) -> None:
        """Apply U2 move (Up face 180°)."""
        self._rotate_face_180(self.U)
        self._cycle_adjacent_pieces_180(self.U)
    
    def u_prime(self) -> None:
        """Apply U' move (Up face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.U)
        self._cycle_adjacent_pieces_counterclockwise(self.U)
    
    def r(self) -> None:
        """Apply R move (Right face 90° clockwise)."""
        self._rotate_face_clockwise(self.R)
        self._cycle_adjacent_pieces_clockwise(self.R)
    
    def r2(self) -> None:
        """Apply R2 move (Right face 180°)."""
        self._rotate_face_180(self.R)
        self._cycle_adjacent_pieces_180(self.R)
    
    def r_prime(self) -> None:
        """Apply R' move (Right face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.R)
        self._cycle_adjacent_pieces_counterclockwise(self.R)
    
    def f(self) -> None:
        """Apply F move (Front face 90° clockwise)."""
        self._rotate_face_clockwise(self.F)
        self._cycle_adjacent_pieces_clockwise(self.F)
    
    def f2(self) -> None:
        """Apply F2 move (Front face 180°)."""
        self._rotate_face_180(self.F)
        self._cycle_adjacent_pieces_180(self.F)
    
    def f_prime(self) -> None:
        """Apply F' move (Front face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.F)
        self._cycle_adjacent_pieces_counterclockwise(self.F)
    
    def d(self) -> None:
        """Apply D move (Down face 90° clockwise)."""
        self._rotate_face_clockwise(self.D)
        self._cycle_adjacent_pieces_clockwise(self.D)
    
    def d2(self) -> None:
        """Apply D2 move (Down face 180°)."""
        self._rotate_face_180(self.D)
        self._cycle_adjacent_pieces_180(self.D)
    
    def d_prime(self) -> None:
        """Apply D' move (Down face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.D)
        self._cycle_adjacent_pieces_counterclockwise(self.D)
    
    def l(self) -> None:
        """Apply L move (Left face 90° clockwise)."""
        self._rotate_face_clockwise(self.L)
        self._cycle_adjacent_pieces_clockwise(self.L)
    
    def l2(self) -> None:
        """Apply L2 move (Left face 180°)."""
        self._rotate_face_180(self.L)
        self._cycle_adjacent_pieces_180(self.L)
    
    def l_prime(self) -> None:
        """Apply L' move (Left face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.L)
        self._cycle_adjacent_pieces_counterclockwise(self.L)
    
    def b(self) -> None:
        """Apply B move (Back face 90° clockwise)."""
        self._rotate_face_clockwise(self.B)
        self._cycle_adjacent_pieces_clockwise(self.B)
    
    def b2(self) -> None:
        """Apply B2 move (Back face 180°)."""
        self._rotate_face_180(self.B)
        self._cycle_adjacent_pieces_180(self.B)
    
    def b_prime(self) -> None:
        """Apply B' move (Back face 90° counterclockwise)."""
        self._rotate_face_counterclockwise(self.B)
        self._cycle_adjacent_pieces_counterclockwise(self.B)

    def apply_move(self, move_str: str) -> None:
        """
        Apply a single move to the cube.
        
        Args:
            move_str: String representation of the move (e.g., "U", "R2", "F'")
            
        Raises:
            ValueError: If the move string is invalid
        """
        from .move_parser import MoveParser, Face, MoveType
        
        move = MoveParser.parse_move(move_str)
        if move is None:
            raise ValueError(f"Invalid move: {move_str}")
        
        # Map move to corresponding method
        move_methods = {
            (Face.U, MoveType.CLOCKWISE): self.u,
            (Face.U, MoveType.DOUBLE): self.u2,
            (Face.U, MoveType.COUNTERCLOCKWISE): self.u_prime,
            (Face.R, MoveType.CLOCKWISE): self.r,
            (Face.R, MoveType.DOUBLE): self.r2,
            (Face.R, MoveType.COUNTERCLOCKWISE): self.r_prime,
            (Face.F, MoveType.CLOCKWISE): self.f,
            (Face.F, MoveType.DOUBLE): self.f2,
            (Face.F, MoveType.COUNTERCLOCKWISE): self.f_prime,
            (Face.D, MoveType.CLOCKWISE): self.d,
            (Face.D, MoveType.DOUBLE): self.d2,
            (Face.D, MoveType.COUNTERCLOCKWISE): self.d_prime,
            (Face.L, MoveType.CLOCKWISE): self.l,
            (Face.L, MoveType.DOUBLE): self.l2,
            (Face.L, MoveType.COUNTERCLOCKWISE): self.l_prime,
            (Face.B, MoveType.CLOCKWISE): self.b,
            (Face.B, MoveType.DOUBLE): self.b2,
            (Face.B, MoveType.COUNTERCLOCKWISE): self.b_prime,
        }
        
        method = move_methods.get((move.face, move.move_type))
        if method is None:
            raise ValueError(f"No method found for move: {move}")
        
        method()

    def apply_move_sequence(self, moves: List[str]) -> None:
        """
        Apply a sequence of moves to the cube.
        
        Args:
            moves: List of move strings to apply in order
            
        Raises:
            ValueError: If any move in the sequence is invalid
        """
        for move_str in moves:
            self.apply_move(move_str)

    def generate_scramble(self, length: int = 20, seed: Optional[int] = None) -> List[str]:
        """
        Generate a random scramble sequence and apply it to the cube.
        
        This method generates a random sequence of moves that avoids redundant
        or canceling moves (e.g., U followed by U', or U U U U).
        
        Args:
            length: Number of moves in the scramble (default: 20)
            seed: Optional random seed for reproducible scrambles
            
        Returns:
            List of move strings representing the scramble sequence
            
        Raises:
            ValueError: If length is not positive
        """
        import random
        
        if length <= 0:
            raise ValueError("Scramble length must be positive")
        
        if seed is not None:
            random.seed(seed)
        
        # All possible moves
        all_moves = [
            "U", "U2", "U'",
            "R", "R2", "R'", 
            "F", "F2", "F'",
            "D", "D2", "D'",
            "L", "L2", "L'",
            "B", "B2", "B'"
        ]
        
        # Group moves by face for avoiding consecutive same-face moves
        face_groups = {
            "U": ["U", "U2", "U'"],
            "R": ["R", "R2", "R'"],
            "F": ["F", "F2", "F'"],
            "D": ["D", "D2", "D'"],
            "L": ["L", "L2", "L'"],
            "B": ["B", "B2", "B'"]
        }
        
        # Opposite faces that shouldn't be consecutive (for better scrambling)
        opposite_faces = {
            "U": "D", "D": "U",
            "R": "L", "L": "R", 
            "F": "B", "B": "F"
        }
        
        scramble = []
        last_face = None
        second_last_face = None
        
        for _ in range(length):
            # Get available moves (exclude same face and opposite face if last two were opposites)
            available_faces = list(face_groups.keys())
            
            # Remove last face to avoid consecutive same-face moves
            if last_face and last_face in available_faces:
                available_faces.remove(last_face)
            
            # If last two moves were opposite faces, avoid continuing the pattern
            if (last_face and second_last_face and 
                last_face in opposite_faces and 
                opposite_faces[last_face] == second_last_face):
                opposite_of_last = opposite_faces.get(last_face)
                if opposite_of_last and opposite_of_last in available_faces:
                    available_faces.remove(opposite_of_last)
            
            # Choose a random face from available faces
            if not available_faces:
                # Fallback: if no faces available (shouldn't happen), use any face
                available_faces = list(face_groups.keys())
            
            chosen_face = random.choice(available_faces)
            chosen_move = random.choice(face_groups[chosen_face])
            
            scramble.append(chosen_move)
            
            # Update face history
            second_last_face = last_face
            last_face = chosen_face
        
        # Apply the scramble to this cube
        self.apply_move_sequence(scramble)
        
        return scramble

    @classmethod
    def create_scrambled_cube(cls, length: int = 20, seed: Optional[int] = None) -> tuple["CubeState", List[str]]:
        """
        Create a new scrambled cube with the given scramble length.
        
        Args:
            length: Number of moves in the scramble (default: 20)
            seed: Optional random seed for reproducible scrambles
            
        Returns:
            Tuple of (scrambled_cube, scramble_sequence)
        """
        cube = cls()
        scramble = cube.generate_scramble(length, seed)
        return cube, scramble
