"""
Simplified Move Table System for Kociemba Algorithm

This module provides a direct approach to coordinate transitions
that works reliably with our existing coordinate system.
"""

from typing import Dict, List, Tuple
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter, Phase1Coordinates, Phase2Coordinates


class SimpleMoveTable:
    """
    Simple and reliable move table system that applies moves directly to cube states.
    
    This approach is more reliable than trying to create representative cubes
    for specific coordinates. Instead, we work with actual cube states.
    """
    
    def __init__(self):
        """Initialize the simple move table system."""
        self.converter = CoordinateConverter()
        
        # All 18 moves
        self.moves = [
            'R', 'L', 'U', 'D', 'F', 'B',
            "R'", "L'", "U'", "D'", "F'", "B'",
            'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
        ]
    
    def apply_move_to_coordinates(self, cube_state: CubeState, move: str) -> Tuple[Phase1Coordinates, Phase2Coordinates]:
        """
        Apply a move to a cube state and return the new coordinates.
        
        Args:
            cube_state: Current cube state
            move: Move to apply
            
        Returns:
            Tuple of (new_phase1_coords, new_phase2_coords)
        """
        # Create a copy and apply the move
        new_cube = cube_state.copy()
        new_cube.apply_move(move)
        
        # Calculate new coordinates
        phase1_coords = self.converter.cube_to_phase1_coordinates(new_cube)
        phase2_coords = self.converter.cube_to_phase2_coordinates(new_cube)
        
        return phase1_coords, phase2_coords
    
    def get_phase1_transitions(self, cube_state: CubeState, move: str) -> Phase1Coordinates:
        """Get Phase 1 coordinate transitions for a move."""
        new_cube = cube_state.copy()
        new_cube.apply_move(move)
        return self.converter.cube_to_phase1_coordinates(new_cube)
    
    def get_phase2_transitions(self, cube_state: CubeState, move: str) -> Phase2Coordinates:
        """Get Phase 2 coordinate transitions for a move."""
        new_cube = cube_state.copy()
        new_cube.apply_move(move)
        return self.converter.cube_to_phase2_coordinates(new_cube)
    
    def get_all_transitions(self, cube_state: CubeState) -> Dict[str, Tuple[Phase1Coordinates, Phase2Coordinates]]:
        """
        Get coordinate transitions for all possible moves.
        
        Args:
            cube_state: Current cube state
            
        Returns:
            Dictionary mapping move -> (phase1_coords, phase2_coords)
        """
        transitions = {}
        
        for move in self.moves:
            phase1_coords, phase2_coords = self.apply_move_to_coordinates(cube_state, move)
            transitions[move] = (phase1_coords, phase2_coords)
        
        return transitions
    
    def is_phase1_solved(self, coords: Phase1Coordinates) -> bool:
        """Check if Phase 1 is solved (all coordinates are 0)."""
        return coords.is_phase1_solved()
    
    def is_phase2_solved(self, coords: Phase2Coordinates) -> bool:
        """Check if Phase 2 is solved (all coordinates are 0)."""
        return coords.is_phase2_solved()
    
    def is_completely_solved(self, phase1_coords: Phase1Coordinates, phase2_coords: Phase2Coordinates) -> bool:
        """Check if the cube is completely solved."""
        return self.is_phase1_solved(phase1_coords) and self.is_phase2_solved(phase2_coords)


class MoveTableCache:
    """
    Caching layer for the simple move table system to improve performance.
    """
    
    def __init__(self):
        """Initialize the caching system."""
        self.simple_table = SimpleMoveTable()
        
        # Cache for cube state -> coordinates mapping
        self.coordinate_cache = {}
        
        # Statistics
        self.cache_hits = 0
        self.cache_misses = 0
    
    def get_coordinates(self, cube_state: CubeState) -> Tuple[Phase1Coordinates, Phase2Coordinates]:
        """
        Get coordinates for a cube state with caching.
        
        Args:
            cube_state: Cube state
            
        Returns:
            Tuple of (phase1_coords, phase2_coords)
        """
        # Create a hashable key from cube state
        cube_key = tuple(cube_state.state.flatten())
        
        if cube_key in self.coordinate_cache:
            self.cache_hits += 1
            return self.coordinate_cache[cube_key]
        
        self.cache_misses += 1
        
        # Calculate coordinates
        phase1_coords = self.simple_table.converter.cube_to_phase1_coordinates(cube_state)
        phase2_coords = self.simple_table.converter.cube_to_phase2_coordinates(cube_state)
        
        # Cache the result
        self.coordinate_cache[cube_key] = (phase1_coords, phase2_coords)
        
        return phase1_coords, phase2_coords
    
    def apply_move_with_cache(self, cube_state: CubeState, move: str) -> Tuple[CubeState, Phase1Coordinates, Phase2Coordinates]:
        """
        Apply a move and return new cube state and coordinates with caching.
        
        Args:
            cube_state: Current cube state
            move: Move to apply
            
        Returns:
            Tuple of (new_cube_state, phase1_coords, phase2_coords)
        """
        # Apply move
        new_cube = cube_state.copy()
        new_cube.apply_move(move)
        
        # Get coordinates with caching
        phase1_coords, phase2_coords = self.get_coordinates(new_cube)
        
        return new_cube, phase1_coords, phase2_coords
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'total_requests': total_requests,
            'hit_rate_percent': round(hit_rate, 2),
            'cache_size': len(self.coordinate_cache)
        }
    
    def clear_cache(self):
        """Clear the cache."""
        self.coordinate_cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0