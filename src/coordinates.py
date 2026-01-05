"""
Coordinate system for Kociemba's two-phase algorithm.

This module defines the coordinate representations used in the Kociemba algorithm:
- Phase 1: Edge orientation, corner orientation, and middle slice coordinates
- Phase 2: Edge permutation, corner permutation, and slice permutation coordinates

The coordinate system allows efficient representation and manipulation of cube states
for the two-phase solving algorithm.
"""

from dataclasses import dataclass
from typing import Optional, List, Tuple
import numpy as np


@dataclass(frozen=True)
class Phase1Coordinates:
    """
    Coordinate representation for Phase 1 of Kociemba's algorithm.
    
    Phase 1 aims to reach the G1 subgroup where:
    - All edges are oriented correctly (edge_orientation = 0)
    - All corners are oriented correctly (corner_orientation = 0) 
    - The middle slice edges are in the middle slice (middle_slice represents which edges)
    
    Attributes:
        edge_orientation: 11-bit number representing edge orientations (0-2047)
        corner_orientation: Base-3 number representing corner orientations (0-2186)
        middle_slice: Combination C(12,4) representing middle slice edges (0-494)
    """
    edge_orientation: int
    corner_orientation: int
    middle_slice: int
    
    def __post_init__(self):
        """Validate coordinate ranges."""
        if not (0 <= self.edge_orientation <= 2047):
            raise ValueError(f"Edge orientation must be 0-2047, got {self.edge_orientation}")
        
        if not (0 <= self.corner_orientation <= 2186):
            raise ValueError(f"Corner orientation must be 0-2186, got {self.corner_orientation}")
        
        if not (0 <= self.middle_slice <= 494):
            raise ValueError(f"Middle slice must be 0-494, got {self.middle_slice}")
    
    def is_phase1_solved(self) -> bool:
        """
        Check if this coordinate represents a Phase 1 solved state (G1 subgroup).
        
        Returns:
            True if all coordinates indicate Phase 1 is solved
        """
        return (self.edge_orientation == 0 and 
                self.corner_orientation == 0 and 
                self.middle_slice == 0)
    
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"Phase1(EO:{self.edge_orientation}, CO:{self.corner_orientation}, MS:{self.middle_slice})"


@dataclass(frozen=True)
class Phase2Coordinates:
    """
    Coordinate representation for Phase 2 of Kociemba's algorithm.
    
    Phase 2 operates within the G1 subgroup and aims to solve the cube completely
    by arranging all pieces in their correct positions.
    
    Attributes:
        edge_permutation: Permutation of 8 edges not in middle slice (0-40319)
        corner_permutation: Permutation of 8 corners (0-40319)
        slice_permutation: Permutation of 4 middle slice edges (0-23)
    """
    edge_permutation: int
    corner_permutation: int
    slice_permutation: int
    
    def __post_init__(self):
        """Validate coordinate ranges."""
        if not (0 <= self.edge_permutation <= 40319):
            raise ValueError(f"Edge permutation must be 0-40319, got {self.edge_permutation}")
        
        if not (0 <= self.corner_permutation <= 40319):
            raise ValueError(f"Corner permutation must be 0-40319, got {self.corner_permutation}")
        
        if not (0 <= self.slice_permutation <= 23):
            raise ValueError(f"Slice permutation must be 0-23, got {self.slice_permutation}")
    
    def is_phase2_solved(self) -> bool:
        """
        Check if this coordinate represents a completely solved cube.
        
        Returns:
            True if all coordinates indicate the cube is solved
        """
        return (self.edge_permutation == 0 and 
                self.corner_permutation == 0 and 
                self.slice_permutation == 0)
    
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"Phase2(EP:{self.edge_permutation}, CP:{self.corner_permutation}, SP:{self.slice_permutation})"


class CoordinateConstants:
    """
    Constants for coordinate calculations and validation.
    """
    
    # Phase 1 coordinate ranges
    MAX_EDGE_ORIENTATION = 2047      # 2^11 - 1 (11 edges, each 0 or 1)
    MAX_CORNER_ORIENTATION = 2186    # 3^7 - 1 (7 corners, each 0, 1, or 2)
    MAX_MIDDLE_SLICE = 494           # C(12,4) - 1 (choose 4 from 12 edges)
    
    # Phase 2 coordinate ranges  
    MAX_EDGE_PERMUTATION = 40319     # 8! - 1 (8 edges permutation)
    MAX_CORNER_PERMUTATION = 40319   # 8! - 1 (8 corners permutation)
    MAX_SLICE_PERMUTATION = 23       # 4! - 1 (4 middle slice edges permutation)
    
    # Edge indices for middle slice (M layer)
    MIDDLE_SLICE_EDGES = {4, 5, 6, 7}  # FR, FL, BL, BR edges
    
    # Solved state coordinates
    SOLVED_PHASE1 = Phase1Coordinates(0, 0, 0)
    SOLVED_PHASE2 = Phase2Coordinates(0, 0, 0)
    
    @classmethod
    def validate_phase1_coordinates(cls, edge_orientation: int, corner_orientation: int, middle_slice: int) -> bool:
        """
        Validate Phase 1 coordinate values.
        
        Args:
            edge_orientation: Edge orientation coordinate
            corner_orientation: Corner orientation coordinate  
            middle_slice: Middle slice coordinate
            
        Returns:
            True if all coordinates are valid
        """
        return (0 <= edge_orientation <= cls.MAX_EDGE_ORIENTATION and
                0 <= corner_orientation <= cls.MAX_CORNER_ORIENTATION and
                0 <= middle_slice <= cls.MAX_MIDDLE_SLICE)
    
    @classmethod
    def validate_phase2_coordinates(cls, edge_permutation: int, corner_permutation: int, slice_permutation: int) -> bool:
        """
        Validate Phase 2 coordinate values.
        
        Args:
            edge_permutation: Edge permutation coordinate
            corner_permutation: Corner permutation coordinate
            slice_permutation: Slice permutation coordinate
            
        Returns:
            True if all coordinates are valid
        """
        return (0 <= edge_permutation <= cls.MAX_EDGE_PERMUTATION and
                0 <= corner_permutation <= cls.MAX_CORNER_PERMUTATION and
                0 <= slice_permutation <= cls.MAX_SLICE_PERMUTATION)


class CoordinateUtils:
    """
    Utility functions for coordinate calculations and conversions.
    """
    
    @staticmethod
    def factorial(n: int) -> int:
        """
        Calculate factorial of n.
        
        Args:
            n: Non-negative integer
            
        Returns:
            n! (factorial of n)
            
        Raises:
            ValueError: If n is negative
        """
        if n < 0:
            raise ValueError("Factorial is not defined for negative numbers")
        
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result
    
    @staticmethod
    def combination(n: int, k: int) -> int:
        """
        Calculate binomial coefficient C(n, k) = n! / (k! * (n-k)!).
        
        Args:
            n: Total number of items
            k: Number of items to choose
            
        Returns:
            Binomial coefficient C(n, k)
            
        Raises:
            ValueError: If n < 0, k < 0, or k > n
        """
        if n < 0 or k < 0:
            raise ValueError("n and k must be non-negative")
        if k > n:
            raise ValueError("k cannot be greater than n")
        
        if k == 0 or k == n:
            return 1
        
        # Use the more efficient formula: C(n,k) = C(n,n-k)
        k = min(k, n - k)
        
        result = 1
        for i in range(k):
            result = result * (n - i) // (i + 1)
        
        return result
    
    @staticmethod
    def power(base: int, exponent: int) -> int:
        """
        Calculate base^exponent efficiently.
        
        Args:
            base: Base number
            exponent: Non-negative exponent
            
        Returns:
            base^exponent
            
        Raises:
            ValueError: If exponent is negative
        """
        if exponent < 0:
            raise ValueError("Exponent must be non-negative")
        
        if exponent == 0:
            return 1
        
        result = 1
        while exponent > 0:
            if exponent % 2 == 1:
                result *= base
            base *= base
            exponent //= 2
        
        return result


class CoordinateConverter:
    """
    Converter between CubeState and coordinate representations for Kociemba's algorithm.
    
    This class provides methods to convert cube states into the mathematical coordinates
    used by the two-phase algorithm, and vice versa.
    """
    
    # Edge piece mapping: cube position -> edge index
    # Edge indices: UF=0, UR=1, UB=2, UL=3, DF=4, DR=5, DB=6, DL=7, FR=8, FL=9, BL=10, BR=11
    EDGE_POSITIONS = {
        # U face edges (positions in cube state array)
        (0, 1): 0,  # UF - Up-Front edge
        (0, 5): 1,  # UR - Up-Right edge  
        (0, 7): 2,  # UB - Up-Back edge
        (0, 3): 3,  # UL - Up-Left edge
        # D face edges
        (3, 1): 4,  # DF - Down-Front edge
        (3, 5): 5,  # DR - Down-Right edge
        (3, 7): 6,  # DB - Down-Back edge
        (3, 3): 7,  # DL - Down-Left edge
        # Middle layer edges
        (2, 5): 8,  # FR - Front-Right edge
        (2, 3): 9,  # FL - Front-Left edge
        (4, 3): 10, # BL - Back-Left edge (from Left face perspective)
        (5, 3): 11, # BR - Back-Right edge (from Back face perspective)
    }
    
    # Corner piece mapping: cube position -> corner index
    # Corner indices: UFR=0, UFL=1, UBL=2, UBR=3, DFR=4, DFL=5, DBL=6, DBR=7
    CORNER_POSITIONS = {
        # U face corners
        (0, 2): 0,  # UFR - Up-Front-Right corner
        (0, 0): 1,  # UFL - Up-Front-Left corner
        (0, 6): 2,  # UBL - Up-Back-Left corner
        (0, 8): 3,  # UBR - Up-Back-Right corner
        # D face corners
        (3, 2): 4,  # DFR - Down-Front-Right corner
        (3, 0): 5,  # DFL - Down-Front-Left corner
        (3, 6): 6,  # DBL - Down-Back-Left corner
        (3, 8): 7,  # DBR - Down-Back-Right corner
    }
    
    def __init__(self):
        """Initialize the coordinate converter."""
        pass
    
    def cube_to_phase1_coordinates(self, cube_state) -> Phase1Coordinates:
        """
        Convert a CubeState to Phase 1 coordinates.
        
        Args:
            cube_state: CubeState instance to convert
            
        Returns:
            Phase1Coordinates representing the cube state
        """
        edge_orientation = self._calculate_edge_orientation(cube_state)
        corner_orientation = self._calculate_corner_orientation(cube_state)
        middle_slice = self._calculate_middle_slice(cube_state)
        
        return Phase1Coordinates(edge_orientation, corner_orientation, middle_slice)
    
    def cube_to_phase2_coordinates(self, cube_state) -> Phase2Coordinates:
        """
        Convert a CubeState to Phase 2 coordinates.
        
        Args:
            cube_state: CubeState instance to convert
            
        Returns:
            Phase2Coordinates representing the cube state
        """
        edge_permutation = self._calculate_edge_permutation(cube_state)
        corner_permutation = self._calculate_corner_permutation(cube_state)
        slice_permutation = self._calculate_slice_permutation(cube_state)
        
        return Phase2Coordinates(edge_permutation, corner_permutation, slice_permutation)
    
    def _calculate_edge_orientation(self, cube_state) -> int:
        """
        Calculate edge orientation coordinate (0-2047).
        
        Each edge can be oriented correctly (0) or flipped (1).
        The coordinate is an 11-bit number representing the orientation
        of the first 11 edges (the 12th is determined by parity).
        
        An edge is considered correctly oriented if its colors match
        the expected pattern for that position. For U/D face edges,
        the U/D color should be on the U/D face. For middle layer edges,
        the F/B color should be on the F/B face.
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Edge orientation coordinate (0-2047)
        """
        orientation = 0
        
        # Define the 12 edge positions and their expected orientations
        edge_positions = [
            # U face edges - U/D color should be on U face
            ((0, 1), (2, 7)),  # UF edge: U face pos 1, F face pos 7
            ((0, 5), (1, 3)),  # UR edge: U face pos 5, R face pos 3  
            ((0, 7), (5, 1)),  # UB edge: U face pos 7, B face pos 1
            ((0, 3), (4, 5)),  # UL edge: U face pos 3, L face pos 5
            
            # D face edges - U/D color should be on D face
            ((3, 1), (2, 1)),  # DF edge: D face pos 1, F face pos 1
            ((3, 5), (1, 7)),  # DR edge: D face pos 5, R face pos 7
            ((3, 7), (5, 7)),  # DB edge: D face pos 7, B face pos 7
            ((3, 3), (4, 1)),  # DL edge: D face pos 3, L face pos 1
            
            # Middle layer edges - F/B color should be on F/B face
            ((2, 5), (1, 1)),  # FR edge: F face pos 5, R face pos 1
            ((2, 3), (4, 7)),  # FL edge: F face pos 3, L face pos 7
            ((4, 3), (5, 5)),  # BL edge: L face pos 3, B face pos 5 (from L perspective)
            ((5, 3), (1, 5)),  # BR edge: B face pos 3, R face pos 5 (from B perspective)
        ]
        
        # Calculate orientation for first 11 edges (12th determined by parity)
        for i in range(11):
            pos1, pos2 = edge_positions[i]
            face1, sticker1 = pos1
            face2, sticker2 = pos2
            
            color1 = cube_state.state[face1, sticker1]
            color2 = cube_state.state[face2, sticker2]
            
            # Determine if edge is flipped based on position type
            is_flipped = self._is_edge_flipped(i, color1, color2, face1, face2)
            
            if is_flipped:
                orientation |= (1 << i)  # Set bit i if edge is flipped
        
        return orientation
    
    def _is_edge_flipped(self, edge_index: int, color1: int, color2: int, face1: int, face2: int) -> bool:
        """
        Determine if an edge is flipped based on its colors and position.
        
        Args:
            edge_index: Index of the edge (0-11)
            color1: Color on first face
            color2: Color on second face  
            face1: First face index
            face2: Second face index
            
        Returns:
            True if edge is flipped, False if correctly oriented
        """
        # Use CubeState constants for color comparison
        # Face constants: U=0, R=1, F=2, D=3, L=4, B=5
        # Color constants: WHITE=0, RED=1, GREEN=2, YELLOW=3, ORANGE=4, BLUE=5
        WHITE, RED, GREEN, YELLOW, ORANGE, BLUE = 0, 1, 2, 3, 4, 5
        
        # For U/D face edges (indices 0-7), check if U/D color is on correct face
        if edge_index < 8:
            if edge_index < 4:  # U face edges (0-3)
                # U/D color should be on U face (face1 should be 0)
                if face1 == 0:  # U face
                    # Check if color1 is white (U face color)
                    return color1 != WHITE
                else:  # face2 should be U face
                    return color2 != WHITE
            else:  # D face edges (4-7)
                # U/D color should be on D face (face1 should be 3)
                if face1 == 3:  # D face
                    # Check if color1 is yellow (D face color)
                    return color1 != YELLOW
                else:  # face2 should be D face
                    return color2 != YELLOW
        
        # For middle layer edges (indices 8-11), check if F/B color is on F/B face
        else:
            # Determine which face should have F/B color
            if edge_index in [8, 9]:  # FR, FL edges - should have F color on F face
                if face1 == 2:  # F face
                    return color1 != GREEN
                elif face2 == 2:  # F face
                    return color2 != GREEN
                else:
                    # Neither face is F face, check for F color
                    return color1 != GREEN and color2 != GREEN
            else:  # BL, BR edges - should have B color on B face
                if face1 == 5:  # B face
                    return color1 != BLUE
                elif face2 == 5:  # B face
                    return color2 != BLUE
                else:
                    # Neither face is B face, check for B color
                    return color1 != BLUE and color2 != BLUE
    
    def _calculate_corner_orientation(self, cube_state) -> int:
        """
        Calculate corner orientation coordinate (0-2186).
        
        Each corner can have orientation 0, 1, or 2 (clockwise twist).
        The coordinate is a base-3 number representing the orientation
        of the first 7 corners (the 8th is determined by constraint).
        
        Corner orientation is determined by looking at the U/D face colors:
        - Orientation 0: U/D color is on U/D face (correctly oriented)
        - Orientation 1: U/D color is on the first adjacent face (120° clockwise twist)
        - Orientation 2: U/D color is on the second adjacent face (240° clockwise twist)
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Corner orientation coordinate (0-2186)
        """
        orientation = 0
        
        # Define the 8 corner positions with their three stickers
        # Each corner has 3 stickers: one on each of 3 adjacent faces
        corner_positions = [
            # UFR corner (index 0): U face, F face, R face
            ((0, 2), (2, 2), (1, 0)),  # U pos 2, F pos 2, R pos 0
            # UFL corner (index 1): U face, F face, L face  
            ((0, 0), (2, 0), (4, 2)),  # U pos 0, F pos 0, L pos 2
            # UBL corner (index 2): U face, B face, L face
            ((0, 6), (5, 2), (4, 0)),  # U pos 6, B pos 2, L pos 0
            # UBR corner (index 3): U face, B face, R face
            ((0, 8), (5, 0), (1, 2)),  # U pos 8, B pos 0, R pos 2
            # DFR corner (index 4): D face, F face, R face
            ((3, 2), (2, 8), (1, 6)),  # D pos 2, F pos 8, R pos 6
            # DFL corner (index 5): D face, F face, L face
            ((3, 0), (2, 6), (4, 8)),  # D pos 0, F pos 6, L pos 8
            # DBL corner (index 6): D face, B face, L face
            ((3, 6), (5, 8), (4, 6)),  # D pos 6, B pos 8, L pos 6
            # DBR corner (index 7): D face, B face, R face
            ((3, 8), (5, 6), (1, 8)),  # D pos 8, B pos 6, R pos 8
        ]
        
        # Calculate orientation for first 7 corners (8th determined by constraint)
        for i in range(7):
            pos1, pos2, pos3 = corner_positions[i]
            
            # Get colors at the three positions
            face1, sticker1 = pos1
            face2, sticker2 = pos2
            face3, sticker3 = pos3
            
            color1 = cube_state.state[face1, sticker1]
            color2 = cube_state.state[face2, sticker2]
            color3 = cube_state.state[face3, sticker3]
            
            # Determine corner orientation based on where U/D color is located
            corner_twist = self._get_corner_twist(i, color1, color2, color3, face1, face2, face3)
            
            # Add to base-3 coordinate: orientation += twist * (3^i)
            orientation += corner_twist * (3 ** i)
        
        return orientation
    
    def _get_corner_twist(self, corner_index: int, color1: int, color2: int, color3: int, 
                         face1: int, face2: int, face3: int) -> int:
        """
        Determine the twist orientation of a corner piece.
        
        Args:
            corner_index: Index of the corner (0-7)
            color1: Color on first face
            color2: Color on second face
            color3: Color on third face
            face1: First face index
            face2: Second face index
            face3: Third face index
            
        Returns:
            Corner twist: 0 (correct), 1 (120° clockwise), 2 (240° clockwise)
        """
        # Color constants: WHITE=0, RED=1, GREEN=2, YELLOW=3, ORANGE=4, BLUE=5
        WHITE, RED, GREEN, YELLOW, ORANGE, BLUE = 0, 1, 2, 3, 4, 5
        
        # For corners, we look for the U/D color (WHITE or YELLOW)
        # The twist is determined by which position the U/D color occupies
        
        if corner_index < 4:  # U face corners (0-3)
            # For U face corners, WHITE should be on the U face (first position)
            target_color = WHITE
            target_face = 0  # U face
        else:  # D face corners (4-7)
            # For D face corners, YELLOW should be on the D face (first position)
            target_color = YELLOW
            target_face = 3  # D face
        
        # Check which position has the target U/D color
        if color1 == target_color and face1 == target_face:
            return 0  # Correctly oriented - U/D color on U/D face
        elif color2 == target_color:
            return 1  # 120° clockwise twist - U/D color on second face
        elif color3 == target_color:
            return 2  # 240° clockwise twist - U/D color on third face
        else:
            # This shouldn't happen in a valid cube state
            # But if it does, we'll check if the U/D color is on the correct face type
            if face1 == target_face and color1 == target_color:
                return 0
            elif face2 == target_face and color2 == target_color:
                return 0
            elif face3 == target_face and color3 == target_color:
                return 0
            else:
                # Fallback: determine twist based on position of U/D color
                if color1 in [WHITE, YELLOW]:
                    return 0
                elif color2 in [WHITE, YELLOW]:
                    return 1
                elif color3 in [WHITE, YELLOW]:
                    return 2
                else:
                    return 0  # Default to no twist if no U/D color found
    
    def _calculate_middle_slice(self, cube_state) -> int:
        """
        Calculate middle slice coordinate (0-494).
        
        This represents which 4 edges are in the middle slice positions.
        Uses combinatorial encoding C(12,4) to represent the selection.
        In solved state, edges 8,9,10,11 are in middle positions -> coordinate 0.
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Middle slice coordinate (0-494)
        """
        # Middle slice positions: FR, FL, BL, BR (indices 8, 9, 10, 11)
        middle_positions = [8, 9, 10, 11]  # FR, FL, BL, BR
        
        # Find which edges are currently in middle slice positions
        edges_in_middle = []
        
        for pos_idx in middle_positions:
            # Get the edge piece at this position
            edge_piece = self._get_edge_at_position(cube_state, pos_idx)
            if edge_piece is not None:
                edges_in_middle.append(edge_piece)
        
        # Sort the edges for consistent encoding
        edges_in_middle.sort()
        
        # Convert to combinatorial index using lexicographic ordering
        # For solved state: [8,9,10,11] should map to index 0
        return self._edges_to_combination_index(edges_in_middle)
    
    def _edges_to_combination_index(self, edges: List[int]) -> int:
        """
        Convert list of 4 edges to combinatorial index.
        
        Uses lexicographic ordering where [8,9,10,11] maps to index 0.
        This is the inverse of the standard combination indexing.
        
        Args:
            edges: List of 4 edge indices (sorted)
            
        Returns:
            Combinatorial index (0-494)
        """
        if len(edges) != 4:
            return 0
        
        # Ensure edges are sorted and valid
        edges = sorted(edges)
        if not all(0 <= edge < 12 for edge in edges):
            return 0
            
        # For the solved state [8,9,10,11], we want index 0
        # This means we need to calculate how many combinations come before this one
        
        # Standard combination to index conversion
        index = 0
        n = 12  # Total edges
        k = 4   # Edges to choose
        
        try:
            # Convert using combinatorial number system
            for i, edge in enumerate(edges):
                # Count combinations that would come before this edge at position i
                for j in range(edges[i-1] + 1 if i > 0 else 0, edge):
                    if n - 1 - j >= 0 and k - 1 - i >= 0:
                        index += CoordinateUtils.combination(n - 1 - j, k - 1 - i)
            
            # For solved state [8,9,10,11], this gives us the maximum index
            # We want solved state to be 0, so we invert the mapping
            max_index = CoordinateUtils.combination(12, 4) - 1  # 494
            result = max_index - index
            
            # Ensure result is in valid range
            return max(0, min(494, result))
            
        except Exception:
            # If anything goes wrong, return a safe default
            return 0
    
    def _binary_to_combination_index(self, mask: int, k: int) -> int:
        """
        Convert binary mask to combinatorial index.
        
        Args:
            mask: Binary mask representing selected items
            k: Number of selected items
            
        Returns:
            Combinatorial index
        """
        index = 0
        bit_pos = 0
        selected = 0
        
        while selected < k and bit_pos < 12:
            if mask & (1 << bit_pos):
                # This bit is set, add combination value
                index += CoordinateUtils.combination(bit_pos, selected + 1)
                selected += 1
            bit_pos += 1
        
        return index
    
    def _calculate_edge_permutation(self, cube_state) -> int:
        """
        Calculate edge permutation coordinate (0-40319).
        
        This represents the permutation of the 8 edges not in middle slice.
        In Phase 2, we track where each non-middle edge is located among
        the non-middle positions, regardless of middle slice edge positions.
        
        Edge indices: UF=0, UR=1, UB=2, UL=3, DF=4, DR=5, DB=6, DL=7
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Edge permutation coordinate (0-40319)
        """
        # Non-middle slice edge pieces and positions
        non_middle_edges = [0, 1, 2, 3, 4, 5, 6, 7]  # UF, UR, UB, UL, DF, DR, DB, DL
        non_middle_positions = [0, 1, 2, 3, 4, 5, 6, 7]  # Same positions
        
        # Find where each non-middle edge is currently located
        edge_locations = {}
        
        # Search all 12 edge positions to find where each non-middle edge is
        for pos_idx in range(12):  # All edge positions
            edge_piece = self._get_edge_at_position(cube_state, pos_idx)
            if edge_piece in non_middle_edges:
                edge_locations[edge_piece] = pos_idx
        
        # For Phase 2, we need to track the permutation of non-middle edges
        # regardless of where they are currently located.
        # We create a permutation based on where each non-middle edge is found.
        
        # Find the current location of each non-middle edge
        edge_positions = {}
        for pos_idx in range(12):  # Search all edge positions
            edge_piece = self._get_edge_at_position(cube_state, pos_idx)
            if edge_piece in non_middle_edges:
                edge_positions[edge_piece] = pos_idx
        
        # Create permutation based on the order of non-middle edges
        # as they appear in non-middle positions only
        permutation_edges = []
        
        # Look at non-middle positions and collect non-middle edges found there
        for pos_idx in non_middle_positions:
            edge_piece = self._get_edge_at_position(cube_state, pos_idx)
            if edge_piece in non_middle_edges:
                permutation_edges.append(edge_piece)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_permutation_edges = []
        for edge in permutation_edges:
            if edge not in seen:
                unique_permutation_edges.append(edge)
                seen.add(edge)
        
        # Add any missing non-middle edges in their natural order
        for edge in non_middle_edges:
            if edge not in unique_permutation_edges:
                unique_permutation_edges.append(edge)
        
        # Ensure we have exactly 8 edges
        unique_permutation_edges = unique_permutation_edges[:8]
        
        # Convert to 0-7 indices for factorial calculation
        normalized_permutation = [non_middle_edges.index(edge) for edge in unique_permutation_edges]
        
        # Convert to factorial number system
        return self._permutation_to_factorial_index(normalized_permutation)
    
    def _permutation_to_factorial_index(self, permutation: List[int]) -> int:
        """
        Convert a permutation to its factorial number system index.
        
        The factorial number system represents permutations as integers.
        For a permutation of n elements, the index ranges from 0 to n!-1.
        
        Args:
            permutation: List representing the permutation
            
        Returns:
            Factorial index (0 to n!-1)
        """
        if not permutation:
            return 0
            
        n = len(permutation)
        index = 0
        
        # Create a working copy to track remaining elements
        remaining = list(range(n))
        
        for i in range(n):
            # Find position of permutation[i] in remaining elements
            pos = remaining.index(permutation[i])
            
            # Add contribution to factorial index
            index += pos * CoordinateUtils.factorial(n - 1 - i)
            
            # Remove this element from remaining
            remaining.pop(pos)
        
        return index
    
    def _calculate_corner_permutation(self, cube_state) -> int:
        """
        Calculate corner permutation coordinate (0-40319).
        
        This represents the permutation of all 8 corners.
        Uses factorial number system to encode the permutation.
        Corner indices: UFR=0, UFL=1, UBL=2, UBR=3, DFR=4, DFL=5, DBL=6, DBR=7
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Corner permutation coordinate (0-40319)
        """
        # All corner pieces and positions
        all_corners = [0, 1, 2, 3, 4, 5, 6, 7]  # UFR, UFL, UBL, UBR, DFR, DFL, DBL, DBR
        corner_positions = [0, 1, 2, 3, 4, 5, 6, 7]  # Same positions
        
        # Find which corners are currently at each position
        corners_at_positions = []
        for pos_idx in corner_positions:
            corner_piece = self._get_corner_at_position(cube_state, pos_idx)
            if corner_piece is not None and corner_piece in all_corners:
                corners_at_positions.append(corner_piece)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_corner_permutation = []
        for corner in corners_at_positions:
            if corner not in seen:
                unique_corner_permutation.append(corner)
                seen.add(corner)
        
        # Add any missing corners in their natural order
        for corner in all_corners:
            if corner not in unique_corner_permutation:
                unique_corner_permutation.append(corner)
        
        # Ensure we have exactly 8 corners
        unique_corner_permutation = unique_corner_permutation[:8]
        
        # Convert to 0-7 indices for factorial calculation
        normalized_permutation = [all_corners.index(corner) for corner in unique_corner_permutation]
        
        # Convert to factorial number system
        return self._permutation_to_factorial_index(normalized_permutation)
    
    def _calculate_slice_permutation(self, cube_state) -> int:
        """
        Calculate slice permutation coordinate (0-23).
        
        This represents the permutation of the 4 middle slice edges.
        Uses factorial number system to encode the permutation.
        Middle slice edges: FR=8, FL=9, BL=10, BR=11
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            Slice permutation coordinate (0-23)
        """
        # Middle slice edge pieces and positions
        middle_slice_edges = [8, 9, 10, 11]  # FR, FL, BL, BR
        middle_positions = [8, 9, 10, 11]  # Same positions
        
        # Find which middle slice edges are currently at middle positions
        edges_at_middle_positions = []
        for pos_idx in middle_positions:
            edge_piece = self._get_edge_at_position(cube_state, pos_idx)
            if edge_piece is not None and edge_piece in middle_slice_edges:
                edges_at_middle_positions.append(edge_piece)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_slice_permutation = []
        for edge in edges_at_middle_positions:
            if edge not in seen:
                unique_slice_permutation.append(edge)
                seen.add(edge)
        
        # Add any missing middle slice edges in their natural order
        for edge in middle_slice_edges:
            if edge not in unique_slice_permutation:
                unique_slice_permutation.append(edge)
        
        # Ensure we have exactly 4 edges
        unique_slice_permutation = unique_slice_permutation[:4]
        
        # Convert to 0-3 indices for factorial calculation
        normalized_permutation = [middle_slice_edges.index(edge) for edge in unique_slice_permutation]
        
        # Convert to factorial number system
        return self._permutation_to_factorial_index(normalized_permutation)
    
    def _identify_edge_pieces(self, cube_state) -> List[Tuple[int, int]]:
        """
        Identify edge pieces and their positions in the cube.
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            List of (edge_index, orientation) tuples for each position
        """
        # Placeholder - will be implemented in detail later
        return [(i, 0) for i in range(12)]
    
    def _identify_corner_pieces(self, cube_state) -> List[Tuple[int, int]]:
        """
        Identify corner pieces and their positions in the cube.
        
        Args:
            cube_state: CubeState instance
            
        Returns:
            List of (corner_index, orientation) tuples for each position
        """
        # Placeholder - will be implemented in detail later
        return [(i, 0) for i in range(8)]
    
    def _get_edge_at_position(self, cube_state, position_index: int) -> Optional[int]:
        """
        Get the edge piece at a specific position index.
        
        Args:
            cube_state: CubeState instance
            position_index: Edge position index (0-11)
            
        Returns:
            Edge piece index (0-11) or None if not found
        """
        # Map position index to actual cube positions
        # Based on the cube layout analysis
        edge_position_map = [
            # U face edges
            ((0, 1), (2, 7)),  # UF: U pos 1, F pos 7
            ((0, 5), (1, 3)),  # UR: U pos 5, R pos 3
            ((0, 7), (5, 1)),  # UB: U pos 7, B pos 1
            ((0, 3), (4, 5)),  # UL: U pos 3, L pos 5
            # D face edges
            ((3, 1), (2, 1)),  # DF: D pos 1, F pos 1
            ((3, 5), (1, 7)),  # DR: D pos 5, R pos 7
            ((3, 7), (5, 7)),  # DB: D pos 7, B pos 7
            ((3, 3), (4, 1)),  # DL: D pos 3, L pos 1
            # Middle layer edges (corrected)
            ((2, 5), (1, 3)),  # FR: F pos 5, R pos 3
            ((2, 3), (4, 5)),  # FL: F pos 3, L pos 5
            ((4, 3), (5, 5)),  # BL: L pos 3, B pos 5
            ((5, 3), (1, 5)),  # BR: B pos 3, R pos 5
        ]
        
        if not (0 <= position_index < 12):
            return None
            
        pos1, pos2 = edge_position_map[position_index]
        face1, sticker1 = pos1
        face2, sticker2 = pos2
        
        # Get colors at this position
        color1 = cube_state.state[face1, sticker1]
        color2 = cube_state.state[face2, sticker2]
        
        # Identify which edge piece this is based on colors
        return self._identify_edge_by_colors(color1, color2)
    
    def _identify_edge_by_colors(self, color1: int, color2: int) -> Optional[int]:
        """
        Identify edge piece by its two colors.
        
        Args:
            color1: First color
            color2: Second color
            
        Returns:
            Edge index (0-11) or None if not found
        """
        # Color constants: WHITE=0, RED=1, GREEN=2, YELLOW=3, ORANGE=4, BLUE=5
        WHITE, RED, GREEN, YELLOW, ORANGE, BLUE = 0, 1, 2, 3, 4, 5
        
        # Create a set of the two colors for easy matching
        colors = {color1, color2}
        
        # Edge color combinations (order doesn't matter)
        edge_colors = [
            {WHITE, GREEN},   # UF (0): White-Green
            {WHITE, RED},     # UR (1): White-Red
            {WHITE, BLUE},    # UB (2): White-Blue
            {WHITE, ORANGE},  # UL (3): White-Orange
            {YELLOW, GREEN},  # DF (4): Yellow-Green
            {YELLOW, RED},    # DR (5): Yellow-Red
            {YELLOW, BLUE},   # DB (6): Yellow-Blue
            {YELLOW, ORANGE}, # DL (7): Yellow-Orange
            {GREEN, RED},     # FR (8): Green-Red
            {GREEN, ORANGE},  # FL (9): Green-Orange
            {BLUE, ORANGE},   # BL (10): Blue-Orange
            {BLUE, RED},      # BR (11): Blue-Red
        ]
        
        # Find matching edge
        for i, edge_color_set in enumerate(edge_colors):
            if colors == edge_color_set:
                return i
        
        return None
    
    def _get_corner_at_position(self, cube_state, position_index: int) -> Optional[int]:
        """
        Get the corner piece at a specific position index.
        
        Args:
            cube_state: CubeState instance
            position_index: Corner position index (0-7)
            
        Returns:
            Corner piece index (0-7) or None if not found
        """
        # Map position index to actual cube positions
        # Each corner has 3 stickers on 3 different faces
        corner_position_map = [
            # U face corners
            ((0, 2), (2, 2), (1, 0)),  # UFR: U pos 2, F pos 2, R pos 0
            ((0, 0), (4, 2), (2, 0)),  # UFL: U pos 0, L pos 2, F pos 0
            ((0, 6), (5, 2), (4, 0)),  # UBL: U pos 6, B pos 2, L pos 0
            ((0, 8), (1, 2), (5, 0)),  # UBR: U pos 8, R pos 2, B pos 0
            # D face corners
            ((3, 2), (1, 6), (2, 8)),  # DFR: D pos 2, R pos 6, F pos 8
            ((3, 0), (2, 6), (4, 8)),  # DFL: D pos 0, F pos 6, L pos 8
            ((3, 6), (4, 6), (5, 8)),  # DBL: D pos 6, L pos 6, B pos 8
            ((3, 8), (5, 6), (1, 8)),  # DBR: D pos 8, B pos 6, R pos 8
        ]
        
        if not (0 <= position_index < 8):
            return None
            
        pos1, pos2, pos3 = corner_position_map[position_index]
        face1, sticker1 = pos1
        face2, sticker2 = pos2
        face3, sticker3 = pos3
        
        # Get colors at this position
        color1 = cube_state.state[face1, sticker1]
        color2 = cube_state.state[face2, sticker2]
        color3 = cube_state.state[face3, sticker3]
        
        # Identify which corner piece this is based on colors
        return self._identify_corner_by_colors(color1, color2, color3)
    
    def _identify_corner_by_colors(self, color1: int, color2: int, color3: int) -> Optional[int]:
        """
        Identify corner piece by its three colors.
        
        Args:
            color1: First color
            color2: Second color
            color3: Third color
            
        Returns:
            Corner index (0-7) or None if not found
        """
        # Color constants: WHITE=0, RED=1, GREEN=2, YELLOW=3, ORANGE=4, BLUE=5
        WHITE, RED, GREEN, YELLOW, ORANGE, BLUE = 0, 1, 2, 3, 4, 5
        
        # Create a set of the three colors for easy matching
        colors = {color1, color2, color3}
        
        # Corner color combinations (order doesn't matter)
        corner_colors = [
            {WHITE, GREEN, RED},     # UFR (0): White-Green-Red
            {WHITE, ORANGE, GREEN},  # UFL (1): White-Orange-Green
            {WHITE, BLUE, ORANGE},   # UBL (2): White-Blue-Orange
            {WHITE, RED, BLUE},      # UBR (3): White-Red-Blue
            {YELLOW, RED, GREEN},    # DFR (4): Yellow-Red-Green
            {YELLOW, GREEN, ORANGE}, # DFL (5): Yellow-Green-Orange
            {YELLOW, ORANGE, BLUE},  # DBL (6): Yellow-Orange-Blue
            {YELLOW, BLUE, RED},     # DBR (7): Yellow-Blue-Red
        ]
        
        # Find matching corner
        for i, corner_color_set in enumerate(corner_colors):
            if colors == corner_color_set:
                return i
        
        return None