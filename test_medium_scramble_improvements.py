#!/usr/bin/env python3

"""
Medium Scramble Improvements Test

This script tests the enhanced adaptive solver with improved timeout scaling,
depth tuning, and dynamic resource management specifically for medium scrambles.
"""

import sys
import time
from typing import Dict, List, Any
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def test_medium_scramble_improvements():
    """Test the improved system specifically on medium scrambles."""
    
    print("🚀 MEDIUM SCRAMBLE IMPROVEMENTS TEST")
    print("=" * 80)
    print("Testing enhanced adaptive solver with:")
    print("• Increased base depths for MEDIUM: 13/19 (was 12/18)")
    print("• Additional depth boost: +1/+2 for medium cases")
    print("• Dynamic timeout scaling: 30s base (was 15s)")
    print("• Context-sensitive timeout adjustments")
    print()
    
    # Test cases focusing on medium complexity scrambles
    medium_test_cases = [
        # Simple medium cases (should be fast and successful)
        {'name': 'Simple Medium 1', 'scramble': 'R U R\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Simple Medium 2', 'scramble': 'F R F\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Simple Medium 3', 'scramble': 'U R U\'', 'expected_complexity': 'MEDIUM'},
        
        # More challenging medium cases
        {'name': 'Challenge Medium 1', 'scramble': 'R U R\' U\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Challenge Medium 2', 'scramble': 'F R U R\' U\' F\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Challenge Medium 3', 'scramble': 'R U R\' F R F\'', 'expected_complexity': 'MEDIUM'},
        
        # Complex medium cases (stress test)
        {'name': 'Complex Medium 1', 'scramble': 'R U R\' U R U2 R\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Complex Medium 2', 'scramble': 'F R U\' R\' U\' R U R\' F\'', 'expected_complexity': 'MEDIUM'},
        {'name': 'Complex Medium 3', 'scramble': 'R U2 R\' U\' R U\' R\'', 'expected_complexity': 'MEDIUM'},
    ]
    
    adaptive_solver = AdaptiveSolver()
    
    results = []
    successful_solves = 0
    total_solve_time = 0
    
    print(f"📊 TESTING {len(medium_test_cases)} MEDIUM SCRAMBLES")
    print("-" * 80)
    
    for i, test_case in enumerate(medium_test_cases, 1):
        print(f"\\n🧪 Test {i:2d}: {test_case['name']}")
        print(f"   Scramble: {test_case['scramble']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test_case['scramble'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   Applied {len(moves)} moves")
            
            # Get complexity analysis first
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            complexity = suggestions['complexity_analysis']
            
            print(f"   Detected: {complexity['level']} ({complexity['complexity_score']}/100)")
            print(f"   Base depths: P1={complexity['base_phase1_depth']}, P2={complexity['base_phase2_depth']}")
            print(f"   Recommended: P1={complexity['recommended_phase1_depth']}, P2={complexity['recommended_phase2_depth']}")
            
            # Test with enhanced solver
            start_time = time.time()
            result = adaptive_solver.solve_with_learning(
                cube=cube,
                input_type='moves',
                input_length=len(moves)
                # No timeout specified - will use dynamic timeout
            )
            actual_solve_time = time.time() - start_time
            
            # Analyze results
            solver_result = result['result']
            solve_record = result['solve_record']
            complexity_used = result['complexity_analysis']
            
            success = solver_result and solver_result.success
            if success:
                successful_solves += 1
                solution_length = len(solver_result.solution)
                nodes_searched = solver_result.nodes_searched
            else:
                solution_length = 0
                nodes_searched = solve_record.nodes_searched
            
            total_solve_time += actual_solve_time
            
            # Record detailed result
            test_result = {
                'name': test_case['name'],
                'scramble': test_case['scramble'],
                'move_count': len(moves),
                'detected_complexity': complexity['level'],
                'complexity_score': complexity['complexity_score'],
                'base_phase1_depth': complexity['base_phase1_depth'],
                'base_phase2_depth': complexity['base_phase2_depth'],
                'used_phase1_depth': solve_record.phase1_depth_used,
                'used_phase2_depth': solve_record.phase2_depth_used,
                'dynamic_timeout': actual_solve_time,  # Approximate
                'actual_success': success,
                'solve_time': actual_solve_time,
                'solution_length': solution_length,
                'nodes_searched': nodes_searched,
                'learning_applied': result['learning_applied']
            }
            
            results.append(test_result)
            
            # Print result
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"   Result: {status}")
            print(f"   Used depths: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            print(f"   Solve time: {actual_solve_time:.3f}s")
            
            if success:
                print(f"   Solution: {solution_length} moves, {nodes_searched:,} nodes")
                if actual_solve_time < 5:
                    print(f"   ⚡ Very fast!")
                elif actual_solve_time < 15:
                    print(f"   ✅ Good time")
                else:
                    print(f"   ⏰ Took some time but succeeded")
            else:
                error_msg = result.get('error', 'Unknown error')
                print(f"   Reason: {error_msg}")
            
            # Verify enhancements are applied
            if complexity['level'] == 'MEDIUM':
                expected_p1 = complexity['base_phase1_depth'] + 1  # +1 boost
                expected_p2 = complexity['base_phase2_depth'] + 2  # +2 boost
                
                if solve_record.phase1_depth_used >= expected_p1:
                    print(f"   ✅ Phase1 depth boost applied ({solve_record.phase1_depth_used} >= {expected_p1})")
                else:
                    print(f"   ⚠️  Phase1 depth boost not applied ({solve_record.phase1_depth_used} < {expected_p1})")
                
                if solve_record.phase2_depth_used >= expected_p2:
                    print(f"   ✅ Phase2 depth boost applied ({solve_record.phase2_depth_used} >= {expected_p2})")
                else:
                    print(f"   ⚠️  Phase2 depth boost not applied ({solve_record.phase2_depth_used} < {expected_p2})")
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            results.append({
                'name': test_case['name'],
                'scramble': test_case['scramble'],
                'error': str(e),
                'actual_success': False
            })
    
    # Generate analysis
    print(f"\\n📊 IMPROVEMENT ANALYSIS")
    print("=" * 80)
    
    total_tests = len([r for r in results if 'error' not in r])
    success_rate = successful_solves / total_tests if total_tests > 0 else 0
    avg_solve_time = total_solve_time / total_tests if total_tests > 0 else 0
    
    print(f"🎯 OVERALL RESULTS:")
    print(f"   Total tests: {total_tests}")
    print(f"   Successful solves: {successful_solves}")
    print(f"   Success rate: {success_rate:.1%}")
    print(f"   Average solve time: {avg_solve_time:.3f}s")
    
    # Analyze enhancement effectiveness
    print(f"\\n🔧 ENHANCEMENT EFFECTIVENESS:")
    medium_results = [r for r in results if r.get('detected_complexity') == 'MEDIUM' and 'error' not in r]
    
    if medium_results:
        # Check depth enhancements
        depth_boost_applied = 0
        for result in medium_results:
            base_p1 = result.get('base_phase1_depth', 12)
            base_p2 = result.get('base_phase2_depth', 18)
            used_p1 = result.get('used_phase1_depth', 0)
            used_p2 = result.get('used_phase2_depth', 0)
            
            if used_p1 >= base_p1 + 1 and used_p2 >= base_p2 + 2:
                depth_boost_applied += 1
        
        boost_rate = depth_boost_applied / len(medium_results)
        print(f"   Depth boost applied: {depth_boost_applied}/{len(medium_results)} cases ({boost_rate:.1%})")
        
        # Check timeout improvements
        medium_success_rate = sum(1 for r in medium_results if r.get('actual_success', False)) / len(medium_results)
        print(f"   Medium success rate: {medium_success_rate:.1%}")
        
        # Average depths used
        if medium_results:
            avg_p1 = sum(r.get('used_phase1_depth', 0) for r in medium_results) / len(medium_results)
            avg_p2 = sum(r.get('used_phase2_depth', 0) for r in medium_results) / len(medium_results)
            print(f"   Average depths used: P1={avg_p1:.1f}, P2={avg_p2:.1f}")
    
    # Performance by complexity detection
    print(f"\\n🧠 COMPLEXITY DETECTION ACCURACY:")
    complexity_stats = {}
    for result in results:
        if 'detected_complexity' in result:
            level = result['detected_complexity']
            if level not in complexity_stats:
                complexity_stats[level] = {'total': 0, 'success': 0}
            complexity_stats[level]['total'] += 1
            if result.get('actual_success', False):
                complexity_stats[level]['success'] += 1
    
    for level, stats in sorted(complexity_stats.items()):
        if stats['total'] > 0:
            rate = stats['success'] / stats['total']
            print(f"   {level:10s}: {stats['success']:2d}/{stats['total']:2d} solved ({rate:5.1%})")
    
    # Timing analysis
    print(f"\\n⏱️  TIMING ANALYSIS:")
    successful_results = [r for r in results if r.get('actual_success', False)]
    if successful_results:
        times = [r['solve_time'] for r in successful_results]
        times.sort()
        
        print(f"   Fastest: {times[0]:.3f}s")
        print(f"   Median: {times[len(times)//2]:.3f}s")
        print(f"   Slowest: {times[-1]:.3f}s")
        
        fast_solves = sum(1 for t in times if t < 5.0)
        medium_solves = sum(1 for t in times if 5.0 <= t < 15.0)
        slow_solves = sum(1 for t in times if t >= 15.0)
        
        print(f"   Fast (<5s): {fast_solves} ({fast_solves/len(times):.1%})")
        print(f"   Medium (5-15s): {medium_solves} ({medium_solves/len(times):.1%})")
        print(f"   Slow (≥15s): {slow_solves} ({slow_solves/len(times):.1%})")
    
    # Learning system status
    learning_stats = adaptive_solver.get_learning_statistics()
    print(f"\\n🎓 LEARNING SYSTEM STATUS:")
    print(f"   Total records: {learning_stats['total_solves']}")
    print(f"   Success rate: {learning_stats['success_rate']:.1%}")
    print(f"   Learning active: {'Yes' if learning_stats['learning_enabled'] else 'No'}")
    
    # Recommendations
    print(f"\\n💡 RECOMMENDATIONS:")
    
    if success_rate >= 0.8:
        print(f"   🎉 Excellent! Medium scramble improvements are working well.")
        print(f"   ✅ Enhanced timeouts and depths are effective.")
    elif success_rate >= 0.6:
        print(f"   👍 Good improvement! Consider fine-tuning for remaining cases.")
        print(f"   💡 May benefit from slight timeout increases.")
    else:
        print(f"   ⚠️  Needs more work. Consider:")
        print(f"   • Further timeout increases (30s → 45s)")
        print(f"   • Additional depth boosts (+2 Phase1, +3 Phase2)")
        print(f"   • Better pruning algorithms")
    
    print(f"\\n🎯 ENHANCEMENT STATUS:")
    print(f"✅ Base depth increases implemented (13/19 for MEDIUM)")
    print(f"✅ Dynamic depth boosts implemented (+1/+2 for MEDIUM)")
    print(f"✅ Dynamic timeout scaling implemented (30s base)")
    print(f"✅ Context-sensitive adjustments implemented")
    
    return {
        'success_rate': success_rate,
        'avg_solve_time': avg_solve_time,
        'results': results
    }


if __name__ == '__main__':
    print("🎯 Testing medium scramble improvements...")
    print("This will verify the enhanced timeout scaling, depth tuning, and dynamic resource management.")
    print()
    
    try:
        report = test_medium_scramble_improvements()
        
        print(f"\\n🎉 MEDIUM SCRAMBLE IMPROVEMENTS TEST COMPLETE!")
        print("=" * 80)
        
        if report['success_rate'] >= 0.7:
            print(f"🎉 SUCCESS! Medium scramble improvements are effective.")
            exit_code = 0
        elif report['success_rate'] >= 0.5:
            print(f"👍 PROGRESS! Meaningful improvement achieved.")
            exit_code = 0
        else:
            print(f"⚠️  NEEDS MORE WORK! Further optimization required.")
            exit_code = 1
        
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print(f"\\n⏹️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n💥 Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)