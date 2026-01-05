#!/usr/bin/env python3

"""
Simple test to verify our solver works with basic cases.
This focuses on cases that should solve quickly to avoid timeout issues.
"""

from src.solver import KociembaSolver
from src.cube_state import CubeState

def test_basic_functionality():
    """Test basic solver functionality with simple cases."""
    print("=== BASIC SOLVER FUNCTIONALITY TEST ===")
    
    solver = KociembaSolver()
    
    # Test 1: Solved cube
    print("1. Testing solved cube...")
    solved_cube = CubeState()
    result = solver.solve(solved_cube)
    print(f"   Success: {result.success}, Moves: {result.total_moves}")
    
    # Test 2: 1-move scramble
    print("2. Testing 1-move scramble (R)...")
    cube1 = CubeState()
    cube1.apply_move('R')
    result = solver.solve(cube1, max_phase1_depth=4, max_phase2_depth=4)
    print(f"   Success: {result.success}, Moves: {result.total_moves}")
    if result.success:
        print(f"   Solution: {' '.join(result.solution)}")
    
    # Test 3: 2-move scramble
    print("3. Testing 2-move scramble (R U)...")
    cube2 = CubeState()
    cube2.apply_move('R')
    cube2.apply_move('U')
    result = solver.solve(cube2, max_phase1_depth=5, max_phase2_depth=5)
    print(f"   Success: {result.success}, Moves: {result.total_moves}")
    if result.success:
        print(f"   Solution: {' '.join(result.solution)}")
    
    # Test 4: Simple 3-move scramble
    print("4. Testing 3-move scramble (R U R')...")
    cube3 = CubeState()
    cube3.apply_move('R')
    cube3.apply_move('U')
    cube3.apply_move("R'")
    result = solver.solve(cube3, max_phase1_depth=6, max_phase2_depth=6)
    print(f"   Success: {result.success}, Moves: {result.total_moves}")
    if result.success:
        print(f"   Solution: {' '.join(result.solution)}")
    
    print("\n=== TEST COMPLETE ===")
    print("If the above tests work, the basic solver functionality is good!")

if __name__ == "__main__":
    test_basic_functionality()