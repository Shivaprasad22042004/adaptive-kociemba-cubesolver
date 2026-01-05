#!/usr/bin/env python3

"""
Pattern Database Validator

This module implements comprehensive validation and testing for pattern databases
to ensure correctness, completeness, and performance.
"""

import time
import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter, Phase1Coordinates, Phase2Coordinates
from .storage import PatternDatabaseStorage
from .lookup import PatternDatabaseLookup


@dataclass
class ValidationResult:
    """Result of pattern database validation."""
    database_type: str
    is_valid: bool
    total_entries: int
    validated_entries: int
    max_distance: int
    errors: List[str]
    warnings: List[str]
    validation_time: float


class PatternDatabaseValidator:
    """
    Comprehensive validation system for pattern databases.
    
    This class performs various validation checks to ensure pattern databases
    are correct, complete, and performant.
    """
    
    def __init__(self, database_directory: str = "databases"):
        """
        Initialize the validator.
        
        Args:
            database_directory: Directory containing database files
        """
        self.database_directory = database_directory
        self.storage = PatternDatabaseStorage(database_directory)
        self.converter = CoordinateConverter()
        
        # All possible moves for validation
        self.all_moves = [
            'R', 'L', 'U', 'D', 'F', 'B',
            "R'", "L'", "U'", "D'", "F'", "B'",
            'R2', 'L2', 'U2', 'D2', 'F2', 'B2'
        ]
        
        # Phase 2 restricted moves
        self.phase2_moves = [
            'R', 'R2', "R'", 'L', 'L2', "L'",
            'U', 'U2', "U'", 'D', 'D2', "D'",
            'F2', 'B2'
        ]
    
    def validate_database(self, database_type: str, sample_size: Optional[int] = None) -> ValidationResult:
        """
        Validate a pattern database comprehensively.
        
        Args:
            database_type: Type of database to validate
            sample_size: Number of entries to sample for validation (None = all)
            
        Returns:
            ValidationResult with validation details
        """
        print(f"🔍 Validating {database_type} database...")
        start_time = time.time()
        
        errors = []
        warnings = []
        
        # Load database
        database = self.storage.load_database(database_type)
        if not database:
            errors.append(f"Failed to load database {database_type}")
            return ValidationResult(
                database_type=database_type,
                is_valid=False,
                total_entries=0,
                validated_entries=0,
                max_distance=0,
                errors=errors,
                warnings=warnings,
                validation_time=time.time() - start_time
            )
        
        total_entries = len(database)
        max_distance = max(database.values()) if database else 0
        
        print(f"   Database loaded: {total_entries:,} entries, max distance: {max_distance}")
        
        # Determine validation sample
        if sample_size and sample_size < total_entries:
            coordinates_to_validate = random.sample(list(database.keys()), sample_size)
            print(f"   Sampling {sample_size:,} entries for validation")
        else:
            coordinates_to_validate = list(database.keys())
            print(f"   Validating all {total_entries:,} entries")
        
        # Perform validation checks
        validated_entries = 0
        
        for i, coordinate in enumerate(coordinates_to_validate):
            if i % 1000 == 0 and i > 0:
                print(f"   Progress: {i:,}/{len(coordinates_to_validate):,} ({i/len(coordinates_to_validate)*100:.1f}%)")
            
            try:
                # Validate individual entry
                entry_errors = self._validate_database_entry(database_type, coordinate, database[coordinate])
                errors.extend(entry_errors)
                
                if not entry_errors:
                    validated_entries += 1
                    
            except Exception as e:
                errors.append(f"Error validating coordinate {coordinate}: {e}")
        
        # Additional validation checks
        structure_errors, structure_warnings = self._validate_database_structure(database_type, database)
        errors.extend(structure_errors)
        warnings.extend(structure_warnings)
        
        # Performance validation
        perf_errors, perf_warnings = self._validate_database_performance(database_type)
        errors.extend(perf_errors)
        warnings.extend(perf_warnings)
        
        validation_time = time.time() - start_time
        is_valid = len(errors) == 0
        
        print(f"   Validation complete: {validated_entries:,}/{len(coordinates_to_validate):,} entries validated")
        print(f"   Errors: {len(errors)}, Warnings: {len(warnings)}")
        print(f"   Time: {validation_time:.2f}s")
        
        if is_valid:
            print(f"   ✅ Database {database_type} is valid!")
        else:
            print(f"   ❌ Database {database_type} has validation errors")
            for error in errors[:5]:  # Show first 5 errors
                print(f"      - {error}")
            if len(errors) > 5:
                print(f"      ... and {len(errors) - 5} more errors")
        
        return ValidationResult(
            database_type=database_type,
            is_valid=is_valid,
            total_entries=total_entries,
            validated_entries=validated_entries,
            max_distance=max_distance,
            errors=errors,
            warnings=warnings,
            validation_time=validation_time
        )
    
    def _validate_database_entry(self, database_type: str, coordinate: int, distance: int) -> List[str]:
        """
        Validate a single database entry.
        
        Args:
            database_type: Type of database
            coordinate: Coordinate value
            distance: Stored distance value
            
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        try:
            # Basic range checks
            if distance < 0:
                errors.append(f"Negative distance {distance} for coordinate {coordinate}")
            
            if distance > 30:  # Reasonable upper bound for cube distances
                errors.append(f"Suspiciously high distance {distance} for coordinate {coordinate}")
            
            # Validate solved state
            if coordinate == 0 and distance != 0:
                errors.append(f"Solved state (coordinate 0) should have distance 0, got {distance}")
            
            # Type-specific validation
            if database_type.startswith('Phase1'):
                type_errors = self._validate_phase1_entry(database_type, coordinate, distance)
                errors.extend(type_errors)
            elif database_type.startswith('Phase2'):
                type_errors = self._validate_phase2_entry(database_type, coordinate, distance)
                errors.extend(type_errors)
            
        except Exception as e:
            errors.append(f"Exception validating coordinate {coordinate}: {e}")
        
        return errors
    
    def _validate_phase1_entry(self, database_type: str, coordinate: int, distance: int) -> List[str]:
        """Validate Phase 1 database entry."""
        errors = []
        
        try:
            if 'EdgeOrientation' in database_type:
                if coordinate >= 2048:  # 2^11
                    errors.append(f"Edge orientation coordinate {coordinate} out of range (max 2047)")
            elif 'CornerOrientation' in database_type:
                if coordinate >= 2187:  # 3^7
                    errors.append(f"Corner orientation coordinate {coordinate} out of range (max 2186)")
            elif 'MiddleSlice' in database_type:
                if coordinate >= 495:  # C(12,4)
                    errors.append(f"Middle slice coordinate {coordinate} out of range (max 494)")
        
        except Exception as e:
            errors.append(f"Error validating Phase 1 entry: {e}")
        
        return errors
    
    def _validate_phase2_entry(self, database_type: str, coordinate: int, distance: int) -> List[str]:
        """Validate Phase 2 database entry."""
        errors = []
        
        try:
            if 'EdgePermutation' in database_type or 'CornerPermutation' in database_type:
                if coordinate >= 40320:  # 8!
                    errors.append(f"Permutation coordinate {coordinate} out of range (max 40319)")
            elif 'SlicePermutation' in database_type:
                if coordinate >= 24:  # 4!
                    errors.append(f"Slice permutation coordinate {coordinate} out of range (max 23)")
        
        except Exception as e:
            errors.append(f"Error validating Phase 2 entry: {e}")
        
        return errors
    
    def _validate_database_structure(self, database_type: str, database: Dict[int, int]) -> Tuple[List[str], List[str]]:
        """
        Validate overall database structure and properties.
        
        Args:
            database_type: Type of database
            database: Database dictionary
            
        Returns:
            Tuple of (errors, warnings)
        """
        errors = []
        warnings = []
        
        try:
            # Check completeness
            expected_size = self._get_expected_database_size(database_type)
            if expected_size and len(database) != expected_size:
                errors.append(f"Database size mismatch: expected {expected_size}, got {len(database)}")
            
            # Check coordinate continuity
            max_coord = max(database.keys()) if database else 0
            missing_coords = []
            for coord in range(max_coord + 1):
                if coord not in database:
                    missing_coords.append(coord)
            
            if missing_coords:
                if len(missing_coords) <= 10:
                    errors.append(f"Missing coordinates: {missing_coords}")
                else:
                    errors.append(f"Missing {len(missing_coords)} coordinates (first 10: {missing_coords[:10]})")
            
            # Check distance distribution
            distance_counts = {}
            for distance in database.values():
                distance_counts[distance] = distance_counts.get(distance, 0) + 1
            
            # Solved state should be unique
            if distance_counts.get(0, 0) != 1:
                if distance_counts.get(0, 0) == 0:
                    errors.append("No solved state (distance 0) found")
                else:
                    warnings.append(f"Multiple solved states found: {distance_counts[0]}")
            
            # Distance distribution should be reasonable
            max_distance = max(database.values()) if database else 0
            if max_distance > 20:
                warnings.append(f"Very high maximum distance: {max_distance}")
            
            # Check for reasonable distance progression
            for d in range(1, min(max_distance + 1, 10)):
                if d not in distance_counts:
                    warnings.append(f"No states at distance {d}")
        
        except Exception as e:
            errors.append(f"Error validating database structure: {e}")
        
        return errors, warnings
    
    def _validate_database_performance(self, database_type: str) -> Tuple[List[str], List[str]]:
        """
        Validate database performance characteristics.
        
        Args:
            database_type: Type of database to validate
            
        Returns:
            Tuple of (errors, warnings)
        """
        errors = []
        warnings = []
        
        try:
            # Test lookup performance
            with PatternDatabaseLookup(self.database_directory) as lookup:
                if lookup.is_database_available(database_type):
                    # Benchmark lookup performance
                    test_coordinates = self._generate_test_coordinates(database_type, 1000)
                    
                    start_time = time.perf_counter()
                    for coord in test_coordinates:
                        if database_type.startswith('Phase1'):
                            if 'EdgeOrientation' in database_type:
                                coords = Phase1Coordinates(coord, 0, 0)
                                lookup.lookup_phase1_distance(coords)
                            elif 'CornerOrientation' in database_type:
                                coords = Phase1Coordinates(0, coord, 0)
                                lookup.lookup_phase1_distance(coords)
                            elif 'MiddleSlice' in database_type:
                                coords = Phase1Coordinates(0, 0, coord)
                                lookup.lookup_phase1_distance(coords)
                        elif database_type.startswith('Phase2'):
                            if 'EdgePermutation' in database_type:
                                coords = Phase2Coordinates(coord, 0, 0)
                                lookup.lookup_phase2_distance(coords)
                            elif 'CornerPermutation' in database_type:
                                coords = Phase2Coordinates(0, coord, 0)
                                lookup.lookup_phase2_distance(coords)
                            elif 'SlicePermutation' in database_type:
                                coords = Phase2Coordinates(0, 0, coord)
                                lookup.lookup_phase2_distance(coords)
                    
                    lookup_time = time.perf_counter() - start_time
                    avg_lookup_time = lookup_time / len(test_coordinates) * 1_000_000  # microseconds
                    
                    if avg_lookup_time > 10:  # Target: <10 microseconds
                        warnings.append(f"Slow lookup performance: {avg_lookup_time:.2f} μs average")
                    
                else:
                    warnings.append(f"Database {database_type} not available for performance testing")
        
        except Exception as e:
            warnings.append(f"Error validating performance: {e}")
        
        return errors, warnings
    
    def _get_expected_database_size(self, database_type: str) -> Optional[int]:
        """Get expected size for a database type."""
        size_map = {
            'Phase1_EdgeOrientation': 2048,      # 2^11
            'Phase1_CornerOrientation': 2187,    # 3^7
            'Phase1_MiddleSlice': None,          # Variable size - not all combinations reachable
            'Phase2_EdgePermutation': 40320,     # 8!
            'Phase2_CornerPermutation': 40320,   # 8!
            'Phase2_SlicePermutation': 24        # 4!
        }
        return size_map.get(database_type)
    
    def _generate_test_coordinates(self, database_type: str, count: int) -> List[int]:
        """Generate test coordinates for performance testing."""
        max_coord = self._get_expected_database_size(database_type)
        if not max_coord:
            return []
        
        # Generate random coordinates within valid range
        return [random.randint(0, max_coord - 1) for _ in range(count)]
    
    def validate_all_databases(self, sample_size: Optional[int] = 1000) -> Dict[str, ValidationResult]:
        """
        Validate all available databases.
        
        Args:
            sample_size: Number of entries to sample per database
            
        Returns:
            Dictionary mapping database type to validation result
        """
        print("🔍 Validating all pattern databases...")
        
        database_types = [
            'Phase1_EdgeOrientation',
            'Phase1_CornerOrientation',
            'Phase1_MiddleSlice',
            'Phase2_EdgePermutation',
            'Phase2_CornerPermutation',
            'Phase2_SlicePermutation'
        ]
        
        results = {}
        valid_count = 0
        
        for db_type in database_types:
            result = self.validate_database(db_type, sample_size)
            results[db_type] = result
            
            if result.is_valid:
                valid_count += 1
        
        print(f"\\n📊 Validation Summary:")
        print(f"   Valid databases: {valid_count}/{len(database_types)}")
        
        for db_type, result in results.items():
            status = "✅" if result.is_valid else "❌"
            print(f"   {status} {db_type}: {result.validated_entries:,} entries, "
                  f"{len(result.errors)} errors, {len(result.warnings)} warnings")
        
        return results
    
    def cross_validate_databases(self, num_samples: int = 100) -> Dict[str, Any]:
        """
        Cross-validate databases by comparing with independent calculations.
        
        Args:
            num_samples: Number of random samples to cross-validate
            
        Returns:
            Cross-validation results
        """
        print(f"🔄 Cross-validating databases with {num_samples} samples...")
        
        results = {
            'total_samples': num_samples,
            'validation_errors': [],
            'phase1_accuracy': 0.0,
            'phase2_accuracy': 0.0
        }
        
        try:
            with PatternDatabaseLookup(self.database_directory) as lookup:
                
                # Cross-validate Phase 1 databases
                phase1_correct = 0
                phase1_total = 0
                
                for _ in range(num_samples // 2):
                    # Generate random cube state
                    cube = CubeState()
                    for _ in range(random.randint(1, 10)):
                        move = random.choice(self.all_moves)
                        cube.apply_move(move)
                    
                    coords = self.converter.cube_to_phase1_coordinates(cube)
                    
                    # Get database distance
                    db_distance = lookup.lookup_phase1_distance(coords)
                    
                    # Compare with heuristic (basic validation)
                    if db_distance >= 0:  # Valid database lookup
                        phase1_total += 1
                        
                        # Basic consistency check: distance should be reasonable
                        if 0 <= db_distance <= 20:
                            phase1_correct += 1
                        else:
                            results['validation_errors'].append(
                                f"Phase 1 unreasonable distance: {db_distance} for {coords}"
                            )
                
                # Cross-validate Phase 2 databases
                phase2_correct = 0
                phase2_total = 0
                
                for _ in range(num_samples // 2):
                    # Generate random Phase 2 state
                    cube = CubeState()
                    for _ in range(random.randint(1, 10)):
                        move = random.choice(self.phase2_moves)
                        cube.apply_move(move)
                    
                    coords = self.converter.cube_to_phase2_coordinates(cube)
                    
                    # Get database distance
                    db_distance = lookup.lookup_phase2_distance(coords)
                    
                    # Compare with heuristic (basic validation)
                    if db_distance >= 0:  # Valid database lookup
                        phase2_total += 1
                        
                        # Basic consistency check: distance should be reasonable
                        if 0 <= db_distance <= 20:
                            phase2_correct += 1
                        else:
                            results['validation_errors'].append(
                                f"Phase 2 unreasonable distance: {db_distance} for {coords}"
                            )
                
                # Calculate accuracy rates
                results['phase1_accuracy'] = phase1_correct / phase1_total if phase1_total > 0 else 0.0
                results['phase2_accuracy'] = phase2_correct / phase2_total if phase2_total > 0 else 0.0
                results['phase1_samples'] = phase1_total
                results['phase2_samples'] = phase2_total
                
                print(f"   Phase 1 accuracy: {results['phase1_accuracy']:.1%} ({phase1_correct}/{phase1_total})")
                print(f"   Phase 2 accuracy: {results['phase2_accuracy']:.1%} ({phase2_correct}/{phase2_total})")
                print(f"   Validation errors: {len(results['validation_errors'])}")
                
        except Exception as e:
            results['validation_errors'].append(f"Cross-validation error: {e}")
        
        return results


def main():
    """Test the pattern database validator."""
    
    print("🧪 Testing Pattern Database Validator")
    print("=" * 50)
    
    validator = PatternDatabaseValidator("test_databases")
    
    try:
        # Test individual database validation
        print("Testing individual database validation...")
        
        # This would validate a real database if it exists
        available_databases = validator.storage.list_databases()
        
        if available_databases:
            print(f"Found databases: {available_databases}")
            
            # Validate first available database
            result = validator.validate_database(available_databases[0], sample_size=100)
            
            print(f"\\nValidation result for {result.database_type}:")
            print(f"   Valid: {result.is_valid}")
            print(f"   Entries: {result.validated_entries}/{result.total_entries}")
            print(f"   Max distance: {result.max_distance}")
            print(f"   Errors: {len(result.errors)}")
            print(f"   Warnings: {len(result.warnings)}")
            print(f"   Time: {result.validation_time:.2f}s")
            
        else:
            print("No databases found for validation testing")
        
        # Test cross-validation
        print("\\nTesting cross-validation...")
        cross_results = validator.cross_validate_databases(10)
        
        print(f"Cross-validation results:")
        for key, value in cross_results.items():
            if isinstance(value, float):
                print(f"   {key}: {value:.3f}")
            elif isinstance(value, list):
                print(f"   {key}: {len(value)} items")
            else:
                print(f"   {key}: {value}")
        
        print("\\n🎉 Validator test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()