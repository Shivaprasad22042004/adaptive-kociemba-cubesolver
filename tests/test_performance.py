"""
Performance tests for the Kociemba solver.

This module tests that the solver meets performance requirements
for various types of scrambles and edge cases.
"""

import pytest
import time
import statistics
from src.solver import KociembaSolver
from src.search import SearchEngine
from src.cube_state import CubeState


class TestSolverPerformance:
    """Test solver performance requirements."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
        self.search_engine = SearchEngine()
    
    def test_solved_cube_instant(self):
        """Test that solved cube is recognized instantly."""
        cube = CubeState()
        
        start_time = time.time()
        result = self.solver.solve(cube)
        elapsed = time.time() - start_time
        
        assert result.success is True
        assert result.total_moves == 0
        assert elapsed < 0.01  # Should be nearly instant
    
    def test_simple_scrambles_fast(self):
        """Test that simple scrambles solve quickly."""
        test_cases = [
            (['R'], 0.5),           # 1-move should be very fast
            (['R', 'U'], 1.0),      # 2-move should be fast
            (['R', 'U', "R'"], 2.0), # 3-move should be reasonably fast
        ]
        
        for scramble, max_time in test_cases:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=6)
            elapsed = time.time() - start_time
            
            assert result.success is True, f"Failed to solve {scramble}"
            assert elapsed <= max_time, f"Scramble {scramble} took {elapsed:.3f}s, expected <= {max_time}s"
    
    def test_moderate_scrambles_reasonable(self):
        """Test that moderate scrambles solve in reasonable time."""
        scrambles = [
            ['R', 'U', 'F'],
            ['R', 'U', 'F', 'D'],
            ['R', 'U', 'F', 'D', 'L'],
        ]
        
        for scramble in scrambles:
            cube = CubeState()
            for move in scramble:
                cube.apply_move(move)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=8, max_phase2_depth=10)
            elapsed = time.time() - start_time
            
            assert result.success is True, f"Failed to solve {scramble}"
            assert elapsed <= 10.0, f"Scramble {scramble} took {elapsed:.3f}s, expected <= 10s"
    
    def test_random_scrambles_performance(self):
        """Test performance on random scrambles."""
        solve_times = []
        success_count = 0
        total_tests = 5
        
        for i in range(total_tests):
            cube, scramble = CubeState.create_scrambled_cube(8, seed=200 + i)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=10, max_phase2_depth=12)
            elapsed = time.time() - start_time
            
            solve_times.append(elapsed)
            
            if result.success:
                success_count += 1
                assert elapsed <= 30.0, f"Random scramble took {elapsed:.3f}s, expected <= 30s"
        
        # Performance requirements
        assert success_count >= total_tests * 0.8, f"Success rate {success_count}/{total_tests} too low"
        
        if solve_times:
            avg_time = statistics.mean(solve_times)
            assert avg_time <= 15.0, f"Average solve time {avg_time:.3f}s too high"
    
    def test_timeout_functionality(self):
        """Test that timeout functionality works correctly."""
        # Create a complex scramble that might take a while
        cube = CubeState()
        complex_scramble = ['R', 'U', 'F', 'D', 'L', 'B']
        for move in complex_scramble:
            cube.apply_move(move)
        
        # Test Phase 1 search with short timeout
        start_time = time.time()
        result = self.search_engine.phase1_search.search(cube, max_depth=8, timeout=3.0)
        elapsed = time.time() - start_time
        
        # Should respect timeout (allow some buffer for cleanup)
        assert elapsed <= 4.0, f"Search took {elapsed:.3f}s, expected <= 4s with 3s timeout"
    
    def test_nodes_per_second_reasonable(self):
        """Test that search explores nodes at reasonable rate."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        cube.apply_move('F')
        
        start_time = time.time()
        result = self.search_engine.phase1_search.search(cube, max_depth=6, timeout=10.0)
        elapsed = time.time() - start_time
        
        if result and elapsed > 0:
            nodes_per_second = result.nodes_searched / elapsed
            # Should explore at least 1000 nodes per second
            assert nodes_per_second >= 1000, f"Only {nodes_per_second:.0f} nodes/sec, expected >= 1000"
    
    def test_cache_effectiveness(self):
        """Test that caching improves performance."""
        cube = CubeState()
        cube.apply_move('R')
        cube.apply_move('U')
        
        # First search (cold cache)
        start_time = time.time()
        result1 = self.search_engine.phase1_search.search(cube, max_depth=5, timeout=5.0)
        elapsed1 = time.time() - start_time
        
        # Second search (warm cache)
        start_time = time.time()
        result2 = self.search_engine.phase1_search.search(cube, max_depth=5, timeout=5.0)
        elapsed2 = time.time() - start_time
        
        if result1 and result2:
            # Second search should be faster (or at least not much slower)
            assert elapsed2 <= elapsed1 * 1.5, f"Cache didn't help: {elapsed1:.3f}s -> {elapsed2:.3f}s"
            
            # Check cache stats
            cache_stats = self.search_engine.get_search_stats()['cache_stats']
            assert cache_stats['hit_rate_percent'] > 0, "Cache should have some hits"


class TestSearchEnginePerformance:
    """Test search engine specific performance."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.search_engine = SearchEngine()
    
    def test_phase1_search_performance(self):
        """Test Phase 1 search performance."""
        test_cases = [
            (CubeState(), 0.01),  # Solved cube
            (CubeState(), 1.0),   # 1-move scramble
            (CubeState(), 2.0),   # 2-move scramble
        ]
        
        # Apply scrambles
        test_cases[1][0].apply_move('R')
        test_cases[2][0].apply_move('R')
        test_cases[2][0].apply_move('U')
        
        for cube, max_time in test_cases:
            start_time = time.time()
            result = self.search_engine.phase1_search.search(cube, max_depth=6, timeout=10.0)
            elapsed = time.time() - start_time
            
            assert result is not None, "Phase 1 search should find solution"
            assert elapsed <= max_time, f"Phase 1 took {elapsed:.3f}s, expected <= {max_time}s"
    
    def test_phase2_search_performance(self):
        """Test Phase 2 search performance."""
        # Create a Phase 1 solved cube (this is tricky, so we'll use a simple case)
        cube = CubeState()
        
        # For this test, we'll assume the cube is already Phase 1 solved
        # In practice, this would come from a Phase 1 solution
        start_time = time.time()
        result = self.search_engine.phase2_search.search(cube, max_depth=6, timeout=10.0)
        elapsed = time.time() - start_time
        
        assert result is not None, "Phase 2 search should find solution"
        assert elapsed <= 0.1, f"Phase 2 on solved cube took {elapsed:.3f}s, expected <= 0.1s"
    
    def test_search_statistics_tracking(self):
        """Test that search statistics are tracked correctly."""
        cube = CubeState()
        cube.apply_move('R')
        
        # Perform a search
        result = self.search_engine.phase1_search.search(cube, max_depth=5, timeout=5.0)
        
        # Check statistics
        stats = self.search_engine.get_search_stats()
        assert stats['phase1_nodes_searched'] > 0, "Should have searched some nodes"
        assert 'cache_stats' in stats, "Should have cache statistics"
        
        cache_stats = stats['cache_stats']
        assert cache_stats['total_requests'] > 0, "Should have made cache requests"
        assert cache_stats['cache_size'] >= 0, "Cache size should be non-negative"


class TestMemoryUsage:
    """Test memory usage characteristics."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    def test_cache_size_reasonable(self):
        """Test that cache doesn't grow too large."""
        # Solve several cubes to populate cache
        for i in range(10):
            cube = CubeState()
            for j in range(i % 3 + 1):  # 1-3 moves
                cube.apply_move('R' if j % 2 == 0 else 'U')
            
            self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
        
        # Check cache size
        stats = self.solver.get_solution_stats()
        cache_stats = stats['search_engine_stats']['cache_stats']
        
        # Cache should be reasonable size (not unlimited growth)
        assert cache_stats['cache_size'] <= 1000, f"Cache size {cache_stats['cache_size']} too large"
    
    def test_no_memory_leaks_multiple_solves(self):
        """Test that multiple solves don't cause memory issues."""
        # This is a basic test - in practice you'd use memory profiling tools
        initial_stats = self.solver.get_solution_stats()
        
        # Solve many cubes
        for i in range(20):
            cube = CubeState()
            if i > 0:
                cube.apply_move('R' if i % 2 == 0 else 'U')
            
            result = self.solver.solve(cube, max_phase1_depth=4, max_phase2_depth=4)
        
        final_stats = self.solver.get_solution_stats()
        
        # Should have processed all solves
        assert final_stats['total_solves'] == 20
        
        # Cache shouldn't grow unbounded
        cache_size = final_stats['search_engine_stats']['cache_stats']['cache_size']
        assert cache_size <= 500, f"Cache grew too large: {cache_size}"


class TestStressTests:
    """Stress tests for the solver."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.solver = KociembaSolver()
    
    @pytest.mark.slow
    def test_many_random_scrambles(self):
        """Test solving many random scrambles (marked as slow test)."""
        success_count = 0
        total_time = 0
        total_tests = 20
        
        for i in range(total_tests):
            cube, scramble = CubeState.create_scrambled_cube(6, seed=300 + i)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=8, max_phase2_depth=10)
            elapsed = time.time() - start_time
            
            total_time += elapsed
            
            if result.success:
                success_count += 1
                # Verify solution
                test_cube, _ = CubeState.create_scrambled_cube(6, seed=300 + i)
                for move in result.solution:
                    test_cube.apply_move(move)
                assert test_cube.is_solved(), f"Solution verification failed for scramble {i}"
        
        # Performance requirements for stress test
        assert success_count >= total_tests * 0.7, f"Success rate {success_count}/{total_tests} too low"
        
        avg_time = total_time / total_tests
        assert avg_time <= 5.0, f"Average solve time {avg_time:.3f}s too high for stress test"
    
    @pytest.mark.slow
    def test_solver_stability(self):
        """Test that solver remains stable over many operations."""
        # Run many solves and check for consistency
        solve_times = []
        
        for i in range(50):
            cube = CubeState()
            # Simple scrambles to ensure consistency
            cube.apply_move('R' if i % 2 == 0 else 'U')
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
            elapsed = time.time() - start_time
            
            assert result.success, f"Solve {i} failed"
            solve_times.append(elapsed)
        
        # Check for stability (times shouldn't vary wildly)
        if len(solve_times) > 1:
            avg_time = statistics.mean(solve_times)
            std_dev = statistics.stdev(solve_times)
            
            # Standard deviation shouldn't be too large compared to mean
            assert std_dev <= avg_time * 2, f"Solve times too variable: avg={avg_time:.3f}, std={std_dev:.3f}"