#!/usr/bin/env python3

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.move_tables_simple import MoveTableCache

print("=== DEBUGGING INVALID STATE ERROR ===")

# Recreate the exact scenario that causes the error
converter = CoordinateConverter()
move_table = MoveTableCache()

# Start with the problematic scramble
complex_cube = CubeState()
scramble_moves = ['R', 'U', 'F', "R'", 'D']
print(f"Applying scramble: {' '.join(scramble_moves)}")

for move in scramble_moves:
    complex_cube.apply_move(move)

print("Initial state after scramble:")
try:
    phase1_coords = converter.cube_to_phase1_coordinates(complex_cube)
    print(f"  Phase 1: EO={phase1_coords.edge_orientation}, CO={phase1_coords.corner_orientation}, MS={phase1_coords.middle_slice}")
    print("  ✅ Initial state is valid")
except Exception as e:
    print(f"  ❌ Initial state is invalid: {e}")
    exit()

print("\nTesting each possible move from this state:")

# Test each of the 18 moves to see which one causes the error
moves_to_test = [
    'R', 'L', 'U', 'D', 'F', 'B',
    "R'", "L'", "U'", "D'", "F'", "B'",
    'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
]

for move in moves_to_test:
    print(f"\nTesting move: {move}")
    
    # Method 1: Direct application
    try:
        test_cube = complex_cube.copy()
        test_cube.apply_move(move)
        direct_coords = converter.cube_to_phase1_coordinates(test_cube)
        print(f"  Direct: EO={direct_coords.edge_orientation}, CO={direct_coords.corner_orientation}, MS={direct_coords.middle_slice} ✅")
    except Exception as e:
        print(f"  Direct: ERROR - {e} ❌")
        
        # Let's debug this specific case
        print("  Debugging this move...")
        test_cube = complex_cube.copy()
        test_cube.apply_move(move)
        
        # Test each coordinate calculation separately
        try:
            eo = converter._calculate_edge_orientation(test_cube)
            print(f"    Edge orientation: {eo}")
        except Exception as e2:
            print(f"    Edge orientation: ERROR - {e2}")
        
        try:
            co = converter._calculate_corner_orientation(test_cube)
            print(f"    Corner orientation: {co}")
        except Exception as e2:
            print(f"    Corner orientation: ERROR - {e2}")
        
        try:
            ms = converter._calculate_middle_slice(test_cube)
            print(f"    Middle slice: {ms}")
        except Exception as e2:
            print(f"    Middle slice: ERROR - {e2}")
            
            # Debug middle slice calculation in detail
            print("    Debugging middle slice calculation...")
            middle_positions = [8, 9, 10, 11]  # FR, FL, BL, BR
            middle_slice_edges = [8, 9, 10, 11]
            
            edges_in_middle = []
            for pos_idx in middle_positions:
                try:
                    edge_piece = converter._get_edge_at_position(test_cube, pos_idx)
                    print(f"      Position {pos_idx}: Edge piece {edge_piece}")
                    if edge_piece is not None and edge_piece in middle_slice_edges:
                        edges_in_middle.append(edge_piece)
                except Exception as e3:
                    print(f"      Position {pos_idx}: ERROR getting edge - {e3}")
            
            print(f"      Edges in middle: {edges_in_middle}")
            
            # Test the combination calculation
            try:
                if len(edges_in_middle) == 4:
                    result = converter._edges_to_combination_index(edges_in_middle)
                    print(f"      Combination index: {result}")
                else:
                    print(f"      Wrong number of edges: {len(edges_in_middle)} (expected 4)")
            except Exception as e3:
                print(f"      Combination calculation: ERROR - {e3}")
        
        continue
    
    # Method 2: Using move table cache
    try:
        new_cube, new_phase1_coords, _ = move_table.apply_move_with_cache(complex_cube, move)
        print(f"  Cache: EO={new_phase1_coords.edge_orientation}, CO={new_phase1_coords.corner_orientation}, MS={new_phase1_coords.middle_slice} ✅")
    except Exception as e:
        print(f"  Cache: ERROR - {e} ❌")

print("\n=== SUMMARY ===")
print("This debug will help us identify:")
print("1. Which specific move causes the error")
print("2. Which coordinate calculation fails")
print("3. What the exact error condition is")
print("4. Whether it's in direct calculation or caching")