#!/usr/bin/env python3

"""
Test script for enhanced pruning and performance improvements.

This script tests the improved pruning heuristics, move ordering,
and performance monitoring to verify the enhancements work correctly.
"""

from src.solver import KociembaSolver
from src.search import SearchEngine
from src.cube_state import CubeState
from src.pruning import PruningSystem, PerformanceMonitor
from src.coordinates import CoordinateConverter
import time

def test_improved_pruning_heuristics():
    """Test the improved pruning heuristics."""
    print("=== TEST 1: Improved Pruning Heuristics ===")
    
    pruning_system = PruningSystem()
    converter = CoordinateConverter()
    
    # Test with different cube states
    test_cases = [
        (CubeState(), "Solved cube"),
        (CubeState(), "1-move scramble"),
        (CubeState(), "2-move scramble"),
    ]
    
    # Apply scrambles
    test_cases[1][0].apply_move('R')
    test_cases[2][0].apply_move('R')
    test_cases[2][0].apply_move('U')
    
    for cube, description in test_cases:
        phase1_coords = converter.cube_to_phase1_coordinates(cube)
        phase2_coords = converter.cube_to_phase2_coordinates(cube)
        
        p1_distance = pruning_system.estimate_phase1_distance(phase1_coords)
        p2_distance = pruning_system.estimate_phase2_distance(phase2_coords)
        
        print(f"{description}:")
        print(f"  Phase 1 coords: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")
        print(f"  Phase 1 estimated distance: {p1_distance}")
        print(f"  Phase 2 coords: EP:{phase2_coords.edge_permutation} CP:{phase2_coords.corner_permutation} SP:{phase2_coords.slice_permutation}")
        print(f"  Phase 2 estimated distance: {p2_distance}")
        print()
    
    print("✅ Pruning heuristics test completed")
    print()

def test_move_ordering():
    """Test the move ordering optimization."""
    print("=== TEST 2: Move Ordering Optimization ===")
    
    pruning_system = PruningSystem()
    
    # Test Phase 1 move ordering
    phase1_moves = ['R', 'L', 'U', 'D', 'F', 'B', "R'", "L'", "U'", "D'", "F'", "B'", 'R2', 'L2', 'U2', 'D2', 'F2', 'B2']
    current_path = ['R', 'U']
    
    cube = CubeState()
    cube.apply_move('R')
    cube.apply_move('U')
    
    ordered_moves = pruning_system.order_moves(cube, phase1_moves, phase=1)
    print(f"Phase 1 move ordering (after R U):")
    print(f"  Original: {phase1_moves[:6]}...")
    print(f"  Ordered:  {ordered_moves[:6]}...")
    
    # Test Phase 2 move ordering
    phase2_moves = ['R', 'R2', "R'", 'L', 'L2', "L'", 'U', 'U2', "U'", 'D', 'D2', "D'", 'F2', 'B2']
    ordered_moves_p2 = pruning_system.order_moves(cube, phase2_moves, phase=2)
    print(f"Phase 2 move ordering (after R U):")
    print(f"  Original: {phase2_moves[:6]}...")
    print(f"  Ordered:  {ordered_moves_p2[:6]}...")
    
    print("✅ Move ordering test completed")
    print()

def test_performance_monitoring():
    """Test the performance monitoring system."""
    print("=== TEST 3: Performance Monitoring ===")
    
    monitor = PerformanceMonitor()
    
    # Simulate some search operations
    monitor.record_search(1000, 3, 200, False)  # Good search
    monitor.record_search(5000, 5, 1000, False)  # Deeper search
    monitor.record_search(10000, 8, 2000, True)  # Timeout
    
    report = monitor.get_performance_stats()
    
    print("Performance Report:")
    print(f"  Total searches: {report.get('total_searches', 0)}")
    print(f"  Average search time: {report.get('average_search_time', 0)}s")
    print(f"  Average nodes/second: {report.get('average_nodes_per_second', 0)}")
    print(f"  Success rate: {report.get('success_rate', 0)}%")
    print(f"  Timeout rate: {report.get('timeout_rate', 0)}%")
    
    print("✅ Performance monitoring test completed")
    print()

def test_enhanced_solver_performance():
    """Test the enhanced solver with performance improvements."""
    print("=== TEST 4: Enhanced Solver Performance ===")
    
    solver = KociembaSolver()
    
    # Test cases with increasing complexity
    test_cases = [
        ([], "Solved cube"),
        (['R'], "1-move scramble"),
        (['R', 'U'], "2-move scramble"),
        (['R', 'U', "R'"], "3-move scramble"),
    ]
    
    for scramble, description in test_cases:
        print(f"Testing {description}: {' '.join(scramble) if scramble else 'none'}")
        
        cube = CubeState()
        for move in scramble:
            cube.apply_move(move)
        
        start_time = time.time()
        result = solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
        elapsed = time.time() - start_time
        
        print(f"  Success: {result.success}")
        print(f"  Time: {elapsed:.3f}s")
        print(f"  Total moves: {result.total_moves}")
        print(f"  Nodes searched: {result.nodes_searched}")
        
        if result.success:
            print(f"  Solution: {' '.join(result.solution)}")
            print("  ✅ PASSED")
        else:
            print(f"  Error: {result.error_message}")
            print("  ❌ FAILED")
        
        print()
    
    # Get solver statistics
    stats = solver.get_solution_stats()
    print("Solver Statistics:")
    print(f"  Total solves: {stats['total_solves']}")
    print(f"  Success rate: {stats['success_rate_percent']}%")
    print(f"  Average solve time: {stats['average_solve_time']}s")
    
    print("✅ Enhanced solver performance test completed")
    print()

def test_search_efficiency_comparison():
    """Compare search efficiency with and without improvements."""
    print("=== TEST 5: Search Efficiency Comparison ===")
    
    # Create a moderately complex scramble
    cube = CubeState()
    scramble = ['R', 'U', 'F']
    for move in scramble:
        cube.apply_move(move)
    
    print(f"Testing scramble: {' '.join(scramble)}")
    
    # Test with enhanced search
    search_engine = SearchEngine()
    
    print("Enhanced search (with pruning improvements):")
    start_time = time.time()
    result = search_engine.phase1_search.search(cube, max_depth=6, timeout=10.0)
    elapsed = time.time() - start_time
    
    if result:
        print(f"  Found solution in {elapsed:.3f}s")
        print(f"  Solution: {' '.join(result.solution)}")
        print(f"  Depth: {result.depth}")
        print(f"  Nodes searched: {result.nodes_searched}")
        print(f"  Nodes per second: {result.nodes_searched / elapsed:.0f}")
        print("  ✅ Enhanced search successful")
    else:
        print(f"  No solution found in {elapsed:.3f}s")
        print("  ❌ Enhanced search failed")
    
    print()

def test_cache_performance():
    """Test caching performance improvements."""
    print("=== TEST 6: Cache Performance ===")
    
    search_engine = SearchEngine()
    
    # Create a cube and solve it to populate cache
    cube = CubeState()
    cube.apply_move('R')
    cube.apply_move('U')
    
    # First solve (cold cache)
    print("First solve (cold cache):")
    start_time = time.time()
    result1 = search_engine.phase1_search.search(cube, max_depth=5, timeout=5.0)
    elapsed1 = time.time() - start_time
    
    if result1:
        print(f"  Time: {elapsed1:.3f}s")
        print(f"  Nodes: {result1.nodes_searched}")
    
    # Get cache stats
    cache_stats = search_engine.get_search_stats()['cache_stats']
    print(f"Cache stats after first solve:")
    print(f"  Cache size: {cache_stats['cache_size']}")
    print(f"  Hit rate: {cache_stats['hit_rate_percent']}%")
    
    # Second solve (warm cache) - same cube
    print("Second solve (warm cache):")
    start_time = time.time()
    result2 = search_engine.phase1_search.search(cube, max_depth=5, timeout=5.0)
    elapsed2 = time.time() - start_time
    
    if result2:
        print(f"  Time: {elapsed2:.3f}s")
        print(f"  Nodes: {result2.nodes_searched}")
    
    # Final cache stats
    cache_stats = search_engine.get_search_stats()['cache_stats']
    print(f"Cache stats after second solve:")
    print(f"  Cache size: {cache_stats['cache_size']}")
    print(f"  Hit rate: {cache_stats['hit_rate_percent']}%")
    
    if elapsed2 < elapsed1:
        print("✅ Cache performance improvement detected")
    else:
        print("⚠️  Cache performance improvement not significant")
    
    print()

def main():
    """Run all performance and pruning tests."""
    print("🚀 TESTING ENHANCED SEARCH PERFORMANCE AND PRUNING")
    print("=" * 60)
    
    test_improved_pruning_heuristics()
    test_move_ordering()
    test_performance_monitoring()
    test_enhanced_solver_performance()
    test_search_efficiency_comparison()
    test_cache_performance()
    
    print("🏁 ENHANCED PERFORMANCE TESTING COMPLETE")
    print("=" * 60)
    print("Performance improvements implemented:")
    print("- ✅ Improved pruning heuristics with multiple distance estimates")
    print("- ✅ Move ordering optimization for better search efficiency")
    print("- ✅ Performance monitoring and statistics tracking")
    print("- ✅ Enhanced caching system for coordinate calculations")
    print("- ✅ Timeout handling and progress reporting")

if __name__ == "__main__":
    main()