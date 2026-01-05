"""
Integration tests for the complete Kociemba two-phase solver.

This module tests the full solver functionality including both phases,
solution verification, error handling, and performance characteristics.
"""

import pytest
import time
from src.solver import KociembaSolver, SolverResult
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter


class TestKociembaSolver:
    """Test the main KociembaSolver class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
        self.converter = CoordinateConverter()
    
    def test_solver_initialization(self):
        """Test solver initializes correctly."""
        assert self.solver is not None
        assert self.solver.search_engine is not None
        assert self.solver.converter is not None
        assert self.solver.total_solves == 0
        assert self.solver.successful_solves == 0
    
    def test_solve_already_solved_cube(self):
        """Test solving an already solved cube."""
        solved_cube = CubeState()
        result = self.solver.solve(solved_cube)
        
        assert result.success is True
        assert result.total_moves == 0
        assert len(result.solution) == 0
        assert len(result.phase1_solution) == 0
        assert len(result.phase2_solution) == 0
        assert result.is_optimal is True
        assert result.error_message is None
        assert result.solve_time >= 0
    
    def test_solve_one_move_scramble(self):
        """Test solving a simple 1-move scramble."""
        cube = CubeState()
        cube.apply_move('R')
        
        result = self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
        
        assert result.success is True
        assert result.total_moves <= 4  # Should be very short
        assert len(result.solution) == result.total_moves
        assert result.solve_time < 1.0  # Should be fast
        
        # Verify solution actually works
        test_cube = CubeState()
        test_cube.apply_move('R')
        for move in result.solution:
            test_cube.apply_move(move)
        assert test_cube.is_solved()
    
    def test_solve_two_move_scramble(self):
        """Test solving a 2-move scramble."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        
        result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
        
        assert result.success is True
        assert result.total_moves <= 6  # Should be reasonably short
        assert result.solve_time < 2.0  # Should be fast
        
        # Verify solution
        test_cube = CubeState()
        test_cube.apply_move('R')
        test_cube.apply_move('U')
        for move in result.solution:
            test_cube.apply_move(move)
        assert test_cube.is_solved()
    
    def test_solve_moderate_scramble(self):
        """Test solving a moderate scramble."""
        cube = CubeState()
        scramble = ['R', 'U', 'F']  # Simpler scramble
        for move in scramble:
            cube.apply_move(move)
        
        result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
        
        assert result.success is True
        assert result.total_moves <= 12  # Should be reasonable
        assert result.solve_time < 30.0  # Should complete in reasonable time
        
        # Verify solution
        test_cube = CubeState()
        for move in scramble:
            test_cube.apply_move(move)
        for move in result.solution:
            test_cube.apply_move(move)
        assert test_cube.is_solved()
    
    def test_solve_simple_scrambles(self):
        """Test solving multiple simple scrambles."""
        success_count = 0
        total_tests = 3
        
        # Use simpler, more predictable scrambles
        test_scrambles = [
            (['R'], "Single R move"),
            (['R', 'U'], "R U sequence"), 
            (['U', 'R'], "U R sequence"),
        ]
        
        for scramble_moves, description in test_scrambles:
            cube = CubeState()
            for move in scramble_moves:
                cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
            
            if result.success:
                success_count += 1
                
                # Verify solution
                test_cube = CubeState()
                for move in scramble_moves:
                    test_cube.apply_move(move)
                for move in result.solution:
                    test_cube.apply_move(move)
                assert test_cube.is_solved()
        
        # Should solve all simple scrambles
        assert success_count >= total_tests * 0.8  # At least 80% success rate
    
    def test_solver_statistics_tracking(self):
        """Test that solver tracks statistics correctly."""
        initial_stats = self.solver.get_solution_stats()
        assert initial_stats['total_solves'] == 0
        assert initial_stats['successful_solves'] == 0
        
        # Solve a few cubes
        cubes = [
            CubeState(),  # Solved
            CubeState(),  # Will scramble with R
            CubeState(),  # Will scramble with R U
        ]
        cubes[1].apply_move('R')
        cubes[2].apply_move('R')
        cubes[2].apply_move('U')
        
        for cube in cubes:
            self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
        
        final_stats = self.solver.get_solution_stats()
        assert final_stats['total_solves'] == 3
        assert final_stats['successful_solves'] >= 2  # Should solve most
        assert final_stats['success_rate_percent'] >= 66.0
        assert final_stats['average_solve_time'] >= 0.0
    
    def test_error_handling_invalid_cube(self):
        """Test error handling with invalid cube states."""
        # Create an invalid cube (this is tricky with our current validation)
        # For now, test with very restrictive limits that should cause failure
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        cube.apply_move('F')
        cube.apply_move('D')
        
        result = self.solver.solve(cube, max_phase1_depth=1, max_phase2_depth=1)
        
        # Should fail with such restrictive limits
        assert result.success is False
        assert result.error_message is not None
        assert "Phase 1 failed" in result.error_message
    
    def test_solution_verification(self):
        """Test the internal solution verification."""
        cube = CubeState()
        cube.apply_move('R')
        
        # Test with a known good solution
        good_solution = ['R', 'R2']  # Should solve R scramble
        assert self.solver._verify_solution(cube, good_solution) is True
        
        # Test with a bad solution
        bad_solution = ['U', 'F']  # Won't solve R scramble
        assert self.solver._verify_solution(cube, bad_solution) is False
        
        # Test with empty solution on scrambled cube
        assert self.solver._verify_solution(cube, []) is False
        
        # Test with empty solution on solved cube
        solved_cube = CubeState()
        assert self.solver._verify_solution(solved_cube, []) is True
    
    def test_is_solution_optimal(self):
        """Test the solution optimality estimation."""
        # Short solutions should be considered optimal
        assert self.solver._is_solution_optimal(15) is True
        assert self.solver._is_solution_optimal(20) is True
        assert self.solver._is_solution_optimal(22) is True
        
        # Long solutions should not be considered optimal
        assert self.solver._is_solution_optimal(25) is False
        assert self.solver._is_solution_optimal(30) is False
    
    def test_is_valid_cube(self):
        """Test cube validation."""
        # Solved cube should be valid
        solved_cube = CubeState()
        assert self.solver.is_valid_cube(solved_cube) is True
        
        # Scrambled cube should be valid
        scrambled_cube = CubeState()
        scrambled_cube.apply_move('R')
        scrambled_cube.apply_move('U')
        assert self.solver.is_valid_cube(scrambled_cube) is True
        
        # Test with various scrambles
        for i in range(3):
            cube, _ = CubeState.create_scrambled_cube(10, seed=100 + i)
            assert self.solver.is_valid_cube(cube) is True


class TestSolverResult:
    """Test the SolverResult data structure."""
    
    def test_solver_result_creation(self):
        """Test creating SolverResult instances."""
        result = SolverResult(
            solution=['R', 'U'],
            phase1_solution=['R'],
            phase2_solution=['U'],
            total_moves=2,
            phase1_depth=1,
            phase2_depth=1,
            solve_time=0.5,
            phase1_time=0.3,
            phase2_time=0.2,
            nodes_searched=100,
            is_optimal=True,
            success=True,
            error_message=None
        )
        
        assert result.solution == ['R', 'U']
        assert result.total_moves == 2
        assert result.success is True
        assert result.is_optimal is True
        assert result.error_message is None
    
    def test_solver_result_failure(self):
        """Test SolverResult for failed solves."""
        result = SolverResult(
            solution=[],
            phase1_solution=[],
            phase2_solution=[],
            total_moves=0,
            phase1_depth=0,
            phase2_depth=0,
            solve_time=5.0,
            phase1_time=5.0,
            phase2_time=0.0,
            nodes_searched=10000,
            is_optimal=False,
            success=False,
            error_message="Phase 1 failed: No solution found"
        )
        
        assert result.success is False
        assert result.error_message is not None
        assert "Phase 1 failed" in result.error_message
        assert result.total_moves == 0


class TestSolverPerformance:
    """Test solver performance characteristics."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    def test_solve_time_reasonable(self):
        """Test that solve times are reasonable for simple cases."""
        test_cases = [
            ([], 0.1),      # Solved cube should be instant
            (['R'], 1.0),   # 1-move should be very fast
            (['R', 'U'], 2.0),  # 2-move should be fast
        ]
        
        for scramble, max_time in test_cases:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
            elapsed = time.time() - start_time
            
            assert result.success is True
            assert elapsed <= max_time, f"Solve took {elapsed:.3f}s, expected <= {max_time}s"
    
    def test_nodes_searched_reasonable(self):
        """Test that the number of nodes searched is reasonable."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        
        result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
        
        assert result.success is True
        assert result.nodes_searched > 0
        assert result.nodes_searched < 10000  # Should not need to search too many nodes
    
    def test_solution_length_reasonable(self):
        """Test that solution lengths are reasonable."""
        test_cases = [
            ([], 0, 0),         # Solved cube
            (['R'], 1, 4),      # 1-move scramble
            (['R', 'U'], 2, 6), # 2-move scramble
        ]
        
        for scramble, min_moves, max_moves in test_cases:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=8, max_phase2_depth=8)
            
            assert result.success is True
            assert min_moves <= result.total_moves <= max_moves, \
                f"Solution length {result.total_moves} not in range [{min_moves}, {max_moves}]"


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    def test_zero_depth_limits(self):
        """Test with zero depth limits."""
        cube = CubeState()
        cube.apply_move('R')
        
        result = self.solver.solve(cube, max_phase1_depth=0, max_phase2_depth=0)
        
        assert result.success is False
        assert result.error_message is not None
    
    def test_very_restrictive_limits(self):
        """Test with very restrictive depth limits."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        cube.apply_move('F')
        
        result = self.solver.solve(cube, max_phase1_depth=1, max_phase2_depth=1)
        
        # Should likely fail with such restrictive limits
        assert result.success is False
        assert result.error_message is not None
    
    def test_solve_from_string_not_implemented(self):
        """Test that solve_from_string returns appropriate error."""
        result = self.solver.solve_from_string("some_cube_string")
        
        assert result.success is False
        assert result.error_message is not None
        assert "not yet implemented" in result.error_message
    
    def test_multiple_solves_statistics(self):
        """Test statistics tracking across multiple solves."""
        # Solve several cubes
        for i in range(5):
            cube = CubeState()
            if i > 0:  # First one is solved, others are scrambled
                for j in range(i):
                    cube.apply_move('R' if j % 2 == 0 else 'U')
            
            self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
        
        stats = self.solver.get_solution_stats()
        assert stats['total_solves'] == 5
        assert stats['successful_solves'] >= 3  # Should solve most
        assert stats['average_solve_time'] >= 0.0
        assert 0.0 <= stats['success_rate_percent'] <= 100.0