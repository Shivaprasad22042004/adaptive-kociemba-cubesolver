"""
Validation result data structure for GUI input validation.

This module provides the ValidationResult class used across all validation utilities.
"""

from typing import List, Optional


class ValidationResult:
    """Result of input validation with detailed feedback."""
    
    def __init__(self, is_valid: bool, message: str = "", suggestions: Optional[List[str]] = None):
        """
        Initialize validation result.
        
        Args:
            is_valid: Whether the input is valid
            message: Error or success message
            suggestions: List of suggestions for fixing invalid input
        """
        self.is_valid = is_valid
        self.message = message
        self.suggestions = suggestions or []
    
    def __bool__(self) -> bool:
        """Allow using ValidationResult in boolean context."""
        return self.is_valid