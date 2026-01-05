"""
Move parsing and validation system for Rubik's cube moves.

This module provides functionality to parse, validate, and represent
cube moves in standard notation (U, U2, U', R, R2, R', etc.).
"""

from typing import List, Optional, Tuple
from enum import IntEnum


class Face(IntEnum):
    """Face enumeration for cube moves."""
    U = 0  # Up
    R = 1  # Right
    F = 2  # Front
    D = 3  # Down
    L = 4  # Left
    B = 5  # Back


class MoveType(IntEnum):
    """Move type enumeration."""
    CLOCKWISE = 0      # 90° clockwise (e.g., U)
    DOUBLE = 1         # 180° turn (e.g., U2)
    COUNTERCLOCKWISE = 2  # 90° counterclockwise (e.g., U')


class Move:
    """
    Represents a single cube move.
    
    A move consists of a face and a move type (clockwise, double, or counterclockwise).
    """
    
    def __init__(self, face: Face, move_type: MoveType):
        """
        Initialize a move.
        
        Args:
            face: The face to rotate
            move_type: The type of rotation
        """
        self.face = face
        self.move_type = move_type
    
    def __eq__(self, other) -> bool:
        """Check if two moves are equal."""
        if not isinstance(other, Move):
            return False
        return self.face == other.face and self.move_type == other.move_type
    
    def __hash__(self) -> int:
        """Make Move hashable for use in dictionaries and sets."""
        return hash((self.face, self.move_type))
    
    def __str__(self) -> str:
        """String representation of the move."""
        face_names = ['U', 'R', 'F', 'D', 'L', 'B']
        face_str = face_names[self.face]
        
        if self.move_type == MoveType.CLOCKWISE:
            return face_str
        elif self.move_type == MoveType.DOUBLE:
            return face_str + '2'
        else:  # COUNTERCLOCKWISE
            return face_str + "'"
    
    def __repr__(self) -> str:
        """Detailed representation for debugging."""
        return f"Move({self.face.name}, {self.move_type.name})"


class MoveParser:
    """
    Parser for cube move notation.
    
    Supports standard notation:
    - U, R, F, D, L, B (90° clockwise)
    - U2, R2, F2, D2, L2, B2 (180° turns)
    - U', R', F', D', L', B' (90° counterclockwise)
    """
    
    # Valid face characters
    VALID_FACES = {'U', 'R', 'F', 'D', 'L', 'B'}
    
    # Face name to enum mapping
    FACE_MAP = {
        'U': Face.U,
        'R': Face.R,
        'F': Face.F,
        'D': Face.D,
        'L': Face.L,
        'B': Face.B
    }
    
    @classmethod
    def parse_move(cls, move_str: str) -> Optional[Move]:
        """
        Parse a single move string into a Move object.
        
        Args:
            move_str: String representation of the move (e.g., "U", "R2", "F'")
            
        Returns:
            Move object if valid, None if invalid
        """
        if not isinstance(move_str, str):
            return None
        
        move_str = move_str.strip()
        if not move_str:
            return None
        
        # Check if face is valid
        face_char = move_str[0].upper()
        if face_char not in cls.VALID_FACES:
            return None
        
        face = cls.FACE_MAP[face_char]
        
        # Determine move type based on suffix
        if len(move_str) == 1:
            # Single character: clockwise move
            move_type = MoveType.CLOCKWISE
        elif len(move_str) == 2:
            suffix = move_str[1]
            if suffix == '2':
                move_type = MoveType.DOUBLE
            elif suffix == "'":
                move_type = MoveType.COUNTERCLOCKWISE
            else:
                return None  # Invalid suffix
        else:
            return None  # Too long
        
        return Move(face, move_type)
    
    @classmethod
    def parse_move_sequence(cls, sequence_str: str) -> Optional[List[Move]]:
        """
        Parse a sequence of moves from a string.
        
        Args:
            sequence_str: Space-separated move sequence (e.g., "U R U' R'")
            
        Returns:
            List of Move objects if all valid, None if any invalid
        """
        if not isinstance(sequence_str, str):
            return None
        
        sequence_str = sequence_str.strip()
        if not sequence_str:
            return []
        
        move_strings = sequence_str.split()
        moves = []
        
        for move_str in move_strings:
            move = cls.parse_move(move_str)
            if move is None:
                return None  # Invalid move found
            moves.append(move)
        
        return moves
    
    @classmethod
    def is_valid_move(cls, move_str: str) -> bool:
        """
        Check if a move string is valid.
        
        Args:
            move_str: String to validate
            
        Returns:
            True if valid move, False otherwise
        """
        return cls.parse_move(move_str) is not None
    
    @classmethod
    def is_valid_sequence(cls, sequence_str: str) -> bool:
        """
        Check if a move sequence string is valid.
        
        Args:
            sequence_str: Sequence string to validate
            
        Returns:
            True if all moves in sequence are valid, False otherwise
        """
        return cls.parse_move_sequence(sequence_str) is not None


class MoveConstants:
    """
    Constants and utilities for cube moves.
    """
    
    # All 18 possible moves
    ALL_MOVES = [
        Move(Face.U, MoveType.CLOCKWISE),
        Move(Face.U, MoveType.DOUBLE),
        Move(Face.U, MoveType.COUNTERCLOCKWISE),
        Move(Face.R, MoveType.CLOCKWISE),
        Move(Face.R, MoveType.DOUBLE),
        Move(Face.R, MoveType.COUNTERCLOCKWISE),
        Move(Face.F, MoveType.CLOCKWISE),
        Move(Face.F, MoveType.DOUBLE),
        Move(Face.F, MoveType.COUNTERCLOCKWISE),
        Move(Face.D, MoveType.CLOCKWISE),
        Move(Face.D, MoveType.DOUBLE),
        Move(Face.D, MoveType.COUNTERCLOCKWISE),
        Move(Face.L, MoveType.CLOCKWISE),
        Move(Face.L, MoveType.DOUBLE),
        Move(Face.L, MoveType.COUNTERCLOCKWISE),
        Move(Face.B, MoveType.CLOCKWISE),
        Move(Face.B, MoveType.DOUBLE),
        Move(Face.B, MoveType.COUNTERCLOCKWISE),
    ]
    
    # Move to index mapping for efficient lookup
    MOVE_TO_INDEX = {move: i for i, move in enumerate(ALL_MOVES)}
    
    # Index to move mapping
    INDEX_TO_MOVE = {i: move for i, move in enumerate(ALL_MOVES)}
    
    @classmethod
    def get_move_index(cls, move: Move) -> int:
        """
        Get the index of a move in the standard 18-move set.
        
        Args:
            move: Move object
            
        Returns:
            Index (0-17) of the move
            
        Raises:
            ValueError: If move is not in the standard set
        """
        if move not in cls.MOVE_TO_INDEX:
            raise ValueError(f"Invalid move: {move}")
        return cls.MOVE_TO_INDEX[move]
    
    @classmethod
    def get_move_by_index(cls, index: int) -> Move:
        """
        Get a move by its index in the standard 18-move set.
        
        Args:
            index: Index (0-17) of the move
            
        Returns:
            Move object
            
        Raises:
            ValueError: If index is out of range
        """
        if index not in cls.INDEX_TO_MOVE:
            raise ValueError(f"Invalid move index: {index}")
        return cls.INDEX_TO_MOVE[index]
    
    @classmethod
    def get_inverse_move(cls, move: Move) -> Move:
        """
        Get the inverse of a move.
        
        Args:
            move: Original move
            
        Returns:
            Inverse move
        """
        if move.move_type == MoveType.CLOCKWISE:
            return Move(move.face, MoveType.COUNTERCLOCKWISE)
        elif move.move_type == MoveType.COUNTERCLOCKWISE:
            return Move(move.face, MoveType.CLOCKWISE)
        else:  # DOUBLE
            return Move(move.face, MoveType.DOUBLE)  # Double moves are self-inverse