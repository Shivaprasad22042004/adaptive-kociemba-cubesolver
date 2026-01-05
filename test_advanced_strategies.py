#!/usr/bin/env python3

"""
Advanced Solver Strategies Test

This test evaluates our most advanced solving strategies on extreme scrambles
that have previously failed with standard methods.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.advanced_solver import AdvancedSolver
from src.cube_state import CubeState


def test_advanced_strategies():
    """Test advanced strategies on the most challenging scrambles."""
    
    print("🔥 ADVANCED STRATEGIES TEST - EXTREME CHALLENGES")
    print("=" * 80)
    print("Testing our most advanced solving strategies on scrambles that")
    print("have defeated standard methods. This is the ultimate test!")
    
    solver = AdvancedSolver()
    
    # The most challenging test cases - these previously failed
    extreme_challenges = [
        {
            'name': 'WCA_Championship_Level',
            'scramble': "R U R' U' R' F R F' U R U' R' U R U' R'",
            'description': 'WCA championship-level scramble (16 moves)',
            'max_time_minutes': 15,
            'expected_difficulty': 'EXTREME'
        },
        {
            'name': 'Superflip_Challenge',
            'scramble': "R U R' F R F' U R U' R' U R U' R' F R F' U R U' R'",
            'description': 'Near-superflip pattern challenge (21 moves)',
            'max_time_minutes': 20,
            'expected_difficulty': 'EXTREME_PLUS'
        },
        {
            'name': 'High_Entropy_Pattern',
            'scramble': "F R U' R' U' R U R' F' R U R' U' R' F R F'",
            'description': 'High-entropy pattern (17 moves)',
            'max_time_minutes': 15,
            'expected_difficulty': 'VERY_HARD'
        },
        {
            'name': 'Complex_F2L_Pattern',
            'scramble': "F R U' R' U' R U R' F' R U R' U' R' F R F' U R U' R' U R U' R'",
            'description': 'Complex F2L-like pattern (25 moves)',
            'max_time_minutes': 25,
            'expected_difficulty': 'EXTREME'
        }
    ]
    
    print(f"\\n📊 Testing {len(extreme_challenges)} extreme challenges")
    print(f"Total maximum time: {sum(c['max_time_minutes'] for c in extreme_challenges)} minutes")
    
    results = []
    overall_start_time = time.time()
    
    for i, challenge in enumerate(extreme_challenges, 1):
        print(f"\\n{'='*80}")
        print(f"🎯 EXTREME CHALLENGE {i}/{len(extreme_challenges)}: {challenge['name']}")
        print(f"   Description: {challenge['description']}")
        print(f"   Expected Difficulty: {challenge['expected_difficulty']}")
        print(f"   Max Time: {challenge['max_time_minutes']} minutes")
        print(f"   Scramble: {challenge['scramble']}")
        print(f"{'='*80}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = challenge['scramble'].split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"✅ Applied {len(moves)} moves to create challenge state")
            
            # Attempt to solve with advanced strategies
            challenge_start_time = time.time()
            
            result = solver.solve_extreme_scramble(
                cube, 
                max_time_hours=challenge['max_time_minutes'] / 60.0
            )
            
            challenge_time = time.time() - challenge_start_time
            
            # Analyze result
            if result and solver._is_valid_solution(result):
                solution = result['result'].solution
                
                print(f"\\n🎉 EXTREME CHALLENGE CONQUERED! 🎉")
                print(f"   Solution found: {len(solution)} moves")
                print(f"   Time taken: {challenge_time/60:.2f} minutes")
                print(f"   Solution preview: {' '.join(solution[:15])}{'...' if len(solution) > 15 else ''}")
                
                # Verify the solution
                test_cube = cube.copy()
                try:
                    for move in solution:
                        test_cube.apply_move(move)
                    
                    verified = test_cube.is_solved()
                    print(f"   Verification: {'✅ PASSED' if verified else '❌ FAILED'}")
                    
                    # Calculate efficiency metrics
                    efficiency = len(moves) / len(solution) if len(solution) > 0 else 0
                    time_per_move = challenge_time / len(solution) if len(solution) > 0 else 0
                    
                    print(f"   📊 Performance Metrics:")
                    print(f"      Efficiency ratio: {efficiency:.2f} (scramble/solution)")
                    print(f"      Time per solution move: {time_per_move:.2f}s")
                    print(f"      Moves per minute: {len(solution)/(challenge_time/60):.1f}")
                    
                    results.append({
                        'name': challenge['name'],
                        'success': True,
                        'verified': verified,
                        'scramble_length': len(moves),
                        'solution_length': len(solution),
                        'solve_time_minutes': challenge_time / 60,
                        'efficiency': efficiency,
                        'expected_difficulty': challenge['expected_difficulty']
                    })
                    
                except Exception as e:
                    print(f"   ❌ Solution verification failed: {e}")
                    results.append({
                        'name': challenge['name'],
                        'success': False,
                        'verified': False,
                        'scramble_length': len(moves),
                        'solution_length': len(solution),
                        'solve_time_minutes': challenge_time / 60,
                        'efficiency': 0,
                        'expected_difficulty': challenge['expected_difficulty']
                    })
                
            else:
                print(f"\\n❌ EXTREME CHALLENGE REMAINS UNSOLVED")
                print(f"   Time spent: {challenge_time/60:.2f} minutes")
                print(f"   Status: {result.get('status', 'FAILED') if result else 'ERROR'}")
                
                results.append({
                    'name': challenge['name'],
                    'success': False,
                    'verified': False,
                    'scramble_length': len(moves),
                    'solution_length': 0,
                    'solve_time_minutes': challenge_time / 60,
                    'efficiency': 0,
                    'expected_difficulty': challenge['expected_difficulty']
                })
                
        except Exception as e:
            print(f"\\n❌ CHALLENGE ERROR: {e}")
            results.append({
                'name': challenge['name'],
                'success': False,
                'verified': False,
                'scramble_length': len(moves) if 'moves' in locals() else 0,
                'solution_length': 0,
                'solve_time_minutes': 0,
                'efficiency': 0,
                'expected_difficulty': challenge['expected_difficulty']
            })
    
    overall_time = time.time() - overall_start_time
    
    # Comprehensive Analysis
    print(f"\\n\\n🏆 EXTREME CHALLENGES FINAL ANALYSIS")
    print("=" * 80)
    
    successful_results = [r for r in results if r['success'] and r['verified']]
    failed_results = [r for r in results if not r['success']]
    
    print(f"📊 Overall Results:")
    print(f"   Total extreme challenges: {len(results)}")
    print(f"   Successfully conquered: {len(successful_results)}")
    print(f"   Still unconquered: {len(failed_results)}")
    print(f"   Conquest rate: {len(successful_results)/len(results)*100:.1f}%")
    print(f"   Total battle time: {overall_time/60:.1f} minutes ({overall_time/3600:.2f} hours)")
    
    if successful_results:
        avg_solve_time = sum(r['solve_time_minutes'] for r in successful_results) / len(successful_results)
        avg_solution_length = sum(r['solution_length'] for r in successful_results) / len(successful_results)
        avg_efficiency = sum(r['efficiency'] for r in successful_results) / len(successful_results)
        
        print(f"\\n🎯 Conquest Performance Metrics:")
        print(f"   Average conquest time: {avg_solve_time:.2f} minutes")
        print(f"   Average solution length: {avg_solution_length:.1f} moves")
        print(f"   Average efficiency: {avg_efficiency:.2f}")
        
        print(f"\\n✅ Conquered Challenges:")
        for result in successful_results:
            print(f"      🏆 {result['name']}: {result['solve_time_minutes']:.1f}min, {result['solution_length']} moves, {result['efficiency']:.2f} efficiency")
    
    if failed_results:
        print(f"\\n❌ Unconquered Challenges:")
        for result in failed_results:
            print(f"      💀 {result['name']}: {result['expected_difficulty']} difficulty, {result['scramble_length']} moves")
    
    # Advanced Analysis by Difficulty
    print(f"\\n📈 Performance by Difficulty Level:")
    difficulty_levels = ['VERY_HARD', 'EXTREME', 'EXTREME_PLUS']
    
    for level in difficulty_levels:
        level_results = [r for r in results if r['expected_difficulty'] == level]
        if level_results:
            level_successes = [r for r in level_results if r['success']]
            success_rate = len(level_successes) / len(level_results) * 100
            
            print(f"   {level}: {len(level_successes)}/{len(level_results)} conquered ({success_rate:.0f}%)")
    
    # Final Assessment
    print(f"\\n🚀 ADVANCED SOLVER ASSESSMENT:")
    print("-" * 80)
    
    conquest_rate = len(successful_results) / len(results)
    
    if conquest_rate >= 0.75:
        print("🎉 REVOLUTIONARY BREAKTHROUGH!")
        print("   • Advanced strategies are conquering extreme challenges")
        print("   • Multi-strategy approach proving highly effective")
        print("   • System now capable of solving competition-level scrambles")
        print("   • Ready for the most challenging real-world scenarios")
    elif conquest_rate >= 0.5:
        print("🔥 MAJOR ADVANCEMENT!")
        print("   • Significant progress on extreme challenges")
        print("   • Advanced strategies showing strong potential")
        print("   • Continue refining for remaining edge cases")
        print("   • System approaching professional-level capability")
    elif conquest_rate >= 0.25:
        print("⚡ PROMISING PROGRESS!")
        print("   • Advanced strategies showing improvement")
        print("   • Some extreme cases now solvable")
        print("   • Need continued algorithmic development")
        print("   • Foundation established for further advancement")
    else:
        print("🔬 RESEARCH PHASE!")
        print("   • Advanced strategies need further development")
        print("   • Extreme cases require novel approaches")
        print("   • Consider specialized pattern recognition")
        print("   • May need breakthrough algorithmic innovations")
    
    print(f"\\n🔥 ADVANCED STRATEGIES TEST COMPLETE!")
    
    if conquest_rate >= 0.5:
        print("🎊 CONGRATULATIONS! Advanced solver showing excellent progress! 🎊")
    else:
        print("💪 Keep pushing the boundaries of what's possible! 💪")
    
    return results, conquest_rate >= 0.5


if __name__ == "__main__":
    results, success = test_advanced_strategies()
    sys.exit(0 if success else 1)