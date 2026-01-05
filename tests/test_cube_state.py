"""
Unit tests for CubeState class.

Tests initialization, copying, equality, solved state detection,
validation, and string representation functionality.
"""

import pytest
import numpy as np
from src.cube_state import CubeState


class TestCubeStateInitialization:
    """Test CubeState initialization functionality."""
    
    def test_default_initialization_creates_solved_cube(self):
        """Test that default initialization creates a solved cube."""
        cube = CubeState()
        assert cube.is_solved()
        assert cube.state.shape == (6, 9)
        assert cube.state.dtype == np.int8
    
    def test_initialization_with_custom_state(self):
        """Test initialization with custom state array."""
        # Create a custom state (scrambled)
        custom_state = np.random.randint(0, 6, size=(6, 9), dtype=np.int8)
        cube = CubeState(custom_state)
        assert np.array_equal(cube.state, custom_state)
        assert cube.state is not custom_state  # Should be a copy
    
    def test_initialization_with_invalid_shape_raises_error(self):
        """Test that invalid state shape raises ValueError."""
        invalid_state = np.zeros((5, 8))
        with pytest.raises(ValueError, match="State must be a 6x9 numpy array"):
            CubeState(invalid_state)
    
    def test_initialization_with_non_array_raises_error(self):
        """Test that non-array state raises ValueError."""
        with pytest.raises(ValueError, match="State must be a 6x9 numpy array"):
            CubeState([[1, 2, 3]])


class TestCubeStateEquality:
    """Test CubeState equality comparison."""
    
    def test_solved_cubes_are_equal(self):
        """Test that two solved cubes are equal."""
        cube1 = CubeState()
        cube2 = CubeState()
        assert cube1 == cube2
    
    def test_different_cubes_are_not_equal(self):
        """Test that different cube states are not equal."""
        cube1 = CubeState()
        state2 = np.zeros((6, 9), dtype=np.int8)
        cube2 = CubeState(state2)
        assert cube1 != cube2
    
    def test_equality_with_non_cubestate_returns_false(self):
        """Test that comparison with non-CubeState returns False."""
        cube = CubeState()
        assert cube != "not a cube"
        assert cube != 42
        assert cube != None


class TestCubeStateSolvedDetection:
    """Test solved state detection."""
    
    def test_default_cube_is_solved(self):
        """Test that default cube is detected as solved."""
        cube = CubeState()
        assert cube.is_solved()
    
    def test_modified_cube_is_not_solved(self):
        """Test that modified cube is not detected as solved."""
        cube = CubeState()
        # Swap two stickers
        cube.state[0, 0] = CubeState.RED
        cube.state[1, 0] = CubeState.WHITE
        assert not cube.is_solved()


class TestCubeStateCopy:
    """Test cube state copying functionality."""
    
    def test_copy_creates_identical_cube(self):
        """Test that copy creates identical but separate cube."""
        original = CubeState()
        copy = original.copy()
        
        assert original == copy
        assert original.state is not copy.state
    
    def test_copy_is_independent(self):
        """Test that copy is independent of original."""
        original = CubeState()
        copy = original.copy()
        
        # Modify original
        original.state[0, 0] = CubeState.RED
        
        # Copy should be unchanged
        assert original != copy
        assert copy.is_solved()


class TestCubeStateStringRepresentation:
    """Test string representation methods."""
    
    def test_str_representation_format(self):
        """Test that __str__ returns properly formatted string."""
        cube = CubeState()
        str_repr = str(cube)
        
        # Should contain all face names
        for face_name in ['U:', 'R:', 'F:', 'D:', 'L:', 'B:']:
            assert face_name in str_repr
        
        # Should contain color names
        assert 'W' in str_repr  # White
        assert 'R' in str_repr  # Red
        assert 'G' in str_repr  # Green
    
    def test_repr_representation(self):
        """Test that __repr__ returns debug-friendly string."""
        cube = CubeState()
        repr_str = repr(cube)
        
        assert "CubeState" in repr_str
        assert "solved=True" in repr_str
        
        # Test with non-solved cube
        cube.state[0, 0] = CubeState.RED
        repr_str = repr(cube)
        assert "solved=False" in repr_str


class TestCubeStateValidation:
    """Test cube state validation functionality."""
    
    def test_solved_cube_is_valid(self):
        """Test that solved cube passes validation."""
        cube = CubeState()
        assert cube.validate()
    
    def test_invalid_shape_fails_validation(self):
        """Test that invalid shape fails validation."""
        cube = CubeState()
        cube.state = np.zeros((5, 8))  # Invalid shape
        assert not cube.validate()
    
    def test_invalid_color_values_fail_validation(self):
        """Test that invalid color values fail validation."""
        cube = CubeState()
        cube.state[0, 0] = 10  # Invalid color
        assert not cube.validate()
        
        cube.state[0, 0] = -1  # Invalid color
        assert not cube.validate()
    
    def test_incorrect_color_count_fails_validation(self):
        """Test that incorrect color counts fail validation."""
        cube = CubeState()
        # Make all stickers white (invalid distribution)
        cube.state.fill(CubeState.WHITE)
        assert not cube.validate()
    
    def test_valid_scrambled_cube_passes_validation(self):
        """Test that valid scrambled cube passes validation."""
        cube = CubeState()
        
        # Create valid scrambled state by swapping stickers of same colors
        # Swap two white stickers
        temp = cube.state[0, 0]
        cube.state[0, 0] = cube.state[0, 1] 
        cube.state[0, 1] = temp
        
        assert cube.validate()


class TestCubeStateConstants:
    """Test cube state constants and color mappings."""
    
    def test_face_constants(self):
        """Test that face constants have correct values."""
        assert CubeState.U == 0
        assert CubeState.R == 1
        assert CubeState.F == 2
        assert CubeState.D == 3
        assert CubeState.L == 4
        assert CubeState.B == 5
    
    def test_color_constants(self):
        """Test that color constants have correct values."""
        assert CubeState.WHITE == 0
        assert CubeState.RED == 1
        assert CubeState.GREEN == 2
        assert CubeState.YELLOW == 3
        assert CubeState.ORANGE == 4
        assert CubeState.BLUE == 5
    
    def test_color_names_mapping(self):
        """Test that color names map correctly to constants."""
        assert CubeState.COLOR_NAMES[CubeState.WHITE] == 'W'
        assert CubeState.COLOR_NAMES[CubeState.RED] == 'R'
        assert CubeState.COLOR_NAMES[CubeState.GREEN] == 'G'
        assert CubeState.COLOR_NAMES[CubeState.YELLOW] == 'Y'
        assert CubeState.COLOR_NAMES[CubeState.ORANGE] == 'O'
        assert CubeState.COLOR_NAMES[CubeState.BLUE] == 'B'


class TestFaceRotationMechanics:
    """Test face rotation mechanics."""
    
    def test_face_clockwise_rotation(self):
        """Test 90-degree clockwise face rotation."""
        cube = CubeState()
        
        # Create a test pattern on U face
        # Original:  [0, 1, 2]
        #           [3, 4, 5]
        #           [6, 7, 8]
        test_pattern = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        cube.state[CubeState.U] = test_pattern
        
        # Rotate clockwise
        cube._rotate_face_clockwise(CubeState.U)
        
        # Expected: [6, 3, 0]
        #          [7, 4, 1]
        #          [8, 5, 2]
        expected = [6, 3, 0, 7, 4, 1, 8, 5, 2]
        assert cube.state[CubeState.U].tolist() == expected
    
    def test_face_counterclockwise_rotation(self):
        """Test 90-degree counterclockwise face rotation."""
        cube = CubeState()
        
        # Create a test pattern on U face
        test_pattern = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        cube.state[CubeState.U] = test_pattern
        
        # Rotate counterclockwise
        cube._rotate_face_counterclockwise(CubeState.U)
        
        # Expected: [2, 5, 8]
        #          [1, 4, 7]
        #          [0, 3, 6]
        expected = [2, 5, 8, 1, 4, 7, 0, 3, 6]
        assert cube.state[CubeState.U].tolist() == expected
    
    def test_face_180_rotation(self):
        """Test 180-degree face rotation."""
        cube = CubeState()
        
        # Create a test pattern on U face
        test_pattern = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        cube.state[CubeState.U] = test_pattern
        
        # Rotate 180 degrees
        cube._rotate_face_180(CubeState.U)
        
        # Expected: [8, 7, 6]
        #          [5, 4, 3]
        #          [2, 1, 0]
        expected = [8, 7, 6, 5, 4, 3, 2, 1, 0]
        assert cube.state[CubeState.U].tolist() == expected
    
    def test_rotation_consistency(self):
        """Test that rotation operations are consistent."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # 4 clockwise rotations should return to original
        for _ in range(4):
            cube._rotate_face_clockwise(CubeState.U)
        assert np.array_equal(cube.state, original_state)
        
        # 1 clockwise + 1 counterclockwise should return to original
        cube._rotate_face_clockwise(CubeState.U)
        cube._rotate_face_counterclockwise(CubeState.U)
        assert np.array_equal(cube.state, original_state)
        
        # 2 x 180 rotations should return to original
        cube._rotate_face_180(CubeState.U)
        cube._rotate_face_180(CubeState.U)
        assert np.array_equal(cube.state, original_state)
    
    def test_adjacent_pieces_u_face(self):
        """Test adjacent piece cycling for U face."""
        cube = CubeState()
        
        # Set unique values for adjacent pieces
        cube.state[CubeState.F, [0, 1, 2]] = [10, 11, 12]  # Front top row
        cube.state[CubeState.R, [0, 1, 2]] = [20, 21, 22]  # Right top row
        cube.state[CubeState.B, [0, 1, 2]] = [30, 31, 32]  # Back top row
        cube.state[CubeState.L, [0, 1, 2]] = [40, 41, 42]  # Left top row
        
        # Cycle clockwise
        cube._cycle_adjacent_pieces_clockwise(CubeState.U)
        
        # Check that pieces moved correctly: F->R, R->B, B->L, L->F
        assert cube.state[CubeState.R, [0, 1, 2]].tolist() == [10, 11, 12]  # F->R
        assert cube.state[CubeState.B, [0, 1, 2]].tolist() == [20, 21, 22]  # R->B
        assert cube.state[CubeState.L, [0, 1, 2]].tolist() == [30, 31, 32]  # B->L
        assert cube.state[CubeState.F, [0, 1, 2]].tolist() == [40, 41, 42]  # L->F
    
    def test_adjacent_pieces_r_face(self):
        """Test adjacent piece cycling for R face."""
        cube = CubeState()
        
        # Set unique values for adjacent pieces
        cube.state[CubeState.U, [2, 5, 8]] = [10, 11, 12]  # Up right column
        cube.state[CubeState.F, [2, 5, 8]] = [20, 21, 22]  # Front right column
        cube.state[CubeState.D, [2, 5, 8]] = [30, 31, 32]  # Down right column
        cube.state[CubeState.B, [6, 3, 0]] = [40, 41, 42]  # Back left column (reversed)
        
        # Cycle clockwise
        cube._cycle_adjacent_pieces_clockwise(CubeState.R)
        
        # Check that pieces moved correctly: U->B, F->U, D->F, B->D
        assert cube.state[CubeState.B, [6, 3, 0]].tolist() == [10, 11, 12]  # U->B
        assert cube.state[CubeState.U, [2, 5, 8]].tolist() == [20, 21, 22]  # F->U
        assert cube.state[CubeState.F, [2, 5, 8]].tolist() == [30, 31, 32]  # D->F
        assert cube.state[CubeState.D, [2, 5, 8]].tolist() == [40, 41, 42]  # B->D
    
    def test_adjacent_pieces_consistency(self):
        """Test that adjacent piece cycling is consistent."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # 4 clockwise cycles should return to original
        for _ in range(4):
            cube._cycle_adjacent_pieces_clockwise(CubeState.U)
        assert np.array_equal(cube.state, original_state)
        
        # 1 clockwise + 1 counterclockwise should return to original
        cube._cycle_adjacent_pieces_clockwise(CubeState.U)
        cube._cycle_adjacent_pieces_counterclockwise(CubeState.U)
        assert np.array_equal(cube.state, original_state)
        
        # 2 x 180 cycles should return to original
        cube._cycle_adjacent_pieces_180(CubeState.U)
        cube._cycle_adjacent_pieces_180(CubeState.U)
        assert np.array_equal(cube.state, original_state)
    
    def test_all_faces_rotation(self):
        """Test that all faces can be rotated without errors."""
        cube = CubeState()
        
        # Test clockwise rotation for all faces
        for face_index in range(6):
            # Create a unique pattern on the face to see rotation effect
            test_pattern = [0, 1, 2, 3, 4, 5, 6, 7, 8]
            cube.state[face_index] = test_pattern
            
            original_face = cube.state[face_index].copy()
            cube._rotate_face_clockwise(face_index)
            
            # Face should be different after rotation (with unique pattern)
            assert not np.array_equal(cube.state[face_index], original_face)
            
            # Reset to solved state for next iteration
            cube = CubeState()
    
    def test_all_faces_adjacent_cycling(self):
        """Test that all faces can have adjacent pieces cycled without errors."""
        cube = CubeState()
        
        # Test adjacent piece cycling for all faces
        for face_index in range(6):
            original_state = cube.state.copy()
            cube._cycle_adjacent_pieces_clockwise(face_index)
            # Some adjacent pieces should be different after cycling
            # (We can't easily test specific changes for all faces, but ensure no errors)
            
            # Restore original state
            cube.state = original_state.copy()
    
    def test_rotation_preserves_cube_validity(self):
        """Test that rotations preserve cube validity."""
        cube = CubeState()
        assert cube.validate()  # Start with valid cube
        
        # Test various rotations
        cube._rotate_face_clockwise(CubeState.U)
        cube._cycle_adjacent_pieces_clockwise(CubeState.U)
        assert cube.validate()  # Should still be valid
        
        cube._rotate_face_180(CubeState.R)
        cube._cycle_adjacent_pieces_180(CubeState.R)
        assert cube.validate()  # Should still be valid
        
        cube._rotate_face_counterclockwise(CubeState.F)
        cube._cycle_adjacent_pieces_counterclockwise(CubeState.F)
        assert cube.validate()  # Should still be valid


class TestIndividualMoves:
    """Test all 18 individual move methods."""
    
    def test_u_moves(self):
        """Test U, U2, U' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test U move
        cube.u()
        assert not cube.is_solved()  # Should be scrambled
        assert cube.validate()  # Should still be valid
        
        # Test U' undoes U
        cube.u_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test U2 move
        cube.u2()
        assert not cube.is_solved()  # Should be scrambled
        assert cube.validate()  # Should still be valid
        
        # Test U2 is self-inverse
        cube.u2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 U moves return to original
        cube.u()
        cube.u()
        cube.u()
        cube.u()
        assert np.array_equal(cube.state, original_state)
    
    def test_r_moves(self):
        """Test R, R2, R' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test R move
        cube.r()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test R' undoes R
        cube.r_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test R2 move
        cube.r2()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test R2 is self-inverse
        cube.r2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 R moves return to original
        cube.r()
        cube.r()
        cube.r()
        cube.r()
        assert np.array_equal(cube.state, original_state)
    
    def test_f_moves(self):
        """Test F, F2, F' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test F move
        cube.f()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test F' undoes F
        cube.f_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test F2 move
        cube.f2()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test F2 is self-inverse
        cube.f2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 F moves return to original
        cube.f()
        cube.f()
        cube.f()
        cube.f()
        assert np.array_equal(cube.state, original_state)
    
    def test_d_moves(self):
        """Test D, D2, D' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test D move
        cube.d()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test D' undoes D
        cube.d_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test D2 move
        cube.d2()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test D2 is self-inverse
        cube.d2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 D moves return to original
        cube.d()
        cube.d()
        cube.d()
        cube.d()
        assert np.array_equal(cube.state, original_state)
    
    def test_l_moves(self):
        """Test L, L2, L' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test L move
        cube.l()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test L' undoes L
        cube.l_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test L2 move
        cube.l2()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test L2 is self-inverse
        cube.l2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 L moves return to original
        cube.l()
        cube.l()
        cube.l()
        cube.l()
        assert np.array_equal(cube.state, original_state)
    
    def test_b_moves(self):
        """Test B, B2, B' moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test B move
        cube.b()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test B' undoes B
        cube.b_prime()
        assert np.array_equal(cube.state, original_state)
        
        # Test B2 move
        cube.b2()
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test B2 is self-inverse
        cube.b2()
        assert np.array_equal(cube.state, original_state)
        
        # Test 4 B moves return to original
        cube.b()
        cube.b()
        cube.b()
        cube.b()
        assert np.array_equal(cube.state, original_state)
    
    def test_all_moves_preserve_validity(self):
        """Test that all moves preserve cube validity."""
        cube = CubeState()
        
        # List of all move methods
        moves = [
            cube.u, cube.u2, cube.u_prime,
            cube.r, cube.r2, cube.r_prime,
            cube.f, cube.f2, cube.f_prime,
            cube.d, cube.d2, cube.d_prime,
            cube.l, cube.l2, cube.l_prime,
            cube.b, cube.b2, cube.b_prime,
        ]
        
        for move in moves:
            cube = CubeState()  # Reset to solved state
            assert cube.validate()  # Start valid
            move()  # Apply move
            assert cube.validate()  # Should still be valid
    
    def test_move_combinations(self):
        """Test combinations of moves work correctly."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test that moves can be combined without errors
        cube.r()
        cube.u()
        cube.r_prime()
        cube.u_prime()
        
        # Should be valid but not necessarily solved
        assert cube.validate()
        
        # Test that inverse sequences work: apply sequence then its inverse
        cube = CubeState()
        # Apply: R U R' U'
        cube.r()
        cube.u()
        cube.r_prime()
        cube.u_prime()
        
        # Apply inverse: U R U' R'
        cube.u()
        cube.r()
        cube.u_prime()
        cube.r_prime()
        
        # Should return to solved state
        assert np.array_equal(cube.state, original_state)
    
    def test_double_moves_consistency(self):
        """Test that double moves are consistent with two single moves."""
        cube1 = CubeState()
        cube2 = CubeState()
        
        # Test U2 = U + U
        cube1.u2()
        cube2.u()
        cube2.u()
        assert np.array_equal(cube1.state, cube2.state)
        
        # Test R2 = R + R
        cube1 = CubeState()
        cube2 = CubeState()
        cube1.r2()
        cube2.r()
        cube2.r()
        assert np.array_equal(cube1.state, cube2.state)
        
        # Test F2 = F + F
        cube1 = CubeState()
        cube2 = CubeState()
        cube1.f2()
        cube2.f()
        cube2.f()
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_prime_moves_consistency(self):
        """Test that prime moves are consistent with three single moves."""
        cube1 = CubeState()
        cube2 = CubeState()
        
        # Test U' = U + U + U
        cube1.u_prime()
        cube2.u()
        cube2.u()
        cube2.u()
        assert np.array_equal(cube1.state, cube2.state)
        
        # Test R' = R + R + R
        cube1 = CubeState()
        cube2 = CubeState()
        cube1.r_prime()
        cube2.r()
        cube2.r()
        cube2.r()
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_all_18_moves_exist(self):
        """Test that all 18 moves are implemented."""
        cube = CubeState()
        
        # Test that all move methods exist and are callable
        move_methods = [
            'u', 'u2', 'u_prime',
            'r', 'r2', 'r_prime', 
            'f', 'f2', 'f_prime',
            'd', 'd2', 'd_prime',
            'l', 'l2', 'l_prime',
            'b', 'b2', 'b_prime',
        ]
        
        for method_name in move_methods:
            assert hasattr(cube, method_name), f"Method {method_name} not found"
            method = getattr(cube, method_name)
            assert callable(method), f"Method {method_name} is not callable"
            
            # Test that the method can be called without error
            cube = CubeState()  # Reset
            method()  # Should not raise an exception


class TestApplyMoveMethods:
    """Test apply_move and apply_move_sequence methods."""
    
    def test_apply_move_basic_functionality(self):
        """Test that apply_move works with basic moves."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test basic moves
        cube.apply_move("U")
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test that U' undoes U
        cube.apply_move("U'")
        assert np.array_equal(cube.state, original_state)
        
        # Test double moves
        cube.apply_move("R2")
        assert not cube.is_solved()
        assert cube.validate()
        
        # Test that R2 is self-inverse
        cube.apply_move("R2")
        assert np.array_equal(cube.state, original_state)
    
    def test_apply_move_all_18_moves(self):
        """Test apply_move with all 18 possible moves."""
        move_strings = [
            "U", "U2", "U'",
            "R", "R2", "R'",
            "F", "F2", "F'",
            "D", "D2", "D'",
            "L", "L2", "L'",
            "B", "B2", "B'"
        ]
        
        for move_str in move_strings:
            cube = CubeState()
            original_state = cube.state.copy()
            
            # Apply move
            cube.apply_move(move_str)
            
            # Should be valid but not necessarily solved
            assert cube.validate()
            
            # For non-180 moves, should not be solved
            if "2" not in move_str:
                assert not cube.is_solved()
    
    def test_apply_move_consistency_with_direct_methods(self):
        """Test that apply_move produces same results as direct method calls."""
        test_cases = [
            ("U", "u"),
            ("U2", "u2"),
            ("U'", "u_prime"),
            ("R", "r"),
            ("R2", "r2"),
            ("R'", "r_prime"),
            ("F", "f"),
            ("F2", "f2"),
            ("F'", "f_prime"),
        ]
        
        for move_str, method_name in test_cases:
            cube1 = CubeState()
            cube2 = CubeState()
            
            # Apply using apply_move
            cube1.apply_move(move_str)
            
            # Apply using direct method
            method = getattr(cube2, method_name)
            method()
            
            # Should produce identical results
            assert np.array_equal(cube1.state, cube2.state)
    
    def test_apply_move_invalid_moves(self):
        """Test that apply_move raises errors for invalid moves."""
        cube = CubeState()
        
        invalid_moves = [
            "X",      # Invalid face
            "U3",     # Invalid modifier
            "R''",    # Double prime
            "",       # Empty string
            "U R",    # Multiple moves in one string
            "123",    # Numbers only
            "UV",     # Invalid two-character move
        ]
        
        for invalid_move in invalid_moves:
            with pytest.raises(ValueError):
                cube.apply_move(invalid_move)
    
    def test_apply_move_sequence_basic_functionality(self):
        """Test basic functionality of apply_move_sequence."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Test simple sequence
        moves = ["R", "U", "R'", "U'"]
        cube.apply_move_sequence(moves)
        
        assert cube.validate()
        
        # Apply inverse sequence to return to original
        inverse_moves = ["U", "R", "U'", "R'"]
        cube.apply_move_sequence(inverse_moves)
        
        assert np.array_equal(cube.state, original_state)
    
    def test_apply_move_sequence_empty_list(self):
        """Test apply_move_sequence with empty list."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        cube.apply_move_sequence([])
        
        # Should remain unchanged
        assert np.array_equal(cube.state, original_state)
        assert cube.is_solved()
    
    def test_apply_move_sequence_single_move(self):
        """Test apply_move_sequence with single move."""
        cube1 = CubeState()
        cube2 = CubeState()
        
        # Apply single move using sequence
        cube1.apply_move_sequence(["R"])
        
        # Apply same move directly
        cube2.apply_move("R")
        
        # Should produce identical results
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_apply_move_sequence_consistency(self):
        """Test that apply_move_sequence is consistent with individual apply_move calls."""
        cube1 = CubeState()
        cube2 = CubeState()
        
        moves = ["R", "U2", "R'", "D", "F'", "L2"]
        
        # Apply using sequence
        cube1.apply_move_sequence(moves)
        
        # Apply individually
        for move in moves:
            cube2.apply_move(move)
        
        # Should produce identical results
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_apply_move_sequence_with_invalid_move(self):
        """Test that apply_move_sequence raises error for invalid moves in sequence."""
        cube = CubeState()
        
        # Sequence with invalid move in the middle
        moves = ["R", "U", "INVALID", "R'"]
        
        with pytest.raises(ValueError):
            cube.apply_move_sequence(moves)
    
    def test_apply_move_sequence_long_sequence(self):
        """Test apply_move_sequence with longer sequences."""
        cube = CubeState()
        
        # Create a longer sequence that should return to solved state
        # Using a sequence where each move is undone by its inverse
        moves = ["R", "R'", "U", "U'", "F", "F'"] * 5  # Repeat 5 times
        
        cube.apply_move_sequence(moves)
        
        # Should still be valid
        assert cube.validate()
        
        # Since each move is immediately undone by its inverse,
        # the cube should remain solved
        assert cube.is_solved()
    
    def test_apply_move_sequence_all_move_types(self):
        """Test apply_move_sequence with all types of moves."""
        cube = CubeState()
        
        # Sequence containing all 18 moves
        moves = [
            "U", "U2", "U'",
            "R", "R2", "R'",
            "F", "F2", "F'",
            "D", "D2", "D'",
            "L", "L2", "L'",
            "B", "B2", "B'"
        ]
        
        cube.apply_move_sequence(moves)
        
        # Should be valid
        assert cube.validate()
    
    def test_apply_move_preserves_cube_validity(self):
        """Test that apply_move always preserves cube validity."""
        cube = CubeState()
        
        moves_to_test = ["U", "R2", "F'", "D", "L'", "B2"]
        
        for move in moves_to_test:
            cube.apply_move(move)
            assert cube.validate(), f"Cube became invalid after move {move}"
    
    def test_apply_move_sequence_preserves_cube_validity(self):
        """Test that apply_move_sequence always preserves cube validity."""
        cube = CubeState()
        
        sequences_to_test = [
            ["R", "U", "R'", "U'"],
            ["F", "R", "U'", "R'", "F'"],
            ["R", "U", "R'", "F'", "U", "F"],
            ["L'", "U'", "L", "U'", "L'", "U2", "L"]
        ]
        
        for sequence in sequences_to_test:
            cube = CubeState()  # Reset to solved state
            cube.apply_move_sequence(sequence)
            assert cube.validate(), f"Cube became invalid after sequence {sequence}"


class TestScrambleGeneration:
    """Test scramble generation functionality."""
    
    def test_generate_scramble_basic_functionality(self):
        """Test basic scramble generation."""
        cube = CubeState()
        original_state = cube.state.copy()
        
        # Generate a scramble
        scramble = cube.generate_scramble(length=10)
        
        # Should return a list of moves
        assert isinstance(scramble, list)
        assert len(scramble) == 10
        
        # All moves should be valid
        for move in scramble:
            assert isinstance(move, str)
            assert move in ["U", "U2", "U'", "R", "R2", "R'", "F", "F2", "F'", 
                          "D", "D2", "D'", "L", "L2", "L'", "B", "B2", "B'"]
        
        # Cube should be scrambled (not solved)
        assert not cube.is_solved()
        assert cube.validate()
        
        # Cube state should be different from original
        assert not np.array_equal(cube.state, original_state)
    
    def test_generate_scramble_default_length(self):
        """Test scramble generation with default length."""
        cube = CubeState()
        scramble = cube.generate_scramble()
        
        # Default length should be 20
        assert len(scramble) == 20
        assert not cube.is_solved()
        assert cube.validate()
    
    def test_generate_scramble_custom_lengths(self):
        """Test scramble generation with various lengths."""
        test_lengths = [1, 5, 15, 25, 50]
        
        for length in test_lengths:
            cube = CubeState()
            scramble = cube.generate_scramble(length=length)
            
            assert len(scramble) == length
            assert cube.validate()
            
            # For length > 1, cube should be scrambled
            if length > 1:
                assert not cube.is_solved()
    
    def test_generate_scramble_with_seed(self):
        """Test scramble generation with seed for reproducibility."""
        seed = 12345
        
        # Generate two scrambles with same seed
        cube1 = CubeState()
        scramble1 = cube1.generate_scramble(length=15, seed=seed)
        
        cube2 = CubeState()
        scramble2 = cube2.generate_scramble(length=15, seed=seed)
        
        # Should generate identical scrambles
        assert scramble1 == scramble2
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_generate_scramble_different_seeds(self):
        """Test that different seeds generate different scrambles."""
        cube1 = CubeState()
        scramble1 = cube1.generate_scramble(length=20, seed=111)
        
        cube2 = CubeState()
        scramble2 = cube2.generate_scramble(length=20, seed=222)
        
        # Should generate different scrambles (very high probability)
        assert scramble1 != scramble2
        assert not np.array_equal(cube1.state, cube2.state)
    
    def test_generate_scramble_invalid_length(self):
        """Test that invalid lengths raise ValueError."""
        cube = CubeState()
        
        invalid_lengths = [0, -1, -10]
        
        for length in invalid_lengths:
            with pytest.raises(ValueError, match="Scramble length must be positive"):
                cube.generate_scramble(length=length)
    
    def test_generate_scramble_no_consecutive_same_face(self):
        """Test that scrambles don't have consecutive moves on same face."""
        cube = CubeState()
        scramble = cube.generate_scramble(length=50, seed=42)
        
        # Check no consecutive same-face moves
        for i in range(len(scramble) - 1):
            current_face = scramble[i][0]  # First character is face
            next_face = scramble[i + 1][0]
            assert current_face != next_face, f"Consecutive same-face moves: {scramble[i]}, {scramble[i+1]}"
    
    def test_generate_scramble_quality(self):
        """Test scramble quality - should use variety of faces and moves."""
        cube = CubeState()
        scramble = cube.generate_scramble(length=30, seed=123)
        
        # Count face usage
        face_counts = {"U": 0, "R": 0, "F": 0, "D": 0, "L": 0, "B": 0}
        move_type_counts = {"clockwise": 0, "double": 0, "prime": 0}
        
        for move in scramble:
            face = move[0]
            face_counts[face] += 1
            
            if len(move) == 1:
                move_type_counts["clockwise"] += 1
            elif move.endswith("2"):
                move_type_counts["double"] += 1
            elif move.endswith("'"):
                move_type_counts["prime"] += 1
        
        # Should use all faces (with reasonable distribution)
        for face, count in face_counts.items():
            assert count > 0, f"Face {face} not used in scramble"
        
        # Should use all move types
        for move_type, count in move_type_counts.items():
            assert count > 0, f"Move type {move_type} not used in scramble"
    
    def test_generate_scramble_preserves_validity(self):
        """Test that scramble generation always preserves cube validity."""
        for length in [1, 10, 25, 50]:
            cube = CubeState()
            scramble = cube.generate_scramble(length=length, seed=length)
            
            assert cube.validate(), f"Cube became invalid after scramble of length {length}"
    
    def test_create_scrambled_cube_class_method(self):
        """Test the create_scrambled_cube class method."""
        cube, scramble = CubeState.create_scrambled_cube(length=15, seed=999)
        
        # Should return a tuple
        assert isinstance(cube, CubeState)
        assert isinstance(scramble, list)
        assert len(scramble) == 15
        
        # Cube should be scrambled
        assert not cube.is_solved()
        assert cube.validate()
        
        # Should be reproducible with same seed
        cube2, scramble2 = CubeState.create_scrambled_cube(length=15, seed=999)
        assert scramble == scramble2
        assert np.array_equal(cube.state, cube2.state)
    
    def test_create_scrambled_cube_default_parameters(self):
        """Test create_scrambled_cube with default parameters."""
        cube, scramble = CubeState.create_scrambled_cube()
        
        # Should use default length of 20
        assert len(scramble) == 20
        assert not cube.is_solved()
        assert cube.validate()
    
    def test_scramble_randomness(self):
        """Test that scrambles without seed are random."""
        scrambles = []
        
        # Generate multiple scrambles without seed
        for _ in range(5):
            cube = CubeState()
            scramble = cube.generate_scramble(length=10)
            scrambles.append(scramble)
        
        # All scrambles should be different (very high probability)
        for i in range(len(scrambles)):
            for j in range(i + 1, len(scrambles)):
                assert scrambles[i] != scrambles[j], "Generated identical scrambles without seed"
    
    def test_scramble_applies_to_cube(self):
        """Test that generate_scramble actually applies the moves to the cube."""
        cube1 = CubeState()
        cube2 = CubeState()
        
        # Generate scramble on cube1
        scramble = cube1.generate_scramble(length=10, seed=555)
        
        # Apply same scramble manually to cube2
        cube2.apply_move_sequence(scramble)
        
        # Should result in identical cube states
        assert np.array_equal(cube1.state, cube2.state)
    
    def test_long_scramble_performance(self):
        """Test that long scrambles can be generated efficiently."""
        import time
        
        cube = CubeState()
        start_time = time.time()
        scramble = cube.generate_scramble(length=100, seed=777)
        end_time = time.time()
        
        # Should complete quickly (less than 1 second)
        assert end_time - start_time < 1.0
        assert len(scramble) == 100
        assert cube.validate()
    
    def test_scramble_move_distribution(self):
        """Test that scrambles have reasonable move distribution."""
        cube = CubeState()
        scramble = cube.generate_scramble(length=60, seed=888)
        
        # Count occurrences of each move
        move_counts = {}
        for move in scramble:
            move_counts[move] = move_counts.get(move, 0) + 1
        
        # Should have reasonable variety (no move should dominate)
        max_count = max(move_counts.values())
        min_count = min(move_counts.values())
        
        # No single move should appear more than 1/3 of the time
        assert max_count <= len(scramble) // 3
        
        # Should use at least 10 different moves in a 60-move scramble
        assert len(move_counts) >= 10