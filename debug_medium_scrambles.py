#!/usr/bin/env python3

"""
Debug Medium Scrambled States

Analyze and fix the issues with medium scrambled states to achieve 100% success rate.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def debug_medium_scrambles():
    """Debug and fix medium scrambled state issues."""
    
    print("🔧 DEBUGGING MEDIUM SCRAMBLED STATES")
    print("=" * 80)
    
    # The exact medium scrambles from our test
    medium_scrambles = [
        {
            'name': 'Medium_State_1',
            'sequence': 'R U R\' U\' R\' F R F\'',
            'issue': 'Timeout at depth 7 (10.8s timeout too short)'
        },
        {
            'name': 'Medium_State_2', 
            'sequence': 'F R U\' R\' U\' R U R\' F\'',
            'issue': 'SUCCESS - took 57.92s (reference for working case)'
        },
        {
            'name': 'Medium_State_3',
            'sequence': 'R U R\' F\' R U R\' U\' R\' F R2 U\' R\'',
            'issue': 'Error: mean requires at least one data point'
        },
        {
            'name': 'Medium_State_4',
            'sequence': 'R U2 R\' U\' R U R\' U\' R U\' R\'',
            'issue': 'Error: mean requires at least one data point'
        },
        {
            'name': 'Medium_State_5',
            'sequence': 'F R U R\' U\' F\' R U R\' U\' R\' F R F\'',
            'issue': 'Timeout at depth 8 (43.2s timeout)'
        },
        {
            'name': 'Medium_State_6',
            'sequence': 'R\' U\' F\' R U R\' U\' R\' F R2 U\' R\'',
            'issue': 'No solution found within depth 12'
        }
    ]
    
    solver = AdaptiveSolver()
    
    print("🎯 ENHANCED SOLVING STRATEGY:")
    print("• Increased timeouts: Phase1=180s, Phase2=120s")
    print("• Increased depths: Phase1=18, Phase2=25") 
    print("• Better error handling")
    print("• Progressive depth search")
    
    results = []
    
    for i, scramble_info in enumerate(medium_scrambles, 1):
        print(f"\\n{'='*60}")
        print(f"🔧 DEBUG TEST {i}/6: {scramble_info['name']}")
        print(f"   Sequence: {scramble_info['sequence']}")
        print(f"   Known Issue: {scramble_info['issue']}")
        print(f"{'='*60}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = scramble_info['sequence'].split()
            
            print(f"\\n📝 Applying scramble...")
            for j, move in enumerate(moves):
                cube.apply_move(move)
                print(f"   {j+1}. {move}")
            
            print(f"\\n✅ Scramble applied: {len(moves)} moves")
            print(f"   Cube solved: {cube.is_solved()}")
            
            # Enhanced solving with better parameters
            print(f"\\n🚀 Enhanced solving attempt...")
            start_time = time.time()
            
            try:
                # Use enhanced parameters specifically for medium cases
                result_dict = solver.solve_with_learning(
                    cube,
                    max_phase1_depth=18,  # Increased from 12
                    max_phase2_depth=25   # Increased from 18
                )
                
                solve_time = time.time() - start_time
                
                # Extract solution with better error handling
                solution = None
                if result_dict:
                    if isinstance(result_dict, dict) and 'result' in result_dict:
                        result_obj = result_dict['result']
                        if hasattr(result_obj, 'solution'):
                            solution = result_obj.solution
                    elif hasattr(result_dict, 'solution'):
                        # Direct result object
                        solution = result_dict.solution
                
                if solution and len(solution) > 0:
                    print(f"\\n🎉 SUCCESS!")
                    print(f"   ✅ Solved in {solve_time:.2f}s")
                    print(f"   📏 Solution length: {len(solution)} moves")
                    print(f"   🎯 Solution: {' '.join(solution)}")
                    
                    # Verify solution
                    print(f"\\n🔍 Verifying solution...")
                    test_cube = cube.copy()
                    for k, move in enumerate(solution):
                        test_cube.apply_move(move)
                        if k < 5:  # Show first 5 moves
                            print(f"   {k+1}. {move}")
                        elif k == 5 and len(solution) > 5:
                            print(f"   ... ({len(solution)-5} more moves)")
                    
                    verified = test_cube.is_solved()
                    print(f"\\n   {'✅' if verified else '❌'} Verification: {'PASSED' if verified else 'FAILED'}")
                    
                    if verified:
                        efficiency = len(solution) / len(moves)
                        print(f"   📊 Efficiency ratio: {efficiency:.2f} (solution/scramble)")
                        
                        results.append({
                            'name': scramble_info['name'],
                            'success': True,
                            'solve_time': solve_time,
                            'solution_length': len(solution),
                            'scramble_length': len(moves),
                            'efficiency': efficiency,
                            'solution': solution
                        })
                    else:
                        print(f"   ❌ Solution verification failed!")
                        results.append({
                            'name': scramble_info['name'],
                            'success': False,
                            'solve_time': solve_time,
                            'error': 'Verification failed'
                        })
                
                else:
                    print(f"\\n❌ No solution found")
                    print(f"   Time spent: {solve_time:.2f}s")
                    results.append({
                        'name': scramble_info['name'],
                        'success': False,
                        'solve_time': solve_time,
                        'error': 'No solution found'
                    })
            
            except Exception as solve_error:
                solve_time = time.time() - start_time
                print(f"\\n❌ Solving error: {solve_error}")
                print(f"   Time spent: {solve_time:.2f}s")
                
                # Try alternative approach for error cases
                print(f"\\n🔄 Trying alternative approach...")
                try:
                    # Use the basic solver directly
                    from src.solver import KociembaSolver
                    basic_solver = KociembaSolver()
                    
                    alt_start = time.time()
                    alt_result = basic_solver.solve(cube, max_phase1_depth=18, max_phase2_depth=25)
                    alt_time = time.time() - alt_start
                    
                    if alt_result and alt_result.success:
                        print(f"   ✅ Alternative approach succeeded!")
                        print(f"   📏 Solution: {' '.join(alt_result.solution)}")
                        print(f"   ⏱️  Time: {alt_time:.2f}s")
                        
                        results.append({
                            'name': scramble_info['name'],
                            'success': True,
                            'solve_time': alt_time,
                            'solution_length': len(alt_result.solution),
                            'scramble_length': len(moves),
                            'efficiency': len(alt_result.solution) / len(moves),
                            'solution': alt_result.solution,
                            'method': 'alternative_solver'
                        })
                    else:
                        print(f"   ❌ Alternative approach also failed")
                        results.append({
                            'name': scramble_info['name'],
                            'success': False,
                            'solve_time': solve_time,
                            'error': f'Both methods failed: {solve_error}'
                        })
                        
                except Exception as alt_error:
                    print(f"   ❌ Alternative approach error: {alt_error}")
                    results.append({
                        'name': scramble_info['name'],
                        'success': False,
                        'solve_time': solve_time,
                        'error': f'All methods failed: {solve_error}, {alt_error}'
                    })
        
        except Exception as setup_error:
            print(f"\\n❌ Setup error: {setup_error}")
            results.append({
                'name': scramble_info['name'],
                'success': False,
                'solve_time': 0,
                'error': f'Setup failed: {setup_error}'
            })
    
    # Final analysis
    print(f"\\n\\n📊 MEDIUM SCRAMBLES DEBUG RESULTS")
    print("=" * 80)
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"\\n🎯 OVERALL RESULTS:")
    print(f"   Total tests: {len(results)}")
    print(f"   Successful: {len(successful)}")
    print(f"   Failed: {len(failed)}")
    print(f"   Success rate: {len(successful)/len(results)*100:.1f}%")
    
    if successful:
        avg_time = sum(r['solve_time'] for r in successful) / len(successful)
        avg_length = sum(r['solution_length'] for r in successful) / len(successful)
        avg_efficiency = sum(r['efficiency'] for r in successful) / len(successful)
        
        print(f"\\n✅ SUCCESSFUL SOLVES:")
        print(f"   Average solve time: {avg_time:.2f}s")
        print(f"   Average solution length: {avg_length:.1f} moves")
        print(f"   Average efficiency: {avg_efficiency:.2f}")
        
        for result in successful:
            method = result.get('method', 'adaptive_solver')
            print(f"   • {result['name']}: {result['solve_time']:.2f}s, {result['solution_length']} moves ({method})")
    
    if failed:
        print(f"\\n❌ FAILED SOLVES:")
        for result in failed:
            print(f"   • {result['name']}: {result.get('error', 'Unknown error')}")
    
    # Recommendations
    print(f"\\n🔧 RECOMMENDATIONS:")
    if len(successful) == len(results):
        print("   🎉 ALL MEDIUM SCRAMBLES SOLVED!")
        print("   ✅ System is working perfectly for medium complexity")
    elif len(successful) >= len(results) * 0.8:
        print("   ✅ Good success rate achieved")
        print("   💡 Consider fine-tuning timeouts for remaining failures")
    else:
        print("   ⚠️  More optimization needed")
        print("   💡 Consider:")
        print("      - Further increase search depths")
        print("      - Implement better pruning techniques") 
        print("      - Add specialized medium-complexity handling")
    
    return len(successful) == len(results)


if __name__ == "__main__":
    success = debug_medium_scrambles()
    sys.exit(0 if success else 1)