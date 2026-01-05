#!/usr/bin/env python3

"""
Comprehensive test of the Adaptive Learning System with multiple scrambles
to demonstrate the full learning capabilities and depth adaptation.
"""

import sys
import time
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def run_comprehensive_test():
    """Run comprehensive test with multiple scrambles to activate learning."""
    
    print("🎯 COMPREHENSIVE ADAPTIVE LEARNING TEST")
    print("=" * 80)
    
    # Initialize adaptive solver
    adaptive_solver = AdaptiveSolver()
    
    # Comprehensive test cases
    test_cases = [
        # EASY scrambles
        {'name': 'EASY-1', 'moves': 'R', 'expected_complexity': 'MEDIUM'},
        {'name': 'EASY-2', 'moves': 'U', 'expected_complexity': 'MEDIUM'},
        {'name': 'EASY-3', 'moves': 'F', 'expected_complexity': 'MEDIUM'},
        
        # MEDIUM scrambles  
        {'name': 'MEDIUM-1', 'moves': 'R U R\'', 'expected_complexity': 'HIGH'},
        {'name': 'MEDIUM-2', 'moves': 'F R F\'', 'expected_complexity': 'HIGH'},
        {'name': 'MEDIUM-3', 'moves': 'U R U\'', 'expected_complexity': 'HIGH'},
        
        # COMPLEX scrambles
        {'name': 'COMPLEX-1', 'moves': 'R U R\' U\' F R F\'', 'expected_complexity': 'HIGH'},
        {'name': 'COMPLEX-2', 'moves': 'R U R\' F R F\' U\'', 'expected_complexity': 'HIGH'},
        
        # VERY COMPLEX (your original)
        {'name': 'VERY_COMPLEX', 'moves': 'DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF', 'expected_complexity': 'VERY_HIGH'}
    ]
    
    print(f"📊 PHASE 1: BUILDING LEARNING DATA")
    print("-" * 60)
    print(f"Running {len(test_cases)} test cases to build learning database...")
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i:2d}: {test_case['name']}")
        print(f"   Moves: {test_case['moves']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            
            # Parse moves (handle both single chars and your complex string)
            if len(test_case['moves']) > 20:  # Complex string like yours
                moves = []
                move_str = test_case['moves']
                j = 0
                while j < len(move_str):
                    if j < len(move_str) - 1 and move_str[j+1] in ['\'', '2']:
                        moves.append(move_str[j:j+2])
                        j += 2
                    else:
                        moves.append(move_str[j])
                        j += 1
            else:  # Normal move sequences
                moves = test_case['moves'].replace('\'', '\'').split()
            
            # Apply moves
            for move in moves:
                cube.apply_move(move)
            
            print(f"   Applied {len(moves)} moves")
            
            # Solve with adaptive learning (short timeout for speed)
            start_time = time.time()
            result = adaptive_solver.solve_with_learning(
                cube=cube,
                input_type='moves',
                input_length=len(moves),
                timeout=15.0  # Shorter timeout for testing
            )
            
            # Record results
            complexity = result['complexity_analysis']
            solve_record = result['solve_record']
            solver_result = result['result']
            
            success = solver_result and solver_result.success
            solve_time = solve_record.solve_time
            
            results.append({
                'name': test_case['name'],
                'complexity_level': complexity['level'],
                'complexity_score': complexity['complexity_score'],
                'success': success,
                'solve_time': solve_time,
                'solution_length': len(solver_result.solution) if success else 0,
                'nodes_searched': solver_result.nodes_searched if success else solve_record.nodes_searched,
                'used_phase1_depth': solve_record.phase1_depth_used,
                'used_phase2_depth': solve_record.phase2_depth_used
            })
            
            if success:
                print(f"   ✅ SUCCESS: {len(solver_result.solution)} moves in {solve_time:.3f}s")
                print(f"   🧠 Complexity: {complexity['level']} (Score: {complexity['complexity_score']})")
                print(f"   📊 Depths used: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            else:
                print(f"   ❌ FAILED: {solve_time:.3f}s")
                print(f"   🧠 Complexity: {complexity['level']} (Score: {complexity['complexity_score']})")
                print(f"   📊 Depths tried: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            
        except Exception as e:
            print(f"   💥 ERROR: {e}")
            results.append({
                'name': test_case['name'],
                'success': False,
                'error': str(e)
            })
    
    print(f"\n📈 PHASE 2: LEARNING SYSTEM ANALYSIS")
    print("-" * 60)
    
    # Get learning statistics
    stats = adaptive_solver.get_learning_statistics()
    
    print(f"🎓 LEARNING SYSTEM STATUS:")
    print(f"   Total solves attempted: {stats['total_solves']}")
    print(f"   Successful solves: {stats['successful_solves']}")
    print(f"   Failed solves: {stats['failed_solves']}")
    print(f"   Overall success rate: {stats['success_rate']:.1%}")
    
    if stats['successful_solves'] > 0:
        print(f"   Average solve time: {stats['avg_solve_time']:.3f}s")
        print(f"   Average solution length: {stats['avg_solution_length']:.1f} moves")
    
    print(f"\n🧠 Learning Status: {'✅ ACTIVE' if stats['learning_enabled'] else '⏳ BUILDING DATA'}")
    if not stats['learning_enabled']:
        remaining = 5 - stats['total_solves']
        print(f"   Need {remaining} more solves to activate learning")
    
    print(f"\n📊 COMPLEXITY DISTRIBUTION:")
    for level, data in stats['complexity_distribution'].items():
        print(f"   {level:10s}: {data['count']:2d} solves ({data['success_rate']:5.1%} success)")
    
    print(f"\n📋 DETAILED RESULTS:")
    print(f"{'Test':<12} {'Complexity':<10} {'Score':<5} {'Success':<7} {'Time':<8} {'Moves':<5} {'Nodes':<8} {'P1/P2'}")
    print("-" * 80)
    
    for result in results:
        if 'error' not in result:
            success_str = "✅ YES" if result['success'] else "❌ NO"
            moves_str = str(result['solution_length']) if result['success'] else "-"
            nodes_str = f"{result['nodes_searched']:,}" if result['nodes_searched'] < 10000 else f"{result['nodes_searched']//1000}k"
            depths_str = f"{result['used_phase1_depth']}/{result['used_phase2_depth']}"
            
            print(f"{result['name']:<12} {result['complexity_level']:<10} {result['complexity_score']:<5} "
                  f"{success_str:<7} {result['solve_time']:<8.3f} {moves_str:<5} {nodes_str:<8} {depths_str}")
        else:
            print(f"{result['name']:<12} {'ERROR':<10} {'-':<5} {'❌ NO':<7} {'-':<8} {'-':<5} {'-':<8} {'-'}")
    
    print(f"\n🎯 PHASE 3: TESTING LEARNED RECOMMENDATIONS")
    print("-" * 60)
    
    # Test depth suggestions for different complexity levels
    test_suggestions = [
        {'name': 'Simple', 'moves': 'R'},
        {'name': 'Medium', 'moves': 'R U R\' U\''},
        {'name': 'Complex', 'moves': 'R U R\' U\' F R F\' U R U\' R\''},
        {'name': 'Your Complex', 'moves': 'DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF'}
    ]
    
    for test in test_suggestions:
        print(f"\n🔍 Analyzing: {test['name']}")
        print(f"   Input: {test['moves']}")
        
        try:
            # Create cube
            cube = CubeState()
            
            # Parse and apply moves
            if len(test['moves']) > 20:
                moves = []
                move_str = test['moves']
                j = 0
                while j < len(move_str):
                    if j < len(move_str) - 1 and move_str[j+1] in ['\'', '2']:
                        moves.append(move_str[j:j+2])
                        j += 2
                    else:
                        moves.append(move_str[j])
                        j += 1
            else:
                moves = test['moves'].replace('\'', '\'').split()
            
            for move in moves:
                cube.apply_move(move)
            
            # Get suggestions
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            
            complexity = suggestions['complexity_analysis']
            recommended = suggestions['recommended_depths']
            time_est = suggestions['estimated_solve_time']
            success_est = suggestions['success_probability']
            
            print(f"   🧠 Complexity: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   📊 Recommended: Phase1={recommended['phase1']}, Phase2={recommended['phase2']}")
            print(f"   ⏱️  Est. time: {time_est['estimated_seconds']:.1f}s")
            print(f"   🎯 Success prob: {success_est['probability']:.1%}")
            
            if complexity['learning_data']['has_learning_data']:
                learning = complexity['learning_data']
                print(f"   🎓 Learning: {learning['confidence']:.1%} confidence from {learning['sample_size']} cases")
            else:
                print(f"   📚 Learning: {complexity['learning_data']['reason']}")
            
        except Exception as e:
            print(f"   💥 Error: {e}")
    
    print(f"\n🎉 COMPREHENSIVE TEST COMPLETE!")
    print("=" * 80)
    
    # Summary
    successful_tests = sum(1 for r in results if r.get('success', False))
    total_tests = len([r for r in results if 'error' not in r])
    
    print(f"📊 FINAL SUMMARY:")
    print(f"   Tests completed: {total_tests}")
    print(f"   Successful solves: {successful_tests}")
    print(f"   Success rate: {successful_tests/total_tests:.1%}" if total_tests > 0 else "   Success rate: N/A")
    print(f"   Learning system: {'✅ Active' if stats['learning_enabled'] else '⏳ Building'}")
    print(f"   Total learning data: {stats['total_solves']} solve records")
    
    return results, stats


if __name__ == '__main__':
    print("🎲 COMPREHENSIVE ADAPTIVE LEARNING SYSTEM TEST")
    print("=" * 80)
    print("This test will:")
    print("1. Run multiple scrambles to build learning data")
    print("2. Demonstrate adaptive depth recommendations")
    print("3. Show learning system statistics and improvements")
    print("4. Test your complex scramble with learned optimizations")
    print()
    
    try:
        results, stats = run_comprehensive_test()
        
        print(f"\n✨ The adaptive learning system is now trained and ready!")
        print(f"🎯 Your complex scramble will benefit from the learned patterns.")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)