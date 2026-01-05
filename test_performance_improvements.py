#!/usr/bin/env python3

"""
Test script for performance improvements in the Kociemba solver.

This script tests the timeout functionality, progress reporting, and 
improved search performance to ensure we don't get stuck for hours.
"""

from src.solver import KociembaSolver
from src.search import SearchEngine
from src.cube_state import CubeState
import time

def test_timeout_functionality():
    """Test that search respects timeout limits."""
    print("=== TEST 1: Timeout Functionality ===")
    
    search_engine = SearchEngine()
    
    # Create a complex scramble that might take a while
    cube = CubeState()
    complex_scramble = ['R', 'U', 'F', 'D', 'L', 'B', 'R2', 'U2']
    for move in complex_scramble:
        cube.apply_move(move)
    
    print(f"Testing Phase 1 search with 5-second timeout...")
    start_time = time.time()
    
    # Try Phase 1 with a short timeout
    result = search_engine.phase1_search.search(cube, max_depth=10, timeout=5.0)
    
    elapsed = time.time() - start_time
    print(f"Search completed in {elapsed:.2f} seconds")
    
    if elapsed <= 6.0:  # Allow 1 second buffer
        print("✅ PASSED: Timeout functionality working")
    else:
        print("❌ FAILED: Search took too long, timeout not working")
    
    if result:
        print(f"Found solution: {' '.join(result.solution)}")
    else:
        print("No solution found within timeout")
    
    print()

def test_simple_scrambles():
    """Test solver with simple scrambles that should solve quickly."""
    print("=== TEST 2: Simple Scrambles (Should Solve Fast) ===")
    
    solver = KociembaSolver()
    
    # Test cases with known simple solutions
    test_cases = [
        (['R'], "1-move scramble"),
        (['R', 'U'], "2-move scramble"),
        (['R', 'U', 'R\''], "3-move scramble"),
    ]
    
    for scramble, description in test_cases:
        print(f"Testing {description}: {' '.join(scramble)}")
        
        cube = CubeState()
        for move in scramble:
            cube.apply_move(move)
        
        start_time = time.time()
        result = solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
        elapsed = time.time() - start_time
        
        print(f"  Result: {'SUCCESS' if result.success else 'FAILED'}")
        print(f"  Time: {elapsed:.3f}s")
        print(f"  Moves: {result.total_moves}")
        
        if result.success and elapsed < 10.0:
            print(f"  ✅ PASSED: {description}")
        else:
            print(f"  ❌ FAILED: {description}")
        
        print()

def test_progress_reporting():
    """Test that progress reporting works during search."""
    print("=== TEST 3: Progress Reporting ===")
    
    search_engine = SearchEngine()
    
    # Create a moderately complex scramble
    cube = CubeState()
    scramble = ['R', 'U', 'F', 'D']
    for move in scramble:
        cube.apply_move(move)
    
    print("Testing progress reporting (should see periodic updates)...")
    print("Looking for Phase 1 solution...")
    
    # Search with reasonable limits
    result = search_engine.phase1_search.search(cube, max_depth=8, timeout=15.0)
    
    if result:
        print(f"✅ Found Phase 1 solution: {' '.join(result.solution)}")
        print(f"   Depth: {result.depth}, Nodes: {result.nodes_searched}")
    else:
        print("❌ No Phase 1 solution found")
    
    print()

def test_integrated_solver_with_limits():
    """Test the integrated solver with reasonable limits."""
    print("=== TEST 4: Integrated Solver with Limits ===")
    
    solver = KociembaSolver()
    
    # Test with a moderate scramble
    cube = CubeState()
    scramble = ['R', 'U', 'F']
    for move in scramble:
        cube.apply_move(move)
    
    print(f"Testing integrated solver with scramble: {' '.join(scramble)}")
    
    start_time = time.time()
    result = solver.solve(cube, max_phase1_depth=8, max_phase2_depth=10)
    elapsed = time.time() - start_time
    
    print(f"Total time: {elapsed:.3f}s")
    print(f"Success: {result.success}")
    
    if result.success:
        print(f"Solution: {' '.join(result.solution)}")
        print(f"Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
        print(f"Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
        print("✅ PASSED: Integrated solver working")
    else:
        print(f"Error: {result.error_message}")
        print("❌ FAILED: Integrated solver failed")
    
    print()

def test_solver_statistics():
    """Test solver statistics and performance tracking."""
    print("=== TEST 5: Solver Statistics ===")
    
    solver = KociembaSolver()
    
    # Solve a few simple cubes
    test_cubes = [
        CubeState(),  # Solved cube
        CubeState(),  # Will be scrambled with R
        CubeState(),  # Will be scrambled with R U
    ]
    
    # Apply scrambles to test cubes
    test_cubes[1].apply_move('R')
    test_cubes[2].apply_move('R')
    test_cubes[2].apply_move('U')
    
    for i, cube in enumerate(test_cubes):
        print(f"Solving test cube {i+1}...")
        result = solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
        print(f"  Success: {result.success}, Moves: {result.total_moves}")
    
    # Check statistics
    stats = solver.get_solution_stats()
    print(f"\nSolver Statistics:")
    print(f"  Total solves: {stats['total_solves']}")
    print(f"  Successful solves: {stats['successful_solves']}")
    print(f"  Success rate: {stats['success_rate_percent']}%")
    print(f"  Average solve time: {stats['average_solve_time']}s")
    
    if stats['total_solves'] == 3 and stats['successful_solves'] >= 2:
        print("✅ PASSED: Statistics tracking working")
    else:
        print("❌ FAILED: Statistics issues")
    
    print()

def main():
    """Run all performance tests."""
    print("🚀 TESTING PERFORMANCE IMPROVEMENTS")
    print("=" * 50)
    
    test_timeout_functionality()
    test_simple_scrambles()
    test_progress_reporting()
    test_integrated_solver_with_limits()
    test_solver_statistics()
    
    print("🏁 PERFORMANCE TESTING COMPLETE")
    print("=" * 50)
    print("If all tests passed, the solver should now:")
    print("- Respect timeout limits (no more 6-hour searches!)")
    print("- Show progress during long searches")
    print("- Solve simple scrambles quickly")
    print("- Handle errors gracefully")

if __name__ == "__main__":
    main()