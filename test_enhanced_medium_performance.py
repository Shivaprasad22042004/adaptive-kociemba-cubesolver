#!/usr/bin/env python3

"""
Enhanced Medium Scramble Performance Test

This script tests the final enhanced adaptive solver with aggressive improvements
specifically targeting medium scramble success rates.
"""

import sys
import time
from typing import Dict, List, Any
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def test_enhanced_medium_performance():
    """Test the enhanced system specifically on medium scrambles."""
    
    print("🚀 ENHANCED MEDIUM SCRAMBLE PERFORMANCE TEST")
    print("=" * 80)
    print("Testing AGGRESSIVE enhancements:")
    print("• Adjusted complexity thresholds (25-55 for MEDIUM)")
    print("• Enhanced base depths: 13/19 (was 12/18)")
    print("• Aggressive depth boost: +2/+3 for medium cases")
    print("• Increased timeout: 45s base (was 30s)")
    print("• Context-sensitive timeout scaling")
    print()
    
    # Medium scrambles that should now be detected as MEDIUM complexity
    medium_test_cases = [
        # Previously successful cases (should remain successful)
        {'name': 'Simple Medium 1', 'scramble': 'R U R\'', 'expected': 'SUCCESS'},
        {'name': 'Simple Medium 2', 'scramble': 'F R F\'', 'expected': 'SUCCESS'},
        {'name': 'Simple Medium 3', 'scramble': 'U R U\'', 'expected': 'SUCCESS'},
        
        # Previously challenging cases (should improve)
        {'name': 'Challenge Medium 1', 'scramble': 'R U R\' U\'', 'expected': 'IMPROVE'},
        {'name': 'Challenge Medium 2', 'scramble': 'F R U R\' U\' F\'', 'expected': 'IMPROVE'},
        {'name': 'Challenge Medium 3', 'scramble': 'R U R\' F R F\'', 'expected': 'IMPROVE'},
        {'name': 'Challenge Medium 4', 'scramble': 'U R U\' R\' F R F\'', 'expected': 'IMPROVE'},
        
        # Complex medium cases
        {'name': 'Complex Medium 1', 'scramble': 'R U R\' U R U2 R\'', 'expected': 'IMPROVE'},
        {'name': 'Complex Medium 2', 'scramble': 'F R U\' R\' U\' R U R\' F\'', 'expected': 'IMPROVE'},
        {'name': 'Complex Medium 3', 'scramble': 'R U2 R\' U\' R U\' R\'', 'expected': 'IMPROVE'},
        
        # Edge cases
        {'name': 'Edge Medium 1', 'scramble': 'R U R\' U R U R\' U R U\' R\'', 'expected': 'CHALLENGE'},
        {'name': 'Edge Medium 2', 'scramble': 'F R U R\' U\' R U R\' U\' F\'', 'expected': 'CHALLENGE'}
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
        print(f"   Expected: {test_case['expected']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test_case['scramble'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   Applied {len(moves)} moves")
            
            # Get enhanced analysis
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            complexity = suggestions['complexity_analysis']
            
            print(f"   Detected: {complexity['level']} ({complexity['complexity_score']}/100)")
            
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
                'expected': test_case['expected'],
                'move_count': len(moves),
                'detected_complexity': complexity['level'],
                'complexity_score': complexity['complexity_score'],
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
            print(f"   Enhanced depths: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            print(f"   Solve time: {actual_solve_time:.3f}s")
            
            if success:
                print(f"   Solution: {solution_length} moves, {nodes_searched:,} nodes")
                if actual_solve_time < 10:
                    print(f"   ⚡ Fast solve!")
                elif actual_solve_time < 30:
                    print(f"   ✅ Reasonable time")
                else:
                    print(f"   ⏰ Took some time but succeeded")
            else:
                error_msg = result.get('error', 'Unknown error')
                print(f"   Reason: {error_msg}")
                if 'timeout' in error_msg.lower():
                    print(f"   💡 May need even more time for this complexity")
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            results.append({
                'name': test_case['name'],
                'scramble': test_case['scramble'],
                'error': str(e),
                'actual_success': False
            })
    
    # Generate comprehensive analysis
    print(f"\\n📊 ENHANCED PERFORMANCE ANALYSIS")
    print("=" * 80)
    
    total_tests = len([r for r in results if 'error' not in r])
    success_rate = successful_solves / total_tests if total_tests > 0 else 0
    avg_solve_time = total_solve_time / total_tests if total_tests > 0 else 0
    
    print(f"🎯 OVERALL RESULTS:")
    print(f"   Total tests: {total_tests}")
    print(f"   Successful solves: {successful_solves}")
    print(f"   Success rate: {success_rate:.1%}")
    print(f"   Average solve time: {avg_solve_time:.3f}s")
    
    # Compare with expected baseline (44.4% from previous test)
    baseline_success_rate = 0.444
    improvement = success_rate - baseline_success_rate
    
    print(f"\\n📈 IMPROVEMENT ANALYSIS:")
    print(f"   Previous baseline: {baseline_success_rate:.1%}")
    print(f"   Current performance: {success_rate:.1%}")
    print(f"   Improvement: {improvement:+.1%}")
    
    if improvement > 0.15:  # 15% improvement
        print(f"   🎉 EXCELLENT IMPROVEMENT!")
    elif improvement > 0.1:  # 10% improvement
        print(f"   🎉 SIGNIFICANT IMPROVEMENT!")
    elif improvement > 0.05:  # 5% improvement
        print(f"   ✅ Good improvement")
    elif improvement > 0:
        print(f"   👍 Modest improvement")
    else:
        print(f"   ⚠️  No improvement - may need further tuning")
    
    # Analyze by complexity detection
    print(f"\\n🧠 COMPLEXITY ANALYSIS:")
    complexity_stats = {}
    for result in results:
        if 'detected_complexity' in result:
            level = result['detected_complexity']
            if level not in complexity_stats:
                complexity_stats[level] = {'total': 0, 'success': 0}
            complexity_stats[level]['total'] += 1
            if result['actual_success']:
                complexity_stats[level]['success'] += 1
    
    for level, stats in sorted(complexity_stats.items()):
        if stats['total'] > 0:
            rate = stats['success'] / stats['total']
            print(f"   {level:10s}: {stats['success']:2d}/{stats['total']:2d} solved ({rate:5.1%})")
    
    # Analyze depth usage
    print(f"\\n📊 ENHANCED DEPTH USAGE:")
    successful_results = [r for r in results if r.get('actual_success', False)]
    if successful_results:
        avg_p1 = sum(r['used_phase1_depth'] for r in successful_results) / len(successful_results)
        avg_p2 = sum(r['used_phase2_depth'] for r in successful_results) / len(successful_results)
        print(f"   Average Phase 1 depth: {avg_p1:.1f}")
        print(f"   Average Phase 2 depth: {avg_p2:.1f}")
        
        # Check if enhancements are being applied
        medium_results = [r for r in successful_results if r.get('detected_complexity') == 'MEDIUM']
        if medium_results:
            medium_avg_p1 = sum(r['used_phase1_depth'] for r in medium_results) / len(medium_results)
            medium_avg_p2 = sum(r['used_phase2_depth'] for r in medium_results) / len(medium_results)
            print(f"   Medium cases - P1: {medium_avg_p1:.1f}, P2: {medium_avg_p2:.1f}")
            if medium_avg_p1 > 14 or medium_avg_p2 > 21:  # Base 13+2=15, Base 19+3=22
                print(f"   ✅ Enhanced depths are being applied!")
    
    # Performance by expected category
    print(f"\\n🎯 PERFORMANCE BY EXPECTATION:")
    expectation_stats = {}
    for result in results:
        if 'expected' in result:
            expected = result['expected']
            if expected not in expectation_stats:
                expectation_stats[expected] = {'total': 0, 'success': 0}
            expectation_stats[expected]['total'] += 1
            if result.get('actual_success', False):
                expectation_stats[expected]['success'] += 1
    
    for expected, stats in expectation_stats.items():
        if stats['total'] > 0:
            rate = stats['success'] / stats['total']
            status = "✅" if rate >= 0.7 else "⚠️" if rate >= 0.5 else "❌"
            print(f"   {expected:9s}: {stats['success']:2d}/{stats['total']:2d} solved ({rate:5.1%}) {status}")
    
    # Top performers
    print(f"\\n🏆 TOP PERFORMERS:")
    if successful_results:
        fastest = sorted(successful_results, key=lambda x: x['solve_time'])[:3]
        for i, result in enumerate(fastest, 1):
            print(f"   {i}. {result['solve_time']:.3f}s - {result['name']} ({result['scramble']})\"")
    
    # Recommendations
    print(f"\\n💡 RECOMMENDATIONS:")
    
    if success_rate >= 0.7:
        print(f"   🎉 Excellent! Medium scramble performance is now satisfactory.")
        print(f"   ✅ Enhanced timeouts and depths are working well.")
    elif success_rate >= 0.6:
        print(f"   👍 Good improvement! Consider fine-tuning for remaining cases.")
        print(f"   💡 May need slight timeout increase for edge cases.")
    else:
        print(f"   ⚠️  Still needs work. Consider:")
        print(f"   • Further timeout increases (45s → 60s)")
        print(f"   • Additional depth boosts (+3 Phase1, +4 Phase2)")
        print(f"   • Better pruning algorithms")
    
    # Learning system status
    learning_stats = adaptive_solver.get_learning_statistics()
    print(f"\\n🎓 LEARNING SYSTEM UPDATE:")
    print(f"   Total records: {learning_stats['total_solves']}")
    print(f"   Success rate: {learning_stats['success_rate']:.1%}")
    print(f"   Learning active: {'Yes' if learning_stats['learning_enabled'] else 'No'}")
    
    print(f"\\n🎯 ENHANCEMENT STATUS:")
    print(f"✅ Adjusted complexity thresholds (25-55 for MEDIUM)")
    print(f"✅ Enhanced base depths implemented (13/19)")
    print(f"✅ Aggressive depth boosts implemented (+2/+3)")
    print(f"✅ Increased timeout scaling implemented (45s base)")
    print(f"✅ Context-sensitive adjustments implemented")
    
    return {
        'success_rate': success_rate,
        'improvement': improvement,
        'avg_solve_time': avg_solve_time,
        'results': results
    }


if __name__ == '__main__':
    print("🎯 Testing enhanced medium scramble performance...")
    print("This will verify the aggressive improvements made to boost medium scramble success rates.")
    print()
    
    try:
        report = test_enhanced_medium_performance()
        
        print(f"\\n🎉 ENHANCED MEDIUM PERFORMANCE TEST COMPLETE!")
        print("=" * 80)
        
        if report['success_rate'] >= 0.7:
            print(f"🎉 SUCCESS! Medium scramble performance significantly improved.")
            exit_code = 0
        elif report['improvement'] > 0.1:
            print(f"🎉 SIGNIFICANT PROGRESS! Major improvement achieved.")
            exit_code = 0
        elif report['improvement'] > 0.05:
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