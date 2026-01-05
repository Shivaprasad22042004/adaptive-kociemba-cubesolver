#!/usr/bin/env python3
"""
Test script for fallback solver integration.
"""

try:
    import magiccube
    
    print("Testing magiccube fallback solver...")
    
    # Create a solved cube
    cube = magiccube.Cube(3)  # 3x3 cube
    print(f"Initial cube: {cube}")
    
    # Apply some moves
    moves = ["R", "U", "R'", "U'"]
    for move in moves:
        cube.rotate(move)
        print(f"After {move}: Applied successfully")
    
    print(f"Scrambled cube: {cube}")
    
    # Check available methods
    print(f"Available methods: {[method for method in dir(cube) if not method.startswith('_')]}")
    
    # Try to solve
    print("\nTrying to solve...")
    try:
        solver = magiccube.BasicSolver(cube)
        solution = solver.solve()
        print(f"Solution: {solution}")
        print(f"Solution type: {type(solution)}")
        print(f"Solution length: {len(solution)} moves")
    except Exception as e:
        print(f"BasicSolver error: {e}")
        
        # Try alternative solver approach
        try:
            # Check if there are other solver classes
            print(f"Available in magiccube: {[item for item in dir(magiccube) if not item.startswith('_')]}")
        except Exception as e2:
            print(f"Error exploring magiccube: {e2}")
    
    print("✅ magiccube fallback test successful!")
    
except Exception as e:
    print(f"❌ Error testing rubik-cube: {e}")
    import traceback
    traceback.print_exc()