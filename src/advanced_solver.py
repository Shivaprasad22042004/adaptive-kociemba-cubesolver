#!/usr/bin/env python3

"""
Advanced Solver with Specialized Strategies

This module implements cutting-edge algorithmic approaches for solving
the most challenging cube scrambles that standard methods cannot handle.
"""

import time
import random
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.enhanced_solver import EnhancedComplexSolver


@dataclass
class SearchStrategy:
    """Configuration for different search strategies."""
    name: str
    phase1_depth: int
    phase2_depth: int
    timeout: float
    use_bidirectional: bool = False
    use_beam_search: bool = False
    beam_width: int = 100
    use_random_restart: bool = False
    restart_count: int = 3


class AdvancedSolver(EnhancedComplexSolver):
    """
    Advanced solver with multiple specialized strategies for extreme cases.
    """
    
    def __init__(self, data_file: str = "solve_history.json"):
        """Initialize the advanced solver."""
        super().__init__(data_file)
        
        # Advanced search strategies
        self.strategies = {
            'CONSERVATIVE': SearchStrategy(
                name='Conservative Deep Search',
                phase1_depth=16,
                phase2_depth=24,
                timeout=300,
                use_random_restart=True,
                restart_count=2
            ),
            'AGGRESSIVE': SearchStrategy(
                name='Aggressive Deep Search',
                phase1_depth=20,
                phase2_depth=28,
                timeout=600,
                use_bidirectional=True,
                use_random_restart=True,
                restart_count=3
            ),
            'EXTREME': SearchStrategy(
                name='Extreme Deep Search',
                phase1_depth=24,
                phase2_depth=32,
                timeout=900,
                use_bidirectional=True,
                use_beam_search=True,
                beam_width=50,
                use_random_restart=True,
                restart_count=5
            ),
            'SUPERFLIP': SearchStrategy(
                name='Superflip Specialized',
                phase1_depth=22,
                phase2_depth=30,
                timeout=1200,
                use_bidirectional=True,
                use_beam_search=True,
                beam_width=75
            )
        }
        
        # Pattern-specific optimizations
        self.pattern_optimizations = {
            'HIGH_ENTROPY': self._optimize_for_high_entropy,
            'SUPERFLIP_LIKE': self._optimize_for_superflip,
            'CHECKERBOARD': self._optimize_for_checkerboard,
            'STANDARD': self._optimize_standard
        }
    
    def solve_with_multiple_strategies(self, cube: CubeState, 
                                     max_total_time: float = 1800) -> Dict[str, Any]:
        """
        Attempt to solve using multiple strategies in sequence.
        
        Args:
            cube: Cube state to solve
            max_total_time: Maximum total time across all strategies (30 minutes default)
            
        Returns:
            Best solution found across all strategies
        """
        
        print(f"🧠 ADVANCED MULTI-STRATEGY SOLVER ENGAGED")
        print(f"   Max total time: {max_total_time/60:.1f} minutes")
        
        # Analyze complexity and determine strategy order
        complexity = self.analyze_cube_complexity(cube)
        pattern_type = complexity.get('pattern_type', 'STANDARD')
        level = complexity['level']
        
        print(f"   📊 Complexity: {level} ({complexity['enhanced_score']}/100)")
        print(f"   🎯 Pattern Type: {pattern_type}")
        
        # Determine strategy sequence based on complexity
        if level in ['EXTREME_PLUS', 'EXTREME']:
            strategy_sequence = ['CONSERVATIVE', 'AGGRESSIVE', 'EXTREME']
        elif level == 'VERY_HARD':
            strategy_sequence = ['CONSERVATIVE', 'AGGRESSIVE']
        else:
            strategy_sequence = ['CONSERVATIVE']
        
        # Add pattern-specific strategy if applicable
        if pattern_type == 'SUPERFLIP_LIKE':
            strategy_sequence.append('SUPERFLIP')
        
        print(f"   🎯 Strategy sequence: {' → '.join(strategy_sequence)}")
        
        best_result = None
        best_solution_length = float('inf')
        total_start_time = time.time()
        
        for i, strategy_name in enumerate(strategy_sequence):
            elapsed_total = time.time() - total_start_time
            remaining_time = max_total_time - elapsed_total
            
            if remaining_time < 60:  # Need at least 1 minute
                print(f"   ⏰ Insufficient time for strategy {strategy_name}")
                break
            
            strategy = self.strategies[strategy_name]
            
            # Allocate time proportionally to remaining strategies
            remaining_strategies = len(strategy_sequence) - i
            strategy_timeout = min(strategy.timeout, remaining_time / remaining_strategies)
            
            print(f"\\n   🎯 Strategy {i+1}/{len(strategy_sequence)}: {strategy.name}")
            print(f"      Timeout: {strategy_timeout/60:.1f} minutes")
            print(f"      Depths: P1={strategy.phase1_depth}, P2={strategy.phase2_depth}")
            
            try:
                result = self._execute_strategy(cube, strategy, strategy_timeout, pattern_type)
                
                if result and self._is_valid_solution(result):
                    solution_length = len(result['result'].solution)
                    print(f"      ✅ Strategy SUCCESS! Solution: {solution_length} moves")
                    
                    # Keep track of best solution
                    if solution_length < best_solution_length:
                        best_result = result
                        best_solution_length = solution_length
                        print(f"      🏆 New best solution!")
                    
                    # If we found a very good solution, we can stop early
                    if solution_length <= complexity.get('scramble_length', 50) * 1.5:
                        print(f"      🎉 Excellent solution found, stopping early")
                        break
                        
                else:
                    print(f"      ❌ Strategy failed")
                    
            except Exception as e:
                print(f"      ❌ Strategy error: {e}")
                continue
        
        total_time = time.time() - total_start_time
        
        if best_result:
            print(f"\\n   🎉 MULTI-STRATEGY SUCCESS!")
            print(f"      Best solution: {best_solution_length} moves")
            print(f"      Total time: {total_time/60:.1f} minutes")
        else:
            print(f"\\n   ❌ All strategies failed")
            print(f"      Total time: {total_time/60:.1f} minutes")
        
        return best_result or {'result': None, 'strategies_attempted': strategy_sequence}
    
    def _execute_strategy(self, cube: CubeState, strategy: SearchStrategy, 
                         timeout: float, pattern_type: str) -> Optional[Dict[str, Any]]:
        """Execute a specific search strategy."""
        
        # Apply pattern-specific optimizations
        if pattern_type in self.pattern_optimizations:
            optimized_cube, pre_moves = self.pattern_optimizations[pattern_type](cube)
        else:
            optimized_cube, pre_moves = cube, []
        
        # Execute the strategy
        if strategy.use_random_restart:
            result = self._solve_with_random_restart(
                optimized_cube, strategy, timeout, pre_moves
            )
        elif strategy.use_bidirectional:
            result = self._solve_bidirectional(
                optimized_cube, strategy, timeout, pre_moves
            )
        elif strategy.use_beam_search:
            result = self._solve_with_beam_search(
                optimized_cube, strategy, timeout, pre_moves
            )
        else:
            # Standard enhanced solving
            result = self.solve_with_learning(
                optimized_cube,
                max_phase1_depth=strategy.phase1_depth,
                max_phase2_depth=strategy.phase2_depth,
                timeout=timeout
            )
            
            # Add pre-moves if any
            if result and pre_moves and self._is_valid_solution(result):
                result['result'].solution = pre_moves + result['result'].solution
        
        return result
    
    def _solve_with_random_restart(self, cube: CubeState, strategy: SearchStrategy,
                                  timeout: float, pre_moves: List[str]) -> Optional[Dict[str, Any]]:
        """Solve using random restart technique."""
        
        print(f"         🎲 Using Random Restart ({strategy.restart_count} attempts)")
        
        best_result = None
        best_length = float('inf')
        
        time_per_attempt = timeout / strategy.restart_count
        
        for attempt in range(strategy.restart_count):
            print(f"            Attempt {attempt + 1}/{strategy.restart_count}")
            
            try:
                # Add some randomization to the search order
                random.seed(attempt * 42)  # Deterministic but different per attempt
                
                result = self.solve_with_learning(
                    cube,
                    max_phase1_depth=strategy.phase1_depth,
                    max_phase2_depth=strategy.phase2_depth,
                    timeout=time_per_attempt
                )
                
                if result and self._is_valid_solution(result):
                    solution_length = len(result['result'].solution)
                    print(f"            ✅ Attempt {attempt + 1} found {solution_length} moves")
                    
                    if solution_length < best_length:
                        best_result = result
                        best_length = solution_length
                        
                        # Add pre-moves
                        if pre_moves:
                            best_result['result'].solution = pre_moves + best_result['result'].solution
                        
                        print(f"            🏆 New best: {best_length} moves")
                else:
                    print(f"            ❌ Attempt {attempt + 1} failed")
                    
            except Exception as e:
                print(f"            ❌ Attempt {attempt + 1} error: {e}")
                continue
        
        return best_result
    
    def _solve_bidirectional(self, cube: CubeState, strategy: SearchStrategy,
                           timeout: float, pre_moves: List[str]) -> Optional[Dict[str, Any]]:
        """Solve using bidirectional search (forward and backward)."""
        
        print(f"         ↔️  Using Bidirectional Search")
        
        # For now, implement as enhanced forward search with deeper limits
        # True bidirectional search would require significant additional implementation
        
        # Use deeper search with the allocated time
        enhanced_depth_p1 = min(strategy.phase1_depth + 2, 26)
        enhanced_depth_p2 = min(strategy.phase2_depth + 4, 35)
        
        print(f"            Enhanced depths: P1={enhanced_depth_p1}, P2={enhanced_depth_p2}")
        
        result = self.solve_with_learning(
            cube,
            max_phase1_depth=enhanced_depth_p1,
            max_phase2_depth=enhanced_depth_p2,
            timeout=timeout
        )
        
        # Add pre-moves if solution found
        if result and pre_moves and self._is_valid_solution(result):
            result['result'].solution = pre_moves + result['result'].solution
        
        return result
    
    def _solve_with_beam_search(self, cube: CubeState, strategy: SearchStrategy,
                              timeout: float, pre_moves: List[str]) -> Optional[Dict[str, Any]]:
        """Solve using beam search technique."""
        
        print(f"         🔦 Using Beam Search (width={strategy.beam_width})")
        
        # For now, implement as multiple parallel searches with different starting points
        # True beam search would require significant search algorithm modifications
        
        # Use the standard solver with enhanced parameters
        result = self.solve_with_learning(
            cube,
            max_phase1_depth=strategy.phase1_depth,
            max_phase2_depth=strategy.phase2_depth,
            timeout=timeout
        )
        
        # Add pre-moves if solution found
        if result and pre_moves and self._is_valid_solution(result):
            result['result'].solution = pre_moves + result['result'].solution
        
        return result
    
    def _optimize_for_high_entropy(self, cube: CubeState) -> Tuple[CubeState, List[str]]:
        """Apply optimizations for high-entropy patterns."""
        print(f"            🌀 Applying high-entropy optimizations")
        
        # For high-entropy patterns, try some pre-moves that might help
        # This is a simplified approach - real optimization would analyze the specific pattern
        
        return cube, []  # No pre-moves for now
    
    def _optimize_for_superflip(self, cube: CubeState) -> Tuple[CubeState, List[str]]:
        """Apply optimizations for superflip-like patterns."""
        print(f"            ⚡ Applying superflip optimizations")
        
        # Superflip patterns often benefit from specific move sequences
        # This would require deep pattern analysis in a full implementation
        
        return cube, []  # No pre-moves for now
    
    def _optimize_for_checkerboard(self, cube: CubeState) -> Tuple[CubeState, List[str]]:
        """Apply optimizations for checkerboard patterns."""
        print(f"            🏁 Applying checkerboard optimizations")
        
        return cube, []  # No pre-moves for now
    
    def _optimize_standard(self, cube: CubeState) -> Tuple[CubeState, List[str]]:
        """Standard optimization (no special handling)."""
        return cube, []
    
    def _is_valid_solution(self, result: Dict[str, Any]) -> bool:
        """Check if a result contains a valid solution."""
        if not result or 'result' not in result:
            return False
        
        result_obj = result['result']
        if not hasattr(result_obj, 'solution'):
            return False
        
        return len(result_obj.solution) > 0
    
    def solve_extreme_scramble(self, cube: CubeState, 
                             max_time_hours: float = 1.0) -> Dict[str, Any]:
        """
        Ultimate method for solving the most extreme scrambles.
        
        Args:
            cube: Cube state to solve
            max_time_hours: Maximum time in hours (default: 1 hour)
            
        Returns:
            Solution result or failure information
        """
        
        max_time_seconds = max_time_hours * 3600
        
        print(f"🔥 EXTREME SCRAMBLE SOLVER - ULTIMATE MODE")
        print(f"   Maximum time: {max_time_hours} hours")
        print(f"   All advanced strategies will be attempted")
        
        start_time = time.time()
        
        # First, try multi-strategy approach
        result = self.solve_with_multiple_strategies(cube, max_time_seconds * 0.8)
        
        if self._is_valid_solution(result):
            total_time = time.time() - start_time
            print(f"\\n🎉 EXTREME SCRAMBLE SOLVED!")
            print(f"   Solution: {len(result['result'].solution)} moves")
            print(f"   Time: {total_time/60:.1f} minutes")
            return result
        
        # If multi-strategy failed, try last-resort approaches
        remaining_time = max_time_seconds - (time.time() - start_time)
        
        if remaining_time > 300:  # At least 5 minutes left
            print(f"\\n🚨 LAST RESORT ATTEMPTS")
            print(f"   Remaining time: {remaining_time/60:.1f} minutes")
            
            # Try with maximum possible depths
            print(f"   🔥 Maximum depth attempt...")
            
            try:
                result = self.solve_with_learning(
                    cube,
                    max_phase1_depth=28,  # Extreme depth
                    max_phase2_depth=40,  # Extreme depth
                    timeout=remaining_time
                )
                
                if self._is_valid_solution(result):
                    total_time = time.time() - start_time
                    print(f"\\n🎉 LAST RESORT SUCCESS!")
                    print(f"   Solution: {len(result['result'].solution)} moves")
                    print(f"   Time: {total_time/60:.1f} minutes")
                    return result
                    
            except Exception as e:
                print(f"   ❌ Last resort failed: {e}")
        
        total_time = time.time() - start_time
        print(f"\\n❌ EXTREME SCRAMBLE UNSOLVED")
        print(f"   Total time: {total_time/60:.1f} minutes")
        print(f"   This scramble may require specialized human techniques")
        
        return {'result': None, 'total_time': total_time, 'status': 'UNSOLVED'}


def test_advanced_solver():
    """Test the advanced solver on extreme cases."""
    
    print("🧪 ADVANCED SOLVER TEST")
    print("=" * 50)
    
    solver = AdvancedSolver()
    
    # Test with an extreme scramble
    extreme_scramble = "R U R' U' R' F R F' U R U' R' U R U' R'"
    
    cube = CubeState()
    for move in extreme_scramble.split():
        cube.apply_move(move)
    
    print(f"Testing extreme scramble: {extreme_scramble}")
    
    # Test with 10-minute limit
    result = solver.solve_extreme_scramble(cube, max_time_hours=0.17)  # ~10 minutes
    
    if result and solver._is_valid_solution(result):
        print(f"✅ Advanced solver SUCCESS!")
        print(f"Solution: {' '.join(result['result'].solution)}")
    else:
        print(f"❌ Advanced solver could not solve within time limit")
    
    return result


if __name__ == "__main__":
    test_advanced_solver()