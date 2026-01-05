#!/usr/bin/env python3

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.move_tables_simple import SimpleMoveTable

print("=== KOCIEMBA ALGORITHM - PROBLEM DEMONSTRATION ===")

# Create a scrambled cube
scrambled_cube, scramble_moves = CubeState.create_scrambled_cube(15, seed=42)
converter = CoordinateConverter()
move_table = SimpleMoveTable()

print(f"Scramble applied: {' '.join(scramble_moves)}")
print()

# Show the problem we're trying to solve
print("🎯 THE PROBLEM:")
print("Given this scrambled cube, find a sequence of moves to solve it.")
print()

# Show current coordinates
phase1_coords = converter.cube_to_phase1_coordinates(scrambled_cube)
phase2_coords = converter.cube_to_phase2_coordinates(scrambled_cube)

print("📊 CURRENT STATE:")
print(f"Phase 1 coordinates: EO={phase1_coords.edge_orientation}, CO={phase1_coords.corner_orientation}, MS={phase1_coords.middle_slice}")
print(f"Phase 2 coordinates: EP={phase2_coords.edge_permutation}, CP={phase2_coords.corner_permutation}, SP={phase2_coords.slice_permutation}")
print()

print("🎯 GOAL STATE:")
print("Phase 1 coordinates: EO=0, CO=0, MS=0")
print("Phase 2 coordinates: EP=0, CP=0, SP=0")
print()

# Show why this is hard
print("❌ WHY BRUTE FORCE DOESN'T WORK:")
print("- Cube has ~43 quintillion possible states")
print("- 18 possible moves from each state")
print("- Solutions can be up to 20 moves long")
print("- 18^20 = 1.2 × 10^25 possible sequences to check")
print("- Even at 1 billion sequences per second, would take 38 billion years!")
print()

# Show Kociemba's solution
print("✅ KOCIEMBA'S SOLUTION:")
print("Split the problem into two phases:")
print()

print("PHASE 1: Get to 'Good' Subgroup")
print("- Goal: EO=0, CO=0, MS=0 (edges oriented, corners oriented, middle slice correct)")
print("- Reduces problem from ~43 quintillion to ~20 billion states")
print("- Use all 18 moves")
print()

print("PHASE 2: Solve Within 'Good' Subgroup")  
print("- Goal: EP=0, CP=0, SP=0 (everything in correct position)")
print("- Only use moves that preserve Phase 1 properties")
print("- Allowed moves: R, R', R2, L, L', L2, U, U', U2, D, D', D2, F2, B2")
print()

# Demonstrate what Phase 1 solved looks like
print("🔍 EXAMPLE: What does Phase 1 solved look like?")
print("Let's apply some moves and see when we get closer to Phase 1 solved...")

test_cube = scrambled_cube.copy()
moves_tried = []

# Try a few moves to show coordinate changes
test_moves = ['R', 'U', 'F', 'D']
for move in test_moves:
    test_cube.apply_move(move)
    moves_tried.append(move)
    
    p1 = converter.cube_to_phase1_coordinates(test_cube)
    p2 = converter.cube_to_phase2_coordinates(test_cube)
    
    print(f"After {' '.join(moves_tried):10}: P1({p1.edge_orientation:4},{p1.corner_orientation:4},{p1.middle_slice:3}) P2({p2.edge_permutation:5},{p2.corner_permutation:5},{p2.slice_permutation:2})")
    
    if p1.is_phase1_solved():
        print("🎉 PHASE 1 SOLVED! Now we can start Phase 2.")
        break

print()
print("🚀 WHAT WE NEED TO IMPLEMENT:")
print("1. Search Algorithm for Phase 1:")
print("   - Try move sequences until EO=0, CO=0, MS=0")
print("   - Use pruning to avoid hopeless branches")
print()
print("2. Search Algorithm for Phase 2:")
print("   - From Phase 1 solved state, try allowed moves")
print("   - Stop when EP=0, CP=0, SP=0")
print()
print("3. Combine the solutions:")
print("   - Phase 1 moves + Phase 2 moves = Complete solution")
print()

print("📋 CURRENT STATUS:")
print("✅ Coordinate system: Can represent any cube state with 6 numbers")
print("✅ Move tables: Can calculate how coordinates change with moves")
print("🔄 Search algorithm: NEXT - The brain that finds the solution")
print()

print("The search algorithm will use our coordinate system and move tables")
print("to systematically find move sequences that solve each phase.")