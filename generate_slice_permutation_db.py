#!/usr/bin/env python3

"""
Generate Phase 2 Slice Permutation Database

This script generates just the Phase 2 Slice Permutation database (24 entries)
as a quick test before generating the larger databases.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.pattern_db import PatternDatabaseGenerator, PatternDatabaseStorage
from src.pattern_db.validator import PatternDatabaseValidator


def generate_slice_permutation_database():
    """Generate Phase 2 Slice Permutation database."""
    
    print("🚀 Generating Phase 2 Slice Permutation Database")
    print("=" * 60)
    
    # Initialize components
    generator = PatternDatabaseGenerator()
    storage = PatternDatabaseStorage("databases")
    validator = PatternDatabaseValidator("databases")
    
    try:
        print("🔄 Generating Phase 2 Slice Permutation database...")
        print("   Expected size: 24 entries (4! permutations)")
        print("   Description: Minimum moves to permute middle slice edges in Phase 2")
        print("-" * 50)
        
        # Generate database
        start_time = time.time()
        database = generator.generate_phase2_slice_permutation_db()
        generation_time = time.time() - start_time
        
        if not database:
            print("   ❌ Failed to generate database")
            return False
        
        print(f"   ✅ Generated {len(database):,} entries in {generation_time:.2f}s")
        
        # Validate basic properties
        max_distance = max(database.values()) if database else 0
        solved_distance = database.get(0, -1)
        
        print(f"   📊 Max distance: {max_distance}")
        print(f"   📊 Solved state distance: {solved_distance}")
        
        if solved_distance != 0:
            print(f"   ⚠️  Warning: Solved state should have distance 0, got {solved_distance}")
        
        # Show all entries (since there are only 24)
        print(f"   📊 Complete distance distribution:")
        distance_distribution = {}
        for distance in database.values():
            distance_distribution[distance] = distance_distribution.get(distance, 0) + 1
        
        for dist in sorted(distance_distribution.keys()):
            count = distance_distribution[dist]
            percentage = count / len(database) * 100
            print(f"      Distance {dist}: {count:,} states ({percentage:.1f}%)")
        
        # Save database
        print(f"   💾 Saving database...")
        filepath = storage.save_database(
            database,
            "Phase2_SlicePermutation",
            compression=True,
            generation_time=generation_time
        )
        
        if filepath:
            print(f"   ✅ Saved to: {filepath}")
        else:
            print(f"   ❌ Failed to save database")
            return False
        
        # Validate database
        print(f"   🔍 Validating database...")
        validation_result = validator.validate_database("Phase2_SlicePermutation", sample_size=None)  # Validate all entries
        
        if validation_result.is_valid:
            print(f"   ✅ Validation passed: {validation_result.validated_entries} entries validated")
        else:
            print(f"   ❌ Validation failed: {len(validation_result.errors)} errors")
            for error in validation_result.errors:
                print(f"      - {error}")
            return False
        
        # Performance summary
        entries_per_second = len(database) / generation_time if generation_time > 0 else 0
        print(f"   ⚡ Performance: {entries_per_second:.0f} entries/second")
        
        # Test the database
        print("\\n🧪 Testing Phase 2 Slice Permutation database...")
        test_slice_permutation_database()
        
        print("\\n🎉 Phase 2 Slice Permutation Database Complete!")
        return True
        
    except Exception as e:
        print(f"   ❌ Error generating database: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_slice_permutation_database():
    """Test the Phase 2 Slice Permutation database."""
    
    try:
        from src.pattern_db import PatternDatabaseLookup
        from src.coordinates import Phase2Coordinates
        
        print("   Initializing lookup system...")
        with PatternDatabaseLookup("databases") as lookup:
            
            # Test database availability
            if lookup.is_database_available("Phase2_SlicePermutation"):
                print("   ✅ Phase2_SlicePermutation database available")
                
                # Test some lookups
                test_cases = [
                    Phase2Coordinates(0, 0, 0),      # Solved state
                    Phase2Coordinates(0, 0, 1),      # Slice permutation only
                    Phase2Coordinates(0, 0, 5),      # Different slice permutation
                    Phase2Coordinates(0, 0, 10),     # Another slice permutation
                    Phase2Coordinates(0, 0, 23),     # Maximum slice permutation
                ]
                
                print("   Testing Phase 2 slice permutation lookups...")
                for coords in test_cases:
                    distance = lookup.lookup_phase2_distance(coords)
                    print(f"      {coords} → {distance} moves")
                
                # Show all available databases
                available = lookup.get_available_databases()
                print(f"   📊 Total databases available: {len(available)}")
                for db in sorted(available):
                    print(f"      ✅ {db}")
                
            else:
                print("   ❌ Phase2_SlicePermutation database not available")
    
    except Exception as e:
        print(f"   ❌ Error testing database: {e}")


if __name__ == "__main__":
    success = generate_slice_permutation_database()
    sys.exit(0 if success else 1)