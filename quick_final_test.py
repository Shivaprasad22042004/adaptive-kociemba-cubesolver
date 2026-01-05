#!/usr/bin/env python3

"""
Quick Final Test - Simple Verification

A focused test to verify our complete system works with scrambled inputs.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def test_simple_scrambles():
    """Test with simple, known scrambles."""
    
    print("🎯 Quick Final Test - Scrambled Cube Solving")
    print("=" * 60)
    
    solver = AdaptiveSolver()
    
    # Simple test scrambles
    test_cases = [
        {
            'name': 'Simple 3-move',
            'scramble': 'R U R\'',
            'expected_max_moves': 10
        },
        {
            'name': 'Medium 6-move', 
            'scramble': 'R U R\' F R F\'',
            'expected_max_moves': 15
        },
        {
            'name': 'Complex 10-move',
            'scramble': 'R U R\' U\' R\' F R F\' U R U\' R\'',
            'expected_max_moves': 25
        }
    ]
    
    results = []
    
    for i, test in enumerate(test_cases, 1):
        print(f"\\n📝 Test {i}: {test['name']}")
        print(f"   Scramble: {test['scramble']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test['scramble'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   ✅ Applied {len(moves)} moves")
            print(f"   Cube solved: {cube.is_solved()}")
            
            # Solve
            print(f"   🔍 Solving...")
            start_time = time.time()
            
            result_dict = solver.solve_with_learning(
                cube, 
                max_phase1_depth=12, 
                max_phase2_depth=18
            )
            
            solve_time = time.time() - start_time
            
            # Extract the actual solution from the result
            solution = None
            if result_dict and 'result' in result_dict:
                result_obj = result_dict['result']
                if hasattr(result_obj, 'solution'):
                    solution = result_obj.solution
            
            if solution and len(solution) > 0:
                print(f"   ✅ SOLVED in {solve_time:.2f}s!")
                print(f"   Solution: {' '.join(solution)}")
                print(f"   Length: {len(solution)} moves")
                
                # Verify
                test_cube = cube.copy()
                for move in solution:
                    test_cube.apply_move(move)
                
                if test_cube.is_solved():
                    print(f"   ✅ Verification: PASSED")
                    success = True
                else:
                    print(f"   ❌ Verification: FAILED")
                    success = False
                
                results.append({
                    'name': test['name'],
                    'success': success,
                    'solve_time': solve_time,
                    'solution_length': len(solution),
                    'verified': test_cube.is_solved()
                })
                
            else:
                print(f"   ❌ No solution found")
                results.append({
                    'name': test['name'],
                    'success': False,
                    'solve_time': solve_time,
                    'solution_length': 0,
                    'verified': False
                })
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append({
                'name': test['name'],
                'success': False,
                'solve_time': 0,
                'solution_length': 0,
                'verified': False
            })
    
    # Summary
    print(f"\\n📊 FINAL RESULTS")
    print("=" * 60)
    
    successful = [r for r in results if r['success'] and r['verified']]
    
    print(f"Total tests: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Success rate: {len(successful)/len(results)*100:.1f}%")
    
    if successful:
        avg_time = sum(r['solve_time'] for r in successful) / len(successful)
        avg_length = sum(r['solution_length'] for r in successful) / len(successful)
        
        print(f"Average solve time: {avg_time:.2f}s")
        print(f"Average solution length: {avg_length:.1f} moves")
        
        print(f"\\n🎉 SYSTEM STATUS: {'✅ WORKING PERFECTLY' if len(successful) == len(results) else '⚠️ PARTIAL SUCCESS'}")
    else:
        print(f"\\n❌ SYSTEM STATUS: NEEDS ATTENTION")
    
    return len(successful) == len(results)


if __name__ == "__main__":
    success = test_simple_scrambles()
    sys.exit(0 if success else 1)