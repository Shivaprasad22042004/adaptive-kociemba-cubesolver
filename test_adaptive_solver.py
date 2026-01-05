#!/usr/bin/env python3

"""
Test script for the new Adaptive Solver with Learning capabilities.

This demonstrates the enhanced features implemented for the Kociemba Cube Solver.
"""

import sys
import time
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver


def test_adaptive_learning():
    """Test the adaptive learning system with various scrambles."""
    
    print("🚀 TESTING ADAPTIVE LEARNING SYSTEM")
    print("=" * 60)
    
    # Initialize adaptive solver
    adaptive_solver = AdaptiveSolver()
    
    # Test cases: Easy, Medium, Complex
    test_cases = [
        {
            'name': 'EASY',
            'moves': 'R',
            'description': 'Single R move - should be very simple'
        },
        {
            'name': 'MEDIUM', 
            'moves': 'R U R\'',
            'description': '3-move scramble - moderate complexity'
        },
        {
            'name': 'COMPLEX',
            'moves': 'R U R\' U\' F R F\' R U R\' U\'',
            'description': '12-move scramble - high complexity'
        }
    ]
    
    print("📊 TESTING DEPTH SUGGESTIONS")
    print("-" * 40)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i}: {test_case['name']} Scramble")
        print(f"   Moves: {test_case['moves']}")
        print(f"   Description: {test_case['description']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test_case['moves'].replace('\'', '\'').split()
            
            for move in moves:
                cube.apply_move(move)
            
            # Get depth suggestions
            suggestions = adaptive_solver.suggest_optimal_depths(cube)
            
            complexity = suggestions['complexity_analysis']
            recommended = suggestions['recommended_depths']
            time_est = suggestions['estimated_solve_time']
            success_est = suggestions['success_probability']
            
            print(f"   🧠 Complexity: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   📊 Recommended depths: Phase1={recommended['phase1']}, Phase2={recommended['phase2']}")
            print(f"   ⏱️  Estimated time: {time_est['estimated_seconds']:.1f}s")
            print(f"   🎯 Success probability: {success_est['probability']:.1%}")
            
            if complexity['learning_data']['has_learning_data']:
                learning = complexity['learning_data']
                print(f"   🎓 Learning: {learning['confidence']:.1%} confidence from {learning['sample_size']} cases")
            else:
                print(f"   📚 Learning: {complexity['learning_data']['reason']}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n📈 TESTING ADAPTIVE SOLVING")
    print("-" * 40)
    
    # Test adaptive solving with learning
    for i, test_case in enumerate(test_cases[:2], 1):  # Test first 2 (easy and medium)
        print(f"\n🎯 Solving Test {i}: {test_case['name']}")
        
        try:
            # Create scrambled cube
            cube = CubeState()
            moves = test_case['moves'].replace('\'', '\'').split()
            
            for move in moves:
                cube.apply_move(move)
            
            print(f"   Applied {len(moves)} moves: {' '.join(moves)}")
            
            # Solve with adaptive learning
            start_time = time.time()
            result = adaptive_solver.solve_with_learning(
                cube=cube,
                input_type='moves',
                input_length=len(moves),
                timeout=30.0
            )
            solve_time = time.time() - start_time
            
            # Display results
            complexity = result['complexity_analysis']
            solve_record = result['solve_record']
            learning_applied = result['learning_applied']
            solver_result = result['result']
            
            print(f"   🧠 Complexity: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   📊 Used depths: Phase1={solve_record.phase1_depth_used}, Phase2={solve_record.phase2_depth_used}")
            
            if learning_applied:
                learning_data = complexity['learning_data']
                print(f"   🎓 Learning applied: {learning_data['confidence']:.1%} confidence")
            else:
                print(f"   📚 Learning: {complexity['learning_data']['reason']}")
            
            if solver_result and solver_result.success:
                print(f"   ✅ SUCCESS: {len(solver_result.solution)} moves in {solve_record.solve_time:.3f}s")
                print(f"   🎯 Solution: {' '.join(solver_result.solution)}")
                print(f"   📈 Nodes searched: {solver_result.nodes_searched:,}")
            else:
                print(f"   ❌ FAILED: {solve_record.solve_time:.3f}s")
                if 'error' in result:
                    print(f"   💥 Error: {result['error']}")
            
            print(f"   📊 Recorded for future learning")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n🎓 LEARNING SYSTEM STATISTICS")
    print("-" * 40)
    
    try:
        stats = adaptive_solver.get_learning_statistics()
        
        if stats['total_solves'] == 0:
            print("📚 No solve history available yet")
        else:
            print(f"📊 Total solves: {stats['total_solves']}")
            print(f"✅ Successful: {stats['successful_solves']} ({stats['success_rate']:.1%})")
            print(f"❌ Failed: {stats['failed_solves']}")
            
            if stats['successful_solves'] > 0:
                print(f"⏱️  Average time: {stats['avg_solve_time']:.3f}s")
                print(f"🎯 Average moves: {stats['avg_solution_length']:.1f}")
            
            print(f"🧠 Learning enabled: {'Yes' if stats['learning_enabled'] else 'No'}")
            
            if stats['complexity_distribution']:
                print(f"📈 Complexity distribution:")
                for level, data in stats['complexity_distribution'].items():
                    print(f"   {level}: {data['count']} solves ({data['success_rate']:.1%} success)")
        
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
    
    print(f"\n🎉 ADAPTIVE LEARNING SYSTEM TEST COMPLETE!")
    print("=" * 60)


def test_complex_scramble():
    """Test the complex scramble from the user."""
    
    print(f"\n🔥 TESTING COMPLEX SCRAMBLE")
    print("=" * 60)
    
    complex_moves = "DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF"
    
    try:
        adaptive_solver = AdaptiveSolver()
        
        # Parse the move sequence
        moves = []
        i = 0
        while i < len(complex_moves):
            if i < len(complex_moves) - 1:
                two_char = complex_moves[i:i+2]
                if two_char[1] in ['\'', '2']:
                    moves.append(two_char)
                    i += 2
                    continue
            
            moves.append(complex_moves[i])
            i += 1
        
        print(f"📝 Input: {complex_moves}")
        print(f"🎯 Parsed {len(moves)} moves")
        
        # Create scrambled cube
        cube = CubeState()
        for move in moves:
            cube.apply_move(move)
        
        print(f"✅ Applied all moves successfully")
        
        # Get depth suggestions
        suggestions = adaptive_solver.suggest_optimal_depths(cube)
        
        complexity = suggestions['complexity_analysis']
        recommended = suggestions['recommended_depths']
        time_est = suggestions['estimated_solve_time']
        success_est = suggestions['success_probability']
        
        print(f"\n🧠 COMPLEXITY ANALYSIS:")
        print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
        print(f"   {complexity['description']}")
        print(f"   Coordinates: EO={complexity['coordinates']['edge_orientation']}, CO={complexity['coordinates']['corner_orientation']}, MS={complexity['coordinates']['middle_slice']}")
        
        print(f"\n📊 RECOMMENDATIONS:")
        print(f"   Recommended depths: Phase1={recommended['phase1']}, Phase2={recommended['phase2']}")
        print(f"   Estimated time: {time_est['estimated_seconds']:.1f}s ({time_est['range_min']:.1f}s - {time_est['range_max']:.1f}s)")
        print(f"   Success probability: {success_est['probability']:.1%}")
        
        alternatives = suggestions['alternative_depths']
        print(f"\n⚙️ ALTERNATIVE OPTIONS:")
        for name, alt in alternatives.items():
            print(f"   {name.title()}: Phase1={alt['phase1']}, Phase2={alt['phase2']} - {alt['description']}")
        
        if complexity['learning_data']['has_learning_data']:
            learning = complexity['learning_data']
            print(f"\n🎓 LEARNING DATA:")
            print(f"   Confidence: {learning['confidence']:.1%}")
            print(f"   Based on {learning['sample_size']} similar cases")
        else:
            print(f"\n📚 LEARNING STATUS: {complexity['learning_data']['reason']}")
        
        print(f"\n💡 RECOMMENDED COMMAND:")
        rec_p1, rec_p2 = recommended['phase1'], recommended['phase2']
        print(f"   python -m src.cli adaptive-solve --cube-state \"{complex_moves}\" --max-phase1-depth {rec_p1} --max-phase2-depth {rec_p2} --timeout 120")
        
    except Exception as e:
        print(f"❌ Error testing complex scramble: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    print("🎲 ADAPTIVE KOCIEMBA SOLVER - ENHANCED FEATURES TEST")
    print("=" * 80)
    
    try:
        # Test basic adaptive learning
        test_adaptive_learning()
        
        # Test complex scramble analysis
        test_complex_scramble()
        
        print(f"\n🎉 ALL TESTS COMPLETED!")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Tests interrupted by user")
    except Exception as e:
        print(f"\n💥 Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)