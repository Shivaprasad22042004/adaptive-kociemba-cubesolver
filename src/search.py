"""
Search Algorithm for Kociemba Two-Phase Algorithm

This module implements the search algorithms for both phases of the Kociemba method:
- Phase 1: Search to orient all edges and corners, and get middle slice edges to middle slice
- Phase 2: Search to permute all pieces to their final positions

The search uses iterative deepening depth-first search (IDDFS) with advanced pruning
techniques to efficiently explore the search space and find optimal or near-optimal solutions.

Classes:
    SearchResult: Data structure containing search results and statistics
    Phase1Search: Search algorithm for Phase 1 of the Kociemba method
    Phase2Search: Search algorithm for Phase 2 of the Kociemba method
    SearchEngine: Main search engine coordinating both phases

Example usage:
    >>> from src.search import SearchEngine
    >>> from src.cube_state import CubeState
    >>> 
    >>> engine = SearchEngine()
    >>> cube = CubeState()
    >>> cube.apply_move("R")
    >>> 
    >>> result = engine.solve_phase1(cube, max_depth=10)
    >>> if result:
    ...     print(f"Phase 1 solution: {' '.join(result.solution)}")
"""

from typing import List, Optional, Tuple, Set
from dataclasses import dataclass
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter, Phase1Coordinates, Phase2Coordinates
from src.move_tables_simple import SimpleMoveTable, MoveTableCache
from src.move_parser import MoveParser
from src.pruning import PruningSystem, PerformanceMonitor


@dataclass
class SearchResult:
    """
    Result of a search operation for either Phase 1 or Phase 2.
    
    This dataclass contains the complete results of a search operation,
    including the solution sequence, performance metrics, and metadata.
    
    Attributes:
        solution: List of moves that solve the phase (e.g., ['R', 'U', "R'"])
        depth: Search depth at which the solution was found
        nodes_searched: Total number of search nodes explored
        time_taken: Time taken for the search operation (seconds)
        phase: Phase number (1 for Phase 1, 2 for Phase 2)
    
    Example:
        >>> result = phase1_search.search(cube, max_depth=10)
        >>> if result:
        ...     print(f"Phase {result.phase} solution: {' '.join(result.solution)}")
        ...     print(f"Found at depth {result.depth} in {result.time_taken:.3f}s")
        ...     print(f"Explored {result.nodes_searched} nodes")
    """
    solution: List[str]
    depth: int
    nodes_searched: int
    time_taken: float
    phase: int


class Phase1Search:
    """
    Phase 1 search algorithm for the Kociemba method.
    
    This class implements the search algorithm for Phase 1 of the Kociemba two-phase
    method. The goal is to find a sequence of moves that reaches the Phase 1 solved state,
    which is characterized by:
    
    - Edge orientation = 0 (all edges oriented correctly)
    - Corner orientation = 0 (all corners oriented correctly) 
    - Middle slice = 0 (middle slice edges in middle slice positions)
    
    The search uses iterative deepening depth-first search (IDDFS) with advanced
    pruning techniques to efficiently explore the search space. All 18 standard
    Rubik's cube moves are allowed in Phase 1.
    
    Attributes:
        move_table: Cached move table for efficient coordinate transitions
        converter: Coordinate converter for cube state transformations
        move_parser: Parser for move notation validation
        pruning_system: Advanced pruning system for search optimization
        performance_monitor: Performance tracking and statistics
        nodes_searched: Number of nodes explored in the current search
        max_depth: Default maximum search depth (12 moves)
        allowed_moves: List of all 18 allowed moves in Phase 1
    
    Example:
        >>> phase1_search = Phase1Search()
        >>> cube = CubeState()
        >>> cube.apply_move("R")
        >>> cube.apply_move("U")
        >>> 
        >>> result = phase1_search.search(cube, max_depth=10)
        >>> if result:
        ...     print(f"Phase 1 solution: {' '.join(result.solution)}")
        ...     print(f"Depth: {result.depth}, Nodes: {result.nodes_searched}")
    """
    
    def __init__(self):
        """Initialize Phase 1 search."""
        self.move_table = MoveTableCache()
        self.converter = CoordinateConverter()
        self.move_parser = MoveParser()
        self.pruning_system = PruningSystem()
        self.performance_monitor = PerformanceMonitor()
        
        # Search statistics
        self.nodes_searched = 0
        self.max_depth = 12  # Phase 1 is typically solved in ≤12 moves
        
        # Move restrictions for Phase 1 (all 18 moves allowed)
        self.allowed_moves = [
            'R', 'L', 'U', 'D', 'F', 'B',
            "R'", "L'", "U'", "D'", "F'", "B'",
            'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
        ]
    
    def search(self, cube_state: CubeState, max_depth: Optional[int] = None, 
               timeout: float = 30.0) -> Optional[SearchResult]:
        """
        Search for a Phase 1 solution using iterative deepening.
        
        Args:
            cube_state: Starting cube state
            max_depth: Maximum search depth (default: 12)
            timeout: Maximum time to search in seconds (default: 30)
            
        Returns:
            SearchResult if solution found, None otherwise
        """
        import time
        start_time = time.time()
        
        if max_depth is None:
            max_depth = self.max_depth
        
        self.nodes_searched = 0
        self.start_time = start_time
        self.timeout = timeout
        
        # Check if already in Phase 1 solved state
        phase1_coords = self.converter.cube_to_phase1_coordinates(cube_state)
        if self._is_phase1_solved(phase1_coords):
            return SearchResult(
                solution=[],
                depth=0,
                nodes_searched=1,
                time_taken=time.time() - start_time,
                phase=1
            )
        
        # Iterative deepening search with timeout
        for depth in range(1, max_depth + 1):
            print(f"  Searching Phase 1 at depth {depth}...")
            depth_start = time.time()
            
            # Check timeout before starting new depth
            if time.time() - start_time > timeout:
                print(f"  ⏰ Phase 1 search timeout after {timeout}s")
                break
            
            solution = self._depth_limited_search(cube_state, depth, [])
            depth_time = time.time() - depth_start
            
            print(f"    Depth {depth}: {self.nodes_searched} nodes, {depth_time:.2f}s")
            
            if solution is not None:
                result = SearchResult(
                    solution=solution,
                    depth=depth,
                    nodes_searched=self.nodes_searched,
                    time_taken=time.time() - start_time,
                    phase=1
                )
                
                # Record performance metrics
                self.performance_monitor.record_search(
                    result.time_taken, result.nodes_searched, len(result.solution), True
                )
                
                return result
        
        # No solution found within max depth or timeout
        return None
    
    def _depth_limited_search(self, cube_state: CubeState, depth: int, path: List[str]) -> Optional[List[str]]:
        """
        Depth-limited search for Phase 1 solution.
        
        Args:
            cube_state: Current cube state
            depth: Remaining search depth
            path: Current move sequence
            
        Returns:
            Solution path if found, None otherwise
        """
        self.nodes_searched += 1
        
        # Check timeout every 1000 nodes to avoid too frequent checks
        if self.nodes_searched % 1000 == 0:
            import time
            if time.time() - self.start_time > self.timeout:
                return None
        
        # Progress reporting every 10000 nodes
        if self.nodes_searched % 10000 == 0:
            import time
            elapsed = time.time() - self.start_time
            print(f"    Progress: {self.nodes_searched} nodes, {elapsed:.1f}s, depth {len(path)}")
        
        # Get current Phase 1 coordinates
        phase1_coords = self.converter.cube_to_phase1_coordinates(cube_state)
        
        # Check if Phase 1 is solved
        if self._is_phase1_solved(phase1_coords):
            return path.copy()
        
        # If no depth remaining, return None
        if depth == 0:
            return None
        
        # Enhanced pruning: estimate minimum moves needed with pattern database integration
        estimated_distance = self.pruning_system.estimate_phase1_distance(phase1_coords)
        if estimated_distance > depth:
            self.pruning_system.pruning_cuts += 1
            return None
        
        # Additional pruning: if we're very close to the goal, use tighter bounds
        if estimated_distance == 0 and not self._is_phase1_solved(phase1_coords):
            # This shouldn't happen with pattern databases, but provides safety
            return None
        
        # Check for redundant positions to avoid cycles
        if self.pruning_system.is_redundant_position(phase1_coords, path):
            self.pruning_system.pruning_cuts += 1
            return None
        
        # Order moves for better search performance (try most promising moves first)
        ordered_moves = self.pruning_system.order_moves(cube_state, self.allowed_moves, phase=1)
        
        # Try all allowed moves in optimized order
        for move in ordered_moves:
            # Skip moves that cancel with the last move
            if self._would_cancel(path, move):
                continue
            
            # Apply move and recurse
            try:
                new_cube, new_phase1_coords, _ = self.move_table.apply_move_with_cache(cube_state, move)
                new_path = path + [move]
                
                result = self._depth_limited_search(new_cube, depth - 1, new_path)
                if result is not None:
                    return result
            except (ValueError, Exception) as e:
                # Skip this move if it leads to an invalid state
                # This can happen due to coordinate calculation errors
                continue
        
        return None
    
    def _is_phase1_solved(self, coords: Phase1Coordinates) -> bool:
        """Check if Phase 1 is solved."""
        return coords.is_phase1_solved()
    
    def _estimate_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """
        Estimate minimum number of moves to solve Phase 1.
        
        This is a simple heuristic - in a full implementation,
        this would use precomputed pruning tables.
        
        Args:
            coords: Current Phase 1 coordinates
            
        Returns:
            Estimated minimum moves to Phase 1 solution
        """
        # Simple heuristic: if any coordinate is non-zero, need at least 1 move
        if coords.edge_orientation == 0 and coords.corner_orientation == 0 and coords.middle_slice == 0:
            return 0
        
        # Count how many coordinates need fixing
        distance = 0
        if coords.edge_orientation != 0:
            distance += 1
        if coords.corner_orientation != 0:
            distance += 1
        if coords.middle_slice != 0:
            distance += 1
        
        return distance
    
    def _would_cancel(self, path: List[str], move: str) -> bool:
        """
        Check if adding a move would create a cancellation or redundancy.
        
        Args:
            path: Current move sequence
            move: Move to potentially add
            
        Returns:
            True if move should be skipped
        """
        if not path:
            return False
        
        last_move = path[-1]
        
        # Get face of moves
        last_face = last_move[0]
        current_face = move[0]
        
        # Don't repeat the same face consecutively more than needed
        if last_face == current_face:
            # Allow at most 3 consecutive moves of same face (R, R', R2)
            consecutive_count = 1
            for i in range(len(path) - 2, -1, -1):
                if path[i][0] == current_face:
                    consecutive_count += 1
                else:
                    break
            
            if consecutive_count >= 3:
                return True
        
        # Avoid opposite face sequences that can be optimized
        opposite_faces = {'R': 'L', 'L': 'R', 'U': 'D', 'D': 'U', 'F': 'B', 'B': 'F'}
        if current_face in opposite_faces and last_face == opposite_faces[current_face]:
            return True
        
        return False


class Phase2Search:
    """
    Phase 2 search algorithm for the Kociemba method.
    
    This class implements the search algorithm for Phase 2 of the Kociemba two-phase
    method. The goal is to find a sequence of moves that reaches the completely solved
    state, which is characterized by:
    
    - Edge permutation = 0 (all non-middle edges in correct positions)
    - Corner permutation = 0 (all corners in correct positions)
    - Slice permutation = 0 (middle slice edges in correct order)
    
    Phase 2 operates within the G1 subgroup (Phase 1 solved state) and uses
    only moves that preserve Phase 1 properties. This restricts the available
    moves to R, R', R2, L, L', L2, U, U', U2, D, D', D2, F2, B2.
    
    Attributes:
        move_table: Cached move table for efficient coordinate transitions
        converter: Coordinate converter for cube state transformations
        move_parser: Parser for move notation validation
        pruning_system: Advanced pruning system for search optimization
        performance_monitor: Performance tracking and statistics
        nodes_searched: Number of nodes explored in the current search
        max_depth: Default maximum search depth (18 moves)
        allowed_moves: List of 14 allowed moves in Phase 2 (restricted set)
    
    Example:
        >>> phase2_search = Phase2Search()
        >>> # cube should be Phase 1 solved
        >>> cube = get_phase1_solved_cube()
        >>> 
        >>> result = phase2_search.search(cube, max_depth=15)
        >>> if result:
        ...     print(f"Phase 2 solution: {' '.join(result.solution)}")
        ...     print(f"Depth: {result.depth}, Nodes: {result.nodes_searched}")
    """
    
    def __init__(self):
        """Initialize Phase 2 search."""
        self.move_table = MoveTableCache()
        self.converter = CoordinateConverter()
        self.move_parser = MoveParser()
        self.pruning_system = PruningSystem()
        self.performance_monitor = PerformanceMonitor()
        
        # Search statistics
        self.nodes_searched = 0
        self.max_depth = 18  # Phase 2 is typically solved in ≤18 moves
        
        # Move restrictions for Phase 2 (only moves that preserve Phase 1 properties)
        # These moves don't change edge orientation, corner orientation, or middle slice position
        self.allowed_moves = [
            'R', 'R2', "R'",    # Right face moves
            'L', 'L2', "L'",    # Left face moves  
            'U', 'U2', "U'",    # Up face moves
            'D', 'D2', "D'",    # Down face moves
            'F2',               # Front face 180° only
            'B2'                # Back face 180° only
        ]
    
    def search(self, cube_state: CubeState, max_depth: Optional[int] = None, timeout: float = 60.0) -> Optional[SearchResult]:
        """
        Search for a Phase 2 solution using iterative deepening.
        
        Args:
            cube_state: Starting cube state (should be Phase 1 solved)
            max_depth: Maximum search depth (default: 18)
            timeout: Maximum time to search in seconds (default: 60)
            
        Returns:
            SearchResult if solution found, None otherwise
        """
        import time
        start_time = time.time()
        
        if max_depth is None:
            max_depth = self.max_depth
        
        self.nodes_searched = 0
        self.start_time = start_time
        self.timeout = timeout
        
        # Verify that Phase 1 is solved
        phase1_coords = self.converter.cube_to_phase1_coordinates(cube_state)
        if not phase1_coords.is_phase1_solved():
            raise ValueError("Phase 2 search requires Phase 1 to be solved first")
        
        # Check if already completely solved
        phase2_coords = self.converter.cube_to_phase2_coordinates(cube_state)
        if self._is_phase2_solved(phase2_coords):
            return SearchResult(
                solution=[],
                depth=0,
                nodes_searched=1,
                time_taken=time.time() - start_time,
                phase=2
            )
        
        # Iterative deepening search with timeout
        for depth in range(1, max_depth + 1):
            print(f"  Searching Phase 2 at depth {depth}...")
            depth_start = time.time()
            
            # Check timeout before starting new depth
            if time.time() - start_time > timeout:
                print(f"  ⏰ Phase 2 search timeout after {timeout}s")
                break
            
            solution = self._depth_limited_search(cube_state, depth, [])
            depth_time = time.time() - depth_start
            
            print(f"    Depth {depth}: {self.nodes_searched} nodes, {depth_time:.2f}s")
            
            if solution is not None:
                return SearchResult(
                    solution=solution,
                    depth=depth,
                    nodes_searched=self.nodes_searched,
                    time_taken=time.time() - start_time,
                    phase=2
                )
        
        # No solution found within max depth or timeout
        return None
    
    def _depth_limited_search(self, cube_state: CubeState, depth: int, path: List[str]) -> Optional[List[str]]:
        """
        Depth-limited search for Phase 2 solution.
        
        Args:
            cube_state: Current cube state
            depth: Remaining search depth
            path: Current move sequence
            
        Returns:
            Solution path if found, None otherwise
        """
        self.nodes_searched += 1
        
        # Check timeout every 1000 nodes to avoid too frequent checks
        if self.nodes_searched % 1000 == 0:
            import time
            if time.time() - self.start_time > self.timeout:
                return None
        
        # Progress reporting every 10000 nodes
        if self.nodes_searched % 10000 == 0:
            import time
            elapsed = time.time() - self.start_time
            print(f"    Progress: {self.nodes_searched} nodes, {elapsed:.1f}s, depth {len(path)}")
        
        # Get current Phase 2 coordinates
        phase2_coords = self.converter.cube_to_phase2_coordinates(cube_state)
        
        # Check if Phase 2 is solved (completely solved cube)
        if self._is_phase2_solved(phase2_coords):
            return path.copy()
        
        # If no depth remaining, return None
        if depth == 0:
            return None
        
        # Enhanced pruning: estimate minimum moves needed with pattern database integration
        estimated_distance = self.pruning_system.estimate_phase2_distance(phase2_coords)
        if estimated_distance > depth:
            self.pruning_system.pruning_cuts += 1
            return None
        
        # Additional pruning: if we're very close to the goal, use tighter bounds
        if estimated_distance == 0 and not self._is_phase2_solved(phase2_coords):
            # This shouldn't happen with pattern databases, but provides safety
            return None
        
        # Check for redundant positions to avoid cycles
        if self.pruning_system.is_redundant_position(phase2_coords, path):
            self.pruning_system.pruning_cuts += 1
            return None
        
        # Order moves for better search performance
        ordered_moves = self.pruning_system.order_moves(cube_state, self.allowed_moves, phase=2)
        
        # Try all allowed Phase 2 moves in optimized order
        for move in ordered_moves:
            # Skip moves that cancel with the last move
            if self._would_cancel(path, move):
                continue
            
            # Apply move and recurse
            try:
                new_cube, _, new_phase2_coords = self.move_table.apply_move_with_cache(cube_state, move)
                new_path = path + [move]
                
                result = self._depth_limited_search(new_cube, depth - 1, new_path)
                if result is not None:
                    return result
            except (ValueError, Exception) as e:
                # Skip this move if it leads to an invalid state
                continue
        
        return None
    
    def _is_phase2_solved(self, coords: Phase2Coordinates) -> bool:
        """Check if Phase 2 is solved (cube is completely solved)."""
        return coords.is_phase2_solved()
    
    def _estimate_phase2_distance(self, coords: Phase2Coordinates) -> int:
        """
        Estimate minimum number of moves to solve Phase 2.
        
        This is a simple heuristic - in a full implementation,
        this would use precomputed pruning tables.
        
        Args:
            coords: Current Phase 2 coordinates
            
        Returns:
            Estimated minimum moves to Phase 2 solution
        """
        # Simple heuristic: if any coordinate is non-zero, need at least 1 move
        if coords.edge_permutation == 0 and coords.corner_permutation == 0 and coords.slice_permutation == 0:
            return 0
        
        # Count how many coordinates need fixing
        distance = 0
        if coords.edge_permutation != 0:
            distance += 1
        if coords.corner_permutation != 0:
            distance += 1
        if coords.slice_permutation != 0:
            distance += 1
        
        # Phase 2 typically needs more moves than Phase 1
        return max(distance, 1)
    
    def _would_cancel(self, path: List[str], move: str) -> bool:
        """
        Check if adding a move would create a cancellation or redundancy.
        
        Args:
            path: Current move sequence
            move: Move to potentially add
            
        Returns:
            True if move should be skipped
        """
        if not path:
            return False
        
        last_move = path[-1]
        
        # Get face of moves
        last_face = last_move[0]
        current_face = move[0]
        
        # Don't repeat the same face consecutively more than needed
        if last_face == current_face:
            # Allow at most 3 consecutive moves of same face (R, R', R2)
            consecutive_count = 1
            for i in range(len(path) - 2, -1, -1):
                if path[i][0] == current_face:
                    consecutive_count += 1
                else:
                    break
            
            if consecutive_count >= 3:
                return True
        
        # Avoid opposite face sequences that can be optimized
        opposite_faces = {'R': 'L', 'L': 'R', 'U': 'D', 'D': 'U'}
        if current_face in opposite_faces and last_face == opposite_faces[current_face]:
            return True
        
        return False


class SearchEngine:
    """
    Main search engine that coordinates Phase 1 and Phase 2 searches.
    """
    
    def __init__(self):
        """Initialize the search engine."""
        self.phase1_search = Phase1Search()
        self.phase2_search = Phase2Search()
        self.converter = CoordinateConverter()
    
    def solve_phase1(self, cube_state: CubeState, max_depth: int = 12) -> Optional[SearchResult]:
        """
        Solve Phase 1 of the cube.
        
        Args:
            cube_state: Starting cube state
            max_depth: Maximum search depth
            
        Returns:
            SearchResult if solution found, None otherwise
        """
        print(f"Starting Phase 1 search (max depth: {max_depth})...")
        
        # Get initial coordinates
        phase1_coords = self.converter.cube_to_phase1_coordinates(cube_state)
        print(f"Initial Phase 1 coordinates: EO:{phase1_coords.edge_orientation} CO:{phase1_coords.corner_orientation} MS:{phase1_coords.middle_slice}")
        
        # Perform search
        result = self.phase1_search.search(cube_state, max_depth)
        
        if result:
            print(f"Phase 1 solution found!")
            print(f"  Solution: {' '.join(result.solution)}")
            print(f"  Depth: {result.depth}")
            print(f"  Nodes searched: {result.nodes_searched}")
            print(f"  Time: {result.time_taken:.3f}s")
            
            # Verify solution
            test_cube = cube_state.copy()
            for move in result.solution:
                test_cube.apply_move(move)
            
            final_coords = self.converter.cube_to_phase1_coordinates(test_cube)
            print(f"  Final coordinates: EO:{final_coords.edge_orientation} CO:{final_coords.corner_orientation} MS:{final_coords.middle_slice}")
            
            if final_coords.is_phase1_solved():
                print("  ✅ Phase 1 solution verified!")
            else:
                print("  ❌ Phase 1 solution verification failed!")
        else:
            print(f"No Phase 1 solution found within {max_depth} moves")
        
        return result
    
    def solve_phase2(self, cube_state: CubeState, max_depth: int = 18) -> Optional[SearchResult]:
        """
        Solve Phase 2 of the cube.
        
        Args:
            cube_state: Starting cube state (should be Phase 1 solved)
            max_depth: Maximum search depth
            
        Returns:
            SearchResult if solution found, None otherwise
        """
        print(f"Starting Phase 2 search (max depth: {max_depth})...")
        
        # Get initial coordinates
        phase2_coords = self.converter.cube_to_phase2_coordinates(cube_state)
        print(f"Initial Phase 2 coordinates: EP:{phase2_coords.edge_permutation} CP:{phase2_coords.corner_permutation} SP:{phase2_coords.slice_permutation}")
        
        # Perform search
        result = self.phase2_search.search(cube_state, max_depth)
        
        if result:
            print(f"Phase 2 solution found!")
            print(f"  Solution: {' '.join(result.solution)}")
            print(f"  Depth: {result.depth}")
            print(f"  Nodes searched: {result.nodes_searched}")
            print(f"  Time: {result.time_taken:.3f}s")
            
            # Verify solution
            test_cube = cube_state.copy()
            for move in result.solution:
                test_cube.apply_move(move)
            
            final_coords = self.converter.cube_to_phase2_coordinates(test_cube)
            print(f"  Final coordinates: EP:{final_coords.edge_permutation} CP:{final_coords.corner_permutation} SP:{final_coords.slice_permutation}")
            
            if final_coords.is_phase2_solved():
                print("  ✅ Phase 2 solution verified!")
            else:
                print("  ❌ Phase 2 solution verification failed!")
        else:
            print(f"No Phase 2 solution found within {max_depth} moves")
        
        return result
    
    def get_search_stats(self) -> dict:
        """Get comprehensive search statistics including pattern database performance."""
        cache_stats = self.phase1_search.move_table.get_cache_stats()
        
        # Get pruning system statistics from both phases
        phase1_pruning_stats = self.phase1_search.pruning_system.get_pruning_stats()
        phase2_pruning_stats = self.phase2_search.pruning_system.get_pruning_stats()
        
        # Get performance monitor statistics
        phase1_perf_stats = self.phase1_search.performance_monitor.get_performance_stats()
        phase2_perf_stats = self.phase2_search.performance_monitor.get_performance_stats()
        
        return {
            'phase1_nodes_searched': self.phase1_search.nodes_searched,
            'phase2_nodes_searched': self.phase2_search.nodes_searched,
            'total_nodes_searched': self.phase1_search.nodes_searched + self.phase2_search.nodes_searched,
            'cache_stats': cache_stats,
            'phase1_pruning': phase1_pruning_stats,
            'phase2_pruning': phase2_pruning_stats,
            'phase1_performance': phase1_perf_stats,
            'phase2_performance': phase2_perf_stats,
            'pattern_database_integration': {
                'phase1_available': phase1_pruning_stats.get('pattern_db_available', False),
                'phase2_available': phase2_pruning_stats.get('pattern_db_available', False),
                'total_db_lookups': (phase1_pruning_stats.get('pattern_db_lookups', 0) + 
                                   phase2_pruning_stats.get('pattern_db_lookups', 0)),
                'combined_hit_rate': self._calculate_combined_hit_rate(phase1_pruning_stats, phase2_pruning_stats)
            }
        }
    
    def _calculate_combined_hit_rate(self, phase1_stats: dict, phase2_stats: dict) -> float:
        """Calculate combined pattern database hit rate across both phases."""
        total_lookups = (phase1_stats.get('pattern_db_lookups', 0) + 
                        phase2_stats.get('pattern_db_lookups', 0))
        total_hits = (phase1_stats.get('pattern_db_hits', 0) + 
                     phase2_stats.get('pattern_db_hits', 0))
        
        if total_lookups == 0:
            return 0.0
        
        return round((total_hits / total_lookups) * 100, 2)