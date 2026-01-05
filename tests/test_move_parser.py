"""
Unit tests for move parsing and validation system.

Tests move parsing, validation, constants, and utilities.
"""

import pytest
from src.move_parser import Move, MoveParser, MoveConstants, Face, MoveType


class TestMove:
    """Test Move class functionality."""
    
    def test_move_creation(self):
        """Test creating Move objects."""
        move = Move(Face.U, MoveType.CLOCKWISE)
        assert move.face == Face.U
        assert move.move_type == MoveType.CLOCKWISE
    
    def test_move_equality(self):
        """Test Move equality comparison."""
        move1 = Move(Face.U, MoveType.CLOCKWISE)
        move2 = Move(Face.U, MoveType.CLOCKWISE)
        move3 = Move(Face.R, MoveType.CLOCKWISE)
        move4 = Move(Face.U, MoveType.DOUBLE)
        
        assert move1 == move2
        assert move1 != move3
        assert move1 != move4
        assert move1 != "not a move"
    
    def test_move_string_representation(self):
        """Test Move string representations."""
        # Clockwise moves
        assert str(Move(Face.U, MoveType.CLOCKWISE)) == "U"
        assert str(Move(Face.R, MoveType.CLOCKWISE)) == "R"
        
        # Double moves
        assert str(Move(Face.U, MoveType.DOUBLE)) == "U2"
        assert str(Move(Face.F, MoveType.DOUBLE)) == "F2"
        
        # Counterclockwise moves
        assert str(Move(Face.U, MoveType.COUNTERCLOCKWISE)) == "U'"
        assert str(Move(Face.L, MoveType.COUNTERCLOCKWISE)) == "L'"
    
    def test_move_repr(self):
        """Test Move repr representation."""
        move = Move(Face.U, MoveType.CLOCKWISE)
        repr_str = repr(move)
        assert "Move" in repr_str
        assert "U" in repr_str
        assert "CLOCKWISE" in repr_str


class TestMoveParser:
    """Test MoveParser functionality."""
    
    def test_parse_single_moves(self):
        """Test parsing individual moves."""
        # Clockwise moves
        move = MoveParser.parse_move("U")
        assert move.face == Face.U
        assert move.move_type == MoveType.CLOCKWISE
        
        move = MoveParser.parse_move("R")
        assert move.face == Face.R
        assert move.move_type == MoveType.CLOCKWISE
        
        # Double moves
        move = MoveParser.parse_move("U2")
        assert move.face == Face.U
        assert move.move_type == MoveType.DOUBLE
        
        move = MoveParser.parse_move("F2")
        assert move.face == Face.F
        assert move.move_type == MoveType.DOUBLE
        
        # Counterclockwise moves
        move = MoveParser.parse_move("U'")
        assert move.face == Face.U
        assert move.move_type == MoveType.COUNTERCLOCKWISE
        
        move = MoveParser.parse_move("B'")
        assert move.face == Face.B
        assert move.move_type == MoveType.COUNTERCLOCKWISE
    
    def test_parse_all_faces(self):
        """Test parsing moves for all faces."""
        faces = ['U', 'R', 'F', 'D', 'L', 'B']
        expected_faces = [Face.U, Face.R, Face.F, Face.D, Face.L, Face.B]
        
        for face_str, expected_face in zip(faces, expected_faces):
            move = MoveParser.parse_move(face_str)
            assert move.face == expected_face
            assert move.move_type == MoveType.CLOCKWISE
    
    def test_parse_case_insensitive(self):
        """Test that parsing is case insensitive."""
        move_lower = MoveParser.parse_move("u")
        move_upper = MoveParser.parse_move("U")
        assert move_lower == move_upper
    
    def test_parse_invalid_moves(self):
        """Test parsing invalid moves returns None."""
        invalid_moves = [
            "",           # Empty string
            " ",          # Whitespace only
            "X",          # Invalid face
            "U3",         # Invalid suffix
            "U''",        # Double prime
            "UU",         # Too long
            "U2'",        # Invalid combination
            123,          # Not a string
            None,         # None input
        ]
        
        for invalid_move in invalid_moves:
            assert MoveParser.parse_move(invalid_move) is None
    
    def test_parse_move_sequence(self):
        """Test parsing move sequences."""
        sequence = MoveParser.parse_move_sequence("U R U' R'")
        expected = [
            Move(Face.U, MoveType.CLOCKWISE),
            Move(Face.R, MoveType.CLOCKWISE),
            Move(Face.U, MoveType.COUNTERCLOCKWISE),
            Move(Face.R, MoveType.COUNTERCLOCKWISE),
        ]
        assert sequence == expected
    
    def test_parse_empty_sequence(self):
        """Test parsing empty sequences."""
        assert MoveParser.parse_move_sequence("") == []
        assert MoveParser.parse_move_sequence("   ") == []
    
    def test_parse_complex_sequence(self):
        """Test parsing complex move sequences."""
        sequence = MoveParser.parse_move_sequence("R U R' U' R' F R2 U' R' U' R U R' F'")
        assert len(sequence) == 14
        assert all(isinstance(move, Move) for move in sequence)
    
    def test_parse_invalid_sequence(self):
        """Test parsing sequences with invalid moves."""
        invalid_sequences = [
            "U R X",      # Invalid move in sequence
            "U R U3",     # Invalid move type
            "U R  U'",    # Extra spaces (should still work)
            123,          # Not a string
            None,         # None input
        ]
        
        # Extra spaces should work
        valid_with_spaces = MoveParser.parse_move_sequence("U R  U'")
        assert valid_with_spaces is not None
        assert len(valid_with_spaces) == 3
        
        # But truly invalid sequences should return None
        assert MoveParser.parse_move_sequence("U R X") is None
        assert MoveParser.parse_move_sequence("U R U3") is None
        assert MoveParser.parse_move_sequence(123) is None
        assert MoveParser.parse_move_sequence(None) is None
    
    def test_is_valid_move(self):
        """Test move validation."""
        valid_moves = ["U", "R2", "F'", "D", "L2", "B'"]
        invalid_moves = ["X", "U3", "", "UU", None, 123]
        
        for move in valid_moves:
            assert MoveParser.is_valid_move(move)
        
        for move in invalid_moves:
            assert not MoveParser.is_valid_move(move)
    
    def test_is_valid_sequence(self):
        """Test sequence validation."""
        valid_sequences = [
            "U R U' R'",
            "R U R' U' R' F R2 U' R' U' R U R' F'",
            "",  # Empty sequence is valid
            "U",  # Single move
        ]
        
        invalid_sequences = [
            "U R X",
            "U R U3",
            None,
            123,
        ]
        
        for sequence in valid_sequences:
            assert MoveParser.is_valid_sequence(sequence)
        
        for sequence in invalid_sequences:
            assert not MoveParser.is_valid_sequence(sequence)


class TestMoveConstants:
    """Test MoveConstants functionality."""
    
    def test_all_moves_count(self):
        """Test that all 18 moves are defined."""
        assert len(MoveConstants.ALL_MOVES) == 18
    
    def test_all_moves_unique(self):
        """Test that all moves are unique."""
        moves_set = set()
        for move in MoveConstants.ALL_MOVES:
            move_tuple = (move.face, move.move_type)
            assert move_tuple not in moves_set, f"Duplicate move: {move}"
            moves_set.add(move_tuple)
    
    def test_all_faces_covered(self):
        """Test that all faces have all move types."""
        faces = set()
        move_types = set()
        
        for move in MoveConstants.ALL_MOVES:
            faces.add(move.face)
            move_types.add(move.move_type)
        
        assert faces == {Face.U, Face.R, Face.F, Face.D, Face.L, Face.B}
        assert move_types == {MoveType.CLOCKWISE, MoveType.DOUBLE, MoveType.COUNTERCLOCKWISE}
    
    def test_move_index_mapping(self):
        """Test move to index mapping."""
        for i, move in enumerate(MoveConstants.ALL_MOVES):
            assert MoveConstants.get_move_index(move) == i
            assert MoveConstants.get_move_by_index(i) == move
    
    def test_invalid_move_index(self):
        """Test error handling for invalid move indices."""
        with pytest.raises(ValueError):
            MoveConstants.get_move_by_index(-1)
        
        with pytest.raises(ValueError):
            MoveConstants.get_move_by_index(18)
        
        # Test invalid move
        invalid_move = Move(Face.U, 999)  # Invalid move type
        with pytest.raises(ValueError):
            MoveConstants.get_move_index(invalid_move)
    
    def test_inverse_moves(self):
        """Test inverse move calculation."""
        # Clockwise <-> Counterclockwise
        u_clockwise = Move(Face.U, MoveType.CLOCKWISE)
        u_counter = Move(Face.U, MoveType.COUNTERCLOCKWISE)
        assert MoveConstants.get_inverse_move(u_clockwise) == u_counter
        assert MoveConstants.get_inverse_move(u_counter) == u_clockwise
        
        # Double moves are self-inverse
        u_double = Move(Face.U, MoveType.DOUBLE)
        assert MoveConstants.get_inverse_move(u_double) == u_double
    
    def test_all_moves_have_inverses(self):
        """Test that all moves have valid inverses."""
        for move in MoveConstants.ALL_MOVES:
            inverse = MoveConstants.get_inverse_move(move)
            assert isinstance(inverse, Move)
            assert inverse in MoveConstants.ALL_MOVES


class TestEnums:
    """Test Face and MoveType enums."""
    
    def test_face_enum_values(self):
        """Test Face enum has correct values."""
        assert Face.U == 0
        assert Face.R == 1
        assert Face.F == 2
        assert Face.D == 3
        assert Face.L == 4
        assert Face.B == 5
    
    def test_move_type_enum_values(self):
        """Test MoveType enum has correct values."""
        assert MoveType.CLOCKWISE == 0
        assert MoveType.DOUBLE == 1
        assert MoveType.COUNTERCLOCKWISE == 2
    
    def test_enum_names(self):
        """Test enum names are correct."""
        assert Face.U.name == 'U'
        assert Face.R.name == 'R'
        assert MoveType.CLOCKWISE.name == 'CLOCKWISE'
        assert MoveType.DOUBLE.name == 'DOUBLE'