#!/usr/bin/env python3

"""
Pattern Database Generator

This module implements the core pattern database generation using breadth-first
search from the solved state. It generates perfect distance lookup tables for
all coordinate subproblems in the Kociemba algorithm.
"""

import time
import threading
from collections import deque
from typing import Dict, List, Callable, Optional, Tuple, Any
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter, Phase1Coordinates, Phase2Coordinates


@dataclass
class GenerationProgress:
    """Progress tracking for database generation."""
    total_states: int
    processed_states: int
    current_depth: int
    max_depth: int
    start_time: float
    estimated_completion: float
    states_per_second: float


class PatternDatabaseGenerator:
    """
    Pattern database generator using breadth-first search.
    
    This class generates pattern databases by performing exhaustive BFS from
    the solved cube state, computing the minimum number of moves needed to
    solve each coordinate subproblem.
    """
    
    def __init__(self, progress_callback: Optional[Callable[[GenerationProgress], None]] = None):
        """
        Initialize the pattern database generator.
        
        Args:
            progress_callback: Optional callback function for progress updates
        """
        self.converter = CoordinateConverter()
        self.progress_callback = progress_callback
        self.should_stop = False
        
        # All 18 possible moves for cube manipulation
        self.all_moves = [
            'R', 'L', 'U', 'D', 'F', 'B',
            "R'", "L'", "U'", "D'", "F'", "B'",
            'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
        ]
        
        # Phase 2 restricted moves (preserve Phase 1 properties)
        self.phase2_moves = [
            'R', 'R2', "R'", 'L', 'L2', "L'",
            'U', 'U2', "U'", 'D', 'D2', "D'",
            'F2', 'B2'
        ]
    
    def stop_generation(self):
        """Stop the current generation process."""
        self.should_stop = True
    
    def generate_phase1_edge_orientation_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 1 edge orientation.
        
        Edge orientation coordinate ranges from 0 to 2047 (2^11).
        Each entry stores the minimum number of moves needed to orient all edges.
        
        Returns:
            Dictionary mapping edge orientation coordinate to minimum distance
        """
        print("🔄 Generating Phase 1 Edge Orientation database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.edge_orientation
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.edge_orientation == 0
        
        return self._generate_database(
            coordinate_space_size=2048,  # 2^11
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.all_moves,
            database_name="Phase1_EdgeOrientation"
        )
    
    def generate_phase1_corner_orientation_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 1 corner orientation.
        
        Corner orientation coordinate ranges from 0 to 2186 (3^7).
        Each entry stores the minimum number of moves needed to orient all corners.
        
        Returns:
            Dictionary mapping corner orientation coordinate to minimum distance
        """
        print("🔄 Generating Phase 1 Corner Orientation database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.corner_orientation
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.corner_orientation == 0
        
        return self._generate_database(
            coordinate_space_size=2187,  # 3^7
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.all_moves,
            database_name="Phase1_CornerOrientation"
        )
    
    def generate_phase1_middle_slice_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 1 middle slice.
        
        Middle slice coordinate ranges from 0 to 494 (C(12,4)).
        Each entry stores the minimum number of moves needed to get middle slice edges
        into the middle slice positions.
        
        Returns:
            Dictionary mapping middle slice coordinate to minimum distance
        """
        print("🔄 Generating Phase 1 Middle Slice database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.middle_slice
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase1_coordinates(cube)
            return coords.middle_slice == 0
        
        return self._generate_database(
            coordinate_space_size=495,  # C(12,4)
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.all_moves,
            database_name="Phase1_MiddleSlice"
        )
    
    def generate_phase2_edge_permutation_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 2 edge permutation.
        
        Edge permutation coordinate ranges from 0 to 40319 (8!).
        Each entry stores the minimum number of moves needed to permute edges
        to their final positions using Phase 2 moves only.
        
        Returns:
            Dictionary mapping edge permutation coordinate to minimum distance
        """
        print("🔄 Generating Phase 2 Edge Permutation database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.edge_permutation
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.edge_permutation == 0
        
        return self._generate_database(
            coordinate_space_size=40320,  # 8!
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.phase2_moves,  # Only Phase 2 moves allowed
            database_name="Phase2_EdgePermutation"
        )
    
    def generate_phase2_corner_permutation_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 2 corner permutation.
        
        Corner permutation coordinate ranges from 0 to 40319 (8!).
        Each entry stores the minimum number of moves needed to permute corners
        to their final positions using Phase 2 moves only.
        
        Returns:
            Dictionary mapping corner permutation coordinate to minimum distance
        """
        print("🔄 Generating Phase 2 Corner Permutation database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.corner_permutation
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.corner_permutation == 0
        
        return self._generate_database(
            coordinate_space_size=40320,  # 8!
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.phase2_moves,  # Only Phase 2 moves allowed
            database_name="Phase2_CornerPermutation"
        )
    
    def generate_phase2_slice_permutation_db(self) -> Dict[int, int]:
        """
        Generate pattern database for Phase 2 slice permutation.
        
        Slice permutation coordinate ranges from 0 to 23 (4!).
        Each entry stores the minimum number of moves needed to permute
        middle slice edges to their final positions.
        
        Returns:
            Dictionary mapping slice permutation coordinate to minimum distance
        """
        print("🔄 Generating Phase 2 Slice Permutation database...")
        
        def get_coordinate(cube: CubeState) -> int:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.slice_permutation
        
        def is_solved(cube: CubeState) -> bool:
            coords = self.converter.cube_to_phase2_coordinates(cube)
            return coords.slice_permutation == 0
        
        return self._generate_database(
            coordinate_space_size=24,  # 4!
            coordinate_function=get_coordinate,
            solved_check=is_solved,
            moves=self.phase2_moves,  # Only Phase 2 moves allowed
            database_name="Phase2_SlicePermutation"
        )
    
    def _generate_database(self, 
                          coordinate_space_size: int,
                          coordinate_function: Callable[[CubeState], int],
                          solved_check: Callable[[CubeState], bool],
                          moves: List[str],
                          database_name: str) -> Dict[int, int]:
        """
        Core database generation using breadth-first search.
        
        This method performs exhaustive BFS from the solved state, exploring
        all reachable states and recording the minimum distance to solve
        each coordinate subproblem.
        
        Args:
            coordinate_space_size: Total number of possible coordinate values
            coordinate_function: Function to extract coordinate from cube state
            solved_check: Function to check if subproblem is solved
            moves: List of allowed moves for this subproblem
            database_name: Name for progress reporting
            
        Returns:
            Dictionary mapping coordinate to minimum distance
        """
        start_time = time.time()
        distances = {}
        
        # Start from solved cube state
        solved_cube = CubeState()
        queue = deque([(solved_cube, 0)])  # (cube_state, distance)
        
        # Track generation progress
        processed_states = 0
        current_depth = 0
        max_depth_seen = 0
        
        print(f"   Starting BFS generation for {database_name}")
        print(f"   Coordinate space size: {coordinate_space_size:,}")
        print(f"   Available moves: {len(moves)}")
        
        while queue and not self.should_stop:
            cube_state, distance = queue.popleft()
            
            # Get coordinate for this state
            coordinate = coordinate_function(cube_state)
            
            # Skip if we've already found a shorter path to this coordinate
            if coordinate in distances:
                continue
            
            # Record the distance for this coordinate
            distances[coordinate] = distance
            processed_states += 1
            
            # Update progress tracking
            if distance > current_depth:
                current_depth = distance
                max_depth_seen = max(max_depth_seen, distance)
                
                elapsed_time = time.time() - start_time
                states_per_second = processed_states / elapsed_time if elapsed_time > 0 else 0
                
                print(f"   Depth {distance}: {len(distances):,}/{coordinate_space_size:,} states "
                      f"({len(distances)/coordinate_space_size*100:.1f}%) "
                      f"- {states_per_second:.0f} states/sec")
                
                # Report progress if callback provided
                if self.progress_callback:
                    progress = GenerationProgress(
                        total_states=coordinate_space_size,
                        processed_states=len(distances),
                        current_depth=current_depth,
                        max_depth=max_depth_seen,
                        start_time=start_time,
                        estimated_completion=start_time + (elapsed_time * coordinate_space_size / len(distances)),
                        states_per_second=states_per_second
                    )
                    self.progress_callback(progress)
            
            # Generate all possible next states by applying moves
            for move in moves:
                try:
                    next_cube = cube_state.copy()
                    next_cube.apply_move(move)
                    
                    # Only add to queue if we haven't seen this coordinate yet
                    next_coordinate = coordinate_function(next_cube)
                    if next_coordinate not in distances:
                        queue.append((next_cube, distance + 1))
                        
                except Exception as e:
                    # Skip invalid moves or states
                    continue
        
        generation_time = time.time() - start_time
        
        if self.should_stop:
            print(f"   ⏹️  Generation stopped by user")
            return {}
        
        print(f"   ✅ Generation complete!")
        print(f"   Generated {len(distances):,} entries in {generation_time:.1f}s")
        print(f"   Max depth: {max_depth_seen}")
        print(f"   Coverage: {len(distances)/coordinate_space_size*100:.1f}%")
        
        # Verify we have complete coverage
        if len(distances) != coordinate_space_size:
            print(f"   ⚠️  Warning: Incomplete coverage! Expected {coordinate_space_size:,}, got {len(distances):,}")
        
        return distances
    
    def generate_all_phase1_databases(self) -> Dict[str, Dict[int, int]]:
        """
        Generate all Phase 1 pattern databases.
        
        Returns:
            Dictionary containing all Phase 1 databases
        """
        print("🚀 Generating all Phase 1 pattern databases...")
        start_time = time.time()
        
        databases = {}
        
        try:
            databases['edge_orientation'] = self.generate_phase1_edge_orientation_db()
            databases['corner_orientation'] = self.generate_phase1_corner_orientation_db()
            databases['middle_slice'] = self.generate_phase1_middle_slice_db()
            
            total_time = time.time() - start_time
            print(f"🎉 All Phase 1 databases generated in {total_time:.1f}s")
            
        except Exception as e:
            print(f"❌ Error generating Phase 1 databases: {e}")
            raise
        
        return databases
    
    def generate_all_phase2_databases(self) -> Dict[str, Dict[int, int]]:
        """
        Generate all Phase 2 pattern databases.
        
        Returns:
            Dictionary containing all Phase 2 databases
        """
        print("🚀 Generating all Phase 2 pattern databases...")
        start_time = time.time()
        
        databases = {}
        
        try:
            databases['edge_permutation'] = self.generate_phase2_edge_permutation_db()
            databases['corner_permutation'] = self.generate_phase2_corner_permutation_db()
            databases['slice_permutation'] = self.generate_phase2_slice_permutation_db()
            
            total_time = time.time() - start_time
            print(f"🎉 All Phase 2 databases generated in {total_time:.1f}s")
            
        except Exception as e:
            print(f"❌ Error generating Phase 2 databases: {e}")
            raise
        
        return databases
    
    def generate_all_databases(self) -> Dict[str, Dict[str, Dict[int, int]]]:
        """
        Generate all pattern databases for both phases.
        
        Returns:
            Dictionary containing all databases organized by phase
        """
        print("🎯 Generating complete pattern database system...")
        start_time = time.time()
        
        all_databases = {
            'phase1': {},
            'phase2': {}
        }
        
        try:
            # Generate Phase 1 databases
            all_databases['phase1'] = self.generate_all_phase1_databases()
            
            # Generate Phase 2 databases  
            all_databases['phase2'] = self.generate_all_phase2_databases()
            
            total_time = time.time() - start_time
            print(f"🎉 Complete pattern database system generated in {total_time:.1f}s")
            
            # Summary statistics
            total_entries = 0
            for phase_dbs in all_databases.values():
                for db in phase_dbs.values():
                    total_entries += len(db)
            
            print(f"📊 Total database entries: {total_entries:,}")
            print(f"📊 Estimated memory usage: {total_entries * 2 / 1024:.1f} KB")  # 2 bytes per entry
            
        except Exception as e:
            print(f"❌ Error generating complete database system: {e}")
            raise
        
        return all_databases


def main():
    """Test the pattern database generator."""
    
    def progress_callback(progress: GenerationProgress):
        """Progress callback for testing."""
        elapsed = time.time() - progress.start_time
        remaining = progress.estimated_completion - time.time()
        
        print(f"    Progress: {progress.processed_states:,}/{progress.total_states:,} "
              f"({progress.processed_states/progress.total_states*100:.1f}%) "
              f"Depth: {progress.current_depth} "
              f"ETA: {remaining:.0f}s")
    
    generator = PatternDatabaseGenerator(progress_callback)
    
    print("🧪 Testing Pattern Database Generator")
    print("=" * 50)
    
    # Test Phase 1 edge orientation database (smallest)
    try:
        print("Testing Phase 1 Edge Orientation database generation...")
        db = generator.generate_phase1_edge_orientation_db()
        print(f"✅ Generated {len(db)} entries")
        
        # Test a few known values
        if 0 in db and db[0] == 0:  # Solved state should be distance 0
            print("✅ Solved state validation passed")
        else:
            print("❌ Solved state validation failed")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()