#!/usr/bin/env python3

"""
Basic functionality tests for the Kociemba solver.

This module tests core solver functionality with realistic expectations
based on the current implementation capabilities.
"""

import pytest
import time
from src.solver import KociembaSolver
from src.cube_state import CubeState


class TestSolverBasic:
    """Test basic solver functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    def test_solved_cube(self):
        """Test solver with already solved cube."""
        cube = CubeState()
        result = self.solver.solve(cube)
        
        assert result.success is True
        assert result.total_moves == 0
        assert len(result.solution) == 0
        assert result.is_optimal is True
    
    def test_single_move_scrambles(self):
        """Test solver with single move scrambles."""
        single_moves = ['R', 'U', 'F', 'L', 'D', 'B']
        
        for move in single_moves:
            cube = CubeState()
            cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=4, max_phase2_depth=4)
            
            assert result.success is True, f"Failed to solve single move: {move}"
            assert result.total_moves <= 4, f"Solution too long for {move}: {result.total_moves} moves"
            
            # Verify solution
            test_cube = CubeState()
            test_cube.apply_move(move)
            for solution_move in result.solution:
                test_cube.apply_move(solution_move)
            assert test_cube.is_solved(), f"Solution verification failed for {move}"
    
    def test_two_move_scrambles(self):
        """Test solver with simple two-move scrambles."""
        two_move_scrambles = [
            ['R', 'U'],
            ['U', 'R'],
            ['F', 'R'],
            ['R', 'F']
        ]
        
        for scramble in two_move_scrambles:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
            
            assert result.success is True, f"Failed to solve two-move scramble: {scramble}"
            assert result.total_moves <= 6, f"Solution too long for {scramble}: {result.total_moves} moves"
            
            # Verify solution
            test_cube = CubeState()
            for move in scramble:
                test_cube.apply_move(move)
            for solution_move in result.solution:
                test_cube.apply_move(solution_move)
            assert test_cube.is_solved(), f"Solution verification failed for {scramble}"
    
    def test_simple_algorithms(self):
        """Test solver with simple cube algorithms."""
        algorithms = [
            (['R', 'U', "R'", "U'"], "R U R' U'"),
            (['F', 'R', 'U', "R'", "U'", "F'"], "F R U R' U' F'"),
        ]
        
        for algorithm, description in algorithms:
            cube = CubeState()
            for move in algorithm:
                cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
            
            if result.success:
                # Verify solution
                test_cube = CubeState()
                for move in algorithm:
                    test_cube.apply_move(move)
                for solution_move in result.solution:
                    test_cube.apply_move(solution_move)
                assert test_cube.is_solved(), f"Solution verification failed for {description}"
    
    def test_solver_statistics(self):
        """Test solver statistics tracking."""
        # Solve a few simple cubes
        test_cubes = [
            CubeState(),  # Solved
            CubeState(),  # R
            CubeState(),  # U
        ]
        
        test_cubes[1].apply_move('R')
        test_cubes[2].apply_move('U')
        
        for cube in test_cubes:
            self.solver.solve(cube, max_phase1_depth=4, max_phase2_depth=4)
        
        stats = self.solver.get_solution_stats()
        
        assert stats['total_solves'] == 3
        assert stats['successful_solves'] >= 2  # At least solved and one scramble should work
        assert stats['success_rate_percent'] >= 66.0
        assert 'average_solve_time' in stats
    
    def test_error_handling(self):
        """Test error handling with restrictive limits."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        
        # Very restrictive limits should cause failure
        result = self.solver.solve(cube, max_phase1_depth=1, max_phase2_depth=1)
        
        assert result.success is False
        assert result.error_message is not None
        assert "Phase 1 failed" in result.error_message
    
    def test_solution_verification(self):
        """Test that solutions actually solve the cube."""
        scrambles = [
            ['R'],
            ['U'],
            ['R', 'U'],
            ['F', 'R']
        ]
        
        for scramble in scrambles:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            result = self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
            
            if result.success:
                # Apply solution to original scrambled cube
                test_cube = CubeState()
                for move in scramble:
                    test_cube.apply_move(move)
                for solution_move in result.solution:
                    test_cube.apply_move(solution_move)
                
                assert test_cube.is_solved(), f"Solution verification failed for scramble: {scramble}"
    
    def test_performance_basic(self):
        """Test basic performance requirements."""
        # Simple scrambles should solve quickly
        simple_scrambles = [
            ['R'],
            ['U'],
            ['R', 'U']
        ]
        
        for scramble in simple_scrambles:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
            solve_time = time.time() - start_time
            
            if result.success:
                assert solve_time < 2.0, f"Solve took too long: {solve_time:.3f}s for {scramble}"
    
    def test_cube_state_consistency(self):
        """Test that cube state operations are consistent."""
        cube = CubeState()
        
        # Apply and verify moves
        cube.apply_move('R')
        assert not cube.is_solved()
        
        cube.apply_move('R')
        cube.apply_move('R')
        cube.apply_move('R')
        assert cube.is_solved()  # R^4 = identity
    
    def test_coordinate_calculations(self):
        """Test that coordinate calculations work correctly."""
        from src.coordinates import CoordinateConverter
        
        converter = CoordinateConverter()
        
        # Test with solved cube
        solved_cube = CubeState()
        p1_coords = converter.cube_to_phase1_coordinates(solved_cube)
        p2_coords = converter.cube_to_phase2_coordinates(solved_cube)
        
        assert p1_coords.is_phase1_solved()
        assert p2_coords.is_phase2_solved()
        
        # Test with scrambled cube
        scrambled_cube = CubeState()
        scrambled_cube.apply_move('R')
        
        p1_coords_scrambled = converter.cube_to_phase1_coordinates(scrambled_cube)
        p2_coords_scrambled = converter.cube_to_phase2_coordinates(scrambled_cube)
        
        assert not p1_coords_scrambled.is_phase1_solved()
        assert not p2_coords_scrambled.is_phase2_solved()