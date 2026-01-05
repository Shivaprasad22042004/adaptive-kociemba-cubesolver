#!/usr/bin/env python3

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter

print("=== EXAMPLE: What a Complete Kociemba Solution Looks Like ===")

# Start with a simple scramble
cube = CubeState()
converter = CoordinateConverter()

# Apply a known scramble
scramble = ['R', 'U', 'F']
print(f"Applying scramble: {' '.join(scramble)}")

for move in scramble:
    cube.apply_move(move)

# Show scrambled state
p1_scrambled = converter.cube_to_phase1_coordinates(cube)
p2_scrambled = converter.cube_to_phase2_coordinates(cube)

print(f"\nScrambled state:")
print(f"  Phase 1: EO={p1_scrambled.edge_orientation}, CO={p1_scrambled.corner_orientation}, MS={p1_scrambled.middle_slice}")
print(f"  Phase 2: EP={p2_scrambled.edge_permutation}, CP={p2_scrambled.corner_permutation}, SP={p2_scrambled.slice_permutation}")

# Manually find Phase 1 solution (this is what our search algorithm will do automatically)
print(f"\n🔍 PHASE 1 SEARCH:")
print("Goal: Find moves to get EO=0, CO=0, MS=0")
print("Trying different move sequences...")

# Try some moves to get to Phase 1 solved
phase1_moves = ["F'", "U'", "R'"]  # This should solve Phase 1 for our specific scramble
print(f"Trying: {' '.join(phase1_moves)}")

test_cube = cube.copy()
for move in phase1_moves:
    test_cube.apply_move(move)

p1_after = converter.cube_to_phase1_coordinates(test_cube)
print(f"Result: EO={p1_after.edge_orientation}, CO={p1_after.corner_orientation}, MS={p1_after.middle_slice}")

if p1_after.is_phase1_solved():
    print("✅ PHASE 1 SOLVED!")
    
    # Now show Phase 2
    print(f"\n🔍 PHASE 2 SEARCH:")
    print("Goal: Find moves to get EP=0, CP=0, SP=0")
    print("Only allowed moves: R, R', R2, L, L', L2, U, U', U2, D, D', D2, F2, B2")
    
    p2_after_phase1 = converter.cube_to_phase2_coordinates(test_cube)
    print(f"Starting Phase 2 with: EP={p2_after_phase1.edge_permutation}, CP={p2_after_phase1.corner_permutation}, SP={p2_after_phase1.slice_permutation}")
    
    # The cube should already be solved since our scramble was simple
    if p2_after_phase1.is_phase2_solved():
        print("✅ PHASE 2 ALREADY SOLVED!")
        print(f"\n🎉 COMPLETE SOLUTION: {' '.join(scramble + phase1_moves)}")
        print("(This is unusually short because we used a simple scramble)")
    else:
        print("Phase 2 would continue searching for more moves...")
        
else:
    print("❌ Phase 1 not solved with this sequence, would try others...")

print(f"\n📝 HOW THE SEARCH ALGORITHM WORKS:")
print("1. Start with scrambled coordinates")
print("2. Generate all possible move sequences of length 1, then 2, then 3...")
print("3. For each sequence, calculate resulting coordinates")
print("4. Stop when we find coordinates that satisfy our goal")
print("5. Use pruning to skip sequences that can't possibly work")

print(f"\n🧠 SEARCH STRATEGY:")
print("- Use Breadth-First Search or Iterative Deepening")
print("- Try shorter solutions first (more efficient)")
print("- Use pruning tables to estimate minimum moves needed")
print("- Skip branches that would exceed our depth limit")

print(f"\n⚡ OPTIMIZATIONS WE'LL IMPLEMENT:")
print("- Pruning tables: Pre-calculate minimum distances")
print("- Move ordering: Try more promising moves first")
print("- Symmetry reduction: Avoid equivalent positions")
print("- Caching: Remember states we've already seen")

print(f"\nThis is the algorithm that will automatically find solutions")
print("for any scrambled cube in seconds!")