#!/usr/bin/env python3

"""
Complex Scramble Challenge Test

This test pushes our Kociemba solver to its limits with increasingly complex
scrambles to identify areas for improvement and optimize performance.
"""

import sys
import os
import time
import random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver
from src.coordinates import CoordinateConverter


def generate_complex_scrambles():
    """Generate increasingly complex scrambles for testing."""
    
    complex_scrambles = [
        {
            'name': 'WCA_Competition_1',
            'scramble': "R U R' U' R' F R F' U R U' R' U R U' R'",
            'description': 'Standard WCA competition scramble (16 moves)',
            'expected_difficulty': 'Medium-Hard'
        },
        {
            'name': 'WCA_Competition_2', 
            'scramble': "F R U' R' U' R U R' F' R U R' U' R' F R F'",
            'description': 'Complex WCA scramble with multiple algorithms (17 moves)',
            'expected_difficulty': 'Hard'
        },
        {
            'name': 'Superflip_Pattern',
            'scramble': "R U R' F R F' U R U' R' U R U' R' F R F' U R U' R'",
            'description': 'Near-superflip pattern (21 moves)',
            'expected_difficulty': 'Very Hard'
        },
        {
            'name': 'Random_Complex_20',
            'scramble': "R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R U2 R' U' R U R'",
            'description': 'Random complex 24-move scramble',
            'expected_difficulty': 'Very Hard'
        },
        {
            'name': 'Checkerboard_Variant',
            'scramble': "R L U D F B R' L' U' D' F' B' R2 L2 U2 D2 F2 B2",
            'description': 'Checkerboard pattern variant (18 moves)',
            'expected_difficulty': 'Hard'
        },
        {
            'name': 'Cross_Plus_F2L',
            'scramble': "F R U' R' U' R U R' F' R U R' U' R' F R F' U R U' R' U R U' R'",
            'description': 'Cross + F2L simulation (25 moves)',
            'expected_difficulty': 'Extreme'
        },
        {
            'name': 'Maximum_Entropy',
            'scramble': "R U2 R' D' R U' R' D R U R' U' R U R' F R F' U R U' R' U R U' R' F R F'",
            'description': 'Maximum entropy scramble (28 moves)',
            'expected_difficulty': 'Extreme'
        }
    ]
    
    # Add some randomly generated complex scrambles
    moves = ['R', 'L', 'U', 'D', 'F', 'B', "R'", "L'", "U'", "D'", "F'", "B'", 
             'R2', 'L2', 'U2', 'D2', 'F2', 'B2']
    
    for i in range(3):
        scramble_length = random.randint(20, 30)
        scramble = []
        last_face = None
        
        for _ in range(scramble_length):
            # Avoid consecutive moves on same face
            available_moves = [m for m in moves if m[0] != last_face]
            move = random.choice(available_moves)
            scramble.append(move)
            last_face = move[0]
        
        complex_scrambles.append({
            'name': f'Random_Extreme_{i+1}',
            'scramble': " ".join(scramble),
            'description': f'Random extreme scramble ({scramble_length} moves)',
            'expected_difficulty': 'Extreme'
        })
    
    return complex_scrambles


def analyze_scramble_complexity(cube: CubeState, converter: CoordinateConverter):
    """Analyze the complexity of a scrambled cube state."""
    
    # Get coordinates
    phase1_coords = converter.cube_to_phase1_coordinates(cube)
    phase2_coords = converter.cube_to_phase2_coordinates(cube)
    
    # Calculate complexity metrics
    complexity_metrics = {
        'edge_orientation': phase1_coords.edge_orientation,
        'corner_orientation': phase1_coords.corner_orientation,
        'middle_slice': phase1_coords.middle_slice,
        'edge_permutation': phase2_coords.edge_permutation,
        'corner_permutation': phase2_coords.corner_permutation,
        'slice_permutation': phase2_coords.slice_permutation,
        'phase1_solved': phase1_coords.is_phase1_solved(),
        'phase2_solved': phase2_coords.is_phase2_solved()
    }
    
    # Calculate overall complexity score
    complexity_score = 0
    if complexity_metrics['edge_orientation'] > 1500:
        complexity_score += 30
    elif complexity_metrics['edge_orientation'] > 500:
        complexity_score += 20
    elif complexity_metrics['edge_orientation'] > 100:
        complexity_score += 10
    
    if complexity_metrics['corner_orientation'] > 1500:
        complexity_score += 30
    elif complexity_metrics['corner_orientation'] > 500:
        complexity_score += 20
    elif complexity_metrics['corner_orientation'] > 100:
        complexity_score += 10
        
    if complexity_metrics['middle_slice'] > 300:
        complexity_score += 40
    elif complexity_metrics['middle_slice'] > 100:
        complexity_score += 25
    elif complexity_metrics['middle_slice'] > 20:
        complexity_score += 15
    
    complexity_metrics['calculated_score'] = complexity_score
    
    if complexity_score >= 75:
        complexity_metrics['level'] = "EXTREME"
    elif complexity_score >= 60:
        complexity_metrics['level'] = "VERY_HARD"
    elif complexity_score >= 40:
        complexity_metrics['level'] = "HARD"
    elif complexity_score >= 20:
        complexity_metrics['level'] = "MEDIUM"
    else:
        complexity_metrics['level'] = "EASY"
    
    return complexity_metrics


def test_complex_scrambles():
    """Test the solver with complex scrambles and analyze performance."""
    
    print("🔥 COMPLEX SCRAMBLE CHALLENGE TEST")
    print("=" * 80)
    print("Testing our Kociemba solver with increasingly complex scrambles")
    print("to identify optimization opportunities and push performance limits!")
    
    solver = AdaptiveSolver()
    converter = CoordinateConverter()
    scrambles = generate_complex_scrambles()
    
    print(f"\\n📊 Generated {len(scrambles)} complex test cases")
    
    results = []
    total_start_time = time.time()
    
    for i, test_case in enumerate(scrambles, 1):
        print(f"\\n🎯 Test {i}/{len(scrambles)}: {test_case['name']}")
        print(f"   Description: {test_case['description']}")
        print(f"   Expected Difficulty: {test_case['expected_difficulty']}")
        print(f"   Scramble: {test_case['scramble']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test_case['scramble'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   ✅ Applied {len(moves)} moves")
            
            # Analyze complexity
            complexity = analyze_scramble_complexity(cube, converter)
            print(f"   📊 Complexity Analysis:")
            print(f"      Calculated Level: {complexity['level']} (Score: {complexity['calculated_score']}/100)")
            print(f"      Phase 1 Solved: {complexity['phase1_solved']}")
            print(f"      EO: {complexity['edge_orientation']}, CO: {complexity['corner_orientation']}, MS: {complexity['middle_slice']}")
            
            # Solve with enhanced parameters for complex cases
            print(f"   🔍 Solving with enhanced parameters...")
            start_time = time.time()
            
            # Use higher depths and longer timeouts for complex cases
            if complexity['level'] in ['EXTREME', 'VERY_HARD']:
                max_phase1_depth = 18
                max_phase2_depth = 25
                print(f"      Using EXTREME parameters: P1={max_phase1_depth}, P2={max_phase2_depth}")
            elif complexity['level'] == 'HARD':
                max_phase1_depth = 15
                max_phase2_depth = 22
                print(f"      Using HARD parameters: P1={max_phase1_depth}, P2={max_phase2_depth}")
            else:
                max_phase1_depth = 12
                max_phase2_depth = 18
                print(f"      Using STANDARD parameters: P1={max_phase1_depth}, P2={max_phase2_depth}")
            
            result_dict = solver.solve_with_learning(
                cube,
                max_phase1_depth=max_phase1_depth,
                max_phase2_depth=max_phase2_depth,
                input_type="complex_test",
                input_length=len(moves)
            )
            
            solve_time = time.time() - start_time
            
            # Extract solution
            solution = None
            if result_dict and 'result' in result_dict:
                result_obj = result_dict['result']
                if hasattr(result_obj, 'solution'):
                    solution = result_obj.solution
            
            if solution and len(solution) > 0:
                print(f"   ✅ SOLVED in {solve_time:.2f}s!")
                print(f"   Solution: {' '.join(solution[:15])}{'...' if len(solution) > 15 else ''}")
                print(f"   Length: {len(solution)} moves")
                
                # Verify solution
                test_cube = cube.copy()
                for move in solution:
                    test_cube.apply_move(move)
                
                verified = test_cube.is_solved()
                print(f"   {'✅' if verified else '❌'} Verification: {'PASSED' if verified else 'FAILED'}")
                
                # Calculate efficiency
                efficiency = len(moves) / len(solution) if len(solution) > 0 else 0
                print(f"   📈 Efficiency: {efficiency:.2f} (scramble/solution ratio)")
                
                results.append({
                    'name': test_case['name'],
                    'expected_difficulty': test_case['expected_difficulty'],
                    'calculated_level': complexity['level'],
                    'scramble_length': len(moves),
                    'success': True,
                    'solve_time': solve_time,
                    'solution_length': len(solution),
                    'verified': verified,
                    'efficiency': efficiency,
                    'complexity_score': complexity['calculated_score']
                })
                
            else:
                print(f"   ❌ No solution found within time limit")
                results.append({
                    'name': test_case['name'],
                    'expected_difficulty': test_case['expected_difficulty'],
                    'calculated_level': complexity['level'],
                    'scramble_length': len(moves),
                    'success': False,
                    'solve_time': solve_time,
                    'solution_length': 0,
                    'verified': False,
                    'efficiency': 0,
                    'complexity_score': complexity['calculated_score']
                })
                
        except Exception as e:
            print(f"   ❌ Error during test: {e}")
            results.append({
                'name': test_case['name'],
                'expected_difficulty': test_case['expected_difficulty'],
                'calculated_level': 'UNKNOWN',
                'scramble_length': len(moves) if 'moves' in locals() else 0,
                'success': False,
                'solve_time': 0,
                'solution_length': 0,
                'verified': False,
                'efficiency': 0,
                'complexity_score': 0
            })
    
    total_time = time.time() - total_start_time
    
    # Comprehensive Analysis
    print(f"\\n\\n📊 COMPLEX SCRAMBLE PERFORMANCE ANALYSIS")
    print("=" * 80)
    
    successful_results = [r for r in results if r['success'] and r['verified']]
    failed_results = [r for r in results if not r['success']]
    
    print(f"🎯 Overall Results:")
    print(f"   Total tests: {len(results)}")
    print(f"   Successful solves: {len(successful_results)}")
    print(f"   Failed solves: {len(failed_results)}")
    print(f"   Success rate: {len(successful_results)/len(results)*100:.1f}%")
    print(f"   Total test time: {total_time:.1f}s")
    
    if successful_results:
        avg_solve_time = sum(r['solve_time'] for r in successful_results) / len(successful_results)
        avg_solution_length = sum(r['solution_length'] for r in successful_results) / len(successful_results)
        avg_efficiency = sum(r['efficiency'] for r in successful_results) / len(successful_results)
        
        print(f"\\n📈 Performance Metrics (Successful Solves):")
        print(f"   Average solve time: {avg_solve_time:.2f}s")
        print(f"   Average solution length: {avg_solution_length:.1f} moves")
        print(f"   Average efficiency: {avg_efficiency:.2f}")
        
        # Performance by difficulty level
        difficulty_levels = ['MEDIUM', 'HARD', 'VERY_HARD', 'EXTREME']
        for level in difficulty_levels:
            level_results = [r for r in successful_results if r['calculated_level'] == level]
            if level_results:
                level_avg_time = sum(r['solve_time'] for r in level_results) / len(level_results)
                level_success_rate = len(level_results) / len([r for r in results if r['calculated_level'] == level]) * 100
                print(f"   {level}: {len(level_results)} solved, {level_avg_time:.2f}s avg, {level_success_rate:.0f}% success")
    
    # Identify areas for improvement
    print(f"\\n🔧 OPTIMIZATION OPPORTUNITIES:")
    print("-" * 80)
    
    if failed_results:
        print(f"❌ Failed Cases Analysis:")
        for result in failed_results:
            print(f"   • {result['name']}: {result['calculated_level']} complexity, {result['scramble_length']} moves")
        
        # Suggest improvements
        extreme_failures = [r for r in failed_results if r['calculated_level'] == 'EXTREME']
        very_hard_failures = [r for r in failed_results if r['calculated_level'] == 'VERY_HARD']
        
        if extreme_failures:
            print(f"\\n🚀 Suggested Improvements for EXTREME cases:")
            print(f"   • Increase Phase 1 depth to 20-22 moves")
            print(f"   • Increase Phase 2 depth to 28-30 moves")
            print(f"   • Implement progressive deepening with longer timeouts")
            print(f"   • Add specialized heuristics for high-entropy states")
        
        if very_hard_failures:
            print(f"\\n🚀 Suggested Improvements for VERY_HARD cases:")
            print(f"   • Increase timeout scaling for complex patterns")
            print(f"   • Implement better move ordering for complex states")
            print(f"   • Add pattern-specific optimizations")
    
    # Success analysis
    if successful_results:
        fast_solves = [r for r in successful_results if r['solve_time'] < 10]
        slow_solves = [r for r in successful_results if r['solve_time'] > 60]
        
        print(f"\\n✅ Success Analysis:")
        print(f"   Fast solves (<10s): {len(fast_solves)}")
        print(f"   Slow solves (>60s): {len(slow_solves)}")
        
        if slow_solves:
            print(f"   Slow solve cases:")
            for result in slow_solves:
                print(f"      • {result['name']}: {result['solve_time']:.1f}s, {result['calculated_level']} complexity")
    
    # Final recommendations
    print(f"\\n🎯 FINAL RECOMMENDATIONS:")
    print("-" * 80)
    
    success_rate = len(successful_results) / len(results)
    
    if success_rate >= 0.8:
        print("✅ EXCELLENT: System handles complex scrambles very well!")
        print("   • Consider fine-tuning for extreme cases")
        print("   • System ready for competition-level scrambles")
    elif success_rate >= 0.6:
        print("✅ GOOD: System handles most complex scrambles well")
        print("   • Focus on optimizing extreme complexity cases")
        print("   • Consider implementing specialized algorithms")
    elif success_rate >= 0.4:
        print("⚠️  MODERATE: System needs optimization for complex cases")
        print("   • Increase search depths for complex patterns")
        print("   • Implement better timeout management")
        print("   • Add pattern-specific heuristics")
    else:
        print("❌ NEEDS IMPROVEMENT: System struggles with complex scrambles")
        print("   • Major optimization needed for complex cases")
        print("   • Consider algorithmic improvements")
        print("   • Implement specialized solving strategies")
    
    print(f"\\n🔥 COMPLEX SCRAMBLE CHALLENGE COMPLETE!")
    print(f"Ready to implement improvements based on analysis! 🚀")
    
    return results, success_rate >= 0.6


if __name__ == "__main__":
    results, success = test_complex_scrambles()
    sys.exit(0 if success else 1)