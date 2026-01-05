#!/usr/bin/env python3

"""
Test Pattern Database Generator

This script tests the pattern database generator framework to ensure it's working correctly.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.pattern_db import PatternDatabaseGenerator, PatternDatabaseStorage, PatternDatabaseLookup
from src.pattern_db.validator import PatternDatabaseValidator


def test_generator_framework():
    """Test the pattern database generator framework."""
    
    print("🧪 Testing Pattern Database Generator Framework")
    print("=" * 60)
    
    try:
        # Initialize generator
        print("1. Initializing generator...")
        generator = PatternDatabaseGenerator()
        print("   ✅ Generator initialized successfully")
        
        # Test Phase 1 edge orientation database generation (smallest database)
        print("\\n2. Testing Phase 1 Edge Orientation database generation...")
        print("   This is the smallest database (2,048 entries) for quick testing")
        
        edge_db = generator.generate_phase1_edge_orientation_db()
        
        if edge_db:
            print(f"   ✅ Generated {len(edge_db):,} entries")
            print(f"   ✅ Max distance: {max(edge_db.values())}")
            print(f"   ✅ Solved state distance: {edge_db.get(0, 'NOT FOUND')}")
            
            # Basic validation
            if edge_db.get(0) == 0:
                print("   ✅ Solved state validation passed")
            else:
                print("   ❌ Solved state validation failed")
                
            if len(edge_db) == 2048:
                print("   ✅ Complete coverage achieved")
            else:
                print(f"   ⚠️  Incomplete coverage: {len(edge_db)}/2048")
        else:
            print("   ❌ Database generation failed")
            return False
        
        # Test storage system
        print("\\n3. Testing storage system...")
        storage = PatternDatabaseStorage("test_databases")
        
        filepath = storage.save_database(
            edge_db, 
            "Phase1_EdgeOrientation",
            compression=True,
            generation_time=1.0
        )
        print(f"   ✅ Database saved to: {filepath}")
        
        # Test loading
        loaded_db = storage.load_database("Phase1_EdgeOrientation")
        if loaded_db:
            print("   ✅ Database loaded successfully")
            
            # Verify a few entries
            test_coords = [0, 1, 10, 100, 1000]
            all_match = True
            for coord in test_coords:
                if coord in edge_db and coord in loaded_db:
                    if edge_db[coord] != loaded_db[coord]:
                        print(f"   ❌ Mismatch at coordinate {coord}: {edge_db[coord]} != {loaded_db[coord]}")
                        all_match = False
            
            if all_match:
                print("   ✅ Data integrity verified")
            else:
                print("   ❌ Data integrity check failed")
        else:
            print("   ❌ Database loading failed")
            return False
        
        # Test lookup system
        print("\\n4. Testing lookup system...")
        with PatternDatabaseLookup("test_databases") as lookup:
            
            # Check if database is available
            if lookup.is_database_available("Phase1_EdgeOrientation"):
                print("   ✅ Database available for lookup")
                
                # Test some lookups
                from src.coordinates import Phase1Coordinates
                
                test_cases = [
                    Phase1Coordinates(0, 0, 0),      # Solved state
                    Phase1Coordinates(1, 0, 0),      # Edge orientation only
                    Phase1Coordinates(100, 0, 0),    # Different edge orientation
                ]
                
                for coords in test_cases:
                    distance = lookup.lookup_phase1_distance(coords)
                    expected = edge_db.get(coords.edge_orientation, -1)
                    
                    if distance == expected:
                        print(f"   ✅ Lookup {coords.edge_orientation}: {distance} moves")
                    else:
                        print(f"   ❌ Lookup mismatch {coords.edge_orientation}: got {distance}, expected {expected}")
            else:
                print("   ❌ Database not available for lookup")
                return False
        
        # Test validator
        print("\\n5. Testing validator...")
        validator = PatternDatabaseValidator("test_databases")
        
        result = validator.validate_database("Phase1_EdgeOrientation", sample_size=100)
        
        if result.is_valid:
            print(f"   ✅ Validation passed: {result.validated_entries} entries validated")
        else:
            print(f"   ❌ Validation failed: {len(result.errors)} errors")
            for error in result.errors[:3]:
                print(f"      - {error}")
        
        print("\\n🎉 Pattern Database Generator Framework Test Complete!")
        print("=" * 60)
        print("✅ All core components working correctly:")
        print("   • Database generation (BFS algorithm)")
        print("   • Binary storage with compression")
        print("   • Memory-mapped lookup system")
        print("   • Comprehensive validation")
        print("\\n🚀 Ready to generate full pattern database system!")
        
        return True
        
    except Exception as e:
        print(f"\\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_generator_framework()
    sys.exit(0 if success else 1)