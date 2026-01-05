#!/usr/bin/env python3

"""
Pattern Database Lookup System

This module provides ultra-fast lookup interface for pattern databases with
microsecond response times and automatic fallback to heuristic estimation.
"""

import time
from typing import Dict, List, Optional, Any
from pathlib import Path

from .storage import PatternDatabaseStorage, MemoryMappedDatabase
from src.coordinates import Phase1Coordinates, Phase2Coordinates


class PatternDatabaseLookup:
    """
    High-performance pattern database lookup system.
    
    This class provides microsecond-level lookups for pattern databases with
    automatic fallback to heuristic estimation when databases are unavailable.
    """
    
    def __init__(self, database_directory: str = "databases"):
        """
        Initialize the lookup system.
        
        Args:
            database_directory: Directory containing database files
        """
        self.database_directory = Path(database_directory)
        self.storage = PatternDatabaseStorage(str(database_directory))
        
        # Memory-mapped databases for ultra-fast access
        self._mmap_databases = {}
        
        # Fallback heuristic system
        self._heuristic_fallback = None
        
        # Performance statistics
        self.lookup_stats = {
            'total_lookups': 0,
            'database_hits': 0,
            'heuristic_fallbacks': 0,
            'total_lookup_time': 0.0,
            'average_lookup_time': 0.0
        }
        
        # Initialize available databases
        self._initialize_databases()
    
    def _initialize_databases(self):
        """Initialize memory-mapped databases for all available database files."""
        print("🔄 Initializing pattern database lookup system...")
        
        # Database type mappings
        database_types = [
            'Phase1_EdgeOrientation',
            'Phase1_CornerOrientation', 
            'Phase1_MiddleSlice',
            'Phase2_EdgePermutation',
            'Phase2_CornerPermutation',
            'Phase2_SlicePermutation'
        ]
        
        initialized_count = 0
        
        for db_type in database_types:
            try:
                mmap_db = self.storage.create_memory_mapped_database(db_type)
                if mmap_db:
                    self._mmap_databases[db_type] = mmap_db
                    initialized_count += 1
                    print(f"   ✅ {db_type}: Ready")
                else:
                    print(f"   ⚠️  {db_type}: Not available")
            except Exception as e:
                print(f"   ❌ {db_type}: Error - {e}")
        
        print(f"📊 Initialized {initialized_count}/{len(database_types)} databases")
        
        if initialized_count == 0:
            print("⚠️  No pattern databases available - will use heuristic fallback")
        elif initialized_count < len(database_types):
            print("⚠️  Some databases missing - partial pattern database support")
        else:
            print("🎉 Full pattern database support available!")
    
    def lookup_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """
        Lookup Phase 1 distance using pattern databases.
        
        Args:
            coords: Phase 1 coordinates
            
        Returns:
            Minimum distance estimate for Phase 1
        """
        start_time = time.perf_counter()
        
        try:
            # Get individual coordinate distances
            eo_dist = self._lookup_single_database('Phase1_EdgeOrientation', coords.edge_orientation)
            co_dist = self._lookup_single_database('Phase1_CornerOrientation', coords.corner_orientation)
            ms_dist = self._lookup_single_database('Phase1_MiddleSlice', coords.middle_slice)
            
            # Use maximum distance (most restrictive constraint)
            if eo_dist is not None and co_dist is not None and ms_dist is not None:
                distance = max(eo_dist, co_dist, ms_dist)
                self.lookup_stats['database_hits'] += 1
            else:
                # Fallback to heuristic estimation
                distance = self._heuristic_phase1_distance(coords)
                self.lookup_stats['heuristic_fallbacks'] += 1
            
            # Update statistics
            lookup_time = time.perf_counter() - start_time
            self._update_lookup_stats(lookup_time)
            
            return distance
            
        except Exception as e:
            # Fallback on any error
            distance = self._heuristic_phase1_distance(coords)
            self.lookup_stats['heuristic_fallbacks'] += 1
            
            lookup_time = time.perf_counter() - start_time
            self._update_lookup_stats(lookup_time)
            
            return distance
    
    def lookup_phase2_distance(self, coords: Phase2Coordinates) -> int:
        """
        Lookup Phase 2 distance using pattern databases.
        
        Args:
            coords: Phase 2 coordinates
            
        Returns:
            Minimum distance estimate for Phase 2
        """
        start_time = time.perf_counter()
        
        try:
            # Get individual coordinate distances
            ep_dist = self._lookup_single_database('Phase2_EdgePermutation', coords.edge_permutation)
            cp_dist = self._lookup_single_database('Phase2_CornerPermutation', coords.corner_permutation)
            sp_dist = self._lookup_single_database('Phase2_SlicePermutation', coords.slice_permutation)
            
            # Use maximum distance (most restrictive constraint)
            if ep_dist is not None and cp_dist is not None and sp_dist is not None:
                distance = max(ep_dist, cp_dist, sp_dist)
                self.lookup_stats['database_hits'] += 1
            else:
                # Fallback to heuristic estimation
                distance = self._heuristic_phase2_distance(coords)
                self.lookup_stats['heuristic_fallbacks'] += 1
            
            # Update statistics
            lookup_time = time.perf_counter() - start_time
            self._update_lookup_stats(lookup_time)
            
            return distance
            
        except Exception as e:
            # Fallback on any error
            distance = self._heuristic_phase2_distance(coords)
            self.lookup_stats['heuristic_fallbacks'] += 1
            
            lookup_time = time.perf_counter() - start_time
            self._update_lookup_stats(lookup_time)
            
            return distance
    
    def _lookup_single_database(self, database_type: str, coordinate: int) -> Optional[int]:
        """
        Lookup distance in a single pattern database.
        
        Args:
            database_type: Type of database to query
            coordinate: Coordinate value to lookup
            
        Returns:
            Distance value or None if lookup failed
        """
        if database_type not in self._mmap_databases:
            return None
        
        try:
            mmap_db = self._mmap_databases[database_type]
            return mmap_db.lookup(coordinate)
        except Exception:
            return None
    
    def is_database_available(self, database_type: str) -> bool:
        """
        Check if a specific database is available.
        
        Args:
            database_type: Type of database to check
            
        Returns:
            True if database is available and ready
        """
        return database_type in self._mmap_databases
    
    def get_available_databases(self) -> List[str]:
        """
        Get list of available databases.
        
        Returns:
            List of available database type identifiers
        """
        return list(self._mmap_databases.keys())
    
    def get_lookup_stats(self) -> Dict[str, Any]:
        """
        Get lookup performance statistics.
        
        Returns:
            Dictionary with performance metrics
        """
        stats = self.lookup_stats.copy()
        
        # Add derived statistics
        if stats['total_lookups'] > 0:
            stats['database_hit_rate'] = stats['database_hits'] / stats['total_lookups']
            stats['heuristic_fallback_rate'] = stats['heuristic_fallbacks'] / stats['total_lookups']
        else:
            stats['database_hit_rate'] = 0.0
            stats['heuristic_fallback_rate'] = 0.0
        
        # Add database availability info
        stats['available_databases'] = len(self._mmap_databases)
        stats['total_databases'] = 6  # Total expected databases
        stats['database_coverage'] = len(self._mmap_databases) / 6
        
        return stats
    
    def reset_stats(self):
        """Reset lookup statistics."""
        self.lookup_stats = {
            'total_lookups': 0,
            'database_hits': 0,
            'heuristic_fallbacks': 0,
            'total_lookup_time': 0.0,
            'average_lookup_time': 0.0
        }
    
    def _update_lookup_stats(self, lookup_time: float):
        """Update lookup performance statistics."""
        self.lookup_stats['total_lookups'] += 1
        self.lookup_stats['total_lookup_time'] += lookup_time
        self.lookup_stats['average_lookup_time'] = (
            self.lookup_stats['total_lookup_time'] / self.lookup_stats['total_lookups']
        )
    
    def _heuristic_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """
        Fallback heuristic estimation for Phase 1.
        
        Args:
            coords: Phase 1 coordinates
            
        Returns:
            Heuristic distance estimate
        """
        # Import here to avoid circular dependency
        if self._heuristic_fallback is None:
            try:
                from src.pruning import PruningSystem
                self._heuristic_fallback = PruningSystem()
            except ImportError:
                # Minimal fallback if pruning system not available
                return self._minimal_phase1_heuristic(coords)
        
        return self._heuristic_fallback.estimate_phase1_distance(coords)
    
    def _heuristic_phase2_distance(self, coords: Phase2Coordinates) -> int:
        """
        Fallback heuristic estimation for Phase 2.
        
        Args:
            coords: Phase 2 coordinates
            
        Returns:
            Heuristic distance estimate
        """
        # Import here to avoid circular dependency
        if self._heuristic_fallback is None:
            try:
                from src.pruning import PruningSystem
                self._heuristic_fallback = PruningSystem()
            except ImportError:
                # Minimal fallback if pruning system not available
                return self._minimal_phase2_heuristic(coords)
        
        return self._heuristic_fallback.estimate_phase2_distance(coords)
    
    def _minimal_phase1_heuristic(self, coords: Phase1Coordinates) -> int:
        """Minimal Phase 1 heuristic when no other system available."""
        if coords.is_phase1_solved():
            return 0
        
        distance = 0
        if coords.edge_orientation != 0:
            distance += 1
        if coords.corner_orientation != 0:
            distance += 1
        if coords.middle_slice != 0:
            distance += 1
        
        return distance
    
    def _minimal_phase2_heuristic(self, coords: Phase2Coordinates) -> int:
        """Minimal Phase 2 heuristic when no other system available."""
        if coords.is_phase2_solved():
            return 0
        
        distance = 0
        if coords.edge_permutation != 0:
            distance += 1
        if coords.corner_permutation != 0:
            distance += 1
        if coords.slice_permutation != 0:
            distance += 1
        
        return max(distance, 1)
    
    def benchmark_lookup_performance(self, num_lookups: int = 10000) -> Dict[str, float]:
        """
        Benchmark lookup performance.
        
        Args:
            num_lookups: Number of lookups to perform for benchmarking
            
        Returns:
            Performance metrics in microseconds
        """
        print(f"🏃 Benchmarking lookup performance with {num_lookups:,} lookups...")
        
        # Reset stats for clean benchmark
        self.reset_stats()
        
        # Test Phase 1 lookups
        phase1_times = []
        for i in range(num_lookups // 2):
            coords = Phase1Coordinates(
                edge_orientation=i % 2048,
                corner_orientation=i % 2187,
                middle_slice=i % 495
            )
            
            start_time = time.perf_counter()
            self.lookup_phase1_distance(coords)
            lookup_time = time.perf_counter() - start_time
            phase1_times.append(lookup_time * 1_000_000)  # Convert to microseconds
        
        # Test Phase 2 lookups
        phase2_times = []
        for i in range(num_lookups // 2):
            coords = Phase2Coordinates(
                edge_permutation=i % 40320,
                corner_permutation=i % 40320,
                slice_permutation=i % 24
            )
            
            start_time = time.perf_counter()
            self.lookup_phase2_distance(coords)
            lookup_time = time.perf_counter() - start_time
            phase2_times.append(lookup_time * 1_000_000)  # Convert to microseconds
        
        # Calculate statistics
        all_times = phase1_times + phase2_times
        
        results = {
            'total_lookups': len(all_times),
            'average_time_us': sum(all_times) / len(all_times),
            'min_time_us': min(all_times),
            'max_time_us': max(all_times),
            'median_time_us': sorted(all_times)[len(all_times) // 2],
            'phase1_average_us': sum(phase1_times) / len(phase1_times),
            'phase2_average_us': sum(phase2_times) / len(phase2_times),
            'lookups_per_second': len(all_times) / (sum(all_times) / 1_000_000)
        }
        
        print(f"📊 Benchmark Results:")
        print(f"   Average lookup time: {results['average_time_us']:.2f} μs")
        print(f"   Min/Max time: {results['min_time_us']:.2f} / {results['max_time_us']:.2f} μs")
        print(f"   Median time: {results['median_time_us']:.2f} μs")
        print(f"   Phase 1 average: {results['phase1_average_us']:.2f} μs")
        print(f"   Phase 2 average: {results['phase2_average_us']:.2f} μs")
        print(f"   Lookups per second: {results['lookups_per_second']:,.0f}")
        
        # Get final stats
        final_stats = self.get_lookup_stats()
        print(f"   Database hit rate: {final_stats['database_hit_rate']:.1%}")
        print(f"   Heuristic fallback rate: {final_stats['heuristic_fallback_rate']:.1%}")
        
        return results
    
    def close(self):
        """Close all memory-mapped databases."""
        for mmap_db in self._mmap_databases.values():
            try:
                mmap_db.close()
            except:
                pass
        self._mmap_databases.clear()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def main():
    """Test the pattern database lookup system."""
    
    print("🧪 Testing Pattern Database Lookup System")
    print("=" * 50)
    
    try:
        with PatternDatabaseLookup("test_databases") as lookup:
            
            # Test database availability
            print("Testing database availability...")
            available = lookup.get_available_databases()
            print(f"Available databases: {available}")
            
            # Test Phase 1 lookups
            print("\\nTesting Phase 1 lookups...")
            test_coords = [
                Phase1Coordinates(0, 0, 0),      # Solved state
                Phase1Coordinates(1, 0, 0),      # Edge orientation only
                Phase1Coordinates(0, 1, 0),      # Corner orientation only
                Phase1Coordinates(0, 0, 1),      # Middle slice only
                Phase1Coordinates(100, 50, 10),  # Mixed state
            ]
            
            for coords in test_coords:
                distance = lookup.lookup_phase1_distance(coords)
                print(f"   {coords} → {distance} moves")
            
            # Test Phase 2 lookups
            print("\\nTesting Phase 2 lookups...")
            test_coords2 = [
                Phase2Coordinates(0, 0, 0),        # Solved state
                Phase2Coordinates(1, 0, 0),        # Edge permutation only
                Phase2Coordinates(0, 1, 0),        # Corner permutation only
                Phase2Coordinates(0, 0, 1),        # Slice permutation only
                Phase2Coordinates(1000, 500, 5),   # Mixed state
            ]
            
            for coords in test_coords2:
                distance = lookup.lookup_phase2_distance(coords)
                print(f"   {coords} → {distance} moves")
            
            # Test performance
            print("\\nTesting lookup performance...")
            stats = lookup.get_lookup_stats()
            print(f"Lookup statistics:")
            for key, value in stats.items():
                if isinstance(value, float):
                    print(f"   {key}: {value:.6f}")
                else:
                    print(f"   {key}: {value}")
            
            # Run benchmark if databases are available
            if available:
                print("\\nRunning performance benchmark...")
                benchmark_results = lookup.benchmark_lookup_performance(1000)
                
                if benchmark_results['average_time_us'] < 10:
                    print("✅ Excellent performance! (<10 μs average)")
                elif benchmark_results['average_time_us'] < 100:
                    print("✅ Good performance! (<100 μs average)")
                else:
                    print("⚠️  Performance could be improved")
            
            print("\\n🎉 Lookup system test completed!")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()