"""
Edge case tests for the Kociemba solver.

This module tests unusual situations, error conditions, and boundary cases
to ensure the solver is robust and handles all scenarios gracefully.
"""

import pytest
from src.solver import KociembaSolver, SolverResult
from src.search import SearchEngine, Phase1Search, Phase2Search
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter, Phase1Coordinates, Phase2Coordinates
from src.pruning import PruningSystem, PerformanceMonitor


class TestSolverEdgeCases:
    """Test edge cases for the main solver."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    def test_solve_with_zero_depth_limits(self):
        """Test solving with zero depth limits."""
        cube = CubeState()
        cube.apply_move('R')
        
        result = self.solver.solve(cube, max_phase1_depth=0, max_phase2_depth=0)
        
        assert result.success is False
        assert result.error_message is not None
        assert result.total_moves == 0
        assert result.solve_time >= 0
    
    def test_solve_with_negative_depth_limits(self):
        """Test solving with negative depth limits (should be handled gracefully)."""
        cube = CubeState()
        cube.apply_move('R')
        
        # The solver should handle negative depths gracefully
        result = self.solver.solve(cube, max_phase1_depth=-1, max_phase2_depth=-1)
        
        assert result.success is False
        assert result.error_message is not None
    
    def test_solve_with_very_large_depth_limits(self):
        """Test solving with unreasonably large depth limits."""
        cube = CubeState()
        cube.apply_move('R')
        
        # Should still work, but might take longer
        result = self.solver.solve(cube, max_phase1_depth=100, max_phase2_depth=100)
        
        # Should succeed but we don't want it to actually search that deep
        assert result.success is True
        assert result.total_moves <= 10  # Should find solution much sooner
    
    def test_solve_already_solved_cube_multiple_times(self):
        """Test solving an already solved cube multiple times."""
        solved_cube = CubeState()
        
        for i in range(5):
            result = self.solver.solve(solved_cube)
            
            assert result.success is True
            assert result.total_moves == 0
            assert len(result.solution) == 0
            assert result.is_optimal is True
    
    def test_solve_with_invalid_cube_state(self):
        """Test solving with an invalid cube state."""
        # Create a cube with invalid state (this is tricky with our validation)
        # We'll test the validation method directly
        cube = CubeState()
        
        # Test the validation method
        assert self.solver.is_valid_cube(cube) is True
        
        # For now, our validation is basic, so most cubes will be considered valid
        # In a full implementation, we'd test with truly invalid cubes
    
    def test_solver_statistics_edge_cases(self):
        """Test solver statistics with edge cases."""
        # Test statistics with no solves
        initial_stats = self.solver.get_solution_stats()
        assert initial_stats['total_solves'] == 0
        assert initial_stats['successful_solves'] == 0
        assert initial_stats['success_rate_percent'] == 0.0
        assert initial_stats['average_solve_time'] == 0.0
        
        # Test statistics after failed solve
        cube = CubeState()
        cube.apply_move('R')
        self.solver.solve(cube, max_phase1_depth=0, max_phase2_depth=0)  # Should fail
        
        stats_after_failure = self.solver.get_solution_stats()
        assert stats_after_failure['total_solves'] == 1
        assert stats_after_failure['successful_solves'] == 0
        assert stats_after_failure['success_rate_percent'] == 0.0


class TestSearchEngineEdgeCases:
    """Test edge cases for the search engine."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.search_engine = SearchEngine()
    
    def test_phase1_search_with_solved_cube(self):
        """Test Phase 1 search with already solved cube."""
        solved_cube = CubeState()
        
        result = self.search_engine.phase1_search.search(solved_cube, max_depth=5, timeout=1.0)
        
        assert result is not None
        assert result.depth == 0
        assert len(result.solution) == 0
        assert result.nodes_searched == 1
    
    def test_phase2_search_with_solved_cube(self):
        """Test Phase 2 search with already solved cube."""
        solved_cube = CubeState()
        
        result = self.search_engine.phase2_search.search(solved_cube, max_depth=5, timeout=1.0)
        
        assert result is not None
        assert result.depth == 0
        assert len(result.solution) == 0
        assert result.nodes_searched == 1
    
    def test_phase2_search_with_phase1_not_solved(self):
        """Test Phase 2 search when Phase 1 is not solved (should raise error)."""
        cube = CubeState()
        cube.apply_move('R')  # This likely breaks Phase 1
        
        with pytest.raises(ValueError, match="Phase 2 search requires Phase 1 to be solved"):
            self.search_engine.phase2_search.search(cube, max_depth=5, timeout=1.0)
    
    def test_search_with_zero_timeout(self):
        """Test search with zero timeout."""
        cube = CubeState()
        cube.apply_move('R')
        
        result = self.search_engine.phase1_search.search(cube, max_depth=5, timeout=0.0)
        
        # Should timeout immediately or find solution very quickly
        assert result is None or result.time_taken <= 0.1
    
    def test_search_with_very_short_timeout(self):
        """Test search with very short timeout."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        cube.apply_move('F')
        
        result = self.search_engine.phase1_search.search(cube, max_depth=8, timeout=0.001)
        
        # Should timeout quickly
        assert result is None or result.time_taken <= 0.1
    
    def test_search_statistics_edge_cases(self):
        """Test search statistics with edge cases."""
        # Test statistics before any searches
        stats = self.search_engine.get_search_stats()
        assert stats['phase1_nodes_searched'] == 0
        assert stats['phase2_nodes_searched'] == 0
        assert 'cache_stats' in stats
        
        # Test after a simple search
        solved_cube = CubeState()
        self.search_engine.phase1_search.search(solved_cube, max_depth=1, timeout=1.0)
        
        updated_stats = self.search_engine.get_search_stats()
        assert updated_stats['phase1_nodes_searched'] >= 1


class TestCoordinateEdgeCases:
    """Test edge cases for coordinate calculations."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.converter = CoordinateConverter()
    
    def test_coordinate_boundary_values(self):
        """Test coordinates at boundary values."""
        solved_cube = CubeState()
        
        phase1_coords = self.converter.cube_to_phase1_coordinates(solved_cube)
        phase2_coords = self.converter.cube_to_phase2_coordinates(solved_cube)
        
        # Solved cube should have all coordinates at 0
        assert phase1_coords.edge_orientation == 0
        assert phase1_coords.corner_orientation == 0
        assert phase1_coords.middle_slice == 0
        assert phase2_coords.edge_permutation == 0
        assert phase2_coords.corner_permutation == 0
        assert phase2_coords.slice_permutation == 0
    
    def test_coordinate_validation(self):
        """Test coordinate validation with edge cases."""
        # Test valid coordinates at boundaries
        valid_phase1 = Phase1Coordinates(0, 0, 0)
        assert valid_phase1.is_phase1_solved() is True
        
        valid_phase1_max = Phase1Coordinates(2047, 2186, 494)
        assert valid_phase1_max.is_phase1_solved() is False
        
        valid_phase2 = Phase2Coordinates(0, 0, 0)
        assert valid_phase2.is_phase2_solved() is True
        
        valid_phase2_max = Phase2Coordinates(40319, 40319, 23)
        assert valid_phase2_max.is_phase2_solved() is False
        
        # Test invalid coordinates (should raise ValueError)
        with pytest.raises(ValueError):
            Phase1Coordinates(-1, 0, 0)  # Negative edge orientation
        
        with pytest.raises(ValueError):
            Phase1Coordinates(2048, 0, 0)  # Too large edge orientation
        
        with pytest.raises(ValueError):
            Phase2Coordinates(0, 0, 24)  # Too large slice permutation
    
    def test_coordinate_string_representation(self):
        """Test coordinate string representations."""
        phase1_coords = Phase1Coordinates(100, 200, 300)
        phase2_coords = Phase2Coordinates(1000, 2000, 10)
        
        phase1_str = str(phase1_coords)
        phase2_str = str(phase2_coords)
        
        assert "EO:100" in phase1_str
        assert "CO:200" in phase1_str
        assert "MS:300" in phase1_str
        
        assert "EP:1000" in phase2_str
        assert "CP:2000" in phase2_str
        assert "SP:10" in phase2_str


class TestPruningSystemEdgeCases:
    """Test edge cases for the pruning system."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.pruning_system = PruningSystem()
    
    def test_distance_estimation_edge_cases(self):
        """Test distance estimation with edge cases."""
        # Test with solved coordinates
        solved_phase1 = Phase1Coordinates(0, 0, 0)
        solved_phase2 = Phase2Coordinates(0, 0, 0)
        
        assert self.pruning_system.estimate_phase1_distance(solved_phase1) == 0
        assert self.pruning_system.estimate_phase2_distance(solved_phase2) == 0
        
        # Test with maximum coordinates
        max_phase1 = Phase1Coordinates(2047, 2186, 494)
        max_phase2 = Phase2Coordinates(40319, 40319, 23)
        
        p1_distance = self.pruning_system.estimate_phase1_distance(max_phase1)
        p2_distance = self.pruning_system.estimate_phase2_distance(max_phase2)
        
        assert p1_distance > 0
        assert p2_distance > 0
        assert p1_distance <= 10  # Should be reasonable
        assert p2_distance <= 10  # Should be reasonable
    
    def test_move_ordering_edge_cases(self):
        """Test move ordering with edge cases."""
        cube = CubeState()
        
        # Test with empty move list
        empty_moves = []
        ordered_empty = self.pruning_system.order_moves(cube, empty_moves, phase=1)
        assert ordered_empty == []
        
        # Test with single move
        single_move = ['R']
        ordered_single = self.pruning_system.order_moves(cube, single_move, phase=1)
        assert ordered_single == ['R']
        
        # Test with all Phase 1 moves
        all_phase1_moves = [
            'R', 'L', 'U', 'D', 'F', 'B',
            "R'", "L'", "U'", "D'", "F'", "B'",
            'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
        ]
        ordered_all = self.pruning_system.order_moves(cube, all_phase1_moves, phase=1)
        assert len(ordered_all) == len(all_phase1_moves)
        assert set(ordered_all) == set(all_phase1_moves)  # Same moves, different order
        
        # Test with Phase 2 moves
        phase2_moves = ['R', 'R2', "R'", 'L', 'L2', "L'", 'U', 'U2', "U'", 'D', 'D2', "D'", 'F2', 'B2']
        ordered_phase2 = self.pruning_system.order_moves(cube, phase2_moves, phase=2)
        assert len(ordered_phase2) == len(phase2_moves)
        assert set(ordered_phase2) == set(phase2_moves)
    
    def test_redundancy_detection_edge_cases(self):
        """Test redundancy detection with edge cases."""
        coords = Phase1Coordinates(100, 200, 300)
        
        # Test with empty move history
        assert self.pruning_system.is_redundant_position(coords, []) is False
        
        # Test with short move history
        short_history = ['R', 'U']
        assert self.pruning_system.is_redundant_position(coords, short_history) is False
        
        # Test with long move history and high coordinates (might be redundant)
        long_history = ['R', 'U', 'F', 'D', 'L', 'B', 'R2']
        high_coords = Phase1Coordinates(2000, 2000, 400)
        result = self.pruning_system.is_redundant_position(high_coords, long_history)
        assert isinstance(result, bool)  # Should return a boolean


class TestPerformanceMonitorEdgeCases:
    """Test edge cases for the performance monitor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = PerformanceMonitor()
    
    def test_monitor_initialization(self):
        """Test performance monitor initializes correctly."""
        assert self.monitor is not None
        assert hasattr(self.monitor, 'search_times')
        assert len(self.monitor.search_times) == 0
        assert self.monitor.success_count == 0
    
    def test_monitor_record_search(self):
        """Test recording search statistics."""
        # Record a search (time_taken, nodes_searched, solution_length, success)
        self.monitor.record_search(1.5, 1000, 5, True)
        
        # Check that stats were updated
        assert len(self.monitor.search_times) == 1
        assert self.monitor.search_times[0] == 1.5
        assert self.monitor.success_count == 1
    
    def test_monitor_performance_stats(self):
        """Test getting performance statistics."""
        # Record some data
        self.monitor.record_search(1.0, 1000, 5, True)
        self.monitor.record_search(2.0, 2000, 8, False)
        
        stats = self.monitor.get_performance_stats()
        
        assert 'average_search_time' in stats
        assert 'average_nodes_per_second' in stats
        assert 'total_searches' in stats
        assert stats['total_searches'] == 2


class TestCubeStateEdgeCases:
    """Test edge cases for cube state operations."""
    
    def test_cube_state_with_many_moves(self):
        """Test cube state after applying many moves."""
        cube = CubeState()
        
        # Apply many moves
        moves = ['R', 'U', 'F', 'D', 'L', 'B'] * 10  # 60 moves
        for move in moves:
            cube.apply_move(move)
        
        # Cube should still be valid
        assert cube.validate() is True
        
        # Should be able to calculate coordinates
        converter = CoordinateConverter()
        phase1_coords = converter.cube_to_phase1_coordinates(cube)
        phase2_coords = converter.cube_to_phase2_coordinates(cube)
        
        assert isinstance(phase1_coords, Phase1Coordinates)
        assert isinstance(phase2_coords, Phase2Coordinates)
    
    def test_cube_state_scramble_edge_cases(self):
        """Test cube state scramble generation edge cases."""
        cube = CubeState()
        
        # Test with minimum scramble length
        scramble = cube.generate_scramble(1)
        assert len(scramble) == 1
        
        # Test with zero scramble length (should raise error)
        with pytest.raises(ValueError):
            cube.generate_scramble(0)
        
        # Test with negative scramble length (should raise error)
        with pytest.raises(ValueError):
            cube.generate_scramble(-1)
        
        # Test with very long scramble
        long_scramble = cube.generate_scramble(100)
        assert len(long_scramble) == 100
        assert cube.validate() is True  # Should still be valid after long scramble