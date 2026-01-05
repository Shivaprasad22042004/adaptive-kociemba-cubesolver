#!/usr/bin/env python3

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.move_tables_simple import MoveTableCache

print("=== DEBUGGING SEARCH DEPTH ERROR ===")

# Recreate the exact search scenario
converter = CoordinateConverter()
move_table = MoveTableCache()

# Start with the problematic scramble
complex_cube = CubeState()
scramble_moves = ['R', 'U', 'F', "R'", 'D']
print(f"Applying scramble: {' '.join(scramble_moves)}")

for move in scramble_moves:
    complex_cube.apply_move(move)

print("Starting systematic search simulation...")

def test_move_sequence(cube, moves, max_depth=3):
    """Test a sequence of moves up to max_depth"""
    if len(moves) >= max_depth:
        return
    
    all_moves = [
        'R', 'L', 'U', 'D', 'F', 'B',
        "R'", "L'", "U'", "D'", "F'", "B'",
        'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
    ]
    
    for move in all_moves:
        new_moves = moves + [move]
        move_str = ' '.join(new_moves)
        
        try:
            # Apply the move sequence
            test_cube = cube.copy()
            for m in new_moves:
                test_cube.apply_move(m)
            
            # Test coordinate calculation
            phase1_coords = converter.cube_to_phase1_coordinates(test_cube)
            
            # Test caching
            _, cached_coords, _ = move_table.apply_move_with_cache(cube, move)
            
            # Check for Phase 1 solved
            if phase1_coords.is_phase1_solved():
                print(f"✅ SOLUTION FOUND: {move_str}")
                return True
                
        except Exception as e:
            print(f"❌ ERROR at sequence '{move_str}': {e}")
            
            # Debug this specific sequence
            print(f"   Debugging sequence: {move_str}")
            test_cube = cube.copy()
            
            for i, m in enumerate(new_moves):
                try:
                    test_cube.apply_move(m)
                    coords = converter.cube_to_phase1_coordinates(test_cube)
                    print(f"   After {' '.join(new_moves[:i+1])}: EO={coords.edge_orientation}, CO={coords.corner_orientation}, MS={coords.middle_slice}")
                except Exception as e2:
                    print(f"   ERROR after {' '.join(new_moves[:i+1])}: {e2}")
                    
                    # Test individual coordinate calculations
                    try:
                        eo = converter._calculate_edge_orientation(test_cube)
                        print(f"     EO: {eo}")
                    except Exception as e3:
                        print(f"     EO: ERROR - {e3}")
                    
                    try:
                        co = converter._calculate_corner_orientation(test_cube)
                        print(f"     CO: {co}")
                    except Exception as e3:
                        print(f"     CO: ERROR - {e3}")
                    
                    try:
                        ms = converter._calculate_middle_slice(test_cube)
                        print(f"     MS: {ms}")
                    except Exception as e3:
                        print(f"     MS: ERROR - {e3}")
                        
                        # Deep debug middle slice
                        print("     Deep debugging middle slice...")
                        middle_positions = [8, 9, 10, 11]
                        for pos_idx in middle_positions:
                            try:
                                edge_piece = converter._get_edge_at_position(test_cube, pos_idx)
                                print(f"       Position {pos_idx}: {edge_piece}")
                            except Exception as e4:
                                print(f"       Position {pos_idx}: ERROR - {e4}")
                    
                    return False
            
            return False
        
        # Recurse to next depth
        if test_move_sequence(test_cube, new_moves, max_depth):
            return True
    
    return False

# Start the search simulation
print("Testing move sequences up to depth 3...")
try:
    result = test_move_sequence(complex_cube, [], max_depth=3)
    if result:
        print("Search completed successfully!")
    else:
        print("Search completed without finding solution (expected for depth 3)")
except Exception as e:
    print(f"Search failed with error: {e}")

print("\n=== ANALYSIS ===")
print("This will help us understand:")
print("1. At what depth the error occurs")
print("2. What specific move sequence causes it")
print("3. Which coordinate calculation fails")
print("4. The exact state that causes the problem")