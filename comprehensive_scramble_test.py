#!/usr/bin/env python3

"""
Comprehensive Scramble Test - Separate Analysis for States vs Sequences

This test provides detailed reports for:
1. Scrambled Sequence Input (Easy/Medium/Hard)
2. Scrambled State Input (Easy/Medium/Hard)

Each category is tested and reported separately with comprehensive metrics.
"""

import sys
import os
import time
import random
import json
from datetime import datetime
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


class ComprehensiveScrambleTest:
    """Comprehensive test system for scrambled states and sequences."""
    
    def __init__(self):
        self.solver = AdaptiveSolver()
        self.results = {
            'scrambled_sequences': {'easy': [], 'medium': [], 'hard': []},
            'scrambled_states': {'easy': [], 'medium': [], 'hard': []}
        }
    
    def generate_scrambled_sequences(self):
        """Generate scrambled sequences for different difficulty levels."""
        
        sequences = {
            'easy': [
                # 3-6 move scrambles
                "R U R'",
                "R U R' U'",
                "F R U R' U' F'",
                "R U R' F R F'",
                "U R U' R'",
                "R U2 R' U'"
            ],
            'medium': [
                # 7-12 move scrambles
                "R U R' U' R' F R F'",
                "F R U' R' U' R U R' F'",
                "R U R' F' R U R' U' R' F R2 U' R'",
                "R U2 R' U' R U R' U' R U' R'",
                "F R U R' U' F' R U R' U' R' F R F'",
                "R' U' F' R U R' U' R' F R2 U' R'"
            ],
            'hard': [
                # 13-20 move scrambles
                "R U R' U' R' F R F' R U R' U' R' F R F' U2 R U R'",
                "F R U' R' U' R U R' F' R U R' U' R' F R F' U R U' R'",
                "R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R U2 R' U' R U R'",
                "R U2 R' U' R U R' U' R U' R' F R F' U R U' R' F R U R' U' F'",
                "F R U R' U' F' R U R' U' R' F R F' U R U' R' U R U2 R' U'",
                "R U R' F' R U R' U' R' F R2 U' R' U2 R U' R' F R U R' U' F'"
            ]
        }
        
        return sequences
    
    def generate_scrambled_states(self):
        """Generate scrambled cube states for different difficulty levels."""
        
        # We'll create states by applying the sequences and then treating them as states
        sequences = self.generate_scrambled_sequences()
        states = {'easy': [], 'medium': [], 'hard': []}
        
        for difficulty in ['easy', 'medium', 'hard']:
            for i, sequence in enumerate(sequences[difficulty]):
                # Create cube state from sequence
                cube = CubeState()
                moves = sequence.split()
                
                try:
                    for move in moves:
                        cube.apply_move(move)
                    
                    states[difficulty].append({
                        'name': f'{difficulty.title()}_State_{i+1}',
                        'description': f'{difficulty.title()} scrambled state ({len(moves)} moves)',
                        'cube_state': cube,
                        'original_sequence': sequence
                    })
                except Exception as e:
                    print(f"Error creating state from {sequence}: {e}")
        
        return states
    
    def test_scrambled_sequences(self):
        """Test scrambled sequence inputs."""
        
        print("🎯 TESTING SCRAMBLED SEQUENCE INPUTS")
        print("=" * 80)
        
        sequences = self.generate_scrambled_sequences()
        
        for difficulty in ['easy', 'medium', 'hard']:
            print(f"\\n📝 {difficulty.upper()} SCRAMBLED SEQUENCES")
            print("-" * 60)
            
            difficulty_results = []
            
            for i, sequence in enumerate(sequences[difficulty], 1):
                print(f"\\n   Test {i}/{len(sequences[difficulty])}: {difficulty.title()} Sequence {i}")
                print(f"   Scramble: {sequence}")
                print(f"   Length: {len(sequence.split())} moves")
                
                try:
                    # Create scrambled cube
                    cube = CubeState()
                    moves = sequence.split()
                    
                    for move in moves:
                        cube.apply_move(move)
                    
                    print(f"   ✅ Scramble applied successfully")
                    print(f"   Cube solved: {cube.is_solved()}")
                    
                    # Solve the cube
                    print(f"   🔍 Solving...")
                    start_time = time.time()
                    
                    # Set appropriate depths based on difficulty
                    depths = {
                        'easy': (10, 15),
                        'medium': (12, 18), 
                        'hard': (15, 22)
                    }
                    phase1_depth, phase2_depth = depths[difficulty]
                    
                    result_dict = self.solver.solve_with_learning(
                        cube,
                        max_phase1_depth=phase1_depth,
                        max_phase2_depth=phase2_depth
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
                        print(f"   Solution: {' '.join(solution)}")
                        print(f"   Solution length: {len(solution)} moves")
                        
                        # Verify solution
                        test_cube = cube.copy()
                        for move in solution:
                            test_cube.apply_move(move)
                        
                        verified = test_cube.is_solved()
                        print(f"   {'✅' if verified else '❌'} Verification: {'PASSED' if verified else 'FAILED'}")
                        
                        difficulty_results.append({
                            'test_name': f'{difficulty.title()}_Sequence_{i}',
                            'scramble': sequence,
                            'scramble_length': len(moves),
                            'success': True,
                            'solve_time': solve_time,
                            'solution': solution,
                            'solution_length': len(solution),
                            'verified': verified,
                            'efficiency_ratio': len(solution) / len(moves) if len(moves) > 0 else 0
                        })
                        
                    else:
                        print(f"   ❌ No solution found")
                        difficulty_results.append({
                            'test_name': f'{difficulty.title()}_Sequence_{i}',
                            'scramble': sequence,
                            'scramble_length': len(moves),
                            'success': False,
                            'solve_time': solve_time,
                            'solution': [],
                            'solution_length': 0,
                            'verified': False,
                            'efficiency_ratio': 0
                        })
                
                except Exception as e:
                    print(f"   ❌ Error: {e}")
                    difficulty_results.append({
                        'test_name': f'{difficulty.title()}_Sequence_{i}',
                        'scramble': sequence,
                        'scramble_length': len(sequence.split()),
                        'success': False,
                        'solve_time': 0,
                        'solution': [],
                        'solution_length': 0,
                        'verified': False,
                        'efficiency_ratio': 0
                    })
            
            self.results['scrambled_sequences'][difficulty] = difficulty_results
            self.print_difficulty_summary('Scrambled Sequences', difficulty, difficulty_results)
    
    def test_scrambled_states(self):
        """Test scrambled state inputs."""
        
        print("\\n\\n🎲 TESTING SCRAMBLED STATE INPUTS")
        print("=" * 80)
        
        states = self.generate_scrambled_states()
        
        for difficulty in ['easy', 'medium', 'hard']:
            print(f"\\n📝 {difficulty.upper()} SCRAMBLED STATES")
            print("-" * 60)
            
            difficulty_results = []
            
            for i, state_info in enumerate(states[difficulty], 1):
                print(f"\\n   Test {i}/{len(states[difficulty])}: {state_info['name']}")
                print(f"   Description: {state_info['description']}")
                print(f"   Original sequence: {state_info['original_sequence']}")
                
                try:
                    cube = state_info['cube_state']
                    
                    print(f"   ✅ State loaded successfully")
                    print(f"   Cube solved: {cube.is_solved()}")
                    
                    # Solve the cube state
                    print(f"   🔍 Solving state...")
                    start_time = time.time()
                    
                    # Set appropriate depths based on difficulty
                    depths = {
                        'easy': (10, 15),
                        'medium': (12, 18),
                        'hard': (15, 22)
                    }
                    phase1_depth, phase2_depth = depths[difficulty]
                    
                    result_dict = self.solver.solve_with_learning(
                        cube,
                        max_phase1_depth=phase1_depth,
                        max_phase2_depth=phase2_depth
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
                        print(f"   Solution: {' '.join(solution)}")
                        print(f"   Solution length: {len(solution)} moves")
                        
                        # Verify solution
                        test_cube = cube.copy()
                        for move in solution:
                            test_cube.apply_move(move)
                        
                        verified = test_cube.is_solved()
                        print(f"   {'✅' if verified else '❌'} Verification: {'PASSED' if verified else 'FAILED'}")
                        
                        original_length = len(state_info['original_sequence'].split())
                        difficulty_results.append({
                            'test_name': state_info['name'],
                            'original_sequence': state_info['original_sequence'],
                            'original_length': original_length,
                            'success': True,
                            'solve_time': solve_time,
                            'solution': solution,
                            'solution_length': len(solution),
                            'verified': verified,
                            'efficiency_ratio': len(solution) / original_length if original_length > 0 else 0
                        })
                        
                    else:
                        print(f"   ❌ No solution found")
                        original_length = len(state_info['original_sequence'].split())
                        difficulty_results.append({
                            'test_name': state_info['name'],
                            'original_sequence': state_info['original_sequence'],
                            'original_length': original_length,
                            'success': False,
                            'solve_time': solve_time,
                            'solution': [],
                            'solution_length': 0,
                            'verified': False,
                            'efficiency_ratio': 0
                        })
                
                except Exception as e:
                    print(f"   ❌ Error: {e}")
                    original_length = len(state_info['original_sequence'].split())
                    difficulty_results.append({
                        'test_name': state_info['name'],
                        'original_sequence': state_info['original_sequence'],
                        'original_length': original_length,
                        'success': False,
                        'solve_time': 0,
                        'solution': [],
                        'solution_length': 0,
                        'verified': False,
                        'efficiency_ratio': 0
                    })
            
            self.results['scrambled_states'][difficulty] = difficulty_results
            self.print_difficulty_summary('Scrambled States', difficulty, difficulty_results)
    
    def print_difficulty_summary(self, test_type, difficulty, results):
        """Print summary for a specific difficulty level."""
        
        print(f"\\n   📊 {difficulty.upper()} {test_type.upper()} SUMMARY:")
        print(f"   {'-' * 50}")
        
        successful = [r for r in results if r['success'] and r['verified']]
        total = len(results)
        
        print(f"   Total tests: {total}")
        print(f"   Successful: {len(successful)}")
        print(f"   Success rate: {len(successful)/total*100:.1f}%")
        
        if successful:
            avg_solve_time = sum(r['solve_time'] for r in successful) / len(successful)
            avg_solution_length = sum(r['solution_length'] for r in successful) / len(successful)
            avg_efficiency = sum(r['efficiency_ratio'] for r in successful) / len(successful)
            
            print(f"   Average solve time: {avg_solve_time:.2f}s")
            print(f"   Average solution length: {avg_solution_length:.1f} moves")
            print(f"   Average efficiency ratio: {avg_efficiency:.2f}")
            
            # Performance categories
            fast_solves = len([r for r in successful if r['solve_time'] < 1.0])
            medium_solves = len([r for r in successful if 1.0 <= r['solve_time'] < 10.0])
            slow_solves = len([r for r in successful if r['solve_time'] >= 10.0])
            
            print(f"   Speed distribution:")
            print(f"     Fast (<1s): {fast_solves} ({fast_solves/len(successful)*100:.1f}%)")
            print(f"     Medium (1-10s): {medium_solves} ({medium_solves/len(successful)*100:.1f}%)")
            print(f"     Slow (>10s): {slow_solves} ({slow_solves/len(successful)*100:.1f}%)")
    
    def generate_comprehensive_report(self):
        """Generate comprehensive final report."""
        
        print("\\n\\n📊 COMPREHENSIVE FINAL REPORT")
        print("=" * 80)
        
        # Overall statistics
        total_sequence_tests = sum(len(self.results['scrambled_sequences'][d]) for d in ['easy', 'medium', 'hard'])
        total_state_tests = sum(len(self.results['scrambled_states'][d]) for d in ['easy', 'medium', 'hard'])
        
        successful_sequences = sum(len([r for r in self.results['scrambled_sequences'][d] if r['success'] and r['verified']]) for d in ['easy', 'medium', 'hard'])
        successful_states = sum(len([r for r in self.results['scrambled_states'][d] if r['success'] and r['verified']]) for d in ['easy', 'medium', 'hard'])
        
        print(f"\\n🎯 OVERALL SYSTEM PERFORMANCE:")
        print(f"   Scrambled Sequences: {successful_sequences}/{total_sequence_tests} ({successful_sequences/total_sequence_tests*100:.1f}% success)")
        print(f"   Scrambled States: {successful_states}/{total_state_tests} ({successful_states/total_state_tests*100:.1f}% success)")
        print(f"   Combined Success Rate: {(successful_sequences + successful_states)/(total_sequence_tests + total_state_tests)*100:.1f}%")
        
        # Detailed breakdown by difficulty
        print(f"\\n📈 PERFORMANCE BY DIFFICULTY LEVEL:")
        
        for difficulty in ['easy', 'medium', 'hard']:
            seq_results = self.results['scrambled_sequences'][difficulty]
            state_results = self.results['scrambled_states'][difficulty]
            
            seq_successful = [r for r in seq_results if r['success'] and r['verified']]
            state_successful = [r for r in state_results if r['success'] and r['verified']]
            
            print(f"\\n   {difficulty.upper()} DIFFICULTY:")
            print(f"     Sequences: {len(seq_successful)}/{len(seq_results)} ({len(seq_successful)/len(seq_results)*100:.1f}% success)")
            print(f"     States: {len(state_successful)}/{len(state_results)} ({len(state_successful)/len(state_results)*100:.1f}% success)")
            
            if seq_successful:
                avg_seq_time = sum(r['solve_time'] for r in seq_successful) / len(seq_successful)
                avg_seq_length = sum(r['solution_length'] for r in seq_successful) / len(seq_successful)
                print(f"     Sequence avg: {avg_seq_time:.2f}s, {avg_seq_length:.1f} moves")
            
            if state_successful:
                avg_state_time = sum(r['solve_time'] for r in state_successful) / len(state_successful)
                avg_state_length = sum(r['solution_length'] for r in state_successful) / len(state_successful)
                print(f"     State avg: {avg_state_time:.2f}s, {avg_state_length:.1f} moves")
        
        # System status assessment
        overall_success_rate = (successful_sequences + successful_states) / (total_sequence_tests + total_state_tests)
        
        print(f"\\n🎉 FINAL SYSTEM STATUS:")
        if overall_success_rate >= 0.8:
            print(f"   ✅ EXCELLENT - System performing at {overall_success_rate*100:.1f}% success rate")
            print(f"   🚀 Ready for production use!")
        elif overall_success_rate >= 0.6:
            print(f"   ✅ GOOD - System performing at {overall_success_rate*100:.1f}% success rate")
            print(f"   💪 Strong performance with room for optimization")
        else:
            print(f"   ⚠️  NEEDS IMPROVEMENT - System at {overall_success_rate*100:.1f}% success rate")
            print(f"   🔧 Consider parameter tuning or algorithm improvements")
        
        return overall_success_rate >= 0.6
    
    def save_detailed_report(self):
        """Save detailed results to JSON file."""
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'test_type': 'Comprehensive Scramble Test',
            'results': self.results,
            'summary': {
                'total_tests': sum(len(self.results['scrambled_sequences'][d]) + len(self.results['scrambled_states'][d]) for d in ['easy', 'medium', 'hard']),
                'successful_tests': sum(len([r for r in self.results['scrambled_sequences'][d] + self.results['scrambled_states'][d] if r['success'] and r['verified']]) for d in ['easy', 'medium', 'hard'])
            }
        }
        
        filename = f"comprehensive_scramble_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"\\n💾 Detailed report saved to: {filename}")
        except Exception as e:
            print(f"\\n⚠️  Could not save report: {e}")


def main():
    """Run comprehensive scramble test."""
    
    print("🚀 COMPREHENSIVE SCRAMBLE TEST - SEQUENCES vs STATES")
    print("=" * 80)
    print("Testing both scrambled sequence inputs and scrambled state inputs")
    print("across Easy, Medium, and Hard difficulty levels with detailed analysis.")
    
    test_system = ComprehensiveScrambleTest()
    
    start_time = time.time()
    
    # Test scrambled sequences
    test_system.test_scrambled_sequences()
    
    # Test scrambled states  
    test_system.test_scrambled_states()
    
    # Generate comprehensive report
    success = test_system.generate_comprehensive_report()
    
    # Save detailed report
    test_system.save_detailed_report()
    
    total_time = time.time() - start_time
    
    print(f"\\n⏱️  Total test time: {total_time:.1f}s")
    print(f"🎯 Test result: {'✅ SUCCESS' if success else '⚠️  NEEDS REVIEW'}")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)