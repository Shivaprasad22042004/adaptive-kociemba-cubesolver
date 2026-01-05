#!/usr/bin/env python3

"""
Examples demonstrating the utility functions and helper classes.

This script shows how to use the various utility functions and helper classes
provided in the utils module for debugging, performance monitoring, and testing.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.utils import (
    validate_move_sequence, optimize_move_sequence, format_solve_time,
    calculate_move_efficiency, generate_test_scrambles, SolutionOptimizer,
    PerformanceTracker, CubeValidator, SearchDebugger, ExampleCubeGenerator,
    MemoryProfiler, create_comprehensive_test_suite
)
from src.cube_state import CubeState
from src.solver import KociembaSolver


def demo_move_validation():
    """Demonstrate move sequence validation."""
    print("🔍 MOVE SEQUENCE VALIDATION DEMO")
    print("=" * 50)
    
    test_sequences = [
        ["R", "U", "R'", "U'"],  # Valid sequence
        ["R", "U", "X", "Y"],    # Invalid moves
        ["F", "R", "U'", "R'", "F'"],  # Valid sequence
        [],  # Empty sequence
        ["R", "R'"],  # Canceling moves
    ]
    
    for i, sequence in enumerate(test_sequences, 1):
        print(f"\nTest {i}: {sequence}")
        is_valid, error = validate_move_sequence(sequence)
        
        if is_valid:
            print(f"  ✅ Valid sequence")
        else:
            print(f"  ❌ Invalid: {error}")


def demo_move_optimization():
    """Demonstrate move sequence optimization."""
    print("\n🔧 MOVE SEQUENCE OPTIMIZATION DEMO")
    print("=" * 50)
    
    test_sequences = [
        ["R", "R", "R", "R"],  # Four R moves = identity
        ["R", "R'"],           # Canceling moves
        ["R", "R", "U", "U'"], # Mixed redundancies
        ["F", "R", "U'", "R'", "F'"],  # Already optimal
        ["R", "R2", "R'"],     # Combines to R2
    ]
    
    optimizer = SolutionOptimizer()
    
    for i, sequence in enumerate(test_sequences, 1):
        print(f"\nTest {i}:")
        print(f"  Original:  {' '.join(sequence) if sequence else 'empty'}")
        
        optimized = optimizer.optimize(sequence)
        print(f"  Optimized: {' '.join(optimized) if optimized else 'empty'}")
        
        if len(optimized) < len(sequence):
            print(f"  💡 Reduced from {len(sequence)} to {len(optimized)} moves")
        elif len(optimized) == len(sequence):
            print(f"  ✅ Already optimal")


def demo_performance_tracking():
    """Demonstrate performance tracking."""
    print("\n📊 PERFORMANCE TRACKING DEMO")
    print("=" * 50)
    
    tracker = PerformanceTracker()
    
    # Simulate some solve operations
    import time
    import random
    
    print("Simulating solve operations...")
    
    for i in range(5):
        # Simulate solve metrics
        solve_time = random.uniform(0.1, 2.0)
        nodes_searched = random.randint(100, 5000)
        solution_length = random.randint(15, 25)
        phase1_time = solve_time * random.uniform(0.3, 0.7)
        phase2_time = solve_time - phase1_time
        cache_hit_rate = random.uniform(10, 90)
        
        tracker.record_solve(
            solve_time, nodes_searched, solution_length,
            phase1_time, phase2_time, cache_hit_rate
        )
        
        print(f"  Solve {i+1}: {solve_time:.3f}s, {nodes_searched} nodes, {solution_length} moves")
    
    # Get summary statistics
    stats = tracker.get_summary_stats()
    print(f"\n📈 Summary Statistics:")
    print(f"  Total solves: {stats['total_solves']}")
    print(f"  Average solve time: {stats['average_solve_time']:.3f}s")
    print(f"  Average nodes searched: {stats['average_nodes_searched']:.0f}")
    print(f"  Average solution length: {stats['average_solution_length']:.1f}")


def demo_cube_validation():
    """Demonstrate cube state validation."""
    print("\n🔍 CUBE STATE VALIDATION DEMO")
    print("=" * 50)
    
    validator = CubeValidator()
    
    # Test with solved cube
    solved_cube = CubeState()
    print("Testing solved cube:")
    result = validator.validate_comprehensive(solved_cube)
    print(f"  Valid: {result['is_valid']}")
    if result['errors']:
        print(f"  Errors: {result['errors']}")
    
    # Test with scrambled cube
    scrambled_cube, moves = CubeState.create_scrambled_cube(10, seed=42)
    print(f"\nTesting scrambled cube ({' '.join(moves)}):")
    result = validator.validate_comprehensive(scrambled_cube)
    print(f"  Valid: {result['is_valid']}")
    print(f"  Solvable: {validator.is_solvable(scrambled_cube)}")


def demo_example_generators():
    """Demonstrate example cube generators."""
    print("\n🎲 EXAMPLE CUBE GENERATORS DEMO")
    print("=" * 50)
    
    generator = ExampleCubeGenerator()
    
    # Generate pattern cubes
    print("Pattern cubes:")
    patterns = generator.generate_pattern_cubes()
    for name, (cube, moves) in patterns.items():
        print(f"  {name}: {len(moves)} moves")
    
    # Generate difficulty test cubes
    print(f"\nDifficulty test cubes:")
    difficulty_cubes = generator.generate_difficulty_test_cubes(count=2, seed=42)
    for cube, moves, difficulty in difficulty_cubes:
        print(f"  {difficulty}: {len(moves)} moves")
    
    # Generate edge cases
    print(f"\nEdge case cubes:")
    edge_cases = generator.generate_edge_case_cubes()
    for name, (cube, description) in edge_cases.items():
        print(f"  {name}: {description}")


def demo_search_debugging():
    """Demonstrate search debugging utilities."""
    print("\n🐛 SEARCH DEBUGGING DEMO")
    print("=" * 50)
    
    debugger = SearchDebugger()
    debugger.enable_tracing()
    
    # Simulate some search steps
    cube = CubeState()
    cube.apply_move("R")
    
    print("Simulating search trace...")
    
    # Simulate search steps
    moves = ["U", "R'", "U'", "R"]
    for i, move in enumerate(moves):
        heuristic = max(0, 4 - i)  # Decreasing heuristic
        is_pruned = i == 2  # Prune one step
        
        debugger.trace_search_step(i + 1, move, cube, heuristic, is_pruned)
        cube.apply_move(move)
    
    # Analyze search efficiency
    analysis = debugger.analyze_search_efficiency()
    print(f"Search analysis:")
    print(f"  Total steps: {analysis['total_search_steps']}")
    print(f"  Pruned steps: {analysis['pruned_steps']}")
    print(f"  Pruning rate: {analysis['pruning_rate']:.1f}%")
    print(f"  Max depth: {analysis['max_depth_reached']}")


def demo_memory_profiling():
    """Demonstrate memory profiling."""
    print("\n💾 MEMORY PROFILING DEMO")
    print("=" * 50)
    
    profiler = MemoryProfiler()
    profiler.enable_profiling()
    
    print("Taking memory snapshots...")
    
    # Take snapshots at different points
    profiler.take_snapshot("startup")
    
    # Create some data structures
    cubes = []
    for i in range(100):
        cube, _ = CubeState.create_scrambled_cube(10)
        cubes.append(cube)
    
    profiler.take_snapshot("after_creating_cubes")
    
    # Clear data
    cubes.clear()
    
    profiler.take_snapshot("after_cleanup")
    
    # Generate memory report
    report = profiler.get_memory_report()
    if 'error' not in report:
        print(f"Memory report:")
        print(f"  Total snapshots: {report['total_snapshots']}")
        print(f"  Peak RSS: {report['peak_rss_mb']:.2f} MB")
        print(f"  Peak VMS: {report['peak_vms_mb']:.2f} MB")
        
        if report['memory_growth']:
            print(f"  Memory growth:")
            for growth in report['memory_growth']:
                print(f"    {growth['from']} -> {growth['to']}: {growth['growth_mb']:+.2f} MB")
    else:
        print(f"Memory profiling not available: {report['error']}")


def demo_comprehensive_test_suite():
    """Demonstrate comprehensive test suite creation."""
    print("\n🧪 COMPREHENSIVE TEST SUITE DEMO")
    print("=" * 50)
    
    print("Creating comprehensive test suite...")
    test_suite = create_comprehensive_test_suite()
    
    print(f"Test suite created:")
    print(f"  Version: {test_suite['metadata']['version']}")
    print(f"  Pattern cubes: {len(test_suite['pattern_cubes'])}")
    print(f"  Difficulty tests: {len(test_suite['difficulty_tests'])}")
    print(f"  Edge cases: {len(test_suite['edge_cases'])}")
    print(f"  Validation tests: {len(test_suite['validation_tests'])}")
    
    benchmark_suite = test_suite['benchmark_suite']
    print(f"  Benchmark suite:")
    for category, tests in benchmark_suite.items():
        print(f"    {category}: {len(tests)} tests")


def demo_efficiency_calculation():
    """Demonstrate solution efficiency calculation."""
    print("\n⚡ SOLUTION EFFICIENCY DEMO")
    print("=" * 50)
    
    test_cases = [
        (["R", "U", "R'", "U'"], 10, "Simple solution"),
        (["R", "R2", "R'"], 5, "Redundant solution"),
        (["F", "R", "U'", "R'", "F'"], 8, "Efficient solution"),
    ]
    
    for solution, scramble_length, description in test_cases:
        print(f"\n{description}:")
        print(f"  Solution: {' '.join(solution)}")
        print(f"  Scramble length: {scramble_length}")
        
        metrics = calculate_move_efficiency(solution, scramble_length)
        print(f"  Efficiency: {metrics['efficiency']:.2f}")
        print(f"  Compression ratio: {metrics['compression_ratio']:.2f}")
        print(f"  Move diversity: {metrics['move_diversity']}")
        print(f"  Face moves: {metrics['face_moves']}")
        print(f"  Prime moves: {metrics['prime_moves']}")
        print(f"  Double moves: {metrics['double_moves']}")


def main():
    """Run all utility demonstrations."""
    print("🛠️  KOCIEMBA SOLVER UTILITIES DEMONSTRATION")
    print("=" * 70)
    
    demos = [
        demo_move_validation,
        demo_move_optimization,
        demo_performance_tracking,
        demo_cube_validation,
        demo_example_generators,
        demo_search_debugging,
        demo_memory_profiling,
        demo_comprehensive_test_suite,
        demo_efficiency_calculation,
    ]
    
    for demo in demos:
        try:
            demo()
        except Exception as e:
            print(f"\n❌ Error in {demo.__name__}: {e}")
        
        print()  # Add spacing between demos
    
    print("🎉 All utility demonstrations completed!")


if __name__ == '__main__':
    main()