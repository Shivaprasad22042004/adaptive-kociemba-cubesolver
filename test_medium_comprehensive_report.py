#!/usr/bin/env python3

"""
Comprehensive Medium Level Test Report

This script tests exactly 5 scrambled states and 5 scramble sequences
to analyze how the enhanced adaptive solver handles medium-complexity cases.
"""

import sys
import time
from typing import Dict, List, Any
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def test_medium_comprehensive_report():
    """Test 5 scrambled states and 5 scramble sequences for medium complexity."""
    
    print("🔍 COMPREHENSIVE MEDIUM LEVEL TEST REPORT")
    print("=" * 80)
    print("Testing 5 scrambled states + 5 scramble sequences")
    print("Focus: Medium complexity detection and solving performance")
    print()
    
    # 5 Scramble Sequences (move sequences to apply)
    scramble_sequences = [
        {
            'name': 'Medium Sequence 1',
            'moves': 'R U R\' U\' F R F\'',
            'description': '7-move mixed algorithm',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium Sequence 2', 
            'moves': 'F R U\' R\' U\' R U R\' F\'',
            'description': '9-move T-perm style sequence',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium Sequence 3',
            'moves': 'R U R\' U R U2 R\' U\' R U\' R\'',
            'description': '11-move complex sequence',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium Sequence 4',
            'moves': 'F R U R\' U\' R U R\' U\' F\' R U R\' U\'',
            'description': '14-move extended algorithm',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium Sequence 5',
            'moves': 'R U2 R\' U\' R U\' R\' F R F\' U R U\' R\'',
            'description': '14-move mixed algorithm',
            'expected_complexity': 'MEDIUM'
        }
    ]
    
    # 5 Scrambled States (pre-defined cube states)
    scrambled_states = [
        {
            'name': 'Medium State 1',
            'scramble_moves': ['R', 'U', 'R\'', 'F', 'R', 'F\'', 'U\''],
            'description': '7-move partially scrambled state',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium State 2',
            'scramble_moves': ['F', 'R', 'U', 'R\'', 'U\'', 'F\'', 'R', 'U', 'R\''],
            'description': '9-move edge-oriented state',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium State 3',
            'scramble_moves': ['R', 'U2', 'R\'', 'U\'', 'R', 'U\'', 'R\'', 'F', 'R', 'F\''],
            'description': '10-move corner-twisted state',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium State 4',
            'scramble_moves': ['F', 'R', 'U\'', 'R\'', 'U\'', 'R', 'U', 'R\'', 'F\'', 'R', 'U', 'R\''],
            'description': '12-move mixed scrambled state',
            'expected_complexity': 'MEDIUM'
        },
        {
            'name': 'Medium State 5',
            'scramble_moves': ['R', 'U', 'R\'', 'U', 'R', 'U2', 'R\'', 'F', 'R', 'U', 'R\'', 'U\'', 'F\''],
            'description': '13-move complex medium state',
            'expected_complexity': 'MEDIUM'
        }
    ]
    
    adaptive_solver = AdaptiveSolver()
    
    all_results = []
    successful_solves = 0
    total_solve_time = 0
    medium_detected = 0
    
    print(f"📊 TESTING 10 MEDIUM-LEVEL CASES")
    print("-" * 80)
    
    # Test scramble sequences
    print(f"\\n🎲 PART 1: SCRAMBLE SEQUENCES (5 tests)")
    print("-" * 40)
    
    for i, test_case in enumerate(scramble_sequences, 1):
        print(f"\\n🧪 Sequence Test {i}: {test_case['name']}")
        print(f"   Moves: {test_case['moves']}")
        print(f"   Description: {test_case['description']}")
        
        try:
            # Create cube and apply sequence
            cube = CubeState()
            moves = test_case['moves'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   Applied {len(moves)} moves to create test case")
            
            # Get complexity analysis
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            complexity = suggestions['complexity_analysis']
            
            print(f"   🧠 Detected: {complexity['level']} ({complexity['complexity_score']}/100)")
            print(f"   📊 Depths: P1={complexity['recommended_phase1_depth']}, P2={complexity['recommended_phase2_depth']}")
            
            # Check if detected as medium
            is_medium = complexity['level'] == 'MEDIUM'
            if is_medium:
                medium_detected += 1
                print(f"   ✅ Correctly detected as MEDIUM")
            else:
                print(f"   ⚠️  Detected as {complexity['level']} (expected MEDIUM)")
            
            # Solve with enhanced adaptive solver
            start_time = time.time()
            result = adaptive_solver.solve_with_learning(
                cube=cube,
                input_type='moves',
                input_length=len(moves)
            )
            actual_solve_time = time.time() - start_time
            
            # Analyze results
            solver_result = result['result']
            solve_record = result['solve_record']
            
            success = solver_result and solver_result.success
            if success:
                successful_solves += 1
                solution_length = len(solver_result.solution)
                nodes_searched = solver_result.nodes_searched
                phase1_moves = len(solver_result.phase1_solution) if hasattr(solver_result, 'phase1_solution') else 0
                phase2_moves = len(solver_result.phase2_solution) if hasattr(solver_result, 'phase2_solution') else 0
            else:
                solution_length = 0
                nodes_searched = solve_record.nodes_searched
                phase1_moves = 0
                phase2_moves = 0
            
            total_solve_time += actual_solve_time
            
            # Record result
            test_result = {
                'type': 'sequence',
                'name': test_case['name'],
                'input': test_case['moves'],
                'description': test_case['description'],
                'input_length': len(moves),
                'detected_complexity': complexity['level'],
                'complexity_score': complexity['complexity_score'],
                'is_medium_detected': is_medium,
                'recommended_phase1_depth': complexity['recommended_phase1_depth'],
                'recommended_phase2_depth': complexity['recommended_phase2_depth'],
                'used_phase1_depth': solve_record.phase1_depth_used,
                'used_phase2_depth': solve_record.phase2_depth_used,
                'success': success,
                'solve_time': actual_solve_time,
                'solution_length': solution_length,
                'phase1_moves': phase1_moves,
                'phase2_moves': phase2_moves,
                'nodes_searched': nodes_searched,
                'learning_applied': result.get('learning_applied', False)
            }
            
            all_results.append(test_result)
            
            # Print result
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"   🎯 Result: {status}")
            print(f"   ⚙️  Used Depths: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            print(f"   ⏱️  Solve Time: {actual_solve_time:.3f}s")
            
            if success:
                print(f"   🎉 Solution: {solution_length} moves ({phase1_moves}+{phase2_moves}), {nodes_searched:,} nodes")
                if actual_solve_time < 10:
                    print(f"   ⚡ Excellent performance!")
                elif actual_solve_time < 30:
                    print(f"   ✅ Good performance")
                else:
                    print(f"   ⏰ Acceptable performance")
            else:
                error_msg = result.get('error', 'Unknown error')
                print(f"   💥 Failure: {error_msg}")
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            all_results.append({
                'type': 'sequence',
                'name': test_case['name'],
                'error': str(e),
                'success': False
            })
    
    # Test scrambled states
    print(f"\\n🎯 PART 2: SCRAMBLED STATES (5 tests)")
    print("-" * 40)
    
    for i, test_case in enumerate(scrambled_states, 1):
        print(f"\\n🧪 State Test {i}: {test_case['name']}")
        print(f"   Scramble: {' '.join(test_case['scramble_moves'])}")
        print(f"   Description: {test_case['description']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            
            for move in test_case['scramble_moves']:
                cube.apply_move(move)
            
            print(f"   Applied {len(test_case['scramble_moves'])} moves to create scrambled state")
            
            # Get complexity analysis
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            complexity = suggestions['complexity_analysis']
            
            print(f"   🧠 Detected: {complexity['level']} ({complexity['complexity_score']}/100)")
            print(f"   📊 Depths: P1={complexity['recommended_phase1_depth']}, P2={complexity['recommended_phase2_depth']}")
            
            # Check if detected as medium
            is_medium = complexity['level'] == 'MEDIUM'
            if is_medium:
                medium_detected += 1
                print(f"   ✅ Correctly detected as MEDIUM")
            else:
                print(f"   ⚠️  Detected as {complexity['level']} (expected MEDIUM)")
            
            # Solve with enhanced adaptive solver
            start_time = time.time()
            result = adaptive_solver.solve_with_learning(
                cube=cube,
                input_type='state',
                input_length=len(test_case['scramble_moves'])
            )
            actual_solve_time = time.time() - start_time
            
            # Analyze results
            solver_result = result['result']
            solve_record = result['solve_record']
            
            success = solver_result and solver_result.success
            if success:
                successful_solves += 1
                solution_length = len(solver_result.solution)
                nodes_searched = solver_result.nodes_searched
                phase1_moves = len(solver_result.phase1_solution) if hasattr(solver_result, 'phase1_solution') else 0
                phase2_moves = len(solver_result.phase2_solution) if hasattr(solver_result, 'phase2_solution') else 0
            else:
                solution_length = 0
                nodes_searched = solve_record.nodes_searched
                phase1_moves = 0
                phase2_moves = 0
            
            total_solve_time += actual_solve_time
            
            # Record result
            test_result = {
                'type': 'state',
                'name': test_case['name'],
                'input': ' '.join(test_case['scramble_moves']),
                'description': test_case['description'],
                'input_length': len(test_case['scramble_moves']),
                'detected_complexity': complexity['level'],
                'complexity_score': complexity['complexity_score'],
                'is_medium_detected': is_medium,
                'recommended_phase1_depth': complexity['recommended_phase1_depth'],
                'recommended_phase2_depth': complexity['recommended_phase2_depth'],
                'used_phase1_depth': solve_record.phase1_depth_used,
                'used_phase2_depth': solve_record.phase2_depth_used,
                'success': success,
                'solve_time': actual_solve_time,
                'solution_length': solution_length,
                'phase1_moves': phase1_moves,
                'phase2_moves': phase2_moves,
                'nodes_searched': nodes_searched,
                'learning_applied': result.get('learning_applied', False)
            }
            
            all_results.append(test_result)
            
            # Print result
            status = "✅ SUCCESS" if success else "❌ FAILED"
            print(f"   🎯 Result: {status}")
            print(f"   ⚙️  Used Depths: P1={solve_record.phase1_depth_used}, P2={solve_record.phase2_depth_used}")
            print(f"   ⏱️  Solve Time: {actual_solve_time:.3f}s")
            
            if success:
                print(f"   🎉 Solution: {solution_length} moves ({phase1_moves}+{phase2_moves}), {nodes_searched:,} nodes")
                if actual_solve_time < 10:
                    print(f"   ⚡ Excellent performance!")
                elif actual_solve_time < 30:
                    print(f"   ✅ Good performance")
                else:
                    print(f"   ⏰ Acceptable performance")
            else:
                error_msg = result.get('error', 'Unknown error')
                print(f"   💥 Failure: {error_msg}")
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            all_results.append({
                'type': 'state',
                'name': test_case['name'],
                'error': str(e),
                'success': False
            })
    
    # Generate comprehensive report
    print(f"\\n📊 COMPREHENSIVE ANALYSIS REPORT")
    print("=" * 80)
    
    # Overall statistics
    total_tests = len([r for r in all_results if 'error' not in r])
    success_rate = successful_solves / total_tests if total_tests > 0 else 0
    avg_solve_time = total_solve_time / total_tests if total_tests > 0 else 0
    medium_detection_rate = medium_detected / total_tests if total_tests > 0 else 0
    
    print(f"🎯 OVERALL PERFORMANCE:")
    print(f"   Total tests: {total_tests}")
    print(f"   Successful solves: {successful_solves}")
    print(f"   Success rate: {success_rate:.1%}")
    print(f"   Average solve time: {avg_solve_time:.3f}s")
    print(f"   Medium detection rate: {medium_detection_rate:.1%}")
    
    # Analysis by type
    print(f"\\n📋 ANALYSIS BY INPUT TYPE:")
    sequence_results = [r for r in all_results if r.get('type') == 'sequence' and 'error' not in r]
    state_results = [r for r in all_results if r.get('type') == 'state' and 'error' not in r]
    
    if sequence_results:
        seq_success = sum(1 for r in sequence_results if r.get('success', False))
        seq_rate = seq_success / len(sequence_results)
        seq_avg_time = sum(r.get('solve_time', 0) for r in sequence_results) / len(sequence_results)
        seq_medium_detected = sum(1 for r in sequence_results if r.get('is_medium_detected', False))
        print(f"   Scramble Sequences: {seq_success}/{len(sequence_results)} solved ({seq_rate:.1%})")
        print(f"                      Avg time: {seq_avg_time:.3f}s, Medium detected: {seq_medium_detected}/{len(sequence_results)}")
    
    if state_results:
        state_success = sum(1 for r in state_results if r.get('success', False))
        state_rate = state_success / len(state_results)
        state_avg_time = sum(r.get('solve_time', 0) for r in state_results) / len(state_results)
        state_medium_detected = sum(1 for r in state_results if r.get('is_medium_detected', False))
        print(f"   Scrambled States:   {state_success}/{len(state_results)} solved ({state_rate:.1%})")
        print(f"                      Avg time: {state_avg_time:.3f}s, Medium detected: {state_medium_detected}/{len(state_results)}")
    
    # Complexity detection analysis
    print(f"\\n🧠 COMPLEXITY DETECTION ANALYSIS:")
    complexity_stats = {}
    
    for result in all_results:
        if 'detected_complexity' in result:
            level = result['detected_complexity']
            if level not in complexity_stats:
                complexity_stats[level] = {'total': 0, 'success': 0}
            complexity_stats[level]['total'] += 1
            if result.get('success', False):
                complexity_stats[level]['success'] += 1
    
    for level, stats in sorted(complexity_stats.items()):
        if stats['total'] > 0:
            rate = stats['success'] / stats['total']
            status = "✅" if rate >= 0.7 else "⚠️" if rate >= 0.5 else "❌"
            print(f"   {level:10s}: {stats['success']:2d}/{stats['total']:2d} solved ({rate:5.1%}) {status}")
    
    # Enhancement effectiveness for medium cases
    print(f"\\n🚀 MEDIUM ENHANCEMENT EFFECTIVENESS:")
    medium_results = [r for r in all_results if r.get('is_medium_detected', False) and 'error' not in r]
    
    if medium_results:
        medium_success_count = sum(1 for r in medium_results if r.get('success', False))
        medium_success_rate = medium_success_count / len(medium_results)
        
        print(f"   Medium cases found: {len(medium_results)}")
        print(f"   Medium success rate: {medium_success_rate:.1%}")
        
        # Average performance for medium cases
        if medium_results:
            avg_p1 = sum(r.get('used_phase1_depth', 0) for r in medium_results) / len(medium_results)
            avg_p2 = sum(r.get('used_phase2_depth', 0) for r in medium_results) / len(medium_results)
            avg_time = sum(r.get('solve_time', 0) for r in medium_results) / len(medium_results)
            avg_nodes = sum(r.get('nodes_searched', 0) for r in medium_results) / len(medium_results)
            
            print(f"   Average depths used: P1={avg_p1:.1f}, P2={avg_p2:.1f}")
            print(f"   Average solve time: {avg_time:.3f}s")
            print(f"   Average nodes searched: {avg_nodes:,.0f}")
    
    # Performance distribution
    print(f"\\n⏱️  PERFORMANCE DISTRIBUTION:")
    successful_results = [r for r in all_results if r.get('success', False)]
    if successful_results:
        times = [r['solve_time'] for r in successful_results]
        times.sort()
        
        fast_count = sum(1 for t in times if t < 10)
        medium_count = sum(1 for t in times if 10 <= t < 30)
        slow_count = sum(1 for t in times if t >= 30)
        
        print(f"   Fast (<10s): {fast_count} ({fast_count/len(times):.1%})")
        print(f"   Medium (10-30s): {medium_count} ({medium_count/len(times):.1%})")
        print(f"   Slow (≥30s): {slow_count} ({slow_count/len(times):.1%})")
        
        if times:
            print(f"   Fastest: {min(times):.3f}s")
            print(f"   Slowest: {max(times):.3f}s")
            print(f"   Median: {times[len(times)//2]:.3f}s")
    
    # Top performers
    print(f"\\n🏆 TOP PERFORMERS:")
    if successful_results:
        fastest = sorted(successful_results, key=lambda x: x['solve_time'])[:3]
        for i, result in enumerate(fastest, 1):
            print(f"   {i}. {result['solve_time']:.3f}s - {result['name']} ({result['type']})")
    
    # Learning system status
    learning_stats = adaptive_solver.get_learning_statistics()
    print(f"\\n🎓 LEARNING SYSTEM STATUS:")
    print(f"   Total historical records: {learning_stats['total_solves']}")
    print(f"   Overall success rate: {learning_stats['success_rate']:.1%}")
    print(f"   Learning system active: {'Yes' if learning_stats['learning_enabled'] else 'No'}")
    
    # Recommendations
    print(f"\\n💡 RECOMMENDATIONS:")
    
    if success_rate >= 0.8:
        print(f"   🎉 Excellent performance! Medium-level handling is working very well.")
        print(f"   ✅ Current enhancements are effective.")
    elif success_rate >= 0.6:
        print(f"   👍 Good performance! Some fine-tuning may help remaining cases.")
        print(f"   💡 Consider slight timeout or depth adjustments.")
    elif success_rate >= 0.4:
        print(f"   ⚠️  Moderate performance. Consider:")
        print(f"      • Increasing timeout limits")
        print(f"      • Further depth enhancements")
        print(f"      • Improved complexity detection")
    else:
        print(f"   ❌ Poor performance. Significant improvements needed:")
        print(f"      • Review complexity detection algorithm")
        print(f"      • Increase base timeouts and depths")
        print(f"      • Consider alternative search strategies")
    
    if medium_detection_rate < 0.7:
        print(f"   🔍 Complexity detection needs improvement:")
        print(f"      • Current detection rate: {medium_detection_rate:.1%}")
        print(f"      • Adjust complexity thresholds")
        print(f"      • Review scoring algorithm")
    
    print(f"\\n🎯 COMPREHENSIVE MEDIUM LEVEL TEST COMPLETE!")
    print("=" * 80)
    
    return {
        'success_rate': success_rate,
        'avg_solve_time': avg_solve_time,
        'medium_detection_rate': medium_detection_rate,
        'results': all_results
    }


if __name__ == '__main__':
    print("🔍 Starting comprehensive medium level test...")
    print("Testing 5 scrambled states and 5 scramble sequences")
    print("Focus: Medium complexity detection and solving performance")
    print()
    
    try:
        report = test_medium_comprehensive_report()
        
        print(f"\\n🎉 TEST COMPLETE!")
        print("=" * 80)
        
        if report['success_rate'] >= 0.7:
            print(f"🎉 SUCCESS! Medium-level handling is performing well.")
            exit_code = 0
        elif report['success_rate'] >= 0.5:
            print(f"👍 GOOD! Reasonable performance with room for improvement.")
            exit_code = 0
        else:
            print(f"⚠️  NEEDS WORK! Performance below expectations.")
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