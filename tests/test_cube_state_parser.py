"""
Unit tests for advanced cube state parsing and validation.

Tests cover format detection, solvability checks, and comprehensive validation
for 54-character cube state strings.
"""

import unittest
from src.gui.utils.cube_state_parser import (
    CubeStateParser, CubeStateFormat, CubeStateConverter
)
from src.gui.utils.validation_result import ValidationResult


class TestCubeStateParser(unittest.TestCase):
    """Test advanced cube state parsing functionality."""
    
    def test_detect_format_colors(self):
        """Test detection of color format."""
        color_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        detected = CubeStateParser.detect_format(color_state)
        self.assertEqual(detected, CubeStateFormat.COLORS)
    
    def test_detect_format_faces(self):
        """Test detection of face format."""
        face_state = "UUUUUUUUUDDDDDDDDDRRRRRRRRRLLLLLLLLLFFFFFFFFFBBBBBBBBB"
        detected = CubeStateParser.detect_format(face_state)
        self.assertEqual(detected, CubeStateFormat.FACES)
    
    def test_detect_format_numeric(self):
        """Test detection of numeric format."""
        numeric_state = "000000000111111111222222222333333333444444444555555555"
        detected = CubeStateParser.detect_format(numeric_state)
        self.assertEqual(detected, CubeStateFormat.NUMERIC)
    
    def test_detect_format_invalid_length(self):
        """Test format detection with invalid length."""
        short_state = "WWWWWWWWW"
        detected = CubeStateParser.detect_format(short_state)
        self.assertIsNone(detected)
    
    def test_detect_format_mixed(self):
        """Test format detection with mixed characters."""
        mixed_state = "WWWWWWWWW0000000001111111112222222223333333334444444444"
        detected = CubeStateParser.detect_format(mixed_state)
        self.assertIsNone(detected)
    
    def test_validate_format_consistency_valid(self):
        """Test format consistency validation with valid input."""
        valid_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.validate_format_consistency(valid_state)
        self.assertTrue(result.is_valid)
        self.assertIn("colors format", result.message)
    
    def test_validate_format_consistency_mixed(self):
        """Test format consistency validation with mixed format."""
        mixed_state = "WWWWWWWWW000000000111111111222222222333333333444444444"
        result = CubeStateParser.validate_format_consistency(mixed_state)
        self.assertFalse(result.is_valid)
        self.assertIn("mixed format", result.message.lower())
    
    def test_validate_color_distribution_valid(self):
        """Test color distribution validation with valid distribution."""
        valid_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.validate_color_distribution(valid_state)
        self.assertTrue(result.is_valid)
        self.assertIn("6 colors", result.message)
    
    def test_validate_color_distribution_invalid(self):
        """Test color distribution validation with invalid distribution."""
        # Too many W's, not enough B's (but keep 54 characters)
        invalid_state = "WWWWWWWWWWYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.validate_color_distribution(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("distribution", result.message.lower())
    
    def test_validate_center_consistency_valid(self):
        """Test center consistency validation with valid centers."""
        valid_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.validate_center_consistency(valid_state)
        self.assertTrue(result.is_valid)
        self.assertIn("Valid center", result.message)
    
    def test_validate_center_consistency_duplicate(self):
        """Test center consistency validation with duplicate centers."""
        # Create state with duplicate center (W appears in two center positions)
        invalid_state = list("WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB")
        invalid_state[13] = 'W'  # Change R center to W (duplicate)
        invalid_state = ''.join(invalid_state)
        
        result = CubeStateParser.validate_center_consistency(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("Duplicate center", result.message)
    
    def test_get_face_colors(self):
        """Test extraction of face colors from cube state."""
        state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        face_colors = CubeStateParser.get_face_colors(state)
        
        expected_colors = {
            'U': 'W',  # Up face center
            'R': 'Y',  # Right face center  
            'F': 'R',  # Front face center
            'D': 'O',  # Down face center
            'L': 'G',  # Left face center
            'B': 'B'   # Back face center
        }
        
        self.assertEqual(face_colors, expected_colors)
    
    def test_comprehensive_validate_valid(self):
        """Test comprehensive validation with valid cube state."""
        valid_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.comprehensive_validate(valid_state)
        self.assertTrue(result.is_valid)
        self.assertIn("Valid cube state", result.message)
    
    def test_comprehensive_validate_invalid_format(self):
        """Test comprehensive validation with invalid format."""
        invalid_state = "XXXXXXXXXYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.comprehensive_validate(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("format", result.message.lower())
    
    def test_comprehensive_validate_invalid_distribution(self):
        """Test comprehensive validation with invalid distribution."""
        invalid_state = "WWWWWWWWWWYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateParser.comprehensive_validate(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("distribution", result.message.lower())
    
    def test_comprehensive_validate_invalid_centers(self):
        """Test comprehensive validation with invalid centers."""
        # Create state with duplicate centers but valid distribution
        # We need to swap characters to maintain distribution
        invalid_state = list("WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB")
        # Swap position 13 (Y center) with position 0 (W corner) to create duplicate W centers
        invalid_state[13], invalid_state[0] = invalid_state[0], invalid_state[13]
        invalid_state = ''.join(invalid_state)
        
        result = CubeStateParser.comprehensive_validate(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("center", result.message.lower())
    
    def test_get_validation_examples(self):
        """Test getting validation examples."""
        examples = CubeStateParser.get_validation_examples()
        
        self.assertIn("colors", examples)
        self.assertIn("faces", examples)
        self.assertIn("numeric", examples)
        
        # Check that all examples are valid
        for format_name, example_list in examples.items():
            for example in example_list:
                with self.subTest(format=format_name, example=example[:20] + "..."):
                    self.assertEqual(len(example), 54)
                    result = CubeStateParser.comprehensive_validate(example)
                    self.assertTrue(result.is_valid, f"Example should be valid: {result.message}")


class TestCubeStateConverter(unittest.TestCase):
    """Test cube state format conversion functionality."""
    
    def test_convert_format_same_format(self):
        """Test conversion when source and target formats are the same."""
        state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        converted = CubeStateConverter.convert_format(state, CubeStateFormat.COLORS)
        self.assertEqual(converted, state.upper())
    
    def test_convert_format_invalid_length(self):
        """Test conversion with invalid length input."""
        invalid_state = "WWWWWWWWW"
        converted = CubeStateConverter.convert_format(invalid_state, CubeStateFormat.FACES)
        self.assertIsNone(converted)
    
    def test_convert_format_unknown_source(self):
        """Test conversion with unknown source format."""
        unknown_state = "X" * 54
        converted = CubeStateConverter.convert_format(unknown_state, CubeStateFormat.COLORS)
        self.assertIsNone(converted)


class TestIntegrationWithValidators(unittest.TestCase):
    """Test integration between cube state parser and validators."""
    
    def test_validator_uses_advanced_parser(self):
        """Test that the validator uses the advanced parser."""
        from src.gui.utils.validators import CubeStateValidator
        
        # Test with valid state
        valid_state = "WWWWWWWWWYYYYYYYYYRRRRRRRRROOOOOOOOOGGGGGGGGGBBBBBBBBB"
        result = CubeStateValidator.validate_cube_state(valid_state)
        self.assertTrue(result.is_valid)
        
        # Test with invalid centers (swap to maintain distribution)
        invalid_state = list(valid_state)
        invalid_state[13], invalid_state[0] = invalid_state[0], invalid_state[13]  # Swap to create duplicate centers
        invalid_state = ''.join(invalid_state)
        
        result = CubeStateValidator.validate_cube_state(invalid_state)
        self.assertFalse(result.is_valid)
        self.assertIn("center", result.message.lower())
    
    def test_validator_examples_are_valid(self):
        """Test that validator examples pass advanced validation."""
        from src.gui.utils.validators import CubeStateValidator
        
        examples = CubeStateValidator.get_example_states()
        for example in examples:
            with self.subTest(example=example[:20] + "..."):
                result = CubeStateValidator.validate_cube_state(example)
                self.assertTrue(result.is_valid, f"Example should be valid: {result.message}")


if __name__ == '__main__':
    unittest.main()