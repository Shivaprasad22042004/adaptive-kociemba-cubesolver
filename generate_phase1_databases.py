#!/usr/bin/env python3

"""
Generate Phase 1 Pattern Databases

This script generates all Phase 1 pattern databases for the Kociemba algorithm:
- Edge Orientation Database (2,048 entries)
- Corner Orientation Database (2,187 entries)  
- Middle Slice Database (495 entries)
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.pattern_db import PatternDatabaseGenerator, PatternDatabaseStorage
from src.pattern_db.validator import PatternDatabaseValidator


def generate_phase1_databases():
    """Generate all Phase 1 pattern databases."""
    
    print("🚀 Generating Phase 1 Pattern Databases")
    print("=" * 60)
    
    # Initialize components
    generator = PatternDatabaseGenerator()
    storage = PatternDatabaseStorage("databases")
    validator = PatternDatabaseValidator("databases")
    
    databases_to_generate = [
        {
            'name': 'Edge Orientation',
            'type': 'Phase1_EdgeOrientation',
            'generator_func': generator.generate_phase1_edge_orientation_db,
            'expected_size': 2048,
            'description': 'Minimum moves to orient all edges'
        },
        {
            'name': 'Corner Orientation', 
            'type': 'Phase1_CornerOrientation',
            'generator_func': generator.generate_phase1_corner_orientation_db,
            'expected_size': 2187,
            'description': 'Minimum moves to orient all corners'
        },
        {
            'name': 'Middle Slice',
            'type': 'Phase1_MiddleSlice', 
            'generator_func': generator.generate_phase1_middle_slice_db,
            'expected_size': 495,
            'description': 'Minimum moves to get middle slice edges in place'
        }
    ]
    
    total_start_time = time.time()
    successful_databases = 0
    
    for i, db_info in enumerate(databases_to_generate, 1):
        print(f"\\n{i}. Generating {db_info['name']} Database")
        print(f"   Description: {db_info['description']}")
        print(f"   Expected size: {db_info['expected_size']:,} entries")
        print("-" * 50)
        
        try:
            # Generate database
            start_time = time.time()
            database = db_info['generator_func']()
            generation_time = time.time() - start_time
            
            if not database:
                print(f"   ❌ Failed to generate {db_info['name']} database")
                continue
            
            print(f"   ✅ Generated {len(database):,} entries in {generation_time:.1f}s")
            
            # Validate basic properties
            max_distance = max(database.values()) if database else 0
            solved_distance = database.get(0, -1)
            
            print(f"   📊 Max distance: {max_distance}")
            print(f"   📊 Solved state distance: {solved_distance}")
            
            if solved_distance != 0:
                print(f"   ⚠️  Warning: Solved state should have distance 0, got {solved_distance}")
            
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
            
            # Validate database
            print(f"   🔍 Validating database...")
            validation_result = validator.validate_database(db_info['type'], sample_size=200)
            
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
            
        except Exception as e:
            print(f"   ❌ Error generating {db_info['name']}: {e}")
            import traceback
            traceback.print_exc()
    
    # Final summary
    total_time = time.time() - total_start_time
    print(f"\\n🎉 Phase 1 Database Generation Complete!")
    print("=" * 60)
    print(f"✅ Successfully generated: {successful_databases}/{len(databases_to_generate)} databases")
    print(f"⏱️  Total time: {total_time:.1f} seconds")
    
    if successful_databases == len(databases_to_generate):
        print("🚀 All Phase 1 databases ready for use!")
        
        # Test the complete system
        print("\\n🧪 Testing complete Phase 1 system...")
        test_phase1_system()
        
        return True
    else:
        print("⚠️  Some databases failed to generate")
        return False


def test_phase1_system():
    """Test the complete Phase 1 pattern database system."""
    
    try:
        from src.pattern_db import PatternDatabaseLookup
        from src.coordinates import Phase1Coordinates
        
        print("   Initializing lookup system...")
        with PatternDatabaseLookup("databases") as lookup:
            
            # Test database availability
            available = lookup.get_available_databases()
            phase1_dbs = [db for db in available if db.startswith('Phase1')]
            
            print(f"   Available Phase 1 databases: {len(phase1_dbs)}/3")
            for db in phase1_dbs:
                print(f"      ✅ {db}")
            
            if len(phase1_dbs) == 3:
                print("   🎉 Complete Phase 1 database system available!")
                
                # Test some lookups
                test_cases = [
                    Phase1Coordinates(0, 0, 0),      # Solved state
                    Phase1Coordinates(1, 0, 0),      # Edge orientation only
                    Phase1Coordinates(0, 1, 0),      # Corner orientation only
                    Phase1Coordinates(0, 0, 1),      # Middle slice only
                    Phase1Coordinates(10, 5, 2),     # Mixed state
                ]
                
                print("   Testing Phase 1 distance lookups...")
                for coords in test_cases:
                    distance = lookup.lookup_phase1_distance(coords)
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
                
            else:
                print("   ⚠️  Incomplete Phase 1 database system")
    
    except Exception as e:
        print(f"   ❌ Error testing Phase 1 system: {e}")


if __name__ == "__main__":
    success = generate_phase1_databases()
    sys.exit(0 if success else 1)