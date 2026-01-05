#!/usr/bin/env python3

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter

# Debug the middle slice calculation error
converter = CoordinateConverter()

print("=== DEBUGGING MIDDLE SLICE ERROR ===")

# Recreate the problematic scramble
complex_cube = CubeState()
scramble_moves = ['R', 'U', 'F', "R'", 'D']
print(f"Applying scramble: {' '.join(scramble_moves)}")

for move in scramble_moves:
    complex_cube.apply_move(move)
    try:
        phase1_coords = converter.cube_to_phase1_coordinates(complex_cube)
        print(f"After {move}: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")
    except Exception as e:
        print(f"Error after {move}: {e}")
        
        # Debug the middle slice calculation directly
        try:
            ms_coord = converter._calculate_middle_slice(complex_cube)
            print(f"Direct middle slice calculation: {ms_coord}")
        except Exception as e2:
            print(f"Direct calculation also failed: {e2}")
        
        # Check what edges are in middle positions
        middle_positions = [8, 9, 10, 11]  # FR, FL, BL, BR
        print("Edges in middle positions:")
        for pos_idx in middle_positions:
            edge_piece = converter._get_edge_at_position(complex_cube, pos_idx)
            print(f"  Position {pos_idx}: Edge piece {edge_piece}")
        
        break

print("\n=== TESTING VARIOUS CUBE STATES ===")

# Test with different scrambles to find the pattern
for seed in [1, 2, 3, 4, 5]:
    try:
        test_cube, _ = CubeState.create_scrambled_cube(5, seed=seed)
        ms_coord = converter._calculate_middle_slice(test_cube)
        print(f"Seed {seed}: MS = {ms_coord}")
    except Exception as e:
        print(f"Seed {seed}: Error = {e}")
        
        # Debug this specific case
        middle_positions = [8, 9, 10, 11]
        edges_in_middle = []
        for pos_idx in middle_positions:
            edge_piece = converter._get_edge_at_position(test_cube, pos_idx)
            edges_in_middle.append(edge_piece)
        
        print(f"  Edges in middle: {edges_in_middle}")
        
        # Check for None values
        none_count = edges_in_middle.count(None)
        if none_count > 0:
            print(f"  Found {none_count} None values!")
        
        break