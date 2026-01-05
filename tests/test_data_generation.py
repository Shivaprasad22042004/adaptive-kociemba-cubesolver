"""
Test data generation utilities for the Kociemba solver tests.

This module provides utilities to generate test cases with known
difficulty levels and expected solution characteristics.
"""

from typing import List, Tuple
from src.cube_state import CubeState


class TestDataGenerator:
    """Generate test data for solver testing."""
    
    @staticmethod
    def generate_simple_scrambles() -> List[Tuple[List[str], str, int]]:
        """
        Generate simple scrambles that should solve quickly.
        
        Returns:
            List of (scramble_moves, description, max_expected_moves)
        """
        return [
            ([], "Solved cube", 0),
            (['R'], "1-move scramble", 3),
            (['R', 'U'], "2-move scramble", 5),
            (['R', 'U', "R'"], "3-move scramble", 6),
            (['R', 'U', 'R', 'U'], "4-move scramble", 8),
        ]
    
    @staticmethod
    def generate_moderate_scrambles() -> List[Tuple[List[str], str, int]]:
        """
        Generate moderate scrambles for testing.
        
        Returns:
            List of (scramble_moves, description, max_expected_moves)
        """
        return [
            (['R', 'U', 'F'], "3-move mixed scramble", 8),
            (['R', 'U', 'F', "R'"], "4-move with inverse", 10),
            (['R', 'U', 'F', 'D'], "4-move all different faces", 10),
            (['R', 'U2', 'F'], "3-move with double turn", 8),
        ]
    
    @staticmethod
    def generate_known_solvable_scrambles() -> List[Tuple[List[str], str, int, int]]:
        """
        Generate scrambles that are known to be solvable within reasonable limits.
        
        Returns:
            List of (scramble_moves, description, max_phase1_depth, max_phase2_depth)
        """
        return [
            (['R'], "Single R move", 4, 4),
            (['R', 'U'], "R U sequence", 5, 5),
            (['R', 'U', "R'"], "R U R' sequence", 6, 6),
            (['R', 'U', 'F'], "R U F sequence", 6, 8),
            (['R2'], "Double turn", 4, 4),
            (['U', 'R', 'U'], "U R U sequence", 5, 6),
        ]
    
    @staticmethod
    def create_test_cube(scramble_moves: List[str]) -> CubeState:
        """
        Create a test cube with the given scramble applied.
        
        Args:
            scramble_moves: List of moves to apply
            
        Returns:
            CubeState with scramble applied
        """
        cube = CubeState()
        for move in scramble_moves:
            cube.apply_move(move)
        return cube
    
    @staticmethod
    def generate_performance_test_cases() -> List[Tuple[List[str], float]]:
        """
        Generate test cases for performance testing.
        
        Returns:
            List of (scramble_moves, max_expected_time_seconds)
        """
        return [
            ([], 0.01),           # Solved cube - instant
            (['R'], 0.5),         # 1-move - very fast
            (['R', 'U'], 1.0),    # 2-move - fast
            (['R', 'U', "R'"], 2.0),  # 3-move - reasonable
            (['R', 'U', 'F'], 5.0),   # 3-move mixed - moderate
        ]
    
    @staticmethod
    def generate_edge_case_scrambles() -> List[Tuple[List[str], str]]:
        """
        Generate edge case scrambles for robustness testing.
        
        Returns:
            List of (scramble_moves, description)
        """
        return [
            ([], "No scramble (solved)"),
            (['R', 'R', 'R', 'R'], "Four R moves (identity)"),
            (['R', "R'"], "R and R' (should cancel)"),
            (['R2', 'R2'], "Two R2 moves (identity)"),
            (['U', 'D', 'U', 'D'], "Alternating U D moves"),
        ]
    
    @staticmethod
    def verify_scramble_solvability(scramble_moves: List[str]) -> bool:
        """
        Verify that a scramble produces a solvable cube state.
        
        Args:
            scramble_moves: List of moves to check
            
        Returns:
            True if the scramble produces a valid, solvable cube
        """
        try:
            cube = TestDataGenerator.create_test_cube(scramble_moves)
            return cube.validate()
        except Exception:
            return False
    
    @staticmethod
    def get_scramble_complexity_estimate(scramble_moves: List[str]) -> int:
        """
        Estimate the complexity of a scramble (rough heuristic).
        
        Args:
            scramble_moves: List of moves in the scramble
            
        Returns:
            Estimated complexity score (higher = more complex)
        """
        if not scramble_moves:
            return 0
        
        complexity = len(scramble_moves)
        
        # Add complexity for different face types
        faces_used = set(move[0] for move in scramble_moves)
        complexity += len(faces_used)
        
        # Add complexity for move types
        has_double_turns = any('2' in move for move in scramble_moves)
        has_prime_moves = any("'" in move for move in scramble_moves)
        
        if has_double_turns:
            complexity += 1
        if has_prime_moves:
            complexity += 1
        
        return complexity


class TestDataGenerationTests:
    """Test the test data generation utilities."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = TestDataGenerator()
    
    def test_generate_simple_scrambles(self):
        """Test simple scramble generation."""
        scrambles = self.generator.generate_simple_scrambles()
        
        assert len(scrambles) > 0
        assert all(len(item) == 3 for item in scrambles)  # (moves, description, max_moves)
        
        # Check solved cube case
        solved_case = scrambles[0]
        assert solved_case[0] == []  # No moves
        assert solved_case[2] == 0   # Zero expected moves
    
    def test_generate_moderate_scrambles(self):
        """Test moderate scramble generation."""
        scrambles = self.generator.generate_moderate_scrambles()
        
        assert len(scrambles) > 0
        assert all(len(item) == 3 for item in scrambles)
        
        # All should have some moves
        assert all(len(item[0]) > 0 for item in scrambles)
    
    def test_generate_known_solvable_scrambles(self):
        """Test known solvable scramble generation."""
        scrambles = self.generator.generate_known_solvable_scrambles()
        
        assert len(scrambles) > 0
        assert all(len(item) == 4 for item in scrambles)  # (moves, description, p1_depth, p2_depth)
        
        # All should have reasonable depth limits
        assert all(item[2] <= 10 and item[3] <= 10 for item in scrambles)
    
    def test_create_test_cube(self):
        """Test test cube creation."""
        # Test with empty scramble
        cube = self.generator.create_test_cube([])
        assert cube.is_solved()
        
        # Test with simple scramble
        cube = self.generator.create_test_cube(['R'])
        assert not cube.is_solved()
        assert cube.validate()
    
    def test_verify_scramble_solvability(self):
        """Test scramble solvability verification."""
        # Valid scrambles should be solvable
        assert self.generator.verify_scramble_solvability([]) is True
        assert self.generator.verify_scramble_solvability(['R']) is True
        assert self.generator.verify_scramble_solvability(['R', 'U']) is True
        
        # Invalid moves should return False
        assert self.generator.verify_scramble_solvability(['X']) is False
    
    def test_get_scramble_complexity_estimate(self):
        """Test scramble complexity estimation."""
        # Empty scramble should have zero complexity
        assert self.generator.get_scramble_complexity_estimate([]) == 0
        
        # Single move should have low complexity
        complexity_1 = self.generator.get_scramble_complexity_estimate(['R'])
        assert complexity_1 > 0
        
        # More moves should have higher complexity
        complexity_2 = self.generator.get_scramble_complexity_estimate(['R', 'U'])
        assert complexity_2 > complexity_1
        
        # Different move types should affect complexity
        complexity_prime = self.generator.get_scramble_complexity_estimate(['R', "R'"])
        complexity_double = self.generator.get_scramble_complexity_estimate(['R', 'R2'])
        assert complexity_prime > complexity_1
        assert complexity_double > complexity_1
    
    def test_generate_performance_test_cases(self):
        """Test performance test case generation."""
        cases = self.generator.generate_performance_test_cases()
        
        assert len(cases) > 0
        assert all(len(item) == 2 for item in cases)  # (moves, max_time)
        
        # Times should be reasonable
        assert all(item[1] > 0 for item in cases)
        assert all(item[1] <= 10.0 for item in cases)  # Not too long
    
    def test_generate_edge_case_scrambles(self):
        """Test edge case scramble generation."""
        cases = self.generator.generate_edge_case_scrambles()
        
        assert len(cases) > 0
        assert all(len(item) == 2 for item in cases)  # (moves, description)
        
        # Should include solved case
        solved_cases = [case for case in cases if len(case[0]) == 0]
        assert len(solved_cases) > 0