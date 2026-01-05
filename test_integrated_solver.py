#!/usr/bin/env python3

"""
Test script for the integrated Kociemba two-phase solver.

This script tests the complete solver functionality including:
- Phase 1 and Phase 2 integration
- Solution verification
- Error handling
- Performance measurement
"""

from src.solver import KociembaSolver
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter

def test_solver_with_solved_cube():
    """Test solver with an already solved cube."""
    print("=== TEST 1: Solved Cube ===")
    
    solver = KociembaSolver()
    solved_cube = CubeState()
    
    result = solver.solve(solved_cube)
    
    print(f"Success: {result.success}")
    print(f"Total moves: {result.total_moves}")
    print(f"Solution: {result.solution}")
    print(f"Solve time: {result.solve_time:.3f}s")
    
    if result.success and result.total_moves == 0:
        print("✅ PASSED: Correctly identified solved cube")
    else:
        print("❌ FAILED: Should have identified solved cube")
    
    print()

def test_solver_with_simple_scramble():
    """Test solver with a simple 1-move scramble."""
    print("=== TEST 2: Simple 1-Move Scramble ===")
    
    solver = KociembaSolver()
    cube = CubeState()
    cube.apply_move('R')  # Simple 1-move scramble
    
    result = solver.solve(cube, max_phase1_depth=5, max_phase2_depth=5)
    
    print(f"Success: {result.success}")
    print(f"Total moves: {result.total_moves}")
    print(f"Solution: {' '.join(result.solution)}")
    print(f"Phase 1 moves: {result.phase1_depth}")
    print(f"Phase 2 moves: {result.phase2_depth}")
    print(f"Solve time: {result.solve_time:.3f}s")
    
    if result.success and result.total_moves <= 3:
        print("✅ PASSED: Found solution for simple scramble")
    else:
        print("❌ FAILED: Should have found short solution")
    
    print()

def test_solver_with_complex_scramble():
    """Test solver with a more complex scramble."""
    print("=== TEST 3: Complex Scramble ===")
    
    solver = KociembaSolver()
    cube = CubeState()
    
    # Apply a sequence of moves to scramble
    scramble_moves = ['R', 'U', 'F', "R'", 'D', 'L']
    print(f"Scramble: {' '.join(scramble_moves)}")
    
    for move in scramble_moves:
        cube.apply_move(move)
    
    result = solver.solve(cube, max_phase1_depth=8, max_phase2_depth=10)
    
    print(f"Success: {result.success}")
    print(f"Total moves: {result.total_moves}")
    print(f"Solution: {' '.join(result.solution)}")
    print(f"Phase 1: {result.phase1_depth} moves, {result.phase1_time:.3f}s")
    print(f"Phase 2: {result.phase2_depth} moves, {result.phase2_time:.3f}s")
    print(f"Total solve time: {result.solve_time:.3f}s")
    print(f"Nodes searched: {result.nodes_searched}")
    
    if result.success:
        print("✅ PASSED: Found solution for complex scramble")
    else:
        print("❌ FAILED: Could not solve complex scramble")
        print(f"Error: {result.error_message}")
    
    print()

def test_solver_with_random_scramble():
    """Test solver with a random scramble."""
    print("=== TEST 4: Random Scramble ===")
    
    solver = KociembaSolver()
    cube, scramble = CubeState.create_scrambled_cube(10, seed=42)
    
    print(f"Random scramble: {' '.join(scramble)}")
    
    result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=15)
    
    print(f"Success: {result.success}")
    print(f"Total moves: {result.total_moves}")
    print(f"Phase 1: {result.phase1_depth} moves")
    print(f"Phase 2: {result.phase2_depth} moves")
    print(f"Total solve time: {result.solve_time:.3f}s")
    print(f"Is optimal: {result.is_optimal}")
    
    if result.success:
        print("✅ PASSED: Found solution for random scramble")
        
        # Verify the solution actually works
        test_cube = cube.copy()
        for move in result.solution:
            test_cube.apply_move(move)
        
        if test_cube.is_solved():
            print("✅ PASSED: Solution verification successful")
        else:
            print("❌ FAILED: Solution verification failed")
    else:
        print("❌ FAILED: Could not solve random scramble")
        print(f"Error: {result.error_message}")
    
    print()

def test_solver_statistics():
    """Test solver statistics tracking."""
    print("=== TEST 5: Solver Statistics ===")
    
    solver = KociembaSolver()
    
    # Solve a few cubes to generate statistics
    for i in range(3):
        cube = CubeState()
        if i > 0:  # First one is solved, others are scrambled
            scramble_moves = ['R', 'U'] * i
            for move in scramble_moves:
                cube.apply_move(move)
        
        result = solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
    
    stats = solver.get_solution_stats()
    
    print(f"Total solves: {stats['total_solves']}")
    print(f"Successful solves: {stats['successful_solves']}")
    print(f"Success rate: {stats['success_rate_percent']}%")
    print(f"Average solve time: {stats['average_solve_time']}s")
    
    if stats['total_solves'] == 3 and stats['successful_solves'] >= 2:
        print("✅ PASSED: Statistics tracking working")
    else:
        print("❌ FAILED: Statistics tracking issues")
    
    print()

def test_error_handling():
    """Test error handling with invalid inputs."""
    print("=== TEST 6: Error Handling ===")
    
    solver = KociembaSolver()
    
    # Test with invalid cube (this is tricky since our validation is basic)
    # For now, just test with very restrictive depth limits
    cube = CubeState()
    cube.apply_move('R')
    cube.apply_move('U')
    cube.apply_move('F')
    
    result = solver.solve(cube, max_phase1_depth=1, max_phase2_depth=1)
    
    print(f"Success: {result.success}")
    print(f"Error message: {result.error_message}")
    
    if not result.success and result.error_message:
        print("✅ PASSED: Error handling working")
    else:
        print("❌ FAILED: Should have failed with restrictive limits")
    
    print()

def main():
    """Run all tests."""
    print("🧪 TESTING INTEGRATED KOCIEMBA SOLVER")
    print("=" * 50)
    
    test_solver_with_solved_cube()
    test_solver_with_simple_scramble()
    test_solver_with_complex_scramble()
    test_solver_with_random_scramble()
    test_solver_statistics()
    test_error_handling()
    
    print("🏁 TESTING COMPLETE")
    print("=" * 50)

if __name__ == "__main__":
    main()