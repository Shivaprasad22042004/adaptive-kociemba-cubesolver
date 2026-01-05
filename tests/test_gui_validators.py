"""
Unit tests for GUI input validation utilities.

Tests cover scramble validation, cube state validation, input type detection,
and edge cases with detailed error reporting.
"""

import unittest
from src.gui.utils.validators import (
    ScrambleValidator, CubeStateValidator, 
    InputTypeDetector, InputValidator
)
from src.gui.utils.validation_result import ValidationResult


class TestValidationResult(unittest.TestCase):
    """Test ValidationResult class functionality."""
    
    def test_valid_result(self):
        """Test valid validation result."""
        result = ValidationResult(True, "Valid input")
        self.assertTrue(result.is_valid)
        self.assertTrue(bool(result))
        self.assertEqual(result.message, "Valid input")
        self.assertEqual(result.suggestions, [])
    
    def test_invalid_result_with_suggestions(self):
        """Test invalid validation result with suggestions."""
        suggestions = ["Try this", "Or this"]
        result = ValidationResult(False, "Invalid input", suggestions)
        self.assertFalse(result.is_valid)
        self.assertFalse(bool(result))
        self.assertEqual(result.message, "Invalid input")
        self.assertEqual(result.suggestions, suggestions)


class TestScrambleValidator(unittest.TestCase):
    """Test scramble sequence validation."""
    
    def test_valid_scrambles(self):
        """Test validation of valid scramble sequences."""
        valid_scrambles = [
            "R U R' U'",
            "F R U' R' F'",
            "U",
            "R2",
            "U'",
            "R U2 R' D R U' R' D'",
            "U R U' L' U R' U' L"
        ]
        
        for scramble in valid_scrambles:
            with self.subTest(scramble=scramble):
                result = ScrambleValidator.validate_scramble(scramble)
                self.assertTrue(result.is_valid, f"Should be valid: {scramble}")
                self.assertIn("Valid scramble", result.message)
    
    def test_invalid_scrambles(self):
        """Test validation of invalid scramble sequences."""
        invalid_scrambles = [
            "X Y Z",  # Invalid faces
            "R U R' U' Q",  # Invalid face Q
            "R3",  # Invalid notation
            "R U R' U' 2",  # Invalid move
            "R U R' U' '",  # Invalid notation
            "RU",  # Missing space
        ]
        
        for scramble in invalid_scrambles:
            with self.subTest(scramble=scramble):
                result = ScrambleValidator.validate_scramble(scramble)
                self.assertFalse(result.is_valid, f"Should be invalid: {scramble}")
                self.assertTrue(len(result.suggestions) > 0)
    
    def test_empty_scramble(self):
        """Test validation of empty scramble."""
        result = ScrambleValidator.validate_scramble("")
        self.assertFalse(result.is_valid)
        self.assertIn("empty", result.message.lower())
        self.assertTrue(len(result.suggestions) > 0)
    
    def test_whitespace_scramble(self):
        """Test validation of whitespace-only scramble."""
        result = ScrambleValidator.validate_scramble("   ")
        self.assertFalse(result.is_valid)
        self.assertIn("empty", result.message.lower())
    
    def test_non_string_input(self):
        """Test validation of non-string input."""
        result = ScrambleValidator.validate_scramble(123)
        self.assertFalse(result.is_valid)
        self.assertIn("string", result.message.lower())
    
    def test_typo_correction(self):
        """Test typo correction suggestions."""
        # Test lowercase correction
        result = ScrambleValidator.validate_scramble("r u r' u'")
        self.assertFalse(result.is_valid)
        # Should suggest corrections for lowercase letters
        
        # Test backtick correction
        result = ScrambleValidator.validate_scramble("R U R` U`")
        self.assertFalse(result.is_valid)
        # Should suggest using ' instead of `
    
    def test_move_count_reporting(self):
        """Test that move count is correctly reported."""
        result = ScrambleValidator.validate_scramble("R")
        self.assertTrue(result.is_valid)
        self.assertIn("1 move", result.message)
        
        result = ScrambleValidator.validate_scramble("R U R' U'")
        self.assertTrue(result.is_valid)
        self.assertIn("4 moves", result.message)
    
    def test_example_scrambles(self):
        """Test that all example scrambles are valid."""
        examples = ScrambleValidator.get_example_scrambles()
        self.assertTrue(len(examples) > 0)
        
        for example in examples:
            with self.subTest(example=example):
                result = ScrambleValidator.validate_scramble(example)
                self.assertTrue(result.is_valid, f"Example should be valid: {example}")


class TestCubeStateValidator(unittest.TestCase):
    """Test cube state validation."""
    
    def test_valid_cube_states(self):
        """Test validation of valid cube states."""
        valid_states = [
            # Standard color scheme (solved cube)
            "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB",
            # Face notation
            "UUUUUUUUUDDDDDDDDDRRRRRRRRRLLLLLLLLLFFFFFFFFFBBBBBBBBB",
            # Numeric notation
            "000000000111111111222222222333333333444444444555555555"
        ]
        
        for state in valid_states:
            with self.subTest(state=state[:20] + "..."):
                result = CubeStateValidator.validate_cube_state(state)
                self.assertTrue(result.is_valid, f"Should be valid cube state")
                self.assertIn("Valid", result.message)
    
    def test_invalid_length(self):
        """Test validation of cube states with wrong length."""
        # Too short
        result = CubeStateValidator.validate_cube_state("WWWWWWWWW")
        self.assertFalse(result.is_valid)
        self.assertIn("54 characters", result.message)
        
        # Too long
        long_state = "W" * 60
        result = CubeStateValidator.validate_cube_state(long_state)
        self.assertFalse(result.is_valid)
        self.assertIn("54 characters", result.message)
    
    def test_empty_cube_state(self):
        """Test validation of empty cube state."""
        result = CubeStateValidator.validate_cube_state("")
        self.assertFalse(result.is_valid)
        self.assertIn("empty", result.message.lower())
        self.assertTrue(len(result.suggestions) > 0)
    
    def test_invalid_characters(self):
        """Test validation with invalid characters."""
        # Invalid character 'X'
        invalid_state = "X" * 54
        result = CubeStateValidator.validate_cube_state(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("format", result.message.lower())
        self.assertIn("X", result.message)
    
    def test_invalid_color_distribution(self):
        """Test validation with wrong color distribution."""
        # All same color (should be 9 of each, not 54 of one)
        invalid_state = "W" * 54
        result = CubeStateValidator.validate_cube_state(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("distribution", result.message.lower())
    
    def test_non_string_input(self):
        """Test validation of non-string input."""
        result = CubeStateValidator.validate_cube_state(123)
        self.assertFalse(result.is_valid)
        self.assertIn("string", result.message.lower())
    
    def test_example_cube_states(self):
        """Test that all example cube states are valid."""
        examples = CubeStateValidator.get_example_states()
        self.assertTrue(len(examples) > 0)
        
        for example in examples:
            with self.subTest(example=example[:20] + "..."):
                result = CubeStateValidator.validate_cube_state(example)
                self.assertTrue(result.is_valid, f"Example should be valid")


class TestInputTypeDetector(unittest.TestCase):
    """Test automatic input type detection."""
    
    def test_detect_scramble(self):
        """Test detection of scramble sequences."""
        scrambles = [
            "R U R' U'",
            "F R U' R' F'",
            "U",
            "R2",
            "U'"
        ]
        
        for scramble in scrambles:
            with self.subTest(scramble=scramble):
                detected = InputTypeDetector.detect_input_type(scramble)
                self.assertEqual(detected, 'scramble')
    
    def test_detect_cube_state(self):
        """Test detection of cube states."""
        cube_states = [
            "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB",
            "UUUUUUUUUDDDDDDDDDRRRRRRRRRLLLLLLLLLFFFFFFFFFBBBBBBBBB",
            "000000000111111111222222222333333333444444444555555555"
        ]
        
        for state in cube_states:
            with self.subTest(state=state[:20] + "..."):
                detected = InputTypeDetector.detect_input_type(state)
                self.assertEqual(detected, 'cube_state')
    
    def test_detect_unknown(self):
        """Test detection of unknown input types."""
        unknown_inputs = [
            "",
            "   ",
            "invalid input here",
            "123",
            None
        ]
        
        for unknown in unknown_inputs:
            with self.subTest(unknown=unknown):
                detected = InputTypeDetector.detect_input_type(unknown)
                self.assertEqual(detected, 'unknown')
    
    def test_detect_non_string(self):
        """Test detection with non-string input."""
        detected = InputTypeDetector.detect_input_type(123)
        self.assertEqual(detected, 'unknown')


class TestInputValidator(unittest.TestCase):
    """Test main input validator functionality."""
    
    def test_validate_scramble_explicit(self):
        """Test validation with explicit scramble type."""
        result = InputValidator.validate_input("R U R' U'", "scramble")
        self.assertTrue(result.is_valid)
    
    def test_validate_cube_state_explicit(self):
        """Test validation with explicit cube state type."""
        state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = InputValidator.validate_input(state, "cube_state")
        self.assertTrue(result.is_valid)
    
    def test_validate_auto_detection(self):
        """Test validation with automatic type detection."""
        # Should detect as scramble
        result = InputValidator.validate_input("R U R' U'", "auto")
        self.assertTrue(result.is_valid)
        
        # Should detect as cube state
        state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = InputValidator.validate_input(state, "auto")
        self.assertTrue(result.is_valid)
    
    def test_validate_unknown_type(self):
        """Test validation with unknown input type."""
        result = InputValidator.validate_input("test", "invalid_type")
        self.assertFalse(result.is_valid)
        self.assertIn("Unknown input type", result.message)
    
    def test_validate_auto_unknown(self):
        """Test validation with auto-detection of unknown input."""
        result = InputValidator.validate_input("completely invalid input", "auto")
        self.assertFalse(result.is_valid)
        self.assertIn("Could not determine", result.message)
    
    def test_get_examples(self):
        """Test getting examples for different input types."""
        scramble_examples = InputValidator.get_examples("scramble")
        self.assertTrue(len(scramble_examples) > 0)
        
        state_examples = InputValidator.get_examples("cube_state")
        self.assertTrue(len(state_examples) > 0)
        
        unknown_examples = InputValidator.get_examples("unknown")
        self.assertEqual(len(unknown_examples), 0)


if __name__ == '__main__':
    unittest.main()