#!/usr/bin/env python3

"""
Example implementation of cube state input parsing.

This shows how cube state input could be added to the solver.
Currently this is just a demonstration - not integrated into the main CLI.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.cube_state import CubeState
from src.solver import KociembaSolver
import numpy as np


def parse_cube_state_string(cube_string: str) -> CubeState:
    """
    Parse a cube state string into a CubeState object.
    
    Expected format: 54 characters representing the cube faces in order:
    U(p) face (9 chars) + R(ight) face (9 chars) + F(ront) face (9 chars) + 
    D(own) face (9 chars) + L(eft) face (9 chars) + B(ack) face (9 chars)
    
    Colors: W=White, R=Red, G=Green, Y=Yellow, O=Orange, B=Blue
    
    Args:
        cube_string: 54-character string representing cube state
        
    Returns:
        CubeState object
        
    Example:
        >>> cube_string = "WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYY0000000000BBBBBBBBB"
        >>> cube = parse_cube_state_string(cube_string)
    """
    if len(cube_string) != 54:
        raise ValueError(f"Cube string must be exactly 54 characters, got {len(cube_string)}")
    
    # Color mapping
    color_map = {
        'W': 0,  # White (Up)
        'R': 1,  # Red (Right)  
        'G': 2,  # Green (Front)
        'Y': 3,  # Yellow (Down)
        'O': 4,  # Orange (Left)
        'B': 5   # Blue (Back)
    }
    
    # Convert string to numpy array
    state = np.zeros((6, 9), dtype=np.int8)
    
    for i, char in enumerate(cube_string):
        if char not in color_map:
            raise ValueError(f"Invalid color '{char}' at position {i}. Use W, R, G, Y, O, B")
        
        face = i // 9  # Which face (0-5)
        position = i % 9  # Position on face (0-8)
        state[face, position] = color_map[char]
    
    return CubeState(state)


def solve_from_cube_state(cube_string: str) -> None:
    """
    Solve a cube from its state representation.
    
    Args:
        cube_string: 54-character string representing cube state
    """
    try:
        print(f"🎯 Parsing cube state...")
        print(f"Input: {cube_string}")
        
        # Parse the cube state
        cube = parse_cube_state_string(cube_string)
        
        # Validate the cube
        if not cube.validate():
            print("❌ Invalid cube state - not physically possible")
            return
        
        print(f"✅ Cube state parsed and validated")
        
        # Check if already solved
        if cube.is_solved():
            print("🎉 Cube is already solved!")
            return
        
        # Solve the cube
        print(f"🔍 Solving cube...")
        solver = KociembaSolver()
        result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=12)
        
        if result.success:
            print(f"\n🎉 Solution found!")
            print(f"   Solution: {' '.join(result.solution)}")
            print(f"   Total moves: {result.total_moves}")
            print(f"   Solve time: {result.solve_time:.3f}s")
            print(f"   Nodes searched: {result.nodes_searched}")
        else:
            print(f"\n❌ Failed to solve cube")
            print(f"   Error: {result.error_message}")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_cube_state_input():
    """Demonstrate cube state input functionality."""
    print("🎲 CUBE STATE INPUT DEMONSTRATION")
    print("=" * 50)
    
    # Example 1: Solved cube
    print("\n1. Testing with solved cube:")
    solved_cube_string = (
        "WWWWWWWWW"  # U face - all white
        "RRRRRRRRR"  # R face - all red
        "GGGGGGGGG"  # F face - all green  
        "YYYYYYYYY"  # D face - all yellow
        "OOOOOOOOO"  # L face - all orange
        "BBBBBBBBB"  # B face - all blue
    )
    solve_from_cube_state(solved_cube_string)
    
    # Example 2: Simple scrambled cube (R move applied)
    print("\n2. Testing with simple scramble (R move applied):")
    r_move_cube_string = (
        "WWWWWWWWG"  # U face - mostly white, one green
        "RRRRRRRRR"  # R face - all red (rotated)
        "GGGGGGGGY"  # F face - mostly green, one yellow
        "YYYYYYYYY"  # D face - mostly yellow, one white  
        "OOOOOOOOO"  # L face - all orange
        "BBBBBBBBB"  # B face - all blue
    )
    # Note: This is a simplified example - actual R move affects more stickers
    
    print("\n💡 This demonstrates how cube state input could work!")
    print("   Currently this is just a proof-of-concept.")
    print("   To use the actual solver, provide move sequences instead:")
    print("   python solve_cube.py solve \"R U R' U'\"")


if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Command line usage
        cube_string = sys.argv[1]
        solve_from_cube_state(cube_string)
    else:
        # Demo mode
        demo_cube_state_input()