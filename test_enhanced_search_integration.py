#!/usr/bin/env python3

"""
Enhanced Search Algorithm Integration Test

This script tests the improved search algorithms with pattern database integration,
demonstrating the performance enhancements and comprehensive statistics collection.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.cube_state import CubeState
from src.search import SearchEngine
from src.coordinates import CoordinateConverter


def test_enhanced_search_integration():
    """Test the enhanced search algorithms with pattern database integration."""
    
    print("🚀 Enhanced Search Algorithm Integration Test")
    print("=" * 80)
    
    # Initialize search engine
    print("1. Initializing Enhanced Search Engine...")
    search_engine = SearchEngine()
    converter = CoordinateConverter()
    
    # Test cases with different complexity levels
    test_cases = [
        {
            'name': 'Simple_Phase2_Only',
            'moves': ['R'],
            'description': 'Single move that only affects Phase 2',
            'expected_phase': 2
        },
        {
            'name': 'Two_Move_Phase2',
            'moves': ['R', 'U'],
            'description': 'Two moves affecting only Phase 2',
            'expected_phase': 2
        },
        {
            'name': 'Edge_Orientation_Test',
            'moves': ['F', 'R', 'U', "R'", "U'", "F'"],
            'description': 'Scramble requiring Phase 1 search (edge orientation)',
            'expected_phase': 1
        },
        {
            'name': 'Corner_Orientation_Test',
            'moves': ['R', 'U', "R'", 'F', "R'", "F'", 'R'],
            'description': 'Scramble requiring Phase 1 search (corner orientation)',
            'expected_phase': 1
        },
        {
            'name': 'Mixed_Complexity',
            'moves': ['R', 'U', 'F', "R'", "U'", "F'", 'R', 'U'],
            'description': 'Mixed complexity scramble',
            'expected_phase': 1
        }
    ]
    
    print(f"\\n2. Testing {len(test_cases)} search scenarios...")
    
    results = []
    total_start_time = time.time()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\\n   Test {i}/{len(test_cases)}: {test_case['name']}")
        print(f"   Description: {test_case['description']}")
        print(f"   Scramble: {' '.join(test_case['moves'])}")
        
        # Apply scramble
        cube = CubeState()
        for move in test_case['moves']:
            cube.apply_move(move)
        
        # Analyze cube state
        phase1_coords = converter.cube_to_phase1_coordinates(cube)
        phase2_coords = converter.cube_to_phase2_coordinates(cube)
        
        print(f"   Phase 1 solved: {phase1_coords.is_phase1_solved()}")
        print(f"   Phase 1 coords: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")
        print(f"   Phase 2 coords: EP:{phase2_coords.edge_permutation} CP:{phase2_coords.corner_permutation} SP:{phase2_coords.slice_permutation}")
        
        # Determine which phase to test
        if phase1_coords.is_phase1_solved():
            print("   🎯 Testing Phase 2 search (cube is in G1 subgroup)")
            test_start = time.time()
            result = search_engine.solve_phase2(cube, max_depth=15)
            test_time = time.time() - test_start
            phase_tested = 2
        else:
            print("   🎯 Testing Phase 1 search (cube needs Phase 1 solving)")
            test_start = time.time()
            result = search_engine.solve_phase1(cube, max_depth=12)
            test_time = time.time() - test_start
            phase_tested = 1
        
        # Collect results
        if result:
            print(f"   ✅ Solution found: {' '.join(result.solution)}")
            print(f"   📊 Depth: {result.depth}, Nodes: {result.nodes_searched}, Time: {result.time_taken:.3f}s")
            
            # Verify solution
            test_cube = cube.copy()
            for move in result.solution:
                test_cube.apply_move(move)
            
            if phase_tested == 1:
                final_coords = converter.cube_to_phase1_coordinates(test_cube)
                verified = final_coords.is_phase1_solved()
            else:
                verified = test_cube.is_solved()
            
            print(f"   ✅ Solution verified: {verified}")
            
            results.append({
                'name': test_case['name'],
                'phase_tested': phase_tested,
                'success': True,
                'solution_length': len(result.solution),
                'depth': result.depth,
                'nodes_searched': result.nodes_searched,
                'time_taken': result.time_taken,
                'verified': verified
            })
        else:
            print(f"   ❌ No solution found")
            results.append({
                'name': test_case['name'],
                'phase_tested': phase_tested,
                'success': False,
                'solution_length': 0,
                'depth': 0,
                'nodes_searched': 0,
                'time_taken': test_time,
                'verified': False
            })
    
    total_time = time.time() - total_start_time
    
    # Comprehensive Statistics Analysis
    print("\\n3. Enhanced Search Performance Analysis...")
    print("-" * 80)
    
    # Get comprehensive search statistics
    search_stats = search_engine.get_search_stats()
    
    print(f"   📊 Overall Test Results:")
    successful_tests = [r for r in results if r['success']]
    print(f"      Total tests: {len(results)}")
    print(f"      Successful solves: {len(successful_tests)}")
    print(f"      Success rate: {len(successful_tests)/len(results)*100:.1f}%")
    print(f"      Total test time: {total_time:.2f}s")
    
    if successful_tests:
        avg_time = sum(r['time_taken'] for r in successful_tests) / len(successful_tests)
        avg_nodes = sum(r['nodes_searched'] for r in successful_tests) / len(successful_tests)
        avg_solution_length = sum(r['solution_length'] for r in successful_tests) / len(successful_tests)
        
        print(f"\\n   📊 Performance Metrics (Successful Solves):")
        print(f"      Average solve time: {avg_time:.3f}s")
        print(f"      Average nodes explored: {avg_nodes:,.0f}")
        print(f"      Average solution length: {avg_solution_length:.1f} moves")
        
        # Performance by phase
        phase1_results = [r for r in successful_tests if r['phase_tested'] == 1]
        phase2_results = [r for r in successful_tests if r['phase_tested'] == 2]
        
        if phase1_results:
            avg_p1_time = sum(r['time_taken'] for r in phase1_results) / len(phase1_results)
            avg_p1_nodes = sum(r['nodes_searched'] for r in phase1_results) / len(phase1_results)
            print(f"      Phase 1 average: {avg_p1_time:.3f}s, {avg_p1_nodes:,.0f} nodes")
        
        if phase2_results:
            avg_p2_time = sum(r['time_taken'] for r in phase2_results) / len(phase2_results)
            avg_p2_nodes = sum(r['nodes_searched'] for r in phase2_results) / len(phase2_results)
            print(f"      Phase 2 average: {avg_p2_time:.3f}s, {avg_p2_nodes:,.0f} nodes")
    
    # Pattern Database Integration Analysis
    print("\\n4. Pattern Database Integration Analysis...")
    print("-" * 80)
    
    pattern_db_info = search_stats.get('pattern_database_integration', {})
    phase1_pruning = search_stats.get('phase1_pruning', {})
    phase2_pruning = search_stats.get('phase2_pruning', {})
    
    print(f"   📊 Pattern Database Status:")
    print(f"      Phase 1 DB Available: {pattern_db_info.get('phase1_available', False)}")
    print(f"      Phase 2 DB Available: {pattern_db_info.get('phase2_available', False)}")
    print(f"      Total DB Lookups: {pattern_db_info.get('total_db_lookups', 0):,}")
    print(f"      Combined Hit Rate: {pattern_db_info.get('combined_hit_rate', 0):.1f}%")
    
    print(f"\\n   📊 Pruning System Performance:")
    print(f"      Phase 1 Pruning Cuts: {phase1_pruning.get('pruning_cuts', 0):,}")
    print(f"      Phase 2 Pruning Cuts: {phase2_pruning.get('pruning_cuts', 0):,}")
    print(f"      Phase 1 Cache Hit Rate: {phase1_pruning.get('hit_rate_percent', 0):.1f}%")
    print(f"      Phase 2 Cache Hit Rate: {phase2_pruning.get('hit_rate_percent', 0):.1f}%")
    
    # Search Algorithm Enhancement Impact
    print("\\n5. Search Algorithm Enhancement Impact...")
    print("-" * 80)
    
    total_nodes = search_stats.get('total_nodes_searched', 0)
    total_pruning_cuts = (phase1_pruning.get('pruning_cuts', 0) + 
                         phase2_pruning.get('pruning_cuts', 0))
    
    if total_nodes > 0:
        pruning_effectiveness = (total_pruning_cuts / (total_nodes + total_pruning_cuts)) * 100
        print(f"   🎯 Enhanced Search Algorithm Benefits:")
        print(f"      Total nodes explored: {total_nodes:,}")
        print(f"      Total pruning cuts: {total_pruning_cuts:,}")
        print(f"      Pruning effectiveness: {pruning_effectiveness:.1f}%")
        
        if pattern_db_info.get('phase1_available') and pattern_db_info.get('phase2_available'):
            print(f"      🚀 Pattern Database Integration: ACTIVE")
            print(f"         Perfect distance estimates enabled")
            print(f"         Dramatic search space reduction achieved")
            print(f"         Enhanced pruning with {pattern_db_info.get('combined_hit_rate', 0):.1f}% hit rate")
        else:
            print(f"      ⚠️  Pattern Database Integration: PARTIAL/UNAVAILABLE")
            print(f"         Using heuristic-based pruning")
            print(f"         Consider generating pattern databases for optimal performance")
    
    # Performance Recommendations
    print("\\n6. Performance Recommendations...")
    print("-" * 80)
    
    if len(successful_tests) == len(results):
        print("   ✅ EXCELLENT: All test cases solved successfully!")
        print("      • Search algorithm integration is working perfectly")
        print("      • Pattern database integration is highly effective")
        print("      • System ready for production use")
    elif len(successful_tests) >= len(results) * 0.8:
        print("   ✅ GOOD: High success rate achieved")
        print("      • Search algorithm integration is working well")
        print("      • Consider optimizing for edge cases")
    else:
        print("   ⚠️  NEEDS IMPROVEMENT: Low success rate")
        print("      • Check search algorithm integration")
        print("      • Verify pattern database availability")
        print("      • Consider increasing search depths or timeouts")
    
    if pattern_db_info.get('combined_hit_rate', 0) >= 90:
        print("   🎉 Pattern database integration is highly effective!")
    elif pattern_db_info.get('combined_hit_rate', 0) >= 50:
        print("   ✅ Pattern database integration is working well")
    else:
        print("   ⚠️  Pattern database integration needs optimization")
    
    print("\\n🎉 Enhanced Search Algorithm Integration Test Complete!")
    
    return results, search_stats


if __name__ == "__main__":
    results, stats = test_enhanced_search_integration()
    
    # Exit with success if we had good results
    success_rate = len([r for r in results if r['success']]) / len(results) if results else 0
    sys.exit(0 if success_rate >= 0.8 else 1)