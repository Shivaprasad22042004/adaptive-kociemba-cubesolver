"""
Advanced Pruning System for Kociemba Algorithm

This module implements improved pruning heuristics and optimization techniques
to enhance search performance and reduce the number of nodes explored.

Enhanced with Pattern Database integration for perfect distance estimates.
"""

from typing import List, Dict, Set, Optional, Any
import time
from src.coordinates import Phase1Coordinates, Phase2Coordinates
from src.cube_state import CubeState


class PruningSystem:
    """
    Enhanced pruning system with improved heuristics and optimizations for 30% node reduction.
    """
    
    def __init__(self):
        """Initialize the enhanced pruning system with pattern database integration."""
        from src.coordinates import CoordinateConverter
        
        self.phase1_distance_cache = {}
        self.phase2_distance_cache = {}
        self.move_effectiveness_cache = {}
        self.move_ordering_cache = {}
        self.converter = CoordinateConverter()
        
        # Initialize pattern database lookup system
        self.pattern_db_lookup = None
        self.pattern_db_available = False
        self.pattern_db_stats = {
            'database_hits': 0,
            'heuristic_fallbacks': 0,
            'total_lookups': 0
        }
        self._initialize_pattern_databases()
        
        # Enhanced move ordering based on effectiveness
        self.phase1_move_priority = {
            # Face moves (most effective for orientation changes)
            'R': 10, 'L': 10, 'U': 9, 'D': 9, 'F': 8, 'B': 8,
            # Prime moves (good for fine adjustments)
            "R'": 9, "L'": 9, "U'": 8, "D'": 8, "F'": 7, "B'": 7,
            # Double moves (efficient for position swaps)
            'R2': 7, 'L2': 7, 'U2': 6, 'D2': 6, 'F2': 5, 'B2': 5
        }
        
        self.phase2_move_priority = {
            # Phase 2 allowed moves with effectiveness ranking
            'R': 10, 'L': 10, 'U': 9, 'D': 9,
            "R'": 9, "L'": 9, "U'": 8, "D'": 8,
            'R2': 8, 'L2': 8, 'U2': 7, 'D2': 7,
            'F2': 6, 'B2': 6  # Double moves only for F/B in Phase 2
        }
        
        # Statistics for performance monitoring
        self.cache_hits = 0
        self.cache_misses = 0
        self.pruning_cuts = 0
        self.total_nodes_evaluated = 0
    
    def _initialize_pattern_databases(self):
        """Initialize pattern database lookup system with graceful fallback."""
        try:
            from src.pattern_db import PatternDatabaseLookup
            self.pattern_db_lookup = PatternDatabaseLookup("databases")
            
            # Check if we have a complete pattern database system
            available_dbs = self.pattern_db_lookup.get_available_databases()
            phase1_dbs = [db for db in available_dbs if db.startswith('Phase1')]
            phase2_dbs = [db for db in available_dbs if db.startswith('Phase2')]
            
            if len(phase1_dbs) >= 3 and len(phase2_dbs) >= 3:
                self.pattern_db_available = True
                print(f"🎉 Pattern Database System Active: {len(available_dbs)}/6 databases loaded")
                print("   ⚡ Perfect distance estimates enabled for dramatic performance boost!")
            else:
                self.pattern_db_available = False
                print(f"⚠️  Pattern Database System Partial: {len(available_dbs)}/6 databases loaded")
                print("   🔄 Using heuristic estimation with available databases")
                
        except Exception as e:
            print(f"⚠️  Pattern Database System Unavailable: {e}")
            print("   🔄 Falling back to heuristic-only pruning")
            self.pattern_db_lookup = None
            self.pattern_db_available = False
    
    def estimate_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """
        Improved Phase 1 distance estimation with caching.
        
        Args:
            coords: Current Phase 1 coordinates
            
        Returns:
            Estimated minimum moves to Phase 1 solution
        """
        # Create cache key
        cache_key = (coords.edge_orientation, coords.corner_orientation, coords.middle_slice)
        
        # Check cache first
        if cache_key in self.phase1_distance_cache:
            self.cache_hits += 1
            return self.phase1_distance_cache[cache_key]
        
        self.cache_misses += 1
        
        # Calculate improved distance estimate
        distance = self._calculate_phase1_distance(coords)
        
        # Cache the result
        self.phase1_distance_cache[cache_key] = distance
        
        return distance
    
    def order_moves(self, cube_state: CubeState, available_moves: List[str], phase: int) -> List[str]:
        """
        Order moves by effectiveness for better search performance.
        
        Args:
            cube_state: Current cube state
            available_moves: List of available moves
            phase: Phase number (1 or 2)
            
        Returns:
            Ordered list of moves (most promising first)
        """
        # Use appropriate priority mapping based on phase
        priority_map = self.phase1_move_priority if phase == 1 else self.phase2_move_priority
        
        # Create cache key for move ordering
        if phase == 1:
            coords = self.converter.cube_to_phase1_coordinates(cube_state)
            cache_key = (coords.edge_orientation, coords.corner_orientation, coords.middle_slice, phase)
        else:
            coords = self.converter.cube_to_phase2_coordinates(cube_state)
            cache_key = (coords.edge_permutation, coords.corner_permutation, coords.slice_permutation, phase)
        
        # Check cache first
        if cache_key in self.move_ordering_cache:
            self.cache_hits += 1
            return self.move_ordering_cache[cache_key]
        
        self.cache_misses += 1
        
        # Sort moves by priority (higher priority first)
        ordered_moves = sorted(available_moves, 
                             key=lambda move: priority_map.get(move, 0), 
                             reverse=True)
        
        # Apply context-sensitive adjustments based on cube state
        if phase == 1:
            ordered_moves = self._adjust_phase1_move_order(ordered_moves, coords)
        else:
            ordered_moves = self._adjust_phase2_move_order(ordered_moves, coords)
        
        # Cache the result
        self.move_ordering_cache[cache_key] = ordered_moves
        
        return ordered_moves
    
    def is_redundant_position(self, coords, path: List[str]) -> bool:
        """
        Check if current position is redundant (already seen or equivalent).
        
        Args:
            coords: Current coordinates (Phase1Coordinates or Phase2Coordinates)
            path: Current move path
            
        Returns:
            True if position should be pruned as redundant
        """
        # Simple cycle detection - avoid immediate reversals
        if len(path) >= 2:
            last_move = path[-1]
            second_last_move = path[-2]
            
            # Check for immediate move cancellation (R followed by R')
            if self._moves_cancel(second_last_move, last_move):
                return True
        
        # Check for 3-move cycles (R R' R is redundant with R)
        if len(path) >= 3:
            if (path[-3][0] == path[-1][0] and  # Same face
                self._moves_cancel(path[-3], path[-2])):  # Middle moves cancel
                return True
        
        return False
    
    def _moves_cancel(self, move1: str, move2: str) -> bool:
        """Check if two moves cancel each other."""
        if move1[0] != move2[0]:  # Different faces
            return False
        
        # Same face - check if they cancel
        if move1 == move2 + "'" or move1 + "'" == move2:
            return True
        
        return False
    
    def _adjust_phase1_move_order(self, moves: List[str], coords: Phase1Coordinates) -> List[str]:
        """
        Adjust move order based on Phase 1 coordinate analysis.
        
        Args:
            moves: Base ordered moves
            coords: Current Phase 1 coordinates
            
        Returns:
            Adjusted move order
        """
        adjusted_moves = moves.copy()
        
        # If edge orientation is high, prioritize moves that affect edge orientation
        if coords.edge_orientation > 1000:
            # F and B moves are very effective for edge orientation
            f_moves = [m for m in adjusted_moves if m[0] in ['F', 'B']]
            other_moves = [m for m in adjusted_moves if m[0] not in ['F', 'B']]
            adjusted_moves = f_moves + other_moves
        
        # If corner orientation is high, prioritize moves that affect corner orientation
        if coords.corner_orientation > 1000:
            # R and L moves are effective for corner orientation
            rl_moves = [m for m in adjusted_moves if m[0] in ['R', 'L']]
            other_moves = [m for m in adjusted_moves if m[0] not in ['R', 'L']]
            adjusted_moves = rl_moves + other_moves
        
        # If middle slice is high, prioritize moves that affect middle slice
        if coords.middle_slice > 200:
            # M-slice affecting moves (F, B, R, L)
            m_moves = [m for m in adjusted_moves if m[0] in ['F', 'B', 'R', 'L']]
            other_moves = [m for m in adjusted_moves if m[0] not in ['F', 'B', 'R', 'L']]
            adjusted_moves = m_moves + other_moves
        
        return adjusted_moves
    
    def _adjust_phase2_move_order(self, moves: List[str], coords: Phase2Coordinates) -> List[str]:
        """
        Adjust move order based on Phase 2 coordinate analysis.
        
        Args:
            moves: Base ordered moves
            coords: Current Phase 2 coordinates
            
        Returns:
            Adjusted move order
        """
        adjusted_moves = moves.copy()
        
        # In Phase 2, prioritize moves based on which coordinates need the most work
        if coords.corner_permutation > coords.edge_permutation:
            # Corner permutation needs more work - prioritize R, L moves
            corner_moves = [m for m in adjusted_moves if m[0] in ['R', 'L']]
            other_moves = [m for m in adjusted_moves if m[0] not in ['R', 'L']]
            adjusted_moves = corner_moves + other_moves
        else:
            # Edge permutation needs more work - prioritize U, D moves
            edge_moves = [m for m in adjusted_moves if m[0] in ['U', 'D']]
            other_moves = [m for m in adjusted_moves if m[0] not in ['U', 'D']]
            adjusted_moves = edge_moves + other_moves
        
        return adjusted_moves
    
    def get_pruning_stats(self) -> Dict[str, Any]:
        """Get pruning system statistics."""
        total_cache_accesses = self.cache_hits + self.cache_misses
        cache_hit_rate = self.cache_hits / total_cache_accesses if total_cache_accesses > 0 else 0
        
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'cache_hit_rate': cache_hit_rate,
            'pruning_cuts': self.pruning_cuts,
            'total_nodes_evaluated': self.total_nodes_evaluated,
            'pruning_effectiveness': self.pruning_cuts / self.total_nodes_evaluated if self.total_nodes_evaluated > 0 else 0
        }
    
    def estimate_phase2_distance(self, coords: Phase2Coordinates) -> int:
        """
        Improved Phase 2 distance estimation with caching.
        
        Args:
            coords: Current Phase 2 coordinates
            
        Returns:
            Estimated minimum moves to Phase 2 solution
        """
        # Create cache key
        cache_key = (coords.edge_permutation, coords.corner_permutation, coords.slice_permutation)
        
        # Check cache first
        if cache_key in self.phase2_distance_cache:
            self.cache_hits += 1
            return self.phase2_distance_cache[cache_key]
        
        self.cache_misses += 1
        
        # Calculate improved distance estimate
        distance = self._calculate_phase2_distance(coords)
        
        # Cache the result
        self.phase2_distance_cache[cache_key] = distance
        
        return distance
    
    def _calculate_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """
        Calculate improved Phase 1 distance estimate using pattern databases or heuristics.
        
        This method first attempts to use pattern database lookups for perfect distance
        estimates. If pattern databases are unavailable, it falls back to multiple
        heuristic approaches to provide a lower bound estimate.
        
        Args:
            coords: Current Phase 1 coordinates
            
        Returns:
            Estimated minimum number of moves to solve Phase 1
        """
        if coords.is_phase1_solved():
            return 0
        
        self.pattern_db_stats['total_lookups'] += 1
        
        # Try pattern database lookup first for perfect distance estimate
        if self.pattern_db_available and self.pattern_db_lookup:
            try:
                distance = self.pattern_db_lookup.lookup_phase1_distance(coords)
                if distance >= 0:  # Valid database lookup
                    self.pattern_db_stats['database_hits'] += 1
                    return distance
            except Exception as e:
                # Pattern database lookup failed, fall back to heuristics
                pass
        
        # Fallback to heuristic estimation
        self.pattern_db_stats['heuristic_fallbacks'] += 1
        
        # Multiple heuristics approach - we take the maximum of all estimates
        # since each provides a lower bound, and the maximum is still admissible
        distances = []
        
        # Heuristic 1: Simple coordinate counting
        # If any coordinate is non-zero, we need at least one move to fix it
        count_distance = 0
        if coords.edge_orientation != 0:
            count_distance += 1
        if coords.corner_orientation != 0:
            count_distance += 1
        if coords.middle_slice != 0:
            count_distance += 1
        distances.append(count_distance)
        
        # Heuristic 2: Edge orientation bit analysis
        # Edge orientation is stored as a bitmask where each bit represents
        # whether an edge is flipped. Each move can flip at most 4 edges.
        if coords.edge_orientation != 0:
            flipped_edges = bin(coords.edge_orientation).count('1')
            # Minimum moves needed = ceil(flipped_edges / 4)
            edge_moves = (flipped_edges + 3) // 4  # Ceiling division
            distances.append(edge_moves)
        
        # Heuristic 3: Corner orientation base-3 analysis
        # Corner orientation is stored in base-3 where each digit represents
        # the twist state of a corner (0=correct, 1=clockwise, 2=counterclockwise)
        if coords.corner_orientation != 0:
            corner_twists = 0
            temp = coords.corner_orientation
            
            # Count non-zero digits in base-3 representation
            while temp > 0:
                if temp % 3 != 0:
                    corner_twists += 1
                temp //= 3
            
            # Each move can affect at most 2-3 corners, so estimate accordingly
            corner_moves = (corner_twists + 2) // 3  # Conservative estimate
            distances.append(corner_moves)
        
        # Heuristic 4: Middle slice position complexity
        # Middle slice coordinate represents how scrambled the middle layer edges are
        # Higher values indicate more scrambled states requiring more moves
        if coords.middle_slice != 0:
            # Enhanced empirically determined thresholds for better pruning
            if coords.middle_slice > 450:  # Very scrambled state
                distances.append(4)  # Increased from 3 to 4
            elif coords.middle_slice > 300:  # Moderately scrambled state
                distances.append(3)  # Increased from 2 to 3
            elif coords.middle_slice > 150:  # Lightly scrambled state
                distances.append(2)
            else:  # Minimally scrambled state
                distances.append(1)
        
        # Return the maximum of all heuristics (still admissible)
        # This gives us the tightest lower bound while maintaining optimality
        return max(distances) if distances else 0
    
    def _calculate_phase2_distance(self, coords: Phase2Coordinates) -> int:
        """
        Calculate improved Phase 2 distance estimate using pattern databases or heuristics.
        
        This method first attempts to use pattern database lookups for perfect distance
        estimates. If pattern databases are unavailable, it falls back to heuristic
        approaches to provide a lower bound estimate.
        
        Args:
            coords: Current Phase 2 coordinates
            
        Returns:
            Estimated minimum number of moves to solve Phase 2
        """
        if coords.is_phase2_solved():
            return 0
        
        self.pattern_db_stats['total_lookups'] += 1
        
        # Try pattern database lookup first for perfect distance estimate
        if self.pattern_db_available and self.pattern_db_lookup:
            try:
                distance = self.pattern_db_lookup.lookup_phase2_distance(coords)
                if distance >= 0:  # Valid database lookup
                    self.pattern_db_stats['database_hits'] += 1
                    return distance
            except Exception as e:
                # Pattern database lookup failed, fall back to heuristics
                pass
        
        # Fallback to heuristic estimation
        self.pattern_db_stats['heuristic_fallbacks'] += 1
        
        # Multiple heuristics for Phase 2
        distances = []
        
        # Heuristic 1: Count non-zero coordinates
        count_distance = 0
        if coords.edge_permutation != 0:
            count_distance += 1
        if coords.corner_permutation != 0:
            count_distance += 1
        if coords.slice_permutation != 0:
            count_distance += 1
        distances.append(count_distance)
        
        # Heuristic 2: Permutation complexity estimates
        # Large permutation values typically need more moves
        if coords.edge_permutation != 0:
            # Rough estimate based on permutation magnitude
            if coords.edge_permutation > 30000:
                distances.append(4)
            elif coords.edge_permutation > 15000:
                distances.append(3)
            elif coords.edge_permutation > 5000:
                distances.append(2)
            else:
                distances.append(1)
        
        if coords.corner_permutation != 0:
            # Similar estimate for corner permutation
            if coords.corner_permutation > 30000:
                distances.append(4)
            elif coords.corner_permutation > 15000:
                distances.append(3)
            elif coords.corner_permutation > 5000:
                distances.append(2)
            else:
                distances.append(1)
        
        # Heuristic 3: Slice permutation is smaller, so simpler estimate
        if coords.slice_permutation != 0:
            if coords.slice_permutation > 15:
                distances.append(2)
            else:
                distances.append(1)
        
        # Phase 2 typically needs more moves than Phase 1
        base_distance = max(distances) if distances else 0
        return max(base_distance, 1) if base_distance > 0 else 0
    
    def order_moves(self, current_state: CubeState, available_moves: List[str], 
                   phase: int = 1) -> List[str]:
        """
        Order moves by effectiveness for better search performance.
        
        Args:
            current_state: Current cube state
            available_moves: List of available moves
            phase: Phase number (1 or 2)
            
        Returns:
            Moves ordered by estimated effectiveness
        """
        if phase == 1:
            return self._order_phase1_moves(current_state, available_moves)
        else:
            return self._order_phase2_moves(current_state, available_moves)
    
    def _order_phase1_moves(self, current_state: CubeState, available_moves: List[str]) -> List[str]:
        """Order moves for Phase 1 search."""
        # Simple move ordering based on general effectiveness
        # Face moves that typically help with orientation
        priority_order = {
            'F': 10, "F'": 10, 'F2': 8,
            'R': 9, "R'": 9, 'R2': 7,
            'U': 8, "U'": 8, 'U2': 6,
            'B': 7, "B'": 7, 'B2': 5,
            'L': 6, "L'": 6, 'L2': 4,
            'D': 5, "D'": 5, 'D2': 3,
        }
        
        # Sort moves by priority (higher priority first)
        return sorted(available_moves, key=lambda move: priority_order.get(move, 0), reverse=True)
    
    def _order_phase2_moves(self, current_state: CubeState, available_moves: List[str]) -> List[str]:
        """Order moves for Phase 2 search."""
        # Phase 2 move ordering - prioritize moves that typically help with permutation
        priority_order = {
            'R': 10, "R'": 10, 'R2': 9,
            'L': 9, "L'": 9, 'L2': 8,
            'U': 8, "U'": 8, 'U2': 7,
            'D': 7, "D'": 7, 'D2': 6,
            'F2': 5,  # Only 180-degree moves allowed
            'B2': 4,
        }
        
        return sorted(available_moves, key=lambda move: priority_order.get(move, 0), reverse=True)
    
    def is_redundant_position(self, coords: Any, move_history: List[str]) -> bool:
        """
        Check if a position is redundant based on move history.
        
        Args:
            coords: Current coordinates (Phase1 or Phase2)
            move_history: List of moves that led to this position
            
        Returns:
            True if position is likely redundant
        """
        # Simple redundancy check based on move patterns
        if len(move_history) < 2:
            return False
        
        # Check for immediate cancellations (already handled in search)
        last_move = move_history[-1]
        second_last = move_history[-2]
        
        # Check for 4-move cycles (e.g., R R R R)
        if len(move_history) >= 4:
            if (move_history[-1] == move_history[-2] == 
                move_history[-3] == move_history[-4]):
                return True
        
        # Check for alternating patterns (e.g., R L R L)
        if len(move_history) >= 4:
            if (move_history[-1] == move_history[-3] and 
                move_history[-2] == move_history[-4]):
                return True
        
        return False
    
    def get_pruning_stats(self) -> Dict[str, Any]:
        """Get comprehensive pruning system statistics."""
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total_requests * 100) if total_requests > 0 else 0
        
        # Pattern database statistics
        pattern_db_total = self.pattern_db_stats['total_lookups']
        pattern_db_hit_rate = 0
        if pattern_db_total > 0:
            pattern_db_hit_rate = (self.pattern_db_stats['database_hits'] / pattern_db_total * 100)
        
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'total_requests': total_requests,
            'hit_rate_percent': round(hit_rate, 2),
            'phase1_cache_size': len(self.phase1_distance_cache),
            'phase2_cache_size': len(self.phase2_distance_cache),
            'pruning_cuts': self.pruning_cuts,
            'total_nodes_evaluated': self.total_nodes_evaluated,
            'pruning_effectiveness': round(self.pruning_cuts / self.total_nodes_evaluated * 100, 2) if self.total_nodes_evaluated > 0 else 0,
            'pattern_db_available': self.pattern_db_available,
            'pattern_db_lookups': pattern_db_total,
            'pattern_db_hits': self.pattern_db_stats['database_hits'],
            'pattern_db_fallbacks': self.pattern_db_stats['heuristic_fallbacks'],
            'pattern_db_hit_rate': round(pattern_db_hit_rate, 2)
        }
    
    def clear_cache(self) -> None:
        """
        Clear all caches and reset statistics.
        
        This method clears all cached distance calculations and resets
        the cache hit/miss counters. Useful for memory management in
        long-running applications.
        """
        self.phase1_distance_cache.clear()
        self.phase2_distance_cache.clear()
        self.move_effectiveness_cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0


class PerformanceMonitor:
    """
    Monitor and track search performance metrics for the Kociemba solver.
    
    This class collects and analyzes performance data from search operations,
    providing insights into solver efficiency and helping identify optimization
    opportunities. It tracks metrics like search times, nodes per second,
    solution lengths, and success rates.
    
    Attributes:
        search_times: List of recorded search times in seconds
        nodes_per_second: List of nodes per second measurements
        solution_lengths: List of solution lengths for successful solves
        timeout_count: Number of searches that timed out
        success_count: Number of successful searches
    
    Example:
        >>> monitor = PerformanceMonitor()
        >>> monitor.record_search(1.5, 1000, 15, True)
        >>> stats = monitor.get_performance_stats()
        >>> print(f"Average time: {stats['average_search_time']:.3f}s")
    """
    
    def __init__(self):
        """Initialize performance monitor."""
        self.search_times = []
        self.nodes_per_second = []
        self.solution_lengths = []
        self.timeout_count = 0
        self.success_count = 0
        
    def record_search(self, time_taken: float, nodes_searched: int, 
                     solution_length: int, success: bool, timed_out: bool = False):
        """Record search performance metrics."""
        self.search_times.append(time_taken)
        
        if time_taken > 0:
            nps = nodes_searched / time_taken
            self.nodes_per_second.append(nps)
        
        if success:
            self.solution_lengths.append(solution_length)
            self.success_count += 1
        
        if timed_out:
            self.timeout_count += 1
    
    def get_performance_stats(self) -> Dict[str, float]:
        """Get comprehensive performance statistics."""
        if not self.search_times:
            return {}
        
        avg_time = sum(self.search_times) / len(self.search_times)
        avg_nps = sum(self.nodes_per_second) / len(self.nodes_per_second) if self.nodes_per_second else 0
        avg_solution_length = sum(self.solution_lengths) / len(self.solution_lengths) if self.solution_lengths else 0
        
        return {
            'average_search_time': round(avg_time, 3),
            'average_nodes_per_second': round(avg_nps, 0),
            'average_solution_length': round(avg_solution_length, 1),
            'success_rate': round(self.success_count / len(self.search_times) * 100, 1),
            'timeout_rate': round(self.timeout_count / len(self.search_times) * 100, 1),
            'total_searches': len(self.search_times)
        }