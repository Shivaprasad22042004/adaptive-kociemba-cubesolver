"""
Utility Functions and Helper Classes for Kociemba Cube Solver

This module provides utility functions, helper classes, and common functionality
used throughout the Kociemba cube solver implementation.

Functions:
    validate_move_sequence: Validate a sequence of moves
    optimize_move_sequence: Optimize a move sequence by removing redundancies
    format_solve_time: Format solve time for display
    calculate_move_efficiency: Calculate efficiency metrics for a solution
    generate_test_scrambles: Generate test scrambles for validation

Classes:
    SolutionOptimizer: Optimize move sequences
    PerformanceTracker: Track and analyze performance metrics
    CubeValidator: Comprehensive cube state validation
"""

import time
import random
from typing import List, Optional, Dict, Any, Tuple, Set
from dataclasses import dataclass
from src.cube_state import CubeState
from src.move_parser import MoveParser


@dataclass
class PerformanceMetrics:
    """
    Performance metrics for solver operations.
    
    Attributes:
        solve_time: Time taken for the solve operation (seconds)
        nodes_searched: Number of search nodes explored
        solution_length: Number of moves in the solution
        phase1_time: Time taken for Phase 1 (seconds)
        phase2_time: Time taken for Phase 2 (seconds)
        cache_hit_rate: Cache hit rate percentage (0-100)
        memory_usage: Estimated memory usage (bytes)
    """
    solve_time: float
    nodes_searched: int
    solution_length: int
    phase1_time: float
    phase2_time: float
    cache_hit_rate: float
    memory_usage: int


def validate_move_sequence(moves: List[str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a sequence of moves for correctness.
    
    This function checks that all moves in a sequence are valid according to
    standard Rubik's cube notation and that the sequence doesn't contain
    obvious errors or inconsistencies.
    
    Args:
        moves: List of move strings to validate
        
    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
        
    Example:
        >>> is_valid, error = validate_move_sequence(["R", "U", "R'", "U'"])
        >>> if is_valid:
        ...     print("Valid move sequence")
        ... else:
        ...     print(f"Invalid: {error}")
    """
    if not moves:
        return True, None
    
    parser = MoveParser()
    
    for i, move in enumerate(moves):
        if not isinstance(move, str):
            return False, f"Move {i+1} is not a string: {move}"
        
        if not parser.is_valid_move(move):
            return False, f"Invalid move at position {i+1}: '{move}'"
    
    # Check for obvious redundancies (optional warning)
    redundancies = _find_move_redundancies(moves)
    if redundancies:
        # This is a warning, not an error
        pass
    
    return True, None


def optimize_move_sequence(moves: List[str]) -> List[str]:
    """
    Optimize a move sequence by removing redundancies and cancellations.
    
    This function applies various optimization techniques to reduce the length
    of a move sequence while maintaining the same final cube state.
    
    Args:
        moves: List of moves to optimize
        
    Returns:
        Optimized list of moves
        
    Example:
        >>> original = ["R", "R", "R", "R"]  # Four R moves = no change
        >>> optimized = optimize_move_sequence(original)
        >>> print(optimized)  # []
        >>> 
        >>> original = ["R", "R'"]  # R followed by R' = no change
        >>> optimized = optimize_move_sequence(original)
        >>> print(optimized)  # []
    """
    if not moves:
        return []
    
    optimizer = SolutionOptimizer()
    return optimizer.optimize(moves)


def format_solve_time(seconds: float) -> str:
    """
    Format solve time for human-readable display.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted time string
        
    Example:
        >>> format_solve_time(0.123)
        '0.123s'
        >>> format_solve_time(1.5)
        '1.500s'
        >>> format_solve_time(65.2)
        '1m 5.200s'
    """
    if seconds < 60:
        return f"{seconds:.3f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.3f}s"
    else:
        hours = int(seconds // 3600)
        remaining_minutes = int((seconds % 3600) // 60)
        remaining_seconds = seconds % 60
        return f"{hours}h {remaining_minutes}m {remaining_seconds:.3f}s"


def calculate_move_efficiency(solution: List[str], scramble_length: int) -> Dict[str, float]:
    """
    Calculate efficiency metrics for a solution.
    
    Args:
        solution: List of solution moves
        scramble_length: Length of the original scramble
        
    Returns:
        Dictionary with efficiency metrics
        
    Example:
        >>> metrics = calculate_move_efficiency(["R", "U", "R'"], 5)
        >>> print(f"Efficiency: {metrics['efficiency']:.2f}")
        >>> print(f"Compression ratio: {metrics['compression_ratio']:.2f}")
    """
    solution_length = len(solution)
    
    # Basic efficiency metrics
    efficiency = scramble_length / solution_length if solution_length > 0 else 0
    compression_ratio = solution_length / scramble_length if scramble_length > 0 else float('inf')
    
    # Move type analysis
    face_moves = sum(1 for move in solution if len(move) == 1)
    prime_moves = sum(1 for move in solution if move.endswith("'"))
    double_moves = sum(1 for move in solution if move.endswith("2"))
    
    return {
        'solution_length': solution_length,
        'scramble_length': scramble_length,
        'efficiency': efficiency,
        'compression_ratio': compression_ratio,
        'face_moves': face_moves,
        'prime_moves': prime_moves,
        'double_moves': double_moves,
        'move_diversity': len(set(move[0] for move in solution))  # Number of different faces used
    }


def generate_test_scrambles(count: int, min_length: int = 5, max_length: int = 20, 
                          seed: Optional[int] = None) -> List[Tuple[List[str], CubeState]]:
    """
    Generate test scrambles for validation and benchmarking.
    
    Args:
        count: Number of scrambles to generate
        min_length: Minimum scramble length
        max_length: Maximum scramble length
        seed: Random seed for reproducible results
        
    Returns:
        List of (scramble_moves, cube_state) tuples
        
    Example:
        >>> scrambles = generate_test_scrambles(5, min_length=10, max_length=15, seed=42)
        >>> for i, (moves, cube) in enumerate(scrambles):
        ...     print(f"Scramble {i+1}: {' '.join(moves)}")
    """
    if seed is not None:
        random.seed(seed)
    
    scrambles = []
    
    for i in range(count):
        length = random.randint(min_length, max_length)
        cube, moves = CubeState.create_scrambled_cube(length, seed=seed + i if seed else None)
        scrambles.append((moves, cube))
    
    return scrambles


class SolutionOptimizer:
    """
    Optimize move sequences by removing redundancies and cancellations.
    
    This class provides methods to optimize move sequences while preserving
    the final cube state. It can remove cancellations, combine moves, and
    apply other optimization techniques.
    """
    
    def __init__(self):
        """Initialize the solution optimizer."""
        self.move_parser = MoveParser()
    
    def optimize(self, moves: List[str]) -> List[str]:
        """
        Optimize a move sequence.
        
        Args:
            moves: List of moves to optimize
            
        Returns:
            Optimized list of moves
        """
        if not moves:
            return []
        
        # Apply multiple optimization passes
        optimized = moves.copy()
        
        # Pass 1: Remove immediate cancellations (R R' -> nothing)
        optimized = self._remove_cancellations(optimized)
        
        # Pass 2: Combine same-face moves (R R -> R2, R R R -> R')
        optimized = self._combine_same_face_moves(optimized)
        
        # Pass 3: Remove cancellations again after combining
        optimized = self._remove_cancellations(optimized)
        
        # Pass 4: Remove identity sequences (R R R R -> nothing)
        optimized = self._remove_identity_sequences(optimized)
        
        return optimized
    
    def _remove_cancellations(self, moves: List[str]) -> List[str]:
        """Remove immediate move cancellations."""
        result = []
        i = 0
        
        while i < len(moves):
            if i + 1 < len(moves) and self._moves_cancel(moves[i], moves[i + 1]):
                # Skip both moves
                i += 2
            else:
                result.append(moves[i])
                i += 1
        
        return result
    
    def _combine_same_face_moves(self, moves: List[str]) -> List[str]:
        """Combine consecutive moves of the same face."""
        if not moves:
            return []
        
        result = []
        current_face = None
        current_count = 0
        
        for move in moves:
            face = move[0]
            
            if face == current_face:
                # Same face, add to count
                if move.endswith("'"):
                    current_count -= 1
                elif move.endswith("2"):
                    current_count += 2
                else:
                    current_count += 1
            else:
                # Different face, finalize previous face
                if current_face is not None:
                    combined_move = self._count_to_move(current_face, current_count)
                    if combined_move:
                        result.append(combined_move)
                
                # Start new face
                current_face = face
                if move.endswith("'"):
                    current_count = -1
                elif move.endswith("2"):
                    current_count = 2
                else:
                    current_count = 1
        
        # Finalize last face
        if current_face is not None:
            combined_move = self._count_to_move(current_face, current_count)
            if combined_move:
                result.append(combined_move)
        
        return result
    
    def _remove_identity_sequences(self, moves: List[str]) -> List[str]:
        """Remove sequences that result in no change."""
        # This is a simplified version - a full implementation would
        # need to track the actual cube state
        return moves
    
    def _moves_cancel(self, move1: str, move2: str) -> bool:
        """Check if two consecutive moves cancel each other."""
        if move1[0] != move2[0]:  # Different faces
            return False
        
        # Same face - check if they cancel
        if move1 == move2:
            return False  # Same move doesn't cancel
        
        # Check specific cancellation patterns
        if (move1.endswith("'") and move2 == move1[0]) or (move1 == move2[0] and move2.endswith("'")):
            return True  # R and R' cancel
        
        return False
    
    def _count_to_move(self, face: str, count: int) -> Optional[str]:
        """Convert a face and count to a move string."""
        count = count % 4  # Normalize to 0-3
        
        if count == 0:
            return None  # No move needed
        elif count == 1:
            return face
        elif count == 2:
            return face + "2"
        elif count == 3:
            return face + "'"
        
        return None


class PerformanceTracker:
    """
    Track and analyze performance metrics for solver operations.
    
    This class collects performance data from solver operations and provides
    analysis and reporting capabilities.
    """
    
    def __init__(self):
        """Initialize the performance tracker."""
        self.metrics_history: List[PerformanceMetrics] = []
        self.start_time = time.time()
    
    def record_solve(self, solve_time: float, nodes_searched: int, solution_length: int,
                    phase1_time: float = 0.0, phase2_time: float = 0.0,
                    cache_hit_rate: float = 0.0, memory_usage: int = 0) -> None:
        """
        Record performance metrics for a solve operation.
        
        Args:
            solve_time: Total solve time in seconds
            nodes_searched: Number of search nodes explored
            solution_length: Length of the solution
            phase1_time: Time spent in Phase 1
            phase2_time: Time spent in Phase 2
            cache_hit_rate: Cache hit rate percentage
            memory_usage: Estimated memory usage in bytes
        """
        metrics = PerformanceMetrics(
            solve_time=solve_time,
            nodes_searched=nodes_searched,
            solution_length=solution_length,
            phase1_time=phase1_time,
            phase2_time=phase2_time,
            cache_hit_rate=cache_hit_rate,
            memory_usage=memory_usage
        )
        
        self.metrics_history.append(metrics)
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """
        Get summary statistics for all recorded metrics.
        
        Returns:
            Dictionary with summary statistics
        """
        if not self.metrics_history:
            return {}
        
        solve_times = [m.solve_time for m in self.metrics_history]
        nodes_searched = [m.nodes_searched for m in self.metrics_history]
        solution_lengths = [m.solution_length for m in self.metrics_history]
        
        return {
            'total_solves': len(self.metrics_history),
            'average_solve_time': sum(solve_times) / len(solve_times),
            'min_solve_time': min(solve_times),
            'max_solve_time': max(solve_times),
            'average_nodes_searched': sum(nodes_searched) / len(nodes_searched),
            'average_solution_length': sum(solution_lengths) / len(solution_lengths),
            'total_runtime': time.time() - self.start_time
        }
    
    def clear_history(self) -> None:
        """Clear all recorded metrics."""
        self.metrics_history.clear()
        self.start_time = time.time()


class CubeValidator:
    """
    Comprehensive cube state validation.
    
    This class provides detailed validation of cube states, including
    physical consistency checks and solvability analysis.
    """
    
    def __init__(self):
        """Initialize the cube validator."""
        pass
    
    def validate_comprehensive(self, cube: CubeState) -> Dict[str, Any]:
        """
        Perform comprehensive validation of a cube state.
        
        Args:
            cube: Cube state to validate
            
        Returns:
            Dictionary with detailed validation results
        """
        results = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'details': {}
        }
        
        # Basic validation
        try:
            basic_valid = cube.validate()
            results['details']['basic_validation'] = basic_valid
            
            if not basic_valid:
                results['is_valid'] = False
                results['errors'].append("Basic cube validation failed")
        except Exception as e:
            results['is_valid'] = False
            results['errors'].append(f"Basic validation error: {e}")
        
        # Additional checks can be added here
        # - Piece count validation
        # - Orientation parity checks
        # - Permutation parity checks
        # - Physical possibility checks
        
        return results
    
    def is_solvable(self, cube: CubeState) -> bool:
        """
        Check if a cube state is theoretically solvable.
        
        Args:
            cube: Cube state to check
            
        Returns:
            True if solvable, False otherwise
        """
        # This is a simplified check - a full implementation would
        # check permutation and orientation parity
        return cube.validate()


class SearchDebugger:
    """
    Debugging utilities for search algorithm analysis.
    
    This class provides tools for analyzing search behavior, tracking
    search paths, and debugging search algorithm performance.
    """
    
    def __init__(self):
        """Initialize the search debugger."""
        self.search_traces: List[Dict[str, Any]] = []
        self.enabled = False
    
    def enable_tracing(self) -> None:
        """Enable search tracing for debugging."""
        self.enabled = True
        self.search_traces.clear()
    
    def disable_tracing(self) -> None:
        """Disable search tracing."""
        self.enabled = False
    
    def trace_search_step(self, depth: int, move: str, cube_state: CubeState, 
                         heuristic_value: int, is_pruned: bool = False) -> None:
        """
        Record a search step for debugging analysis.
        
        Args:
            depth: Current search depth
            move: Move being applied
            cube_state: Current cube state
            heuristic_value: Heuristic estimate for this position
            is_pruned: Whether this branch was pruned
        """
        if not self.enabled:
            return
        
        trace_entry = {
            'depth': depth,
            'move': move,
            'cube_hash': hash(str(cube_state.state.tobytes())),
            'heuristic_value': heuristic_value,
            'is_pruned': is_pruned,
            'timestamp': time.time()
        }
        
        self.search_traces.append(trace_entry)
    
    def analyze_search_efficiency(self) -> Dict[str, Any]:
        """
        Analyze search efficiency from collected traces.
        
        Returns:
            Dictionary with search efficiency analysis
        """
        if not self.search_traces:
            return {'error': 'No search traces available'}
        
        total_steps = len(self.search_traces)
        pruned_steps = sum(1 for trace in self.search_traces if trace['is_pruned'])
        
        depth_distribution = {}
        for trace in self.search_traces:
            depth = trace['depth']
            depth_distribution[depth] = depth_distribution.get(depth, 0) + 1
        
        return {
            'total_search_steps': total_steps,
            'pruned_steps': pruned_steps,
            'pruning_rate': pruned_steps / total_steps * 100 if total_steps > 0 else 0,
            'depth_distribution': depth_distribution,
            'max_depth_reached': max(trace['depth'] for trace in self.search_traces),
            'average_heuristic': sum(trace['heuristic_value'] for trace in self.search_traces) / total_steps
        }
    
    def get_search_path_to_solution(self) -> List[str]:
        """
        Extract the search path that led to the solution.
        
        Returns:
            List of moves in the solution path
        """
        # This is a simplified version - a full implementation would
        # track the actual solution path through the search tree
        solution_moves = []
        for trace in self.search_traces:
            if not trace['is_pruned'] and trace['heuristic_value'] == 0:
                solution_moves.append(trace['move'])
        
        return solution_moves
    
    def export_search_trace(self, filename: str) -> bool:
        """
        Export search trace to a file for detailed analysis.
        
        Args:
            filename: Output filename for the trace data
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            import json
            
            with open(filename, 'w') as f:
                json.dump(self.search_traces, f, indent=2)
            
            return True
        except Exception:
            return False


class ExampleCubeGenerator:
    """
    Generate example cubes for testing and demonstration purposes.
    
    This class provides methods to create various types of cube states
    for testing different aspects of the solver.
    """
    
    def __init__(self):
        """Initialize the example cube generator."""
        self.move_parser = MoveParser()
    
    def generate_pattern_cubes(self) -> Dict[str, Tuple[CubeState, List[str]]]:
        """
        Generate cubes with well-known patterns.
        
        Returns:
            Dictionary mapping pattern names to (cube_state, moves_to_create) tuples
        """
        patterns = {}
        
        # Superflip pattern (all edges flipped)
        superflip_moves = [
            "R", "L", "U2", "F", "U'", "D", "R2", "F2", "L", "D'", 
            "B2", "R2", "U", "F2", "U", "R2", "U", "B2", "L2", "F2"
        ]
        cube = CubeState()
        cube.apply_move_sequence(superflip_moves)
        patterns['superflip'] = (cube, superflip_moves)
        
        # Checkerboard pattern
        checkerboard_moves = ["R2", "L2", "U2", "D2", "F2", "B2"]
        cube = CubeState()
        cube.apply_move_sequence(checkerboard_moves)
        patterns['checkerboard'] = (cube, checkerboard_moves)
        
        # Four spots pattern
        four_spots_moves = ["F", "R", "U", "R'", "U'", "F'", "f", "R", "U", "R'", "U'", "f'"]
        cube = CubeState()
        cube.apply_move_sequence(four_spots_moves)
        patterns['four_spots'] = (cube, four_spots_moves)
        
        # Six spots pattern
        six_spots_moves = ["R", "U2", "R2", "F", "R", "F'", "U2", "R'", "F", "R", "F'"]
        cube = CubeState()
        cube.apply_move_sequence(six_spots_moves)
        patterns['six_spots'] = (cube, six_spots_moves)
        
        return patterns
    
    def generate_difficulty_test_cubes(self, count: int = 10, seed: Optional[int] = None) -> List[Tuple[CubeState, List[str], str]]:
        """
        Generate cubes of varying difficulty levels for testing.
        
        Args:
            count: Number of cubes to generate per difficulty level
            seed: Random seed for reproducible results
            
        Returns:
            List of (cube_state, scramble_moves, difficulty_level) tuples
        """
        if seed is not None:
            random.seed(seed)
        
        test_cubes = []
        
        # Easy cubes (1-5 moves)
        for i in range(count):
            length = random.randint(1, 5)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + i if seed else None)
            test_cubes.append((cube, moves, 'easy'))
        
        # Medium cubes (6-12 moves)
        for i in range(count):
            length = random.randint(6, 12)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + count + i if seed else None)
            test_cubes.append((cube, moves, 'medium'))
        
        # Hard cubes (13-20 moves)
        for i in range(count):
            length = random.randint(13, 20)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + 2*count + i if seed else None)
            test_cubes.append((cube, moves, 'hard'))
        
        return test_cubes
    
    def generate_edge_case_cubes(self) -> Dict[str, Tuple[CubeState, str]]:
        """
        Generate edge case cubes for comprehensive testing.
        
        Returns:
            Dictionary mapping case names to (cube_state, description) tuples
        """
        edge_cases = {}
        
        # Already solved cube
        solved_cube = CubeState()
        edge_cases['solved'] = (solved_cube, "Already solved cube")
        
        # Single move scrambles for each face
        for face in ['R', 'L', 'U', 'D', 'F', 'B']:
            cube = CubeState()
            cube.apply_move(face)
            edge_cases[f'single_{face.lower()}'] = (cube, f"Single {face} move")
        
        # Two-move combinations that might be tricky
        tricky_combinations = [
            (['R', 'U'], "R U combination"),
            (['R', 'F'], "R F combination"),
            (['U', 'F'], "U F combination"),
            (['R2', 'U2'], "Double move combination"),
        ]
        
        for moves, description in tricky_combinations:
            cube = CubeState()
            cube.apply_move_sequence(moves)
            case_name = '_'.join(moves).lower().replace("'", "p").replace("2", "2")
            edge_cases[case_name] = (cube, description)
        
        return edge_cases
    
    def generate_benchmark_suite(self, seed: Optional[int] = None) -> Dict[str, List[Tuple[CubeState, List[str]]]]:
        """
        Generate a comprehensive benchmark suite for performance testing.
        
        Args:
            seed: Random seed for reproducible results
            
        Returns:
            Dictionary mapping test categories to lists of (cube_state, scramble_moves) tuples
        """
        if seed is not None:
            random.seed(seed)
        
        benchmark_suite = {}
        
        # Quick tests (1-3 moves, should solve very fast)
        quick_tests = []
        for i in range(20):
            length = random.randint(1, 3)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + i if seed else None)
            quick_tests.append((cube, moves))
        benchmark_suite['quick'] = quick_tests
        
        # Standard tests (10-15 moves, typical scrambles)
        standard_tests = []
        for i in range(50):
            length = random.randint(10, 15)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + 100 + i if seed else None)
            standard_tests.append((cube, moves))
        benchmark_suite['standard'] = standard_tests
        
        # Challenge tests (18-25 moves, harder scrambles)
        challenge_tests = []
        for i in range(20):
            length = random.randint(18, 25)
            cube, moves = CubeState.create_scrambled_cube(length, seed=seed + 200 + i if seed else None)
            challenge_tests.append((cube, moves))
        benchmark_suite['challenge'] = challenge_tests
        
        # Pattern tests (known patterns)
        pattern_cubes = self.generate_pattern_cubes()
        pattern_tests = [(cube, moves) for cube, moves in pattern_cubes.values()]
        benchmark_suite['patterns'] = pattern_tests
        
        return benchmark_suite


class MemoryProfiler:
    """
    Memory usage profiling utilities for performance analysis.
    
    This class provides tools to monitor memory usage during solver operations.
    """
    
    def __init__(self):
        """Initialize the memory profiler."""
        self.snapshots: List[Dict[str, Any]] = []
        self.enabled = False
    
    def enable_profiling(self) -> None:
        """Enable memory profiling."""
        self.enabled = True
        self.snapshots.clear()
    
    def disable_profiling(self) -> None:
        """Disable memory profiling."""
        self.enabled = False
    
    def take_snapshot(self, label: str) -> None:
        """
        Take a memory usage snapshot.
        
        Args:
            label: Description of this snapshot point
        """
        if not self.enabled:
            return
        
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            memory_info = process.memory_info()
            
            snapshot = {
                'label': label,
                'timestamp': time.time(),
                'rss_mb': memory_info.rss / 1024 / 1024,  # Resident Set Size in MB
                'vms_mb': memory_info.vms / 1024 / 1024,  # Virtual Memory Size in MB
            }
            
            self.snapshots.append(snapshot)
            
        except ImportError:
            # psutil not available, use basic memory tracking
            snapshot = {
                'label': label,
                'timestamp': time.time(),
                'rss_mb': 0,  # Not available without psutil
                'vms_mb': 0,
            }
            
            self.snapshots.append(snapshot)
    
    def get_memory_report(self) -> Dict[str, Any]:
        """
        Generate a memory usage report from collected snapshots.
        
        Returns:
            Dictionary with memory usage analysis
        """
        if not self.snapshots:
            return {'error': 'No memory snapshots available'}
        
        peak_rss = max(snapshot['rss_mb'] for snapshot in self.snapshots)
        peak_vms = max(snapshot['vms_mb'] for snapshot in self.snapshots)
        
        memory_growth = []
        if len(self.snapshots) > 1:
            for i in range(1, len(self.snapshots)):
                growth = self.snapshots[i]['rss_mb'] - self.snapshots[i-1]['rss_mb']
                memory_growth.append({
                    'from': self.snapshots[i-1]['label'],
                    'to': self.snapshots[i]['label'],
                    'growth_mb': growth
                })
        
        return {
            'total_snapshots': len(self.snapshots),
            'peak_rss_mb': peak_rss,
            'peak_vms_mb': peak_vms,
            'memory_growth': memory_growth,
            'snapshots': self.snapshots
        }


def create_comprehensive_test_suite() -> Dict[str, Any]:
    """
    Create a comprehensive test suite for the Kociemba solver.
    
    This function generates a complete test suite including various cube
    states, expected behaviors, and performance benchmarks.
    
    Returns:
        Dictionary containing the complete test suite
    """
    generator = ExampleCubeGenerator()
    
    test_suite = {
        'metadata': {
            'created_at': time.time(),
            'version': '1.0',
            'description': 'Comprehensive Kociemba solver test suite'
        },
        'pattern_cubes': generator.generate_pattern_cubes(),
        'difficulty_tests': generator.generate_difficulty_test_cubes(count=5, seed=42),
        'edge_cases': generator.generate_edge_case_cubes(),
        'benchmark_suite': generator.generate_benchmark_suite(seed=42),
        'validation_tests': _create_validation_test_cases()
    }
    
    return test_suite


def _create_validation_test_cases() -> List[Dict[str, Any]]:
    """
    Create test cases for cube state validation.
    
    Returns:
        List of validation test case dictionaries
    """
    test_cases = []
    
    # Valid cube states
    valid_cases = [
        {
            'name': 'solved_cube',
            'cube': CubeState(),
            'expected_valid': True,
            'description': 'Standard solved cube'
        }
    ]
    
    # Add some scrambled cubes that should be valid
    for i in range(5):
        cube, moves = CubeState.create_scrambled_cube(10, seed=100 + i)
        valid_cases.append({
            'name': f'scrambled_cube_{i+1}',
            'cube': cube,
            'expected_valid': True,
            'description': f'Scrambled cube with moves: {" ".join(moves)}'
        })
    
    test_cases.extend(valid_cases)
    
    return test_cases


def _find_move_redundancies(moves: List[str]) -> List[str]:
    """
    Find obvious redundancies in a move sequence.
    
    Args:
        moves: List of moves to analyze
        
    Returns:
        List of redundancy descriptions
    """
    redundancies = []
    
    # Look for immediate cancellations
    for i in range(len(moves) - 1):
        if moves[i][0] == moves[i + 1][0]:
            if (moves[i].endswith("'") and moves[i + 1] == moves[i][0]) or \
               (moves[i] == moves[i + 1][0] and moves[i + 1].endswith("'")):
                redundancies.append(f"Cancellation at positions {i+1}-{i+2}: {moves[i]} {moves[i+1]}")
    
    # Look for four-move cycles
    for i in range(len(moves) - 3):
        if all(moves[i + j] == moves[i] for j in range(4)):
            redundancies.append(f"Four-move cycle at position {i+1}: {moves[i]} repeated 4 times")
    
    return redundancies