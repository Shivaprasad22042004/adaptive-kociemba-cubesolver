#!/usr/bin/env python3

from src.search import SearchEngine, Phase1Search
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter

# Test Phase 1 search algorithm
print("=== PHASE 1 SEARCH ALGORITHM TESTING ===")

# Initialize components
search_engine = SearchEngine()
converter = CoordinateConverter()

# Test 1: Already solved cube
print("\n1. Testing with solved cube:")
solved_cube = CubeState()
result = search_engine.solve_phase1(solved_cube, max_depth=5)

if result and result.depth == 0:
    print("✅ Correctly identified solved cube (0 moves)")
else:
    print("❌ Failed to identify solved cube")

# Test 2: Simple scramble (1 move)
print("\n2. Testing with 1-move scramble:")
simple_cube = CubeState()
simple_cube.apply_move('R')

# Check if this breaks Phase 1
phase1_coords = converter.cube_to_phase1_coordinates(simple_cube)
print(f"After R move: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")

result = search_engine.solve_phase1(simple_cube, max_depth=5)

if result:
    print(f"✅ Found solution in {result.depth} moves: {' '.join(result.solution)}")
    
    # Verify the solution
    test_cube = simple_cube.copy()
    for move in result.solution:
        test_cube.apply_move(move)
    
    final_coords = converter.cube_to_phase1_coordinates(test_cube)
    if final_coords.is_phase1_solved():
        print("✅ Solution verified!")
    else:
        print("❌ Solution verification failed!")
else:
    print("❌ No solution found")

# Test 3: 2-move scramble
print("\n3. Testing with 2-move scramble:")
two_move_cube = CubeState()
two_move_cube.apply_move('R')
two_move_cube.apply_move('U')

phase1_coords = converter.cube_to_phase1_coordinates(two_move_cube)
print(f"After R U: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")

result = search_engine.solve_phase1(two_move_cube, max_depth=6)

if result:
    print(f"✅ Found solution in {result.depth} moves: {' '.join(result.solution)}")
else:
    print("❌ No solution found")

# Test 4: More complex scramble
print("\n4. Testing with complex scramble:")
complex_cube = CubeState()
scramble_moves = ['R', 'U', 'F', "R'", 'D']
print(f"Scramble: {' '.join(scramble_moves)}")

for move in scramble_moves:
    complex_cube.apply_move(move)

phase1_coords = converter.cube_to_phase1_coordinates(complex_cube)
print(f"After scramble: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")

result = search_engine.solve_phase1(complex_cube, max_depth=8)

if result:
    print(f"✅ Found solution in {result.depth} moves: {' '.join(result.solution)}")
    
    # Verify the solution
    test_cube = complex_cube.copy()
    for move in result.solution:
        test_cube.apply_move(move)
    
    final_coords = converter.cube_to_phase1_coordinates(test_cube)
    if final_coords.is_phase1_solved():
        print("✅ Solution verified!")
    else:
        print("❌ Solution verification failed!")
else:
    print("❌ No solution found")

# Test 5: Random scramble
print("\n5. Testing with random scramble:")
random_cube, scramble = CubeState.create_scrambled_cube(8, seed=42)
print(f"Random scramble applied")

phase1_coords = converter.cube_to_phase1_coordinates(random_cube)
print(f"After scramble: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")

result = search_engine.solve_phase1(random_cube, max_depth=10)

if result:
    print(f"✅ Found solution in {result.depth} moves")
    print(f"Solution: {' '.join(result.solution)}")
    
    # Verify the solution
    test_cube = random_cube.copy()
    for move in result.solution:
        test_cube.apply_move(move)
    
    final_coords = converter.cube_to_phase1_coordinates(test_cube)
    if final_coords.is_phase1_solved():
        print("✅ Solution verified!")
    else:
        print("❌ Solution verification failed!")
else:
    print("❌ No solution found")

# Test 6: Search statistics
print("\n6. Search Statistics:")
stats = search_engine.get_search_stats()
print(f"Phase 1 nodes searched: {stats['phase1_nodes_searched']}")
print(f"Cache statistics: {stats['cache_stats']}")

print("\n=== PHASE 1 SEARCH TESTING COMPLETE ===")
print("Phase 1 search algorithm is ready!")
print("Next: Implement Phase 2 search for complete cube solving")