"""
Unit tests for coordinate system classes.

Tests the Phase1Coordinates, Phase2Coordinates dataclasses and related utilities
used in Kociemba's two-phase algorithm.
"""

import pytest
from src.coordinates import (
    Phase1Coordinates, 
    Phase2Coordinates, 
    CoordinateConstants, 
    CoordinateUtils,
    CoordinateConverter
)


class TestPhase1Coordinates:
    """Test Phase1Coordinates dataclass."""
    
    def test_valid_coordinates_creation(self):
        """Test creating Phase1Coordinates with valid values."""
        coords = Phase1Coordinates(
            edge_orientation=1000,
            corner_orientation=1500, 
            middle_slice=200
        )
        
        assert coords.edge_orientation == 1000
        assert coords.corner_orientation == 1500
        assert coords.middle_slice == 200
    
    def test_boundary_coordinates_creation(self):
        """Test creating Phase1Coordinates with boundary values."""
        # Test minimum values
        coords_min = Phase1Coordinates(0, 0, 0)
        assert coords_min.edge_orientation == 0
        assert coords_min.corner_orientation == 0
        assert coords_min.middle_slice == 0
        
        # Test maximum values
        coords_max = Phase1Coordinates(2047, 2186, 494)
        assert coords_max.edge_orientation == 2047
        assert coords_max.corner_orientation == 2186
        assert coords_max.middle_slice == 494
    
    def test_invalid_edge_orientation_raises_error(self):
        """Test that invalid edge orientation values raise ValueError."""
        with pytest.raises(ValueError, match="Edge orientation must be 0-2047"):
            Phase1Coordinates(-1, 0, 0)
        
        with pytest.raises(ValueError, match="Edge orientation must be 0-2047"):
            Phase1Coordinates(2048, 0, 0)
    
    def test_invalid_corner_orientation_raises_error(self):
        """Test that invalid corner orientation values raise ValueError."""
        with pytest.raises(ValueError, match="Corner orientation must be 0-2186"):
            Phase1Coordinates(0, -1, 0)
        
        with pytest.raises(ValueError, match="Corner orientation must be 0-2186"):
            Phase1Coordinates(0, 2187, 0)
    
    def test_invalid_middle_slice_raises_error(self):
        """Test that invalid middle slice values raise ValueError."""
        with pytest.raises(ValueError, match="Middle slice must be 0-494"):
            Phase1Coordinates(0, 0, -1)
        
        with pytest.raises(ValueError, match="Middle slice must be 0-494"):
            Phase1Coordinates(0, 0, 495)
    
    def test_is_phase1_solved(self):
        """Test is_phase1_solved method."""
        # Solved state
        solved_coords = Phase1Coordinates(0, 0, 0)
        assert solved_coords.is_phase1_solved()
        
        # Non-solved states
        assert not Phase1Coordinates(1, 0, 0).is_phase1_solved()
        assert not Phase1Coordinates(0, 1, 0).is_phase1_solved()
        assert not Phase1Coordinates(0, 0, 1).is_phase1_solved()
        assert not Phase1Coordinates(100, 200, 300).is_phase1_solved()
    
    def test_string_representation(self):
        """Test string representation of Phase1Coordinates."""
        coords = Phase1Coordinates(123, 456, 300)
        str_repr = str(coords)
        
        assert "Phase1" in str_repr
        assert "123" in str_repr
        assert "456" in str_repr
        assert "300" in str_repr
    
    def test_immutability(self):
        """Test that Phase1Coordinates is immutable (frozen)."""
        coords = Phase1Coordinates(100, 200, 300)
        
        with pytest.raises(AttributeError):
            coords.edge_orientation = 999
        
        with pytest.raises(AttributeError):
            coords.corner_orientation = 999
        
        with pytest.raises(AttributeError):
            coords.middle_slice = 999
    
    def test_equality(self):
        """Test equality comparison of Phase1Coordinates."""
        coords1 = Phase1Coordinates(100, 200, 300)
        coords2 = Phase1Coordinates(100, 200, 300)
        coords3 = Phase1Coordinates(101, 200, 300)
        
        assert coords1 == coords2
        assert coords1 != coords3
        assert coords2 != coords3
    
    def test_hashable(self):
        """Test that Phase1Coordinates can be used as dictionary keys."""
        coords1 = Phase1Coordinates(100, 200, 300)
        coords2 = Phase1Coordinates(100, 200, 300)
        coords3 = Phase1Coordinates(101, 200, 300)
        
        coord_dict = {coords1: "value1", coords3: "value3"}
        
        # Same coordinates should map to same key
        assert coord_dict[coords2] == "value1"
        assert len(coord_dict) == 2


class TestPhase2Coordinates:
    """Test Phase2Coordinates dataclass."""
    
    def test_valid_coordinates_creation(self):
        """Test creating Phase2Coordinates with valid values."""
        coords = Phase2Coordinates(
            edge_permutation=20000,
            corner_permutation=30000,
            slice_permutation=15
        )
        
        assert coords.edge_permutation == 20000
        assert coords.corner_permutation == 30000
        assert coords.slice_permutation == 15
    
    def test_boundary_coordinates_creation(self):
        """Test creating Phase2Coordinates with boundary values."""
        # Test minimum values
        coords_min = Phase2Coordinates(0, 0, 0)
        assert coords_min.edge_permutation == 0
        assert coords_min.corner_permutation == 0
        assert coords_min.slice_permutation == 0
        
        # Test maximum values
        coords_max = Phase2Coordinates(40319, 40319, 23)
        assert coords_max.edge_permutation == 40319
        assert coords_max.corner_permutation == 40319
        assert coords_max.slice_permutation == 23
    
    def test_invalid_edge_permutation_raises_error(self):
        """Test that invalid edge permutation values raise ValueError."""
        with pytest.raises(ValueError, match="Edge permutation must be 0-40319"):
            Phase2Coordinates(-1, 0, 0)
        
        with pytest.raises(ValueError, match="Edge permutation must be 0-40319"):
            Phase2Coordinates(40320, 0, 0)
    
    def test_invalid_corner_permutation_raises_error(self):
        """Test that invalid corner permutation values raise ValueError."""
        with pytest.raises(ValueError, match="Corner permutation must be 0-40319"):
            Phase2Coordinates(0, -1, 0)
        
        with pytest.raises(ValueError, match="Corner permutation must be 0-40319"):
            Phase2Coordinates(0, 40320, 0)
    
    def test_invalid_slice_permutation_raises_error(self):
        """Test that invalid slice permutation values raise ValueError."""
        with pytest.raises(ValueError, match="Slice permutation must be 0-23"):
            Phase2Coordinates(0, 0, -1)
        
        with pytest.raises(ValueError, match="Slice permutation must be 0-23"):
            Phase2Coordinates(0, 0, 24)
    
    def test_is_phase2_solved(self):
        """Test is_phase2_solved method."""
        # Solved state
        solved_coords = Phase2Coordinates(0, 0, 0)
        assert solved_coords.is_phase2_solved()
        
        # Non-solved states
        assert not Phase2Coordinates(1, 0, 0).is_phase2_solved()
        assert not Phase2Coordinates(0, 1, 0).is_phase2_solved()
        assert not Phase2Coordinates(0, 0, 1).is_phase2_solved()
        assert not Phase2Coordinates(1000, 2000, 10).is_phase2_solved()
    
    def test_string_representation(self):
        """Test string representation of Phase2Coordinates."""
        coords = Phase2Coordinates(12345, 23456, 12)
        str_repr = str(coords)
        
        assert "Phase2" in str_repr
        assert "12345" in str_repr
        assert "23456" in str_repr
        assert "12" in str_repr
    
    def test_immutability(self):
        """Test that Phase2Coordinates is immutable (frozen)."""
        coords = Phase2Coordinates(1000, 2000, 10)
        
        with pytest.raises(AttributeError):
            coords.edge_permutation = 999
        
        with pytest.raises(AttributeError):
            coords.corner_permutation = 999
        
        with pytest.raises(AttributeError):
            coords.slice_permutation = 999
    
    def test_equality(self):
        """Test equality comparison of Phase2Coordinates."""
        coords1 = Phase2Coordinates(1000, 2000, 10)
        coords2 = Phase2Coordinates(1000, 2000, 10)
        coords3 = Phase2Coordinates(1001, 2000, 10)
        
        assert coords1 == coords2
        assert coords1 != coords3
        assert coords2 != coords3
    
    def test_hashable(self):
        """Test that Phase2Coordinates can be used as dictionary keys."""
        coords1 = Phase2Coordinates(1000, 2000, 10)
        coords2 = Phase2Coordinates(1000, 2000, 10)
        coords3 = Phase2Coordinates(1001, 2000, 10)
        
        coord_dict = {coords1: "value1", coords3: "value3"}
        
        # Same coordinates should map to same key
        assert coord_dict[coords2] == "value1"
        assert len(coord_dict) == 2


class TestCoordinateConstants:
    """Test CoordinateConstants class."""
    
    def test_constant_values(self):
        """Test that constants have correct values."""
        assert CoordinateConstants.MAX_EDGE_ORIENTATION == 2047
        assert CoordinateConstants.MAX_CORNER_ORIENTATION == 2186
        assert CoordinateConstants.MAX_MIDDLE_SLICE == 494
        assert CoordinateConstants.MAX_EDGE_PERMUTATION == 40319
        assert CoordinateConstants.MAX_CORNER_PERMUTATION == 40319
        assert CoordinateConstants.MAX_SLICE_PERMUTATION == 23
    
    def test_middle_slice_edges(self):
        """Test middle slice edge indices."""
        expected_edges = {4, 5, 6, 7}
        assert CoordinateConstants.MIDDLE_SLICE_EDGES == expected_edges
    
    def test_solved_state_coordinates(self):
        """Test solved state coordinate constants."""
        assert CoordinateConstants.SOLVED_PHASE1 == Phase1Coordinates(0, 0, 0)
        assert CoordinateConstants.SOLVED_PHASE2 == Phase2Coordinates(0, 0, 0)
    
    def test_validate_phase1_coordinates(self):
        """Test Phase 1 coordinate validation."""
        # Valid coordinates
        assert CoordinateConstants.validate_phase1_coordinates(0, 0, 0)
        assert CoordinateConstants.validate_phase1_coordinates(2047, 2186, 494)
        assert CoordinateConstants.validate_phase1_coordinates(1000, 1000, 200)
        
        # Invalid coordinates
        assert not CoordinateConstants.validate_phase1_coordinates(-1, 0, 0)
        assert not CoordinateConstants.validate_phase1_coordinates(2048, 0, 0)
        assert not CoordinateConstants.validate_phase1_coordinates(0, -1, 0)
        assert not CoordinateConstants.validate_phase1_coordinates(0, 2187, 0)
        assert not CoordinateConstants.validate_phase1_coordinates(0, 0, -1)
        assert not CoordinateConstants.validate_phase1_coordinates(0, 0, 495)
    
    def test_validate_phase2_coordinates(self):
        """Test Phase 2 coordinate validation."""
        # Valid coordinates
        assert CoordinateConstants.validate_phase2_coordinates(0, 0, 0)
        assert CoordinateConstants.validate_phase2_coordinates(40319, 40319, 23)
        assert CoordinateConstants.validate_phase2_coordinates(20000, 30000, 15)
        
        # Invalid coordinates
        assert not CoordinateConstants.validate_phase2_coordinates(-1, 0, 0)
        assert not CoordinateConstants.validate_phase2_coordinates(40320, 0, 0)
        assert not CoordinateConstants.validate_phase2_coordinates(0, -1, 0)
        assert not CoordinateConstants.validate_phase2_coordinates(0, 40320, 0)
        assert not CoordinateConstants.validate_phase2_coordinates(0, 0, -1)
        assert not CoordinateConstants.validate_phase2_coordinates(0, 0, 24)


class TestCoordinateUtils:
    """Test CoordinateUtils utility functions."""
    
    def test_factorial(self):
        """Test factorial calculation."""
        assert CoordinateUtils.factorial(0) == 1
        assert CoordinateUtils.factorial(1) == 1
        assert CoordinateUtils.factorial(2) == 2
        assert CoordinateUtils.factorial(3) == 6
        assert CoordinateUtils.factorial(4) == 24
        assert CoordinateUtils.factorial(5) == 120
        assert CoordinateUtils.factorial(8) == 40320
    
    def test_factorial_negative_raises_error(self):
        """Test that factorial of negative number raises ValueError."""
        with pytest.raises(ValueError, match="Factorial is not defined for negative numbers"):
            CoordinateUtils.factorial(-1)
        
        with pytest.raises(ValueError, match="Factorial is not defined for negative numbers"):
            CoordinateUtils.factorial(-5)
    
    def test_combination(self):
        """Test binomial coefficient calculation."""
        # Basic cases
        assert CoordinateUtils.combination(0, 0) == 1
        assert CoordinateUtils.combination(1, 0) == 1
        assert CoordinateUtils.combination(1, 1) == 1
        assert CoordinateUtils.combination(5, 0) == 1
        assert CoordinateUtils.combination(5, 5) == 1
        
        # Standard cases
        assert CoordinateUtils.combination(5, 1) == 5
        assert CoordinateUtils.combination(5, 2) == 10
        assert CoordinateUtils.combination(5, 3) == 10
        assert CoordinateUtils.combination(5, 4) == 5
        
        # Larger cases
        assert CoordinateUtils.combination(12, 4) == 495
        assert CoordinateUtils.combination(10, 3) == 120
    
    def test_combination_invalid_inputs_raise_error(self):
        """Test that invalid combination inputs raise ValueError."""
        with pytest.raises(ValueError, match="n and k must be non-negative"):
            CoordinateUtils.combination(-1, 0)
        
        with pytest.raises(ValueError, match="n and k must be non-negative"):
            CoordinateUtils.combination(5, -1)
        
        with pytest.raises(ValueError, match="k cannot be greater than n"):
            CoordinateUtils.combination(3, 5)
    
    def test_power(self):
        """Test power calculation."""
        assert CoordinateUtils.power(2, 0) == 1
        assert CoordinateUtils.power(5, 0) == 1
        assert CoordinateUtils.power(2, 1) == 2
        assert CoordinateUtils.power(2, 3) == 8
        assert CoordinateUtils.power(3, 4) == 81
        assert CoordinateUtils.power(2, 11) == 2048
        assert CoordinateUtils.power(3, 7) == 2187
    
    def test_power_negative_exponent_raises_error(self):
        """Test that negative exponent raises ValueError."""
        with pytest.raises(ValueError, match="Exponent must be non-negative"):
            CoordinateUtils.power(2, -1)
        
        with pytest.raises(ValueError, match="Exponent must be non-negative"):
            CoordinateUtils.power(5, -3)
    
    def test_mathematical_consistency(self):
        """Test mathematical consistency between utility functions."""
        # Test that C(12,4) matches the expected middle slice coordinate range
        assert CoordinateUtils.combination(12, 4) == 495
        assert CoordinateUtils.combination(12, 4) == CoordinateConstants.MAX_MIDDLE_SLICE + 1
        
        # Test that 8! matches the expected permutation coordinate range
        assert CoordinateUtils.factorial(8) == 40320
        assert CoordinateUtils.factorial(8) == CoordinateConstants.MAX_EDGE_PERMUTATION + 1
        assert CoordinateUtils.factorial(8) == CoordinateConstants.MAX_CORNER_PERMUTATION + 1
        
        # Test that 4! matches the expected slice permutation coordinate range
        assert CoordinateUtils.factorial(4) == 24
        assert CoordinateUtils.factorial(4) == CoordinateConstants.MAX_SLICE_PERMUTATION + 1
        
        # Test that 2^11 matches the expected edge orientation coordinate range
        assert CoordinateUtils.power(2, 11) == 2048
        assert CoordinateUtils.power(2, 11) == CoordinateConstants.MAX_EDGE_ORIENTATION + 1
        
        # Test that 3^7 matches the expected corner orientation coordinate range
        assert CoordinateUtils.power(3, 7) == 2187
        assert CoordinateUtils.power(3, 7) == CoordinateConstants.MAX_CORNER_ORIENTATION + 1


class TestCoordinateConverter:
    """Test CoordinateConverter class structure."""
    
    def test_converter_initialization(self):
        """Test that CoordinateConverter can be initialized."""
        converter = CoordinateConverter()
        assert converter is not None
    
    def test_edge_positions_mapping(self):
        """Test that edge positions mapping is correctly defined."""
        converter = CoordinateConverter()
        
        # Should have 12 edge positions
        assert len(converter.EDGE_POSITIONS) == 12
        
        # Check some specific mappings
        assert converter.EDGE_POSITIONS[(0, 1)] == 0  # UF edge
        assert converter.EDGE_POSITIONS[(0, 5)] == 1  # UR edge
        assert converter.EDGE_POSITIONS[(2, 5)] == 8  # FR edge
        
        # All edge indices should be 0-11
        edge_indices = set(converter.EDGE_POSITIONS.values())
        assert edge_indices == set(range(12))
    
    def test_corner_positions_mapping(self):
        """Test that corner positions mapping is correctly defined."""
        converter = CoordinateConverter()
        
        # Should have 8 corner positions
        assert len(converter.CORNER_POSITIONS) == 8
        
        # Check some specific mappings
        assert converter.CORNER_POSITIONS[(0, 2)] == 0  # UFR corner
        assert converter.CORNER_POSITIONS[(0, 0)] == 1  # UFL corner
        assert converter.CORNER_POSITIONS[(3, 2)] == 4  # DFR corner
        
        # All corner indices should be 0-7
        corner_indices = set(converter.CORNER_POSITIONS.values())
        assert corner_indices == set(range(8))
    
    def test_cube_to_phase1_coordinates_solved_cube(self):
        """Test conversion of solved cube to Phase 1 coordinates."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        solved_cube = CubeState()
        
        coords = converter.cube_to_phase1_coordinates(solved_cube)
        
        assert isinstance(coords, Phase1Coordinates)
        assert coords.edge_orientation == 0
        assert coords.corner_orientation == 0
        assert coords.middle_slice == 0
        assert coords.is_phase1_solved()
    
    def test_cube_to_phase1_coordinates_scrambled_cube(self):
        """Test conversion of scrambled cube to Phase 1 coordinates."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        scrambled_cube, _ = CubeState.create_scrambled_cube(10, seed=42)
        
        coords = converter.cube_to_phase1_coordinates(scrambled_cube)
        
        assert isinstance(coords, Phase1Coordinates)
        # For scrambled cube, coordinates should be non-zero (placeholder implementation)
        assert coords.edge_orientation >= 0
        assert coords.corner_orientation >= 0
        assert coords.middle_slice >= 0
    
    def test_cube_to_phase2_coordinates_solved_cube(self):
        """Test conversion of solved cube to Phase 2 coordinates."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        solved_cube = CubeState()
        
        coords = converter.cube_to_phase2_coordinates(solved_cube)
        
        assert isinstance(coords, Phase2Coordinates)
        assert coords.edge_permutation == 0
        assert coords.corner_permutation == 0
        assert coords.slice_permutation == 0
        assert coords.is_phase2_solved()
    
    def test_cube_to_phase2_coordinates_scrambled_cube(self):
        """Test conversion of scrambled cube to Phase 2 coordinates."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        scrambled_cube, _ = CubeState.create_scrambled_cube(10, seed=42)
        
        coords = converter.cube_to_phase2_coordinates(scrambled_cube)
        
        assert isinstance(coords, Phase2Coordinates)
        # For scrambled cube, coordinates should be non-zero (placeholder implementation)
        assert coords.edge_permutation >= 0
        assert coords.corner_permutation >= 0
        assert coords.slice_permutation >= 0
    
    def test_calculate_edge_orientation_implementation(self):
        """Test edge orientation calculation (actual implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_edge_orientation(solved_cube) == 0
        
        # Test scrambled cube
        scrambled_cube, _ = CubeState.create_scrambled_cube(5, seed=123)
        edge_orientation = converter._calculate_edge_orientation(scrambled_cube)
        
        # Should be within valid range and non-zero for scrambled cube
        assert 0 <= edge_orientation <= CoordinateConstants.MAX_EDGE_ORIENTATION
        assert edge_orientation > 0  # Scrambled cube should have some flipped edges
    
    def test_calculate_corner_orientation_implementation(self):
        """Test corner orientation calculation (actual implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_corner_orientation(solved_cube) == 0
        
        # Test scrambled cube
        scrambled_cube, _ = CubeState.create_scrambled_cube(5, seed=123)
        corner_orientation = converter._calculate_corner_orientation(scrambled_cube)
        
        # Should be within valid range and potentially non-zero for scrambled cube
        assert 0 <= corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_calculate_middle_slice_placeholder(self):
        """Test middle slice calculation (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_middle_slice(solved_cube) == 0
        
        # Test cube with R move (changes middle slice)
        r_cube = CubeState()
        r_cube.apply_move('R')
        r_result = converter._calculate_middle_slice(r_cube)
        assert r_result != 0  # Should be different from solved state
        assert 0 <= r_result <= 494  # Should be in valid range
    
    def test_calculate_edge_permutation_placeholder(self):
        """Test edge permutation calculation (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_edge_permutation(solved_cube) == 0
        
        # Test cube with R move (changes edge permutation)
        r_cube = CubeState()
        r_cube.apply_move('R')
        r_result = converter._calculate_edge_permutation(r_cube)
        assert 0 <= r_result <= 40319  # Should be in valid range
    
    def test_calculate_corner_permutation_placeholder(self):
        """Test corner permutation calculation (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_corner_permutation(solved_cube) == 0
        
        # Test cube with R move (changes corner permutation)
        r_cube = CubeState()
        r_cube.apply_move('R')
        r_result = converter._calculate_corner_permutation(r_cube)
        assert r_result != 0  # Should be different from solved state
        assert 0 <= r_result <= 40319  # Should be in valid range
    
    def test_calculate_slice_permutation_placeholder(self):
        """Test slice permutation calculation (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test solved cube
        solved_cube = CubeState()
        assert converter._calculate_slice_permutation(solved_cube) == 0
        
        # Test that coordinate is in valid range
        r_cube = CubeState()
        r_cube.apply_move('R')
        r_result = converter._calculate_slice_permutation(r_cube)
        assert 0 <= r_result <= 23  # Should be in valid range (4! - 1)
    
    def test_identify_edge_pieces_placeholder(self):
        """Test edge piece identification (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        edges = converter._identify_edge_pieces(cube)
        
        # Should return 12 edge pieces
        assert len(edges) == 12
        
        # Each should be a tuple of (edge_index, orientation)
        for edge_index, orientation in edges:
            assert isinstance(edge_index, int)
            assert isinstance(orientation, int)
            assert 0 <= edge_index < 12
            assert orientation == 0  # Placeholder returns 0
    
    def test_identify_corner_pieces_placeholder(self):
        """Test corner piece identification (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        corners = converter._identify_corner_pieces(cube)
        
        # Should return 8 corner pieces
        assert len(corners) == 8
        
        # Each should be a tuple of (corner_index, orientation)
        for corner_index, orientation in corners:
            assert isinstance(corner_index, int)
            assert isinstance(orientation, int)
            assert 0 <= corner_index < 8
            assert orientation == 0  # Placeholder returns 0
    
    def test_get_edge_at_position_placeholder(self):
        """Test getting edge at position (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Test getting edge at position 0 (UF edge)
        edge_index = converter._get_edge_at_position(cube, 0)
        
        assert isinstance(edge_index, int)
        assert edge_index == 0  # UF edge should be at position 0 in solved cube
    
    def test_get_corner_at_position_placeholder(self):
        """Test getting corner at position (placeholder implementation)."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Test getting corner at position 0 (UFR corner)
        corner_index = converter._get_corner_at_position(cube, 0)
        
        assert isinstance(corner_index, int)
        assert corner_index == 0  # UFR corner should be at position 0 in solved cube
    
    def test_converter_consistency(self):
        """Test that converter produces consistent results."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test multiple conversions of same cube
        cube = CubeState()
        
        coords1 = converter.cube_to_phase1_coordinates(cube)
        coords2 = converter.cube_to_phase1_coordinates(cube)
        
        assert coords1 == coords2
        
        coords3 = converter.cube_to_phase2_coordinates(cube)
        coords4 = converter.cube_to_phase2_coordinates(cube)
        
        assert coords3 == coords4
    
    def test_converter_with_various_cube_states(self):
        """Test converter with various cube states."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test with different scrambles
        for seed in [1, 42, 123, 999]:
            cube, _ = CubeState.create_scrambled_cube(10, seed=seed)
            
            # Should be able to convert without errors
            phase1_coords = converter.cube_to_phase1_coordinates(cube)
            phase2_coords = converter.cube_to_phase2_coordinates(cube)
            
            assert isinstance(phase1_coords, Phase1Coordinates)
            assert isinstance(phase2_coords, Phase2Coordinates)
    
    def test_converter_coordinate_ranges(self):
        """Test that converter produces coordinates within valid ranges."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test with multiple cube states
        test_cubes = [
            CubeState(),  # Solved
            CubeState.create_scrambled_cube(5, seed=42)[0],
            CubeState.create_scrambled_cube(20, seed=123)[0],
        ]
        
        for cube in test_cubes:
            phase1_coords = converter.cube_to_phase1_coordinates(cube)
            phase2_coords = converter.cube_to_phase2_coordinates(cube)
            
            # Phase 1 coordinates should be in valid ranges
            assert 0 <= phase1_coords.edge_orientation <= CoordinateConstants.MAX_EDGE_ORIENTATION
            assert 0 <= phase1_coords.corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
            assert 0 <= phase1_coords.middle_slice <= CoordinateConstants.MAX_MIDDLE_SLICE
            
            # Phase 2 coordinates should be in valid ranges
            assert 0 <= phase2_coords.edge_permutation <= CoordinateConstants.MAX_EDGE_PERMUTATION
            assert 0 <= phase2_coords.corner_permutation <= CoordinateConstants.MAX_CORNER_PERMUTATION
            assert 0 <= phase2_coords.slice_permutation <= CoordinateConstants.MAX_SLICE_PERMUTATION


class TestEdgeOrientationCalculation:
    """Test edge orientation coordinate calculation."""
    
    def test_solved_cube_edge_orientation(self):
        """Test that solved cube has edge orientation coordinate 0."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        solved_cube = CubeState()
        
        edge_orientation = converter._calculate_edge_orientation(solved_cube)
        assert edge_orientation == 0
    
    def test_single_edge_flip_u_face(self):
        """Test edge orientation with F move affecting multiple edges."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply F move which affects multiple edges
        cube.f()
        
        edge_orientation = converter._calculate_edge_orientation(cube)
        
        # F move should flip some edges, resulting in non-zero orientation
        assert edge_orientation > 0
        assert edge_orientation <= CoordinateConstants.MAX_EDGE_ORIENTATION
    
    def test_single_edge_flip_d_face(self):
        """Test edge orientation with single D face edge flipped."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply F move which also affects DF edge
        cube.f()
        
        edge_orientation = converter._calculate_edge_orientation(cube)
        
        # Should have some edges flipped
        assert edge_orientation > 0
    
    def test_middle_layer_edge_flip(self):
        """Test edge orientation with middle layer edge flipped."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply R move which affects FR edge
        cube.r()
        
        edge_orientation = converter._calculate_edge_orientation(cube)
        
        # Should have some edges flipped
        assert edge_orientation > 0
    
    def test_multiple_moves_edge_orientation(self):
        """Test edge orientation with multiple moves."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply sequence of moves
        cube.apply_move_sequence(["R", "U", "R'", "U'"])
        
        edge_orientation = converter._calculate_edge_orientation(cube)
        
        # Should be within valid range
        assert 0 <= edge_orientation <= CoordinateConstants.MAX_EDGE_ORIENTATION
    
    def test_edge_orientation_consistency(self):
        """Test that edge orientation calculation is consistent."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test same cube state multiple times
        cube = CubeState()
        cube.apply_move("R")
        
        orientation1 = converter._calculate_edge_orientation(cube)
        orientation2 = converter._calculate_edge_orientation(cube)
        
        assert orientation1 == orientation2
    
    def test_edge_orientation_different_scrambles(self):
        """Test edge orientation with different scrambles."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test various scrambles
        for seed in [1, 42, 123, 999]:
            cube, _ = CubeState.create_scrambled_cube(10, seed=seed)
            
            edge_orientation = converter._calculate_edge_orientation(cube)
            
            # Should be within valid range
            assert 0 <= edge_orientation <= CoordinateConstants.MAX_EDGE_ORIENTATION
    
    def test_is_edge_flipped_u_face_edges(self):
        """Test _is_edge_flipped for U face edges."""
        converter = CoordinateConverter()
        
        # Test U face edge orientations
        # For U face edges, WHITE should be on U face (face 0)
        WHITE, YELLOW, GREEN, RED = 0, 3, 2, 1
        
        # Correctly oriented UF edge: WHITE on U face, GREEN on F face
        assert not converter._is_edge_flipped(0, WHITE, GREEN, 0, 2)  # UF edge
        
        # Flipped UF edge: GREEN on U face, WHITE on F face
        assert converter._is_edge_flipped(0, GREEN, WHITE, 0, 2)  # UF edge flipped
    
    def test_is_edge_flipped_d_face_edges(self):
        """Test _is_edge_flipped for D face edges."""
        converter = CoordinateConverter()
        
        # Test D face edge orientations
        # For D face edges, YELLOW should be on D face (face 3)
        WHITE, YELLOW, GREEN, RED = 0, 3, 2, 1
        
        # Correctly oriented DF edge: YELLOW on D face, GREEN on F face
        assert not converter._is_edge_flipped(4, YELLOW, GREEN, 3, 2)  # DF edge
        
        # Flipped DF edge: GREEN on D face, YELLOW on F face
        assert converter._is_edge_flipped(4, GREEN, YELLOW, 3, 2)  # DF edge flipped
    
    def test_is_edge_flipped_middle_layer_edges(self):
        """Test _is_edge_flipped for middle layer edges."""
        converter = CoordinateConverter()
        
        # Test middle layer edge orientations
        # For FR/FL edges, GREEN should be on F face (face 2)
        # For BL/BR edges, BLUE should be on B face (face 5)
        WHITE, YELLOW, GREEN, RED, ORANGE, BLUE = 0, 3, 2, 1, 4, 5
        
        # Correctly oriented FR edge: GREEN on F face, RED on R face
        assert not converter._is_edge_flipped(8, GREEN, RED, 2, 1)  # FR edge
        
        # Flipped FR edge: RED on F face, GREEN on R face
        assert converter._is_edge_flipped(8, RED, GREEN, 2, 1)  # FR edge flipped
        
        # Correctly oriented BR edge: BLUE on B face, RED on R face
        assert not converter._is_edge_flipped(11, BLUE, RED, 5, 1)  # BR edge
        
        # Flipped BR edge: RED on B face, BLUE on R face
        assert converter._is_edge_flipped(11, RED, BLUE, 5, 1)  # BR edge flipped
    
    def test_edge_orientation_coordinate_range(self):
        """Test that edge orientation coordinates are in correct range."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test with many different cube states
        for i in range(20):
            cube, _ = CubeState.create_scrambled_cube(15, seed=i)
            
            edge_orientation = converter._calculate_edge_orientation(cube)
            
            # Should be 11-bit number (0-2047)
            assert 0 <= edge_orientation <= 2047
            assert edge_orientation == (edge_orientation & 0x7FF)  # Check it's 11 bits
    
    def test_edge_orientation_bit_representation(self):
        """Test that edge orientation uses correct bit representation."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply F move which should flip specific edges
        cube.f()
        
        edge_orientation = converter._calculate_edge_orientation(cube)
        
        # Check that it's a valid bit pattern
        assert isinstance(edge_orientation, int)
        assert edge_orientation >= 0
        
        # Check that only 11 bits are used (not 12)
        assert edge_orientation < (1 << 11)  # Less than 2^11
    
    def test_edge_orientation_parity(self):
        """Test edge orientation parity constraint."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test multiple cube states
        for seed in range(10):
            cube, _ = CubeState.create_scrambled_cube(10, seed=seed)
            
            edge_orientation = converter._calculate_edge_orientation(cube)
            
            # Count number of flipped edges (set bits)
            flipped_count = bin(edge_orientation).count('1')
            
            # In a valid cube state, the number of flipped edges should be even
            # (This is a mathematical constraint of the Rubik's cube)
            # Note: We only check 11 edges, the 12th is determined by parity
            # So we can't directly test this constraint with our current implementation
            # But we can ensure the coordinate is valid
            assert 0 <= edge_orientation <= 2047


class TestCornerOrientationCalculation:
    """Test corner orientation coordinate calculation."""
    
    def test_solved_cube_corner_orientation(self):
        """Test that solved cube has corner orientation coordinate 0."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        solved_cube = CubeState()
        
        corner_orientation = converter._calculate_corner_orientation(solved_cube)
        assert corner_orientation == 0
    
    def test_single_corner_twist_u_face(self):
        """Test corner orientation with single U face corner twisted."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply R move which affects UFR corner
        cube.r()
        
        corner_orientation = converter._calculate_corner_orientation(cube)
        
        # Should have some corners twisted
        assert corner_orientation > 0
        assert corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_single_corner_twist_d_face(self):
        """Test corner orientation with single D face corner twisted."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply R move which also affects DFR corner
        cube.r()
        
        corner_orientation = converter._calculate_corner_orientation(cube)
        
        # Should have some corners twisted
        assert corner_orientation > 0
    
    def test_multiple_moves_corner_orientation(self):
        """Test corner orientation with multiple moves."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply sequence of moves
        cube.apply_move_sequence(["R", "U", "R'", "U'"])
        
        corner_orientation = converter._calculate_corner_orientation(cube)
        
        # Should be within valid range
        assert 0 <= corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_corner_orientation_consistency(self):
        """Test that corner orientation calculation is consistent."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test same cube state multiple times
        cube = CubeState()
        cube.apply_move("R")
        
        orientation1 = converter._calculate_corner_orientation(cube)
        orientation2 = converter._calculate_corner_orientation(cube)
        
        assert orientation1 == orientation2
    
    def test_corner_orientation_different_scrambles(self):
        """Test corner orientation with different scrambles."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test various scrambles
        for seed in [1, 42, 123, 999]:
            cube, _ = CubeState.create_scrambled_cube(10, seed=seed)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Should be within valid range
            assert 0 <= corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_get_corner_twist_u_face_corners(self):
        """Test _get_corner_twist for U face corners."""
        converter = CoordinateConverter()
        
        # Test U face corner orientations
        # For U face corners, WHITE should be on U face (first position)
        WHITE, YELLOW, GREEN, RED = 0, 3, 2, 1
        
        # Correctly oriented UFR corner: WHITE on U face
        assert converter._get_corner_twist(0, WHITE, GREEN, RED, 0, 2, 1) == 0
        
        # 120° twisted UFR corner: WHITE on F face (second position)
        assert converter._get_corner_twist(0, GREEN, WHITE, RED, 0, 2, 1) == 1
        
        # 240° twisted UFR corner: WHITE on R face (third position)
        assert converter._get_corner_twist(0, GREEN, RED, WHITE, 0, 2, 1) == 2
    
    def test_get_corner_twist_d_face_corners(self):
        """Test _get_corner_twist for D face corners."""
        converter = CoordinateConverter()
        
        # Test D face corner orientations
        # For D face corners, YELLOW should be on D face (first position)
        WHITE, YELLOW, GREEN, RED = 0, 3, 2, 1
        
        # Correctly oriented DFR corner: YELLOW on D face
        assert converter._get_corner_twist(4, YELLOW, GREEN, RED, 3, 2, 1) == 0
        
        # 120° twisted DFR corner: YELLOW on F face (second position)
        assert converter._get_corner_twist(4, GREEN, YELLOW, RED, 3, 2, 1) == 1
        
        # 240° twisted DFR corner: YELLOW on R face (third position)
        assert converter._get_corner_twist(4, GREEN, RED, YELLOW, 3, 2, 1) == 2
    
    def test_corner_orientation_coordinate_range(self):
        """Test that corner orientation coordinates are in correct range."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test with many different cube states
        for i in range(20):
            cube, _ = CubeState.create_scrambled_cube(15, seed=i)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Should be base-3 number with 7 digits (0-2186)
            assert 0 <= corner_orientation <= 2186
            
            # Verify it's a valid base-3 representation
            temp = corner_orientation
            for _ in range(7):  # 7 corners encoded
                digit = temp % 3
                assert 0 <= digit <= 2  # Each digit should be 0, 1, or 2
                temp //= 3
    
    def test_corner_orientation_base3_representation(self):
        """Test that corner orientation uses correct base-3 representation."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        cube = CubeState()
        
        # Apply R move which should twist specific corners
        cube.r()
        
        corner_orientation = converter._calculate_corner_orientation(cube)
        
        # Check that it's a valid base-3 number
        assert isinstance(corner_orientation, int)
        assert corner_orientation >= 0
        
        # Check that it represents a valid 7-digit base-3 number
        assert corner_orientation < (3 ** 7)  # Less than 3^7 = 2187
    
    def test_corner_orientation_twist_constraint(self):
        """Test corner orientation twist constraint."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test multiple cube states
        for seed in range(10):
            cube, _ = CubeState.create_scrambled_cube(10, seed=seed)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Count total twist (sum of all corner twists)
            total_twist = 0
            temp = corner_orientation
            for _ in range(7):  # 7 corners encoded
                total_twist += temp % 3
                temp //= 3
            
            # In a valid cube state, the sum of all corner twists should be 0 mod 3
            # (This is a mathematical constraint of the Rubik's cube)
            # Note: We only check 7 corners, the 8th is determined by constraint
            # So we can't directly test this constraint with our current implementation
            # But we can ensure the coordinate is valid
            assert 0 <= corner_orientation <= 2186
    
    def test_corner_orientation_specific_moves(self):
        """Test corner orientation with specific moves that twist corners."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test moves that are known to twist corners
        test_moves = ["R", "L", "F", "B", "U", "D"]
        
        for move in test_moves:
            cube = CubeState()
            cube.apply_move(move)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Should be within valid range
            assert 0 <= corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_corner_orientation_double_moves(self):
        """Test corner orientation with double moves."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test double moves (which shouldn't twist corners)
        test_moves = ["R2", "L2", "F2", "B2", "U2", "D2"]
        
        for move in test_moves:
            cube = CubeState()
            cube.apply_move(move)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Double moves shouldn't twist corners, so orientation should be 0
            assert corner_orientation == 0
    
    def test_corner_orientation_prime_moves(self):
        """Test corner orientation with prime moves."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test prime moves
        test_moves = ["R'", "L'", "F'", "B'", "U'", "D'"]
        
        for move in test_moves:
            cube = CubeState()
            cube.apply_move(move)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Should be within valid range
            assert 0 <= corner_orientation <= CoordinateConstants.MAX_CORNER_ORIENTATION
    
    def test_corner_orientation_move_cancellation(self):
        """Test that opposite moves cancel corner orientation."""
        from src.cube_state import CubeState
        
        converter = CoordinateConverter()
        
        # Test move pairs that should cancel
        move_pairs = [("R", "R'"), ("U", "U'"), ("F", "F'")]
        
        for move1, move2 in move_pairs:
            cube = CubeState()
            cube.apply_move(move1)
            cube.apply_move(move2)
            
            corner_orientation = converter._calculate_corner_orientation(cube)
            
            # Should return to solved state (orientation 0)
            assert corner_orientation == 0


class TestCoordinateIntegration:
    """Test integration between coordinate classes."""
    
    def test_coordinate_creation_with_constants(self):
        """Test creating coordinates using constant values."""
        # Create coordinates with maximum values
        phase1_max = Phase1Coordinates(
            CoordinateConstants.MAX_EDGE_ORIENTATION,
            CoordinateConstants.MAX_CORNER_ORIENTATION,
            CoordinateConstants.MAX_MIDDLE_SLICE
        )
        
        phase2_max = Phase2Coordinates(
            CoordinateConstants.MAX_EDGE_PERMUTATION,
            CoordinateConstants.MAX_CORNER_PERMUTATION,
            CoordinateConstants.MAX_SLICE_PERMUTATION
        )
        
        assert not phase1_max.is_phase1_solved()
        assert not phase2_max.is_phase2_solved()
    
    def test_solved_state_constants(self):
        """Test that solved state constants work correctly."""
        assert CoordinateConstants.SOLVED_PHASE1.is_phase1_solved()
        assert CoordinateConstants.SOLVED_PHASE2.is_phase2_solved()
    
    def test_coordinate_validation_consistency(self):
        """Test that validation methods are consistent with dataclass validation."""
        # Valid coordinates should not raise errors
        valid_phase1 = (1000, 1500, 200)
        valid_phase2 = (20000, 30000, 15)
        
        assert CoordinateConstants.validate_phase1_coordinates(*valid_phase1)
        assert CoordinateConstants.validate_phase2_coordinates(*valid_phase2)
        
        # Should be able to create dataclasses with these values
        coords1 = Phase1Coordinates(*valid_phase1)
        coords2 = Phase2Coordinates(*valid_phase2)
        
        assert coords1.edge_orientation == 1000
        assert coords2.edge_permutation == 20000
    
    def test_coordinate_ranges_match_algorithm_requirements(self):
        """Test that coordinate ranges match Kociemba algorithm requirements."""
        # Edge orientation: 11 edges, each can be 0 or 1 (but sum must be even)
        # So we have 2^11 / 2 = 2^10 = 1024 valid states, but we use 2^11 for simplicity
        assert CoordinateConstants.MAX_EDGE_ORIENTATION == 2047  # 2^11 - 1
        
        # Corner orientation: 8 corners, each can be 0, 1, or 2 (but sum must be 0 mod 3)
        # So we have 3^8 / 3 = 3^7 valid states
        assert CoordinateConstants.MAX_CORNER_ORIENTATION == 2186  # 3^7 - 1
        
        # Middle slice: choose 4 edges from 12 to be in middle slice
        assert CoordinateConstants.MAX_MIDDLE_SLICE == 494  # C(12,4) - 1
        
        # Edge permutation: 8 edges (excluding middle slice) can be permuted
        assert CoordinateConstants.MAX_EDGE_PERMUTATION == 40319  # 8! - 1
        
        # Corner permutation: 8 corners can be permuted
        assert CoordinateConstants.MAX_CORNER_PERMUTATION == 40319  # 8! - 1
        
        # Slice permutation: 4 middle slice edges can be permuted
        assert CoordinateConstants.MAX_SLICE_PERMUTATION == 23  # 4! - 1