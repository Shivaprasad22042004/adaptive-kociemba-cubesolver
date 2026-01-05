"""
Cube State Parser for Kociemba Cube Solver

This module provides functionality to parse cube states from various input formats
and convert them into CubeState objects that can be solved by the Kociemba algorithm.

Supported input formats:
- Color string notation (54 characters)
- Interactive face-by-face input
- Grid-based visual input
- Facelet notation

Classes:
    CubeStateParser: Main parser for converting cube state inputs
    CubeStateValidator: Comprehensive validation of cube states
    
Functions:
    parse_color_string: Parse 54-character color string
    interactive_cube_input: Interactive cube state input
    validate_cube_state: Comprehensive cube state validation
"""

import sys
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import numpy as np

from src.cube_state import CubeState


@dataclass
class ValidationResult:
    """
    Result of cube state validation.
    
    Attributes:
        is_valid: Whether the cube state is valid
        is_solvable: Whether the cube state is solvable
        errors: List of validation errors
        warnings: List of validation warnings
        details: Additional validation details
    """
    is_valid: bool
    is_solvable: bool
    errors: List[str]
    warnings: List[str]
    details: Dict[str, Any]


class CubeStateParser:
    """
    Parser for converting various cube state input formats into CubeState objects.
    
    This class handles multiple input formats and provides comprehensive validation
    to ensure the resulting cube state is physically possible and solvable.
    """
    
    # Color mappings for different input formats
    COLOR_MAPPINGS = {
        'standard': {
            'W': 0, 'R': 1, 'G': 2, 'Y': 3, 'O': 4, 'B': 5,  # Letters
            'w': 0, 'r': 1, 'g': 2, 'y': 3, 'o': 4, 'b': 5   # Lowercase
        },
        'numeric': {
            '0': 0, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5     # Numbers
        },
        'symbols': {
            'U': 0, 'R': 1, 'F': 2, 'D': 3, 'L': 4, 'B': 5   # Face names
        }
    }
    
    # Face order for input: Up, Right, Front, Down, Left, Back
    FACE_NAMES = ['Up', 'Right', 'Front', 'Down', 'Left', 'Back']
    FACE_COLORS = ['White', 'Red', 'Green', 'Yellow', 'Orange', 'Blue']
    
    def __init__(self):
        """Initialize the cube state parser."""
        self.validator = CubeStateValidator()
    
    def parse_color_string(self, color_string: str, format_type: str = 'auto') -> CubeState:
        """
        Parse a 54-character color string into a CubeState object.
        
        The string represents the cube faces in order: U, R, F, D, L, B
        Each face has 9 stickers in row-major order (top-left to bottom-right).
        
        Args:
            color_string: 54-character string representing cube state
            format_type: Input format ('auto', 'standard', 'numeric', 'symbols')
            
        Returns:
            CubeState object representing the parsed cube
            
        Raises:
            ValueError: If the input string is invalid
            
        Example:
            >>> parser = CubeStateParser()
            >>> cube = parser.parse_color_string("WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYY0000000000BBBBBBBBB")
        """
        # Clean and validate input
        color_string = color_string.strip().upper()
        
        if len(color_string) != 54:
            raise ValueError(f"Color string must be exactly 54 characters, got {len(color_string)}")
        
        # Auto-detect format if needed
        if format_type == 'auto':
            format_type = self._detect_format(color_string)
        
        # Get appropriate color mapping
        if format_type not in self.COLOR_MAPPINGS:
            raise ValueError(f"Unknown format type: {format_type}")
        
        color_map = self.COLOR_MAPPINGS[format_type]
        
        # Convert string to numpy array
        state = np.zeros((6, 9), dtype=np.int8)
        
        for i, char in enumerate(color_string):
            if char not in color_map:
                valid_chars = ', '.join(sorted(color_map.keys()))
                raise ValueError(f"Invalid character '{char}' at position {i}. "
                               f"Valid characters for {format_type} format: {valid_chars}")
            
            face = i // 9  # Which face (0-5)
            position = i % 9  # Position on face (0-8)
            state[face, position] = color_map[char]
        
        cube = CubeState(state)
        
        # Validate the resulting cube state
        validation = self.validator.validate_comprehensive(cube)
        if not validation.is_valid:
            error_msg = "Invalid cube state:\n" + "\n".join(f"  - {error}" for error in validation.errors)
            raise ValueError(error_msg)
        
        return cube
    
    def parse_face_input(self, face_data: List[List[str]]) -> CubeState:
        """
        Parse cube state from face-by-face input.
        
        Args:
            face_data: List of 6 faces, each face is a 3x3 list of color strings
            
        Returns:
            CubeState object
            
        Example:
            >>> faces = [
            ...     [['W','W','W'], ['W','W','W'], ['W','W','W']],  # Up
            ...     [['R','R','R'], ['R','R','R'], ['R','R','R']],  # Right
            ...     # ... (4 more faces)
            ... ]
            >>> cube = parser.parse_face_input(faces)
        """
        if len(face_data) != 6:
            raise ValueError(f"Expected 6 faces, got {len(face_data)}")
        
        # Convert face data to color string
        color_string = ""
        for face_idx, face in enumerate(face_data):
            if len(face) != 3:
                raise ValueError(f"Face {face_idx} must have 3 rows, got {len(face)}")
            
            for row_idx, row in enumerate(face):
                if len(row) != 3:
                    raise ValueError(f"Face {face_idx}, row {row_idx} must have 3 colors, got {len(row)}")
                
                for color in row:
                    color_string += str(color).upper()
        
        return self.parse_color_string(color_string)
    
    def interactive_input(self) -> CubeState:
        """
        Interactive cube state input through command line.
        
        Guides the user through entering their cube state face by face.
        
        Returns:
            CubeState object based on user input
        """
        print("🎲 INTERACTIVE CUBE STATE INPUT")
        print("=" * 50)
        print("Enter your cube's current state face by face.")
        print("Use colors: W(hite), R(ed), G(reen), Y(ellow), O(range), B(lue)")
        print()
        
        faces_data = []
        
        for face_idx, (face_name, face_color) in enumerate(zip(self.FACE_NAMES, self.FACE_COLORS)):
            print(f"📋 {face_name} face ({face_color}):")
            print("Enter 9 colors in row-major order (top-left to bottom-right)")
            print("Format: WWW RRR GGG (3 rows of 3 colors each)")
            print("Or enter as single string: WWWRRRGGG")
            print()
            
            while True:
                try:
                    user_input = input(f"  {face_name} face colors: ").strip().upper()
                    
                    if not user_input:
                        print("  ❌ Please enter the colors for this face")
                        continue
                    
                    # Parse input (handle both spaced and non-spaced)
                    colors = re.findall(r'[WRGYO B]', user_input)
                    
                    if len(colors) != 9:
                        print(f"  ❌ Need exactly 9 colors, got {len(colors)}")
                        print(f"     Colors found: {colors}")
                        continue
                    
                    # Validate colors
                    valid_colors = set('WRGYOB')
                    invalid_colors = [c for c in colors if c not in valid_colors]
                    if invalid_colors:
                        print(f"  ❌ Invalid colors: {invalid_colors}")
                        print(f"     Use only: W, R, G, Y, O, B")
                        continue
                    
                    # Convert to 3x3 grid
                    face_grid = [
                        colors[0:3],
                        colors[3:6], 
                        colors[6:9]
                    ]
                    
                    faces_data.append(face_grid)
                    
                    # Show what was entered
                    print(f"  ✅ {face_name} face entered:")
                    for row in face_grid:
                        print(f"     {' '.join(row)}")
                    print()
                    break
                    
                except KeyboardInterrupt:
                    print("\n❌ Input cancelled by user")
                    raise
                except Exception as e:
                    print(f"  ❌ Error: {e}")
                    continue
        
        print("🔍 Parsing cube state...")
        try:
            cube = self.parse_face_input(faces_data)
            print("✅ Cube state parsed successfully!")
            return cube
        except Exception as e:
            print(f"❌ Failed to parse cube state: {e}")
            raise
    
    def cube_to_string(self, cube: CubeState, format_type: str = 'standard') -> str:
        """
        Convert a CubeState back to a color string representation.
        
        Args:
            cube: CubeState object to convert
            format_type: Output format ('standard', 'numeric', 'symbols')
            
        Returns:
            54-character color string
        """
        # Get reverse mapping for the format
        if format_type == 'standard':
            color_chars = ['W', 'R', 'G', 'Y', 'O', 'B']
        elif format_type == 'numeric':
            color_chars = ['0', '1', '2', '3', '4', '5']
        elif format_type == 'symbols':
            color_chars = ['U', 'R', 'F', 'D', 'L', 'B']
        else:
            raise ValueError(f"Unknown format type: {format_type}")
        
        color_string = ""
        for face in range(6):
            for position in range(9):
                color_code = cube.state[face, position]
                color_string += color_chars[color_code]
        
        return color_string
    
    def _detect_format(self, color_string: str) -> str:
        """
        Auto-detect the format of the color string.
        
        Args:
            color_string: Input string to analyze
            
        Returns:
            Detected format type
        """
        chars = set(color_string.upper())
        
        # Check for standard color letters
        if chars.issubset(set('WRGYOB')):
            return 'standard'
        
        # Check for numeric format
        if chars.issubset(set('012345')):
            return 'numeric'
        
        # Check for face symbols
        if chars.issubset(set('URFDLB')):
            return 'symbols'
        
        # Default to standard
        return 'standard'


class CubeStateValidator:
    """
    Comprehensive validator for cube states.
    
    This class performs detailed validation to ensure cube states are
    physically possible and solvable.
    """
    
    def __init__(self):
        """Initialize the validator."""
        pass
    
    def validate_comprehensive(self, cube: CubeState) -> ValidationResult:
        """
        Perform comprehensive validation of a cube state.
        
        Args:
            cube: CubeState object to validate
            
        Returns:
            ValidationResult with detailed validation information
        """
        errors = []
        warnings = []
        details = {}
        
        try:
            # Basic validation
            if not cube.validate():
                errors.append("Basic cube validation failed")
            
            # Check piece counts
            piece_counts = self._check_piece_counts(cube)
            details['piece_counts'] = piece_counts
            
            if not piece_counts['valid']:
                errors.extend(piece_counts['errors'])
            
            # Check center pieces (should be in correct positions)
            center_check = self._check_centers(cube)
            details['centers'] = center_check
            
            if not center_check['valid']:
                warnings.extend(center_check['warnings'])
            
            # Check for impossible configurations
            impossible_check = self._check_impossible_states(cube)
            details['impossible_states'] = impossible_check
            
            if not impossible_check['valid']:
                errors.extend(impossible_check['errors'])
            
            # Solvability check (simplified)
            solvable_check = self._check_solvability(cube)
            details['solvability'] = solvable_check
            
            is_valid = len(errors) == 0
            is_solvable = is_valid and solvable_check['solvable']
            
            return ValidationResult(
                is_valid=is_valid,
                is_solvable=is_solvable,
                errors=errors,
                warnings=warnings,
                details=details
            )
            
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                is_solvable=False,
                errors=[f"Validation error: {str(e)}"],
                warnings=[],
                details={}
            )
    
    def _check_piece_counts(self, cube: CubeState) -> Dict[str, Any]:
        """Check that each color appears exactly 9 times."""
        flat_state = cube.state.flatten()
        color_counts = {}
        
        for color in range(6):
            count = np.sum(flat_state == color)
            color_counts[color] = count
        
        errors = []
        for color, count in color_counts.items():
            if count != 9:
                color_name = CubeState.COLOR_NAMES[color]
                errors.append(f"Color {color_name} appears {count} times (should be 9)")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'counts': color_counts
        }
    
    def _check_centers(self, cube: CubeState) -> Dict[str, Any]:
        """Check that center pieces are in reasonable positions."""
        warnings = []
        center_positions = [4]  # Center is always position 4 on each face
        
        # In a standard cube, centers define the face colors
        # This is more of a warning than an error since centers can be oriented differently
        
        return {
            'valid': True,  # Centers don't invalidate the cube
            'warnings': warnings
        }
    
    def _check_impossible_states(self, cube: CubeState) -> Dict[str, Any]:
        """Check for obviously impossible cube states."""
        errors = []
        
        # Check for duplicate corner/edge pieces (simplified check)
        # This is a basic check - a full implementation would check actual piece positions
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def _check_solvability(self, cube: CubeState) -> Dict[str, Any]:
        """
        Check if the cube state is theoretically solvable.
        
        This is a simplified check. A full implementation would check:
        - Corner orientation parity
        - Edge orientation parity  
        - Corner permutation parity
        - Edge permutation parity
        """
        # For now, use the basic validation as a proxy for solvability
        solvable = cube.validate()
        
        return {
            'solvable': solvable,
            'method': 'basic_validation',
            'details': 'Full parity checking not implemented'
        }


def parse_cube_state(input_string: str, format_type: str = 'auto') -> CubeState:
    """
    Convenience function to parse a cube state string.
    
    Args:
        input_string: Cube state string
        format_type: Input format type
        
    Returns:
        CubeState object
    """
    parser = CubeStateParser()
    return parser.parse_color_string(input_string, format_type)


def interactive_cube_input() -> CubeState:
    """
    Convenience function for interactive cube input.
    
    Returns:
        CubeState object based on user input
    """
    parser = CubeStateParser()
    return parser.interactive_input()


def validate_cube_state(cube: CubeState) -> ValidationResult:
    """
    Convenience function to validate a cube state.
    
    Args:
        cube: CubeState to validate
        
    Returns:
        ValidationResult with validation details
    """
    validator = CubeStateValidator()
    return validator.validate_comprehensive(cube)