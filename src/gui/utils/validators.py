"""
Input validation utilities for the GUI interface.

This module provides validation functions for different types of cube input,
including scramble sequences and cube state strings, with detailed error
messages and suggestions for the GUI.
"""

from typing import List, Tuple, Optional
import re
from ...move_parser import MoveParser
from .validation_result import ValidationResult
from .cube_state_parser import CubeStateParser


class ScrambleValidator:
    """Validator for scramble sequences with detailed error reporting."""
    
    # Common typos and their corrections
    COMMON_TYPOS = {
        'u': 'U', 'r': 'R', 'f': 'F', 'd': 'D', 'l': 'L', 'b': 'B',
        'U`': "U'", 'R`': "R'", 'F`': "F'", 'D`': "D'", 'L`': "L'", 'B`': "B'",
        'U3': "U'", 'R3': "R'", 'F3': "F'", 'D3': "D'", 'L3': "L'", 'B3': "B'",
    }
    
    # Valid move pattern
    MOVE_PATTERN = re.compile(r"^[URFDLB][2']?$")
    
    @classmethod
    def validate_scramble(cls, scramble: str) -> ValidationResult:
        """
        Validate a scramble sequence with detailed feedback.
        
        Args:
            scramble: The scramble string to validate
            
        Returns:
            ValidationResult with validation status and feedback
        """
        if not isinstance(scramble, str):
            return ValidationResult(
                False, 
                "Input must be a string",
                ["Please enter a valid scramble sequence"]
            )
        
        scramble = scramble.strip()
        
        # Check for empty input
        if not scramble:
            return ValidationResult(
                False,
                "Scramble cannot be empty",
                [
                    "Enter a scramble sequence like: R U R' U'",
                    "Use standard notation: U, R, F, D, L, B",
                    "Add 2 for double turns: U2, R2",
                    "Add ' for counterclockwise: U', R'"
                ]
            )
        
        # Split into individual moves
        moves = scramble.split()
        
        # Check each move
        invalid_moves = []
        suggestions = []
        
        for i, move in enumerate(moves):
            if not cls._is_valid_move_format(move):
                invalid_moves.append((i, move))
                
                # Try to suggest corrections
                correction = cls._suggest_correction(move)
                if correction:
                    suggestions.append(f"'{move}' → '{correction}'")
        
        # If there are invalid moves, provide detailed feedback
        if invalid_moves:
            if len(invalid_moves) == 1:
                pos, move = invalid_moves[0]
                message = f"Invalid move '{move}' at position {pos + 1}"
            else:
                invalid_list = [f"'{move}'" for _, move in invalid_moves]
                message = f"Invalid moves: {', '.join(invalid_list)}"
            
            # Add general suggestions if no specific corrections found
            if not suggestions:
                suggestions = [
                    "Use only face letters: U, R, F, D, L, B",
                    "Add 2 for double turns: U2, R2, F2",
                    "Add ' for counterclockwise: U', R', F'",
                    "Separate moves with spaces: R U R' U'"
                ]
            
            return ValidationResult(False, message, suggestions)
        
        # Additional validation using the existing parser
        parsed_moves = MoveParser.parse_move_sequence(scramble)
        if parsed_moves is None:
            return ValidationResult(
                False,
                "Invalid scramble sequence",
                [
                    "Check move notation: U, R, F, D, L, B",
                    "Use 2 for double turns and ' for counterclockwise",
                    "Separate moves with spaces"
                ]
            )
        
        # Success case
        move_count = len(parsed_moves)
        if move_count == 1:
            message = f"Valid scramble with 1 move"
        else:
            message = f"Valid scramble with {move_count} moves"
        
        return ValidationResult(True, message)
    
    @classmethod
    def _is_valid_move_format(cls, move: str) -> bool:
        """Check if a move string matches the valid format."""
        return bool(cls.MOVE_PATTERN.match(move))
    
    @classmethod
    def _suggest_correction(cls, invalid_move: str) -> Optional[str]:
        """
        Suggest a correction for an invalid move.
        
        Args:
            invalid_move: The invalid move string
            
        Returns:
            Suggested correction or None if no suggestion available
        """
        # Direct typo correction
        if invalid_move in cls.COMMON_TYPOS:
            return cls.COMMON_TYPOS[invalid_move]
        
        # Case correction
        if len(invalid_move) >= 1:
            corrected = invalid_move[0].upper() + invalid_move[1:]
            if cls._is_valid_move_format(corrected):
                return corrected
        
        # Try removing extra characters
        cleaned = re.sub(r'[^URFDLB2\']', '', invalid_move.upper())
        if cleaned and cls._is_valid_move_format(cleaned):
            return cleaned
        
        return None
    
    @classmethod
    def get_example_scrambles(cls) -> List[str]:
        """Get example scrambles for user guidance."""
        return [
            "R U R' U'",
            "F R U' R' F'",
            "R U2 R' D R U' R' D'",
            "U R U' L' U R' U' L",
            "R U R' F' R U R' U' R' F R2 U' R'"
        ]


class CubeStateValidator:
    """Validator for 54-character cube state strings."""
    
    # Valid color characters (standard color scheme)
    VALID_COLORS = {'W', 'Y', 'R', 'O', 'G', 'B'}  # White, Yellow, Red, Orange, Green, Blue
    
    # Alternative color schemes
    ALTERNATIVE_COLORS = {
        'U', 'D', 'R', 'L', 'F', 'B',  # Face-based notation
        '0', '1', '2', '3', '4', '5',   # Numeric notation
    }
    
    @classmethod
    def validate_cube_state(cls, state: str) -> ValidationResult:
        """
        Validate a 54-character cube state string with comprehensive checks.
        
        Args:
            state: The cube state string to validate
            
        Returns:
            ValidationResult with validation status and feedback
        """
        if not isinstance(state, str):
            return ValidationResult(
                False,
                "Cube state must be a string",
                ["Enter a 54-character string representing the cube state"]
            )
        
        state = state.strip()
        
        # Check for empty input
        if len(state) == 0:
            return ValidationResult(
                False,
                "Cube state cannot be empty",
                [
                    "Enter a 54-character string",
                    "Use colors: W, Y, R, O, G, B",
                    "Or face notation: U, D, R, L, F, B",
                    "Or numbers: 0, 1, 2, 3, 4, 5"
                ]
            )
        
        # Use the advanced parser for comprehensive validation
        return CubeStateParser.comprehensive_validate(state)
    
    @classmethod
    def get_example_states(cls) -> List[str]:
        """Get example cube states for user guidance."""
        examples = CubeStateParser.get_validation_examples()
        return [
            # Solved states in different formats
            examples["colors"][0],
            examples["faces"][0], 
            examples["numeric"][0]
        ]


class InputTypeDetector:
    """Utility to automatically detect input type (scramble vs cube state)."""
    
    @classmethod
    def detect_input_type(cls, input_str: str) -> str:
        """
        Detect whether input is a scramble sequence or cube state.
        
        Args:
            input_str: The input string to analyze
            
        Returns:
            'scramble', 'cube_state', or 'unknown'
        """
        if not isinstance(input_str, str):
            return 'unknown'
        
        input_str = input_str.strip()
        
        if not input_str:
            return 'unknown'
        
        # Check length first - cube states are always 54 characters
        if len(input_str) == 54:
            # Additional check: cube states typically don't have spaces
            if ' ' not in input_str:
                return 'cube_state'
        
        # Check if it looks like a move sequence
        if ' ' in input_str or len(input_str) <= 10:
            # Contains spaces or is short - likely a scramble
            moves = input_str.split()
            if all(ScrambleValidator._is_valid_move_format(move) for move in moves):
                return 'scramble'
        
        # If it's a single "move" that could be valid
        if ScrambleValidator._is_valid_move_format(input_str):
            return 'scramble'
        
        # Default to unknown
        return 'unknown'


class InputValidator:
    """Main validator class that combines all validation functionality."""
    
    @classmethod
    def validate_input(cls, input_str: str, input_type: str = 'auto') -> ValidationResult:
        """
        Validate input based on specified or detected type.
        
        Args:
            input_str: The input string to validate
            input_type: 'scramble', 'cube_state', or 'auto' for auto-detection
            
        Returns:
            ValidationResult with validation status and feedback
        """
        if input_type == 'auto':
            input_type = InputTypeDetector.detect_input_type(input_str)
            
            if input_type == 'unknown':
                return ValidationResult(
                    False,
                    "Could not determine input type",
                    [
                        "For scrambles: Use move notation like 'R U R' U''",
                        "For cube states: Enter exactly 54 characters",
                        "Select the input type manually if needed"
                    ]
                )
        
        if input_type == 'scramble':
            return ScrambleValidator.validate_scramble(input_str)
        elif input_type == 'cube_state':
            return CubeStateValidator.validate_cube_state(input_str)
        else:
            return ValidationResult(
                False,
                f"Unknown input type: {input_type}",
                ["Use 'scramble' or 'cube_state' as input type"]
            )
    
    @classmethod
    def get_examples(cls, input_type: str) -> List[str]:
        """Get example inputs for the specified type."""
        if input_type == 'scramble':
            return ScrambleValidator.get_example_scrambles()
        elif input_type == 'cube_state':
            return CubeStateValidator.get_example_states()
        else:
            return []