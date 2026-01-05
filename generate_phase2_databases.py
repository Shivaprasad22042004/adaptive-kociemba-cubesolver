#!/usr/bin/env python3

"""
Generate Phase 2 Pattern Databases

This script generates all Phase 2 pattern databases for the Kociemba algorithm:
- Edge Permutation Database (40,320 entries)
- Corner Permutation Database (40,320 entries)  
- Slice Permutation Database (24 entries)
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.pattern_db import PatternDatabaseGenerator, PatternDatabaseStorage
from src.pattern_db.validator import PatternDatabaseValidator


def generate_phase2_databases():
    """Generate all Phase 2 pattern databases."""
    
    print("🚀 Generating Phase 2 Pattern Databases")
    print("=" * 60)
    print("⚠️  Note: Phase 2 databases are larger and will take longer to generate")
    print("   Expected generation time: 5-15 minutes per database")
    print()
    
    # Initialize components
    generator = PatternDatabaseGenerator()
    storage = PatternDatabaseStorage("databases")
    validator = PatternDatabaseValidator("databases")
    
    databases_to_generate = [
        {
            'name': 'Edge Permutation',
            'type': 'Phase2_EdgePermutation',
            'generator_func': generator.generate_phase2_edge_permutation_db,
            'expected_size': 40320,
            'description': 'Minimum moves to permute edges in Phase 2'
        },
        {
            'name': 'Corner Permutation', 
            'type': 'Phase2_CornerPermutation',
            'generator_func': generator.generate_phase2_corner_permutation_db,
            'expected_size': 40320,
            'description': 'Minimum moves to permute corners in Phase 2'
        },
        {
            'name': 'Slice Permutation',
            'type': 'Phase2_SlicePermutation', 
            'generator_func': generator.generate_phase2_slice_permutation_db,
            'expected_size': 24,
            'description': 'Minimum moves to permute middle slice edges in Phase 2'
        }
    ]
    
    total_start_time = time.time()
    successful_databases = 0
    
    for i, db_info in enumerate(databases_to_generate, 1):
        print(f"\\n{i}. Generating {db_info['name']} Database")
        print(f"   Description: {db_info['description']}")
        print(f"   Expected size: {db_info['expected_size']:,} entries")
        
        if db_info['expected_size'] > 1000:
            estimated_time = db_info['expected_size'] / 100  # Rough estimate: 100 entries/second
            print(f"   Estimated time: {estimated_time/60:.1f} minutes")
        
        print("-" * 50)
        
        try:
            # Generate database
            start_time = time.time()
            print(f"   🔄 Starting generation at {time.strftime('%H:%M:%S')}...")
            
            database = db_info['generator_func']()
            generation_time = time.time() - start_time
            
            if not database:
                print(f"   ❌ Failed to generate {db_info['name']} database")
                continue
            
            print(f"   ✅ Generated {len(database):,} entries in {generation_time/60:.1f} minutes")
            
            # Validate basic properties
            max_distance = max(database.values()) if database else 0
            solved_distance = database.get(0, -1)
            
            print(f"   📊 Max distance: {max_distance}")
            print(f"   📊 Solved state distance: {solved_distance}")
            
            if solved_distance != 0:
                print(f"   ⚠️  Warning: Solved state should have distance 0, got {solved_distance}")
            
            # Calculate statistics
            distance_distribution = {}
            for distance in database.values():
                distance_distribution[distance] = distance_distribution.get(distance, 0) + 1
            
            print(f"   📊 Distance distribution:")
            for dist in sorted(distance_distribution.keys())[:10]:  # Show first 10 distances
                count = distance_distribution[dist]
                percentage = count / len(database) * 100
                print(f"      Distance {dist}: {count:,} states ({percentage:.1f}%)")
            
            if len(distance_distribution) > 10:
                print(f"      ... and {len(distance_distribution) - 10} more distances")
            
            # Save database
            print(f"   💾 Saving database...")
            filepath = storage.save_database(
                database,
                db_info['type'],
                compression=True,
                generation_time=generation_time
            )
            
            if filepath:
                print(f"   ✅ Saved to: {filepath}")
            else:
                print(f"   ❌ Failed to save database")
                continue
            
            # Validate database (sample validation for large databases)
            print(f"   🔍 Validating database...")
            sample_size = min(1000, len(database) // 10)  # Sample 10% or max 1000 entries
            validation_result = validator.validate_database(db_info['type'], sample_size=sample_size)
            
            if validation_result.is_valid:
                print(f"   ✅ Validation passed: {validation_result.validated_entries} entries validated")
                successful_databases += 1
            else:
                print(f"   ❌ Validation failed: {len(validation_result.errors)} errors")
                for error in validation_result.errors[:3]:
                    print(f"      - {error}")
            
            # Performance summary
            entries_per_second = len(database) / generation_time if generation_time > 0 else 0
            print(f"   ⚡ Performance: {entries_per_second:.0f} entries/second")
            
            # Memory usage estimate
            memory_usage = len(database) * 2 / 1024  # 2 bytes per entry, convert to KB
            print(f"   💾 Estimated memory usage: {memory_usage:.1f} KB")
            
        except Exception as e:
            print(f"   ❌ Error generating {db_info['name']}: {e}")
            import traceback
            traceback.print_exc()
    
    # Final summary
    total_time = time.time() - total_start_time
    print(f"\\n🎉 Phase 2 Database Generation Complete!")
    print("=" * 60)
    print(f"✅ Successfully generated: {successful_databases}/{len(databases_to_generate)} databases")
    print(f"⏱️  Total time: {total_time/60:.1f} minutes")
    
    if successful_databases == len(databases_to_generate):
        print("🚀 All Phase 2 databases ready for use!")
        
        # Test the complete system
        print("\\n🧪 Testing complete Phase 2 system...")
        test_phase2_system()
        
        return True
    else:
        print("⚠️  Some databases failed to generate")
        return False


def test_phase2_system():
    """Test the complete Phase 2 pattern database system."""
    
    try:
        from src.pattern_db import PatternDatabaseLookup
        from src.coordinates import Phase2Coordinates
        
        print("   Initializing lookup system...")
        with PatternDatabaseLookup("databases") as lookup:
            
            # Test database availability
            available = lookup.get_available_databases()
            phase2_dbs = [db for db in available if db.startswith('Phase2')]
            
            print(f"   Available Phase 2 databases: {len(phase2_dbs)}/3")
            for db in phase2_dbs:
                print(f"      ✅ {db}")
            
            if len(phase2_dbs) == 3:
                print("   🎉 Complete Phase 2 database system available!")
                
                # Test some lookups
                test_cases = [
                    Phase2Coordinates(0, 0, 0),      # Solved state
                    Phase2Coordinates(1, 0, 0),      # Edge permutation only
                    Phase2Coordinates(0, 1, 0),      # Corner permutation only
                    Phase2Coordinates(0, 0, 1),      # Slice permutation only
                    Phase2Coordinates(100, 50, 2),   # Mixed state
                ]
                
                print("   Testing Phase 2 distance lookups...")
                for coords in test_cases:
                    distance = lookup.lookup_phase2_distance(coords)
                    print(f"      {coords} → {distance} moves")
                
                # Performance benchmark
                print("   Running performance benchmark...")
                benchmark_results = lookup.benchmark_lookup_performance(1000)
                
                avg_time = benchmark_results['average_time_us']
                if avg_time < 10:
                    print(f"   ✅ Excellent performance: {avg_time:.2f} μs average")
                elif avg_time < 100:
                    print(f"   ✅ Good performance: {avg_time:.2f} μs average")
                else:
                    print(f"   ⚠️  Performance could be improved: {avg_time:.2f} μs average")
                
                print(f"   📊 Lookups per second: {benchmark_results['lookups_per_second']:,.0f}")
                
                # Test complete system (Phase 1 + Phase 2)
                print("\\n   Testing complete pattern database system...")
                all_dbs = [db for db in available if db.startswith('Phase')]
                print(f"   Total databases available: {len(all_dbs)}/6")
                
                if len(all_dbs) == 6:
                    print("   🎉 Complete pattern database system operational!")
                    
                    # Calculate total memory usage
                    stats = lookup.get_lookup_stats()
                    print(f"   📊 Database coverage: {stats['database_coverage']:.1%}")
                    print(f"   📊 Cache hit rate: {stats['database_hit_rate']:.1%}")
                else:
                    print("   ⚠️  Incomplete pattern database system")
                
            else:
                print("   ⚠️  Incomplete Phase 2 database system")
    
    except Exception as e:
        print(f"   ❌ Error testing Phase 2 system: {e}")


if __name__ == "__main__":
    print("⚠️  WARNING: Phase 2 database generation can take 15-30 minutes!")
    print("   This will generate large databases (40,320 entries each)")
    print("   Make sure you have sufficient time and system resources.")
    print()
    
    response = input("Do you want to continue? (y/N): ").strip().lower()
    if response not in ['y', 'yes']:
        print("Generation cancelled.")
        sys.exit(0)
    
    success = generate_phase2_databases()
    sys.exit(0 if success else 1)