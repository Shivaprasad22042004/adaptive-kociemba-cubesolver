#!/usr/bin/env python3

from src.search import SearchEngine
from src.cube_state import CubeState
import time

# Test timeout with a complex scramble
search_engine = SearchEngine()
cube = CubeState()
scramble = ['R', 'U', 'F', 'D', 'L', 'B']
for move in scramble:
    cube.apply_move(move)

print('Testing 5-second timeout...')
start = time.time()
result = search_engine.phase1_search.search(cube, max_depth=10, timeout=5.0)
elapsed = time.time() - start
print(f'Completed in {elapsed:.2f} seconds')
print(f'Result: {"Found" if result else "Timeout"}')

if elapsed <= 6.0:
    print("✅ Timeout working correctly!")
else:
    print("❌ Timeout still not working")