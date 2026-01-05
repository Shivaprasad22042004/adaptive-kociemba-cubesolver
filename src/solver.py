"""
Integrated Kociemba Two-Phase Cube Solver

This module provides the main solver interface that coordinates Phase 1 and Phase 2
searches to completely solve any scrambled 3x3 Rubik's cube using the Kociemba algorithm.

The Kociemba algorithm is a two-phase approach:
- Phase 1: Orient all edges and corners, get middle slice edges to middle slice
- Phase 2: Permute all pieces to their final positions using restricted moves

Example usage:
    >>> from src.solver import KociembaSolver
    >>> from src.cube_state import CubeState
    >>> 
    >>> solver = KociembaSolver()
    >>> cube = CubeState()
    >>> cube.apply_move("R")
    >>> cube.apply_move("U")
    >>> 
    >>> result = solver.solve(cube)
    >>> if result.success:
    ...     print(f"Solution: {' '.join(result.solution)}")
    ...     print(f"Moves: {result.total_moves}")

Classes:
    SolverResult: Comprehensive result data structure
    KociembaSolver: Main solver interface

Functions:
    None (all functionality is class-based)
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import time

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.search import SearchEngine, SearchResult


@dataclass
class SolverResult:
    """
    Comprehensive result of a complete two-phase solve operation.
    
    This dataclass contains detailed information about both phases of the Kociemba
    algorithm and the complete solution, including performance metrics and error
    information if the solve failed.
    
    Attributes:
        solution: Complete move sequence that solves the cube
        phase1_solution: Phase 1 moves only (orientation phase)
        phase2_solution: Phase 2 moves only (permutation phase)
        total_moves: Total number of moves in the complete solution
        phase1_depth: Search depth reached in Phase 1
        phase2_depth: Search depth reached in Phase 2
        solve_time: Total time taken for the complete solve (seconds)
        phase1_time: Time taken for Phase 1 search (seconds)
        phase2_time: Time taken for Phase 2 search (seconds)
        nodes_searched: Total number of search nodes explored
        is_optimal: Whether the solution is considered optimal (≤22 moves)
        success: Whether the solve completed successfully
        error_message: Detailed error message if solve failed, None if successful
    
    Example:
        >>> result = solver.solve(cube)
        >>> if result.success:
        ...     print(f"Solution: {' '.join(result.solution)}")
        ...     print(f"Total moves: {result.total_moves}")
        ...     print(f"Solve time: {result.solve_time:.3f}s")
        ... else:
        ...     print(f"Solve failed: {result.error_message}")
    """
    solution: List[str]           # Complete move sequence
    phase1_solution: List[str]    # Phase 1 moves only
    phase2_solution: List[str]    # Phase 2 moves only
    total_moves: int              # Total move count
    phase1_depth: int             # Phase 1 search depth
    phase2_depth: int             # Phase 2 search depth
    solve_time: float             # Total solving time
    phase1_time: float            # Phase 1 solving time
    phase2_time: float            # Phase 2 solving time
    nodes_searched: int           # Total nodes explored
    is_optimal: bool              # Whether solution is optimal
    success: bool                 # Whether solve was successful
    error_message: Optional[str]  # Error message if solve failed


class KociembaSolver:
    """
    Main Kociemba two-phase cube solver.
    
    This class provides the primary interface for solving Rubik's cubes using
    the Kociemba algorithm. It coordinates Phase 1 and Phase 2 searches and
    provides comprehensive results and error handling.
    
    The solver maintains internal statistics about solve attempts and provides
    methods for validating cube states and retrieving performance metrics.
    
    Attributes:
        search_engine: SearchEngine instance for performing Phase 1 and 2 searches
        converter: CoordinateConverter for cube state coordinate calculations
        total_solves: Total number of solve attempts made
        successful_solves: Number of successful solve attempts
        total_solve_time: Cumulative time spent on all solve attempts
    
    Example:
        >>> solver = KociembaSolver()
        >>> cube = CubeState()
        >>> cube.apply_move("R")
        >>> cube.apply_move("U")
        >>> 
        >>> result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=15)
        >>> if result.success:
        ...     print(f"Solution: {' '.join(result.solution)}")
        ... else:
        ...     print(f"Failed: {result.error_message}")
        >>> 
        >>> stats = solver.get_solution_stats()
        >>> print(f"Success rate: {stats['success_rate_percent']}%")
    """
    
    def __init__(self):
        """Initialize the Kociemba solver."""
        self.search_engine = SearchEngine()
        self.converter = CoordinateConverter()
        
        # Statistics
        self.total_solves = 0
        self.successful_solves = 0
        self.total_solve_time = 0.0
    
    def solve(self, cube_state: CubeState, max_phase1_depth: int = 12, 
              max_phase2_depth: int = 18, phase1_depth: int = None, 
              phase2_depth: int = None, timeout: int = None) -> SolverResult:
        """
        Solve a scrambled cube using the Kociemba two-phase algorithm.
        
        This method performs a complete two-phase solve:
        1. Phase 1: Orient all edges and corners, get middle slice edges to middle slice
        2. Phase 2: Permute all pieces to their final positions using restricted moves
        
        The method includes comprehensive validation, error handling, and performance
        tracking. It returns detailed results regardless of success or failure.
        
        Args:
            cube_state: The scrambled cube state to solve. Must be a valid, solvable cube.
            max_phase1_depth: Maximum search depth for Phase 1 (default: 12).
                             Phase 1 is typically solved in ≤12 moves.
            max_phase2_depth: Maximum search depth for Phase 2 (default: 18).
                             Phase 2 is typically solved in ≤18 moves.
            
        Returns:
            SolverResult containing the complete solution and detailed statistics.
            The result includes timing information, move counts, search statistics,
            and error information if the solve failed.
            
        Raises:
            No exceptions are raised - all errors are captured in the SolverResult.
            
        Example:
            >>> solver = KociembaSolver()
            >>> cube = CubeState()
            >>> cube.apply_move("R")
            >>> cube.apply_move("U")
            >>> 
            >>> result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=15)
            >>> if result.success:
            ...     print(f"Solution: {' '.join(result.solution)}")
            ...     print(f"Total moves: {result.total_moves}")
            ...     print(f"Solve time: {result.solve_time:.3f}s")
            ... else:
            ...     print(f"Solve failed: {result.error_message}")
        """
        start_time = time.time()
        self.total_solves += 1
        
        # Handle alternative parameter names for GUI compatibility
        if phase1_depth is not None:
            max_phase1_depth = phase1_depth
        if phase2_depth is not None:
            max_phase2_depth = phase2_depth
        # Note: timeout parameter is accepted but not implemented in this version
        
        try:
            # Validate input cube state
            if not self.is_valid_cube(cube_state):
                return SolverResult(
                    solution=[], phase1_solution=[], phase2_solution=[],
                    total_moves=0, phase1_depth=0, phase2_depth=0,
                    solve_time=0.0, phase1_time=0.0, phase2_time=0.0,
                    nodes_searched=0, is_optimal=False, success=False,
                    error_message="Invalid cube state: cube is not solvable"
                )
            
            # Check if already solved
            if cube_state.is_solved():
                solve_time = time.time() - start_time
                self.successful_solves += 1
                self.total_solve_time += solve_time
                
                return SolverResult(
                    solution=[], phase1_solution=[], phase2_solution=[],
                    total_moves=0, phase1_depth=0, phase2_depth=0,
                    solve_time=solve_time, phase1_time=0.0, phase2_time=0.0,
                    nodes_searched=1, is_optimal=True, success=True,
                    error_message=None
                )
            
            print(f"🎯 Starting Kociemba solve...")
            print(f"   Max Phase 1 depth: {max_phase1_depth}")
            print(f"   Max Phase 2 depth: {max_phase2_depth}")
            
            # Phase 1: Orient edges and corners, get middle slice correct
            phase1_start = time.time()
            phase1_result = self.search_engine.phase1_search.search(cube_state, max_phase1_depth)
            phase1_time = time.time() - phase1_start
            
            if phase1_result is None:
                solve_time = time.time() - start_time
                return SolverResult(
                    solution=[], phase1_solution=[], phase2_solution=[],
                    total_moves=0, phase1_depth=0, phase2_depth=0,
                    solve_time=solve_time, phase1_time=phase1_time, phase2_time=0.0,
                    nodes_searched=self.search_engine.phase1_search.nodes_searched,
                    is_optimal=False, success=False,
                    error_message=f"Phase 1 failed: No solution found within {max_phase1_depth} moves"
                )
            
            print(f"✅ Phase 1 complete: {len(phase1_result.solution)} moves")
            print(f"   Solution: {' '.join(phase1_result.solution)}")
            
            # Apply Phase 1 solution to get Phase 1 solved state
            phase1_solved_cube = cube_state.copy()
            for move in phase1_result.solution:
                phase1_solved_cube.apply_move(move)
            
            # Verify Phase 1 is actually solved
            phase1_coords = self.converter.cube_to_phase1_coordinates(phase1_solved_cube)
            if not phase1_coords.is_phase1_solved():
                solve_time = time.time() - start_time
                return SolverResult(
                    solution=[], phase1_solution=phase1_result.solution, phase2_solution=[],
                    total_moves=len(phase1_result.solution), phase1_depth=phase1_result.depth, phase2_depth=0,
                    solve_time=solve_time, phase1_time=phase1_time, phase2_time=0.0,
                    nodes_searched=phase1_result.nodes_searched, is_optimal=False, success=False,
                    error_message="Phase 1 solution verification failed"
                )
            
            # Check if cube is already completely solved after Phase 1
            if phase1_solved_cube.is_solved():
                solve_time = time.time() - start_time
                self.successful_solves += 1
                self.total_solve_time += solve_time
                
                print(f"🎉 Cube solved after Phase 1 only!")
                
                return SolverResult(
                    solution=phase1_result.solution, phase1_solution=phase1_result.solution, phase2_solution=[],
                    total_moves=len(phase1_result.solution), phase1_depth=phase1_result.depth, phase2_depth=0,
                    solve_time=solve_time, phase1_time=phase1_time, phase2_time=0.0,
                    nodes_searched=phase1_result.nodes_searched, is_optimal=True, success=True,
                    error_message=None
                )
            
            # Phase 2: Permute all pieces to final positions
            phase2_start = time.time()
            phase2_result = self.search_engine.phase2_search.search(phase1_solved_cube, max_phase2_depth)
            phase2_time = time.time() - phase2_start
            
            if phase2_result is None:
                solve_time = time.time() - start_time
                return SolverResult(
                    solution=phase1_result.solution, phase1_solution=phase1_result.solution, phase2_solution=[],
                    total_moves=len(phase1_result.solution), phase1_depth=phase1_result.depth, phase2_depth=0,
                    solve_time=solve_time, phase1_time=phase1_time, phase2_time=phase2_time,
                    nodes_searched=phase1_result.nodes_searched + self.search_engine.phase2_search.nodes_searched,
                    is_optimal=False, success=False,
                    error_message=f"Phase 2 failed: No solution found within {max_phase2_depth} moves"
                )
            
            print(f"✅ Phase 2 complete: {len(phase2_result.solution)} moves")
            print(f"   Solution: {' '.join(phase2_result.solution)}")
            
            # Combine solutions
            complete_solution = phase1_result.solution + phase2_result.solution
            
            # Verify complete solution
            verification_result = self._verify_solution(cube_state, complete_solution)
            
            solve_time = time.time() - start_time
            
            if verification_result:
                self.successful_solves += 1
                self.total_solve_time += solve_time
                
                print(f"🎉 Complete solution found!")
                print(f"   Total moves: {len(complete_solution)}")
                print(f"   Phase 1: {len(phase1_result.solution)} moves")
                print(f"   Phase 2: {len(phase2_result.solution)} moves")
                print(f"   Solve time: {solve_time:.3f}s")
                
                return SolverResult(
                    solution=complete_solution,
                    phase1_solution=phase1_result.solution,
                    phase2_solution=phase2_result.solution,
                    total_moves=len(complete_solution),
                    phase1_depth=phase1_result.depth,
                    phase2_depth=phase2_result.depth,
                    solve_time=solve_time,
                    phase1_time=phase1_time,
                    phase2_time=phase2_time,
                    nodes_searched=phase1_result.nodes_searched + phase2_result.nodes_searched,
                    is_optimal=self._is_solution_optimal(len(complete_solution)),
                    success=True,
                    error_message=None
                )
            else:
                return SolverResult(
                    solution=complete_solution,
                    phase1_solution=phase1_result.solution,
                    phase2_solution=phase2_result.solution,
                    total_moves=len(complete_solution),
                    phase1_depth=phase1_result.depth,
                    phase2_depth=phase2_result.depth,
                    solve_time=solve_time,
                    phase1_time=phase1_time,
                    phase2_time=phase2_time,
                    nodes_searched=phase1_result.nodes_searched + phase2_result.nodes_searched,
                    is_optimal=False,
                    success=False,
                    error_message="Complete solution verification failed"
                )
                
        except Exception as e:
            solve_time = time.time() - start_time
            return SolverResult(
                solution=[], phase1_solution=[], phase2_solution=[],
                total_moves=0, phase1_depth=0, phase2_depth=0,
                solve_time=solve_time, phase1_time=0.0, phase2_time=0.0,
                nodes_searched=0, is_optimal=False, success=False,
                error_message=f"Unexpected error during solve: {str(e)}"
            )
    
    def solve_from_string(self, cube_string: str) -> SolverResult:
        """
        Solve a cube from a string representation.
        
        This method will parse a string representation of a cube state and solve it.
        Currently this is a placeholder for future implementation.
        
        Args:
            cube_string: String representation of the cube state. Format TBD.
            
        Returns:
            SolverResult containing the solution or error information.
            Currently always returns a failure result with appropriate error message.
            
        Note:
            This is a placeholder for future implementation when we add
            string-based cube input parsing. The exact string format will be
            determined based on user requirements.
            
        Example:
            >>> solver = KociembaSolver()
            >>> result = solver.solve_from_string("RRRUUUFFF...")  # Future format
            >>> # Currently returns error about not being implemented
        """
        # TODO: Implement cube string parsing
        return SolverResult(
            solution=[], phase1_solution=[], phase2_solution=[],
            total_moves=0, phase1_depth=0, phase2_depth=0,
            solve_time=0.0, phase1_time=0.0, phase2_time=0.0,
            nodes_searched=0, is_optimal=False, success=False,
            error_message="String-based cube input not yet implemented"
        )
    
    def is_valid_cube(self, cube_state: CubeState) -> bool:
        """
        Check if a cube state is valid and solvable.
        
        This method validates that the cube state represents a physically possible
        and solvable Rubik's cube configuration. It checks for proper piece counts,
        valid orientations, and solvability constraints.
        
        Args:
            cube_state: Cube state to validate. Should be a CubeState instance.
            
        Returns:
            True if cube is valid and solvable, False otherwise.
            
        Example:
            >>> solver = KociembaSolver()
            >>> cube = CubeState()
            >>> cube.apply_move("R")
            >>> solver.is_valid_cube(cube)  # Returns True
            >>> 
            >>> # Invalid cube would return False
            >>> invalid_cube = CubeState()
            >>> # ... modify cube to invalid state ...
            >>> solver.is_valid_cube(invalid_cube)  # Returns False
        """
        try:
            # Use the existing validation method
            if not cube_state.validate():
                return False
            
            # Additional solvability checks could be added here
            # For now, we rely on the basic validation
            return True
            
        except Exception:
            return False
    
    def get_solution_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive solver statistics.
        
        This method returns detailed performance statistics about all solve attempts
        made by this solver instance, including success rates, timing information,
        and search engine statistics.
        
        Returns:
            Dictionary containing solver performance statistics with the following keys:
            - total_solves: Total number of solve attempts
            - successful_solves: Number of successful solve attempts
            - success_rate_percent: Success rate as a percentage (0-100)
            - total_solve_time: Total time spent on all solve attempts (seconds)
            - average_solve_time: Average time per successful solve (seconds)
            - search_engine_stats: Detailed search engine statistics
            
        Example:
            >>> solver = KociembaSolver()
            >>> # ... perform some solves ...
            >>> stats = solver.get_solution_stats()
            >>> print(f"Success rate: {stats['success_rate_percent']}%")
            >>> print(f"Average solve time: {stats['average_solve_time']:.3f}s")
            >>> print(f"Total solves: {stats['total_solves']}")
        """
        avg_solve_time = (self.total_solve_time / self.successful_solves 
                         if self.successful_solves > 0 else 0.0)
        success_rate = (self.successful_solves / self.total_solves * 100 
                       if self.total_solves > 0 else 0.0)
        
        return {
            'total_solves': self.total_solves,
            'successful_solves': self.successful_solves,
            'success_rate_percent': round(success_rate, 2),
            'total_solve_time': round(self.total_solve_time, 3),
            'average_solve_time': round(avg_solve_time, 3),
            'search_engine_stats': self.search_engine.get_search_stats()
        }
    
    def _verify_solution(self, original_cube: CubeState, solution: List[str]) -> bool:
        """
        Verify that a solution actually solves the cube.
        
        Args:
            original_cube: The original scrambled cube
            solution: The proposed solution sequence
            
        Returns:
            True if solution solves the cube, False otherwise
        """
        try:
            # Apply solution to a copy of the original cube
            test_cube = original_cube.copy()
            
            for move in solution:
                test_cube.apply_move(move)
            
            # Check if the result is a solved cube
            return test_cube.is_solved()
            
        except Exception:
            return False
    
    def _is_solution_optimal(self, move_count: int) -> bool:
        """
        Estimate if a solution is optimal or near-optimal.
        
        Args:
            move_count: Number of moves in the solution
            
        Returns:
            True if solution is likely optimal, False otherwise
        """
        # Kociemba solutions are typically 20-25 moves
        # Solutions under 22 moves are considered very good
        return move_count <= 22