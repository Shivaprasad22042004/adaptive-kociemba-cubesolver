#!/usr/bin/env python3

"""
Command-Line Interface for the Kociemba Cube Solver

This module provides a user-friendly CLI for solving Rubik's cubes using
the Kociemba two-phase algorithm.
"""

import argparse
import sys
import time
from typing import List, Optional

from src.solver import KociembaSolver
from src.cube_state import CubeState
from src.cube_state_parser import CubeStateParser, parse_cube_state, interactive_cube_input
from src.coordinates import CoordinateConverter
from src.adaptive_solver import AdaptiveSolver
import re


class CubeSolverCLI:
    """Command-line interface for the Kociemba cube solver."""
    
    def __init__(self):
        """Initialize the CLI."""
        self.solver = KociembaSolver()
        self.adaptive_solver = AdaptiveSolver()
    
    def create_parser(self) -> argparse.ArgumentParser:
        """Create and configure the argument parser."""
        parser = argparse.ArgumentParser(
            description="Kociemba Two-Phase Rubik's Cube Solver",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  %(prog)s solve --scramble "R U R' U'"
  %(prog)s solve-state --cube-state "RUR'U'"                    # Move sequence
  %(prog)s solve-state --cube-state "WWWWWWWWWRRR..."           # Cube state (54 chars)
  %(prog)s solve-state --interactive
  %(prog)s benchmark --count 10
  %(prog)s validate --scramble "R U R' U'"
  %(prog)s demo
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Solve command
        solve_parser = subparsers.add_parser('solve', help='Solve a scrambled cube')
        solve_group = solve_parser.add_mutually_exclusive_group(required=True)
        solve_group.add_argument('--scramble', type=str, 
                               help='Scramble sequence (e.g., "R U R\' U\'")')
        solve_group.add_argument('--interactive', action='store_true',
                               help='Interactive cube input mode')
        solve_parser.add_argument('--max-phase1-depth', type=int, default=10,
                                help='Maximum Phase 1 search depth (default: 10)')
        solve_parser.add_argument('--max-phase2-depth', type=int, default=15,
                                help='Maximum Phase 2 search depth (default: 15)')
        solve_parser.add_argument('--verbose', '-v', action='store_true',
                                help='Show detailed solving information')
        
        # Validate command
        validate_parser = subparsers.add_parser('validate', help='Validate a cube state or scramble')
        validate_parser.add_argument('--scramble', type=str, required=True,
                                   help='Scramble sequence to validate')
        
        # Benchmark command
        benchmark_parser = subparsers.add_parser('benchmark', help='Run performance benchmarks')
        benchmark_parser.add_argument('--count', type=int, default=10,
                                    help='Number of test cubes to solve (default: 10)')
        benchmark_parser.add_argument('--scramble-length', type=int, default=6,
                                    help='Length of test scrambles (default: 6)')
        benchmark_parser.add_argument('--max-phase1-depth', type=int, default=8,
                                    help='Maximum Phase 1 search depth (default: 8)')
        benchmark_parser.add_argument('--max-phase2-depth', type=int, default=10,
                                    help='Maximum Phase 2 search depth (default: 10)')
        
        # Demo command
        demo_parser = subparsers.add_parser('demo', help='Run solver demonstration')
        demo_parser.add_argument('--examples', type=int, default=3,
                                help='Number of example solves to show (default: 3)')
        
        # Statistics command
        stats_parser = subparsers.add_parser('stats', help='Show solver statistics')
        
        # Adaptive solve command (enhanced with learning)
        adaptive_parser = subparsers.add_parser('adaptive-solve', help='Solve with adaptive learning system')
        adaptive_group = adaptive_parser.add_mutually_exclusive_group(required=True)
        adaptive_group.add_argument('--cube-state', type=str,
                                  help='Cube state (54 chars) OR move sequence (auto-detect)')
        adaptive_group.add_argument('--interactive', action='store_true',
                                  help='Interactive cube state input')
        adaptive_parser.add_argument('--format', type=str, default='auto',
                                   choices=['auto', 'standard', 'numeric', 'symbols'],
                                   help='Input format (default: auto-detect)')
        adaptive_parser.add_argument('--max-phase1-depth', type=int,
                                   help='Override Phase 1 depth (disables learning)')
        adaptive_parser.add_argument('--max-phase2-depth', type=int,
                                   help='Override Phase 2 depth (disables learning)')
        adaptive_parser.add_argument('--timeout', type=float, default=60.0,
                                   help='Timeout in seconds (default: 60)')
        adaptive_parser.add_argument('--verbose', '-v', action='store_true',
                                   help='Show detailed solving information')
        
        # Learning statistics command
        learning_stats_parser = subparsers.add_parser('learning-stats', help='Show learning system statistics')
        
        # Suggest depths command
        suggest_parser = subparsers.add_parser('suggest-depths', help='Suggest optimal depths without solving')
        suggest_parser.add_argument('--cube-state', type=str, required=True,
                                  help='Cube state (54 chars) OR move sequence (auto-detect)')
        suggest_parser.add_argument('--format', type=str, default='auto',
                                  choices=['auto', 'standard', 'numeric', 'symbols'],
                                  help='Input format (default: auto-detect)')
        
        # Solve-state command (unified input feature)
        solve_state_parser = subparsers.add_parser('solve-state', help='Solve cube from state or move sequence (auto-detect)')
        state_group = solve_state_parser.add_mutually_exclusive_group(required=True)
        state_group.add_argument('--cube-state', type=str,
                               help='Cube state (54 chars) OR move sequence (e.g., "WWWWWWWWW..." or "R U R\' U\'")')
        state_group.add_argument('--interactive', action='store_true',
                               help='Interactive cube state input')
        solve_state_parser.add_argument('--format', type=str, default='auto',
                                      choices=['auto', 'standard', 'numeric', 'symbols'],
                                      help='Input format (default: auto-detect)')
        solve_state_parser.add_argument('--max-phase1-depth', type=int, default=10,
                                      help='Maximum Phase 1 search depth (default: 10)')
        solve_state_parser.add_argument('--max-phase2-depth', type=int, default=15,
                                      help='Maximum Phase 2 search depth (default: 15)')
        solve_state_parser.add_argument('--verbose', '-v', action='store_true',
                                      help='Show detailed solving information')
        solve_state_parser.add_argument('--validate-only', action='store_true',
                                      help='Only validate the cube state, don\'t solve')
        
        return parser
    
    def solve_command(self, args) -> int:
        """Handle the solve command."""
        if args.scramble:
            return self.solve_from_scramble(args.scramble, args)
        elif args.interactive:
            return self.solve_interactive(args)
        else:
            print("Error: Must specify either --scramble or --interactive")
            return 1
    
    def solve_from_scramble(self, scramble_str: str, args) -> int:
        """Solve a cube from a scramble sequence."""
        try:
            # Parse and validate scramble
            moves = scramble_str.strip().split()
            if not moves:
                print("Error: Empty scramble sequence")
                return 1
            
            # Create and scramble cube
            cube = CubeState()
            print(f"Applying scramble: {scramble_str}")
            
            for move in moves:
                try:
                    cube.apply_move(move)
                except ValueError as e:
                    print(f"Error: Invalid move '{move}' in scramble: {e}")
                    return 1
            
            # Solve the cube
            print("\nSolving cube...")
            if args.verbose:
                print(f"Search limits: Phase 1 depth {args.max_phase1_depth}, Phase 2 depth {args.max_phase2_depth}")
            
            start_time = time.time()
            result = self.solver.solve(cube, args.max_phase1_depth, args.max_phase2_depth)
            solve_time = time.time() - start_time
            
            # Display results
            if result.success:
                print("\n🎉 Solution found!")
                print(f"Solution: {' '.join(result.solution)}")
                print(f"Total moves: {result.total_moves}")
                print(f"Solve time: {solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
                    print(f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {result.nodes_searched}")
                    print(f"  Optimal: {result.is_optimal}")
                
                # Verify solution
                if self._verify_solution(moves, result.solution):
                    print("✅ Solution verified!")
                else:
                    print("❌ Solution verification failed!")
                    return 1
                
                return 0
            else:
                print("\n❌ Failed to solve cube")
                print(f"Error: {result.error_message}")
                print(f"Search time: {solve_time:.3f}s")
                return 1
                
        except Exception as e:
            print(f"Error: {e}")
            return 1
    
    def solve_interactive(self, args) -> int:
        """Interactive cube input and solving."""
        print("\n=== Interactive Cube Solver ===")
        print("This mode is not yet implemented.")
        print("Please use --scramble mode for now.")
        print("\nExample: python -m src.cli solve --scramble \"R U R' U'\"")
        return 1
    
    def solve_state_command(self, args) -> int:
        """Handle the solve-state command."""
        try:
            if args.cube_state:
                return self.solve_from_input_string(args.cube_state, args)
            elif args.interactive:
                return self.solve_from_interactive_state(args)
            else:
                print("Error: Must specify either --cube-state or --interactive")
                return 1
        except Exception as e:
            print(f"Error: {e}")
            return 1
    
    def detect_input_type(self, input_string: str) -> str:
        """
        Detect whether input is a move sequence or cube state string.
        
        Args:
            input_string: The input string to analyze
            
        Returns:
            'moves' if it's a move sequence, 'state' if it's a cube state
        """
        # Clean the input
        cleaned = input_string.strip().upper()
        
        # Check if it's exactly 54 characters and contains only valid color letters
        if len(cleaned) == 54:
            # Check if all characters are valid cube state colors
            valid_colors = set('WRGYOBULFD')  # Include face letters too
            if all(c in valid_colors for c in cleaned):
                # Further check: if it contains mostly color letters, it's likely a state
                color_letters = set('WRGYOB')
                color_count = sum(1 for c in cleaned if c in color_letters)
                if color_count > 40:  # Most characters are color letters
                    return 'state'
        
        # Check if it looks like move notation
        # Remove spaces and check for move patterns
        no_spaces = cleaned.replace(' ', '')
        
        # Move patterns: single letters optionally followed by ' or 2
        move_pattern = re.compile(r'^[RLUDFB]([\'2]?)$')
        
        # Split into potential moves and check each one
        potential_moves = []
        i = 0
        while i < len(no_spaces):
            if i < len(no_spaces) - 1:
                # Check for 2-character moves (like R', R2)
                two_char = no_spaces[i:i+2]
                if move_pattern.match(two_char):
                    potential_moves.append(two_char)
                    i += 2
                    continue
            
            # Check for 1-character moves
            one_char = no_spaces[i]
            if move_pattern.match(one_char):
                potential_moves.append(one_char)
                i += 1
            else:
                # Invalid character for move notation
                break
        
        # If we successfully parsed the entire string as moves, it's a move sequence
        if i == len(no_spaces) and len(potential_moves) > 0:
            return 'moves'
        
        # Default to state if we can't determine
        return 'state'
    
    def solve_from_input_string(self, input_string: str, args) -> int:
        """
        Solve from either a move sequence or cube state string (auto-detect).
        
        Args:
            input_string: Either a move sequence or 54-character cube state
            args: Command line arguments
            
        Returns:
            Exit code (0 for success, 1 for failure)
        """
        try:
            # Detect input type
            input_type = self.detect_input_type(input_string)
            
            print(f"🔍 Input detection: {input_type}")
            print(f"📝 Input: {input_string}")
            print()
            
            if input_type == 'moves':
                return self.solve_from_move_sequence_string(input_string, args)
            else:
                return self.solve_from_cube_state_string(input_string, args)
                
        except Exception as e:
            print(f"❌ Error processing input: {e}")
            return 1
    
    def analyze_cube_complexity(self, cube: CubeState) -> dict:
        """
        Analyze the complexity of a scrambled cube to determine appropriate search depths.
        
        Args:
            cube: CubeState to analyze
            
        Returns:
            Dictionary with complexity analysis and recommended depths
        """
        try:
            # Get Phase 1 coordinates to analyze complexity
            coord_calc = CoordinateConverter()
            coords = coord_calc.cube_to_phase1_coordinates(cube)
            
            # Calculate complexity metrics
            edge_orientation = coords.edge_orientation
            corner_orientation = coords.corner_orientation 
            middle_slice = coords.middle_slice
            
            # Simple complexity scoring (0-100)
            complexity_score = 0
            
            # Edge orientation complexity (0-30 points)
            if edge_orientation > 1500:  # High EO values indicate more scrambled edges
                complexity_score += 30
            elif edge_orientation > 500:
                complexity_score += 20
            elif edge_orientation > 100:
                complexity_score += 10
            
            # Corner orientation complexity (0-30 points)  
            if corner_orientation > 1500:  # High CO values indicate more scrambled corners
                complexity_score += 30
            elif corner_orientation > 500:
                complexity_score += 20
            elif corner_orientation > 100:
                complexity_score += 10
                
            # Middle slice complexity (0-40 points)
            if middle_slice > 300:  # High MS values indicate more scrambled middle slice
                complexity_score += 40
            elif middle_slice > 100:
                complexity_score += 25
            elif middle_slice > 20:
                complexity_score += 15
            
            # Determine complexity level and recommended depths
            if complexity_score >= 70:
                level = "VERY_HIGH"
                phase1_depth = 18
                phase2_depth = 22
                description = "Extremely complex scramble - may take several minutes"
            elif complexity_score >= 50:
                level = "HIGH" 
                phase1_depth = 15
                phase2_depth = 20
                description = "Complex scramble - may take 30-60 seconds"
            elif complexity_score >= 30:
                level = "MEDIUM"
                phase1_depth = 12
                phase2_depth = 18
                description = "Moderate scramble - should solve in 10-30 seconds"
            elif complexity_score >= 15:
                level = "LOW"
                phase1_depth = 10
                phase2_depth = 15
                description = "Simple scramble - should solve quickly"
            else:
                level = "VERY_LOW"
                phase1_depth = 8
                phase2_depth = 12
                description = "Very simple scramble - should solve in seconds"
            
            return {
                'complexity_score': complexity_score,
                'level': level,
                'description': description,
                'recommended_phase1_depth': phase1_depth,
                'recommended_phase2_depth': phase2_depth,
                'coordinates': {
                    'edge_orientation': edge_orientation,
                    'corner_orientation': corner_orientation,
                    'middle_slice': middle_slice
                }
            }
            
        except Exception as e:
            # Fallback to medium complexity if analysis fails
            return {
                'complexity_score': 35,
                'level': "MEDIUM",
                'description': "Unable to analyze complexity - using medium settings",
                'recommended_phase1_depth': 12,
                'recommended_phase2_depth': 18,
                'coordinates': {},
                'error': str(e)
            }
    
    def solve_from_move_sequence_string(self, moves_string: str, args) -> int:
        """
        Solve a cube from a move sequence string.
        
        Args:
            moves_string: String containing move sequence
            args: Command line arguments
            
        Returns:
            Exit code (0 for success, 1 for failure)
        """
        try:
            print("🎯 Processing as move sequence...")
            
            # Parse moves from the string
            # Handle both spaced and non-spaced input
            cleaned = moves_string.strip().upper().replace(' ', '')
            
            # Parse individual moves
            moves = []
            i = 0
            while i < len(cleaned):
                if i < len(cleaned) - 1:
                    # Check for 2-character moves (R', R2, etc.)
                    two_char = cleaned[i:i+2]
                    if re.match(r'^[RLUDFB][\'2]$', two_char):
                        moves.append(two_char)
                        i += 2
                        continue
                
                # Single character move
                if re.match(r'^[RLUDFB]$', cleaned[i]):
                    moves.append(cleaned[i])
                    i += 1
                else:
                    raise ValueError(f"Invalid move character: {cleaned[i]}")
            
            if not moves:
                print("❌ No valid moves found in input")
                return 1
            
            print(f"✅ Parsed {len(moves)} moves: {' '.join(moves)}")
            
            # Create cube and apply moves
            cube = CubeState()
            print(f"🎲 Applying moves to solved cube...")
            
            for i, move in enumerate(moves):
                try:
                    cube.apply_move(move)
                    if args.verbose:
                        print(f"  Applied move {i+1}: {move}")
                except ValueError as e:
                    print(f"❌ Error applying move '{move}': {e}")
                    return 1
            
            print(f"✅ Successfully applied all moves")
            
            # Check if cube is already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Analyze cube complexity and determine adaptive search depths
            complexity = self.analyze_cube_complexity(cube)
            
            # Use adaptive depths if user didn't specify custom depths
            if args.max_phase1_depth == 10 and args.max_phase2_depth == 15:  # Default values
                adaptive_phase1 = complexity['recommended_phase1_depth']
                adaptive_phase2 = complexity['recommended_phase2_depth']
                print(f"\n🧠 Complexity Analysis:")
                print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
                print(f"   {complexity['description']}")
                print(f"   Adaptive depths: Phase1={adaptive_phase1}, Phase2={adaptive_phase2}")
                print()
            else:
                adaptive_phase1 = args.max_phase1_depth
                adaptive_phase2 = args.max_phase2_depth
                print(f"\n🎯 Using custom search depths: Phase1={adaptive_phase1}, Phase2={adaptive_phase2}")
            
            # Solve the cube
            print(f"🎯 Solving scrambled cube...")
            if args.verbose:
                print(f"Search limits: Phase 1 depth {adaptive_phase1}, Phase 2 depth {adaptive_phase2}")
                if 'coordinates' in complexity:
                    coords = complexity['coordinates']
                    print(f"Complexity metrics: EO={coords.get('edge_orientation', 'N/A')}, CO={coords.get('corner_orientation', 'N/A')}, MS={coords.get('middle_slice', 'N/A')}")
            
            start_time = time.time()
            result = self.solver.solve(cube, adaptive_phase1, adaptive_phase2)
            solve_time = time.time() - start_time
            
            # Display results
            if result.success:
                print("\n🎉 Solution found!")
                print(f"Solution: {' '.join(result.solution)}")
                print(f"Total moves: {result.total_moves}")
                print(f"Solve time: {solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
                    print(f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {result.nodes_searched}")
                    print(f"  Optimal: {result.is_optimal}")
                
                # Verify solution
                if self._verify_solution(moves, result.solution):
                    print("✅ Solution verified!")
                else:
                    print("❌ Solution verification failed!")
                    return 1
                
                return 0
            else:
                print("\n❌ Failed to solve cube")
                print(f"Error: {result.error_message}")
                print(f"Search time: {solve_time:.3f}s")
                return 1
                
        except Exception as e:
            print(f"❌ Error processing move sequence: {e}")
            return 1
    
    def solve_from_cube_state_string(self, cube_state_str: str, args) -> int:
        """
        Solve a cube from its state representation.
        
        Args:
            cube_state_str: 54-character cube state string
            args: Command line arguments
            
        Returns:
            Exit code (0 for success, 1 for failure)
        """
        try:
            print("🎯 Processing as cube state...")
            print(f"Format: {args.format}")
            
            # Parse the cube state
            cube = parse_cube_state(cube_state_str, args.format)
            
            print("✅ Cube state parsed and validated successfully!")
            
            # Show cube visualization if verbose
            if args.verbose:
                parser = CubeStateParser()
                print(f"\n📋 Cube visualization:")
                # Add a simple visualization here
                print(f"Cube state: {cube_state_str}")
            
            # Check if validation only
            if hasattr(args, 'validate_only') and args.validate_only:
                print("✅ Cube state is valid and solvable!")
                return 0
            
            # Check if already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Analyze cube complexity and determine adaptive search depths
            complexity = self.analyze_cube_complexity(cube)
            
            # Use adaptive depths if user didn't specify custom depths
            if args.max_phase1_depth == 10 and args.max_phase2_depth == 15:  # Default values
                adaptive_phase1 = complexity['recommended_phase1_depth']
                adaptive_phase2 = complexity['recommended_phase2_depth']
                print(f"\n🧠 Complexity Analysis:")
                print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
                print(f"   {complexity['description']}")
                print(f"   Adaptive depths: Phase1={adaptive_phase1}, Phase2={adaptive_phase2}")
                print()
            else:
                adaptive_phase1 = args.max_phase1_depth
                adaptive_phase2 = args.max_phase2_depth
                print(f"\n🎯 Using custom search depths: Phase1={adaptive_phase1}, Phase2={adaptive_phase2}")
            
            # Solve the cube
            print(f"🎯 Solving cube...")
            if args.verbose:
                print(f"Search limits: Phase 1 depth {adaptive_phase1}, Phase 2 depth {adaptive_phase2}")
                if 'coordinates' in complexity:
                    coords = complexity['coordinates']
                    print(f"Complexity metrics: EO={coords.get('edge_orientation', 'N/A')}, CO={coords.get('corner_orientation', 'N/A')}, MS={coords.get('middle_slice', 'N/A')}")
            
            start_time = time.time()
            result = self.solver.solve(cube, adaptive_phase1, adaptive_phase2)
            solve_time = time.time() - start_time
            
            # Display results
            if result.success:
                print("\n🎉 Solution found!")
                print(f"Solution: {' '.join(result.solution)}")
                print(f"Total moves: {result.total_moves}")
                print(f"Solve time: {solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
                    print(f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {result.nodes_searched}")
                    print(f"  Optimal: {result.is_optimal}")
                
                # Verify solution by applying it to the original cube
                if self._verify_cube_state_solution(cube_state_str, result.solution, args.format):
                    print("✅ Solution verified!")
                else:
                    print("❌ Solution verification failed!")
                    return 1
                
                return 0
            else:
                print("\n❌ Failed to solve cube")
                print(f"Error: {result.error_message}")
                print(f"Search time: {solve_time:.3f}s")
                return 1
                
        except Exception as e:
            print(f"❌ Error parsing or solving cube state: {e}")
            return 1
    
    def solve_from_cube_state(self, cube_state_str: str, args) -> int:
        """Solve a cube from its state representation."""
        try:
            print(f"🎯 Parsing cube state...")
            print(f"Input: {cube_state_str}")
            print(f"Format: {args.format}")
            
            # Parse the cube state
            cube = parse_cube_state(cube_state_str, args.format)
            
            print("✅ Cube state parsed and validated successfully!")
            
            # Show cube visualization if verbose
            if args.verbose:
                parser = CubeStateParser()
                print(f"\n📋 Cube visualization:")
                # Add a simple visualization here
                print(f"Cube state: {cube_state_str}")
            
            # Check if validation only
            if args.validate_only:
                print("✅ Cube state is valid and solvable!")
                return 0
            
            # Check if already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Solve the cube
            print(f"\n🎯 Solving cube...")
            if args.verbose:
                print(f"Search limits: Phase 1 depth {args.max_phase1_depth}, Phase 2 depth {args.max_phase2_depth}")
            
            start_time = time.time()
            result = self.solver.solve(cube, args.max_phase1_depth, args.max_phase2_depth)
            solve_time = time.time() - start_time
            
            # Display results
            if result.success:
                print("\n🎉 Solution found!")
                print(f"Solution: {' '.join(result.solution)}")
                print(f"Total moves: {result.total_moves}")
                print(f"Solve time: {solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
                    print(f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {result.nodes_searched}")
                    print(f"  Optimal: {result.is_optimal}")
                
                # Verify solution by applying it to the original cube
                if self._verify_cube_state_solution(cube_state_str, result.solution, args.format):
                    print("✅ Solution verified!")
                else:
                    print("❌ Solution verification failed!")
                    return 1
                
                return 0
            else:
                print("\n❌ Failed to solve cube")
                print(f"Error: {result.error_message}")
                print(f"Search time: {solve_time:.3f}s")
                return 1
                
        except Exception as e:
            print(f"❌ Error parsing or solving cube state: {e}")
            return 1
    
    def solve_from_interactive_state(self, args) -> int:
        """Solve a cube using interactive state input."""
        try:
            print("\n🎮 Interactive Cube State Input")
            print("=" * 50)
            
            # Get cube state interactively
            cube = interactive_cube_input()
            
            print("✅ Cube state input complete!")
            
            # Check if validation only
            if args.validate_only:
                print("✅ Cube state is valid and solvable!")
                return 0
            
            # Check if already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Solve the cube
            print(f"\n🎯 Solving cube...")
            if args.verbose:
                print(f"Search limits: Phase 1 depth {args.max_phase1_depth}, Phase 2 depth {args.max_phase2_depth}")
            
            start_time = time.time()
            result = self.solver.solve(cube, args.max_phase1_depth, args.max_phase2_depth)
            solve_time = time.time() - start_time
            
            # Display results
            if result.success:
                print("\n🎉 Solution found!")
                print(f"Solution: {' '.join(result.solution)}")
                print(f"Total moves: {result.total_moves}")
                print(f"Solve time: {solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {result.phase1_depth} moves in {result.phase1_time:.3f}s")
                    print(f"  Phase 2: {result.phase2_depth} moves in {result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {result.nodes_searched}")
                    print(f"  Optimal: {result.is_optimal}")
                
                return 0
            else:
                print("\n❌ Failed to solve cube")
                print(f"Error: {result.error_message}")
                print(f"Search time: {solve_time:.3f}s")
                return 1
                
        except KeyboardInterrupt:
            print("\n❌ Interactive input cancelled by user")
            return 1
        except Exception as e:
            print(f"❌ Error in interactive mode: {e}")
            return 1
    
    def validate_command(self, args) -> int:
        """Handle the validate command."""
        try:
            moves = args.scramble.strip().split()
            if not moves:
                print("Error: Empty scramble sequence")
                return 1
            
            print(f"Validating scramble: {args.scramble}")
            
            # Test each move
            cube = CubeState()
            for i, move in enumerate(moves):
                try:
                    cube.apply_move(move)
                    print(f"  ✅ Move {i+1}: {move}")
                except ValueError as e:
                    print(f"  ❌ Move {i+1}: {move} - {e}")
                    return 1
            
            # Check cube validity
            if cube.validate():
                print("\n✅ Scramble is valid!")
                print(f"Applied {len(moves)} moves successfully")
                return 0
            else:
                print("\n❌ Resulting cube state is invalid!")
                return 1
                
        except Exception as e:
            print(f"Error: {e}")
            return 1
    
    def benchmark_command(self, args) -> int:
        """Handle the benchmark command."""
        print(f"\n=== Kociemba Solver Benchmark ===")
        print(f"Testing with {args.count} scrambles of length {args.scramble_length}")
        print(f"Search limits: Phase 1 depth {args.max_phase1_depth}, Phase 2 depth {args.max_phase2_depth}")
        print()
        
        results = []
        successful_solves = 0
        total_time = 0
        total_moves = 0
        
        for i in range(args.count):
            print(f"Test {i+1}/{args.count}: ", end="", flush=True)
            
            # Generate random scramble
            cube, scramble = CubeState.create_scrambled_cube(args.scramble_length, seed=i*42)
            
            # Solve
            start_time = time.time()
            result = self.solver.solve(cube, args.max_phase1_depth, args.max_phase2_depth)
            solve_time = time.time() - start_time
            
            total_time += solve_time
            
            if result.success:
                successful_solves += 1
                total_moves += result.total_moves
                print(f"✅ {result.total_moves} moves in {solve_time:.3f}s")
            else:
                print(f"❌ Failed in {solve_time:.3f}s")
            
            results.append((result.success, solve_time, result.total_moves if result.success else 0))
        
        # Summary statistics
        print(f"\n=== Benchmark Results ===")
        print(f"Success rate: {successful_solves}/{args.count} ({successful_solves/args.count*100:.1f}%)")
        print(f"Total time: {total_time:.3f}s")
        print(f"Average time per solve: {total_time/args.count:.3f}s")
        
        if successful_solves > 0:
            avg_moves = total_moves / successful_solves
            print(f"Average solution length: {avg_moves:.1f} moves")
            
            successful_times = [t for success, t, _ in results if success]
            if successful_times:
                print(f"Average successful solve time: {sum(successful_times)/len(successful_times):.3f}s")
        
        # Performance rating
        if successful_solves / args.count >= 0.8:
            print("\n🏆 Performance: Excellent")
        elif successful_solves / args.count >= 0.6:
            print("\n👍 Performance: Good")
        elif successful_solves / args.count >= 0.4:
            print("\n⚠️  Performance: Fair")
        else:
            print("\n❌ Performance: Poor")
        
        return 0
    
    def demo_command(self, args) -> int:
        """Handle the demo command."""
        print("\n=== Kociemba Solver Demonstration ===")
        print("This demo shows the solver in action with example scrambles.\n")
        
        # Example scrambles of increasing complexity
        examples = [
            ("R", "Single move"),
            ("R U R' U'", "Simple algorithm"),
            ("R U F R' F' U'", "6-move scramble"),
        ]
        
        for i, (scramble, description) in enumerate(examples[:args.examples]):
            print(f"Example {i+1}: {description}")
            print(f"Scramble: {scramble}")
            
            # Create and scramble cube
            cube = CubeState()
            moves = scramble.split()
            for move in moves:
                cube.apply_move(move)
            
            # Solve
            print("Solving...", end="", flush=True)
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
            solve_time = time.time() - start_time
            
            if result.success:
                print(f" ✅ Solved!")
                print(f"  Solution: {' '.join(result.solution)}")
                print(f"  Moves: {result.total_moves}, Time: {solve_time:.3f}s")
            else:
                print(f" ❌ Failed to solve")
                print(f"  Error: {result.error_message}")
            
            print()
        
        print("Demo complete! Try solving your own scrambles with:")
        print('  python -m src.cli solve --scramble "your scramble here"')
        
        return 0
    
    def stats_command(self, args) -> int:
        """Handle the stats command."""
        stats = self.solver.get_solution_stats()
        
        print("\n=== Solver Statistics ===")
        if stats['total_solves'] == 0:
            print("No solves recorded yet.")
            print("Run some solves first to see statistics!")
        else:
            print(f"Total solves: {stats['total_solves']}")
            print(f"Successful solves: {stats['successful_solves']}")
            print(f"Success rate: {stats['success_rate_percent']}%")
            print(f"Average solve time: {stats['average_solve_time']}s")
            
            if 'search_engine_stats' in stats:
                engine_stats = stats['search_engine_stats']
                print(f"\nSearch Statistics:")
                print(f"  Phase 1 nodes: {engine_stats.get('phase1_nodes_searched', 0)}")
                print(f"  Phase 2 nodes: {engine_stats.get('phase2_nodes_searched', 0)}")
                
                if 'cache_stats' in engine_stats:
                    cache_stats = engine_stats['cache_stats']
                    print(f"  Cache hit rate: {cache_stats.get('hit_rate_percent', 0)}%")
        
        return 0
    
    def _verify_solution(self, scramble_moves: List[str], solution_moves: List[str]) -> bool:
        """Verify that a solution actually solves the scramble."""
        try:
            cube = CubeState()
            
            # Apply scramble
            for move in scramble_moves:
                cube.apply_move(move)
            
            # Apply solution
            for move in solution_moves:
                cube.apply_move(move)
            
            return cube.is_solved()
        except Exception:
            return False
    
    def _verify_cube_state_solution(self, cube_state_str: str, solution_moves: List[str], format_type: str = 'auto') -> bool:
        """Verify that a solution actually solves the given cube state."""
        try:
            # Parse the original cube state
            cube = parse_cube_state(cube_state_str, format_type)
            
            # Apply solution
            for move in solution_moves:
                cube.apply_move(move)
            
            return cube.is_solved()
        except Exception:
            return False
    
    def run(self, args: Optional[List[str]] = None) -> int:
        """Run the CLI with the given arguments."""
        parser = self.create_parser()
        parsed_args = parser.parse_args(args)
        
        if not parsed_args.command:
            parser.print_help()
            return 1
        
        # Route to appropriate command handler
        if parsed_args.command == 'solve':
            return self.solve_command(parsed_args)
        elif parsed_args.command == 'solve-state':
            return self.solve_state_command(parsed_args)
        elif parsed_args.command == 'validate':
            return self.validate_command(parsed_args)
        elif parsed_args.command == 'benchmark':
            return self.benchmark_command(parsed_args)
        elif parsed_args.command == 'demo':
            return self.demo_command(parsed_args)
        elif parsed_args.command == 'stats':
            return self.stats_command(parsed_args)
        elif parsed_args.command == 'adaptive-solve':
            return self.adaptive_solve_command(parsed_args)
        elif parsed_args.command == 'learning-stats':
            return self.learning_stats_command(parsed_args)
        elif parsed_args.command == 'suggest-depths':
            return self.suggest_depths_command(parsed_args)
        else:
            print(f"Unknown command: {parsed_args.command}")
            return 1


def main():
    """Main entry point for the CLI."""
    cli = CubeSolverCLI()
    return cli.run()


if __name__ == '__main__':
    sys.exit(main())
    
    def solve_with_adaptive_learning(self, input_string: str, args) -> int:
        """
        Solve using the adaptive learning system.
        
        Args:
            input_string: Either a move sequence or cube state string
            args: Command line arguments
            
        Returns:
            Exit code (0 for success, 1 for failure)
        """
        try:
            # Detect input type
            input_type = self.detect_input_type(input_string)
            
            print(f"🔍 Input detection: {input_type}")
            print(f"📝 Input: {input_string}")
            print()
            
            # Create cube from input
            if input_type == 'moves':
                print("🎯 Processing as move sequence...")
                
                # Parse moves
                cleaned = input_string.strip().upper().replace(' ', '')
                moves = []
                i = 0
                while i < len(cleaned):
                    if i < len(cleaned) - 1:
                        two_char = cleaned[i:i+2]
                        if re.match(r'^[RLUDFB][\'2]$', two_char):
                            moves.append(two_char)
                            i += 2
                            continue
                    
                    if re.match(r'^[RLUDFB]$', cleaned[i]):
                        moves.append(cleaned[i])
                        i += 1
                    else:
                        raise ValueError(f"Invalid move character: {cleaned[i]}")
                
                print(f"✅ Parsed {len(moves)} moves: {' '.join(moves)}")
                
                # Apply moves to cube
                cube = CubeState()
                for move in moves:
                    cube.apply_move(move)
                
                input_length = len(moves)
            else:
                print("🎯 Processing as cube state...")
                cube = parse_cube_state(input_string, args.format)
                input_length = 54
            
            print("✅ Input processed successfully!")
            
            # Check if already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Use adaptive solver with learning
            print(f"\n🧠 Starting adaptive solve with learning...")
            
            def progress_callback(nodes, time_elapsed, current_depth):
                if args.verbose:
                    print(f"   Progress: {nodes:,} nodes, {time_elapsed:.1f}s, depth {current_depth}")
            
            result = self.adaptive_solver.solve_with_learning(
                cube=cube,
                max_phase1_depth=args.max_phase1_depth,
                max_phase2_depth=args.max_phase2_depth,
                input_type=input_type,
                input_length=input_length,
                progress_callback=progress_callback if args.verbose else None,
                timeout=args.timeout
            )
            
            # Display results
            complexity = result['complexity_analysis']
            solve_record = result['solve_record']
            learning_applied = result['learning_applied']
            solver_result = result['result']
            
            print(f"\n🧠 Complexity Analysis:")
            print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   {complexity['description']}")
            print(f"   Recommended depths: Phase1={complexity['recommended_phase1_depth']}, Phase2={complexity['recommended_phase2_depth']}")
            
            if learning_applied:
                learning_data = complexity['learning_data']
                print(f"   🎓 Learning applied: {learning_data['confidence']:.1%} confidence from {learning_data['sample_size']} similar cases")
            else:
                print(f"   📚 Learning: {complexity['learning_data']['reason']}")
            
            if solver_result and solver_result.success:
                print(f"\n🎉 Solution found!")
                print(f"Solution: {' '.join(solver_result.solution)}")
                print(f"Total moves: {solver_result.total_moves}")
                print(f"Solve time: {solve_record.solve_time:.3f}s")
                
                if args.verbose:
                    print(f"\nDetailed breakdown:")
                    print(f"  Phase 1: {solver_result.phase1_depth} moves in {solver_result.phase1_time:.3f}s")
                    print(f"  Phase 2: {solver_result.phase2_depth} moves in {solver_result.phase2_time:.3f}s")
                    print(f"  Nodes searched: {solver_result.nodes_searched:,}")
                    print(f"  Optimal: {solver_result.is_optimal}")
                
                print(f"\n📊 Learning Record:")
                print(f"   Recorded for future learning with complexity level: {solve_record.complexity_level}")
                print(f"   Success: {solve_record.success}, Time: {solve_record.solve_time:.3f}s")
                
                return 0
            else:
                print(f"\n❌ Failed to solve cube")
                if 'error' in result:
                    print(f"Error: {result['error']}")
                elif solver_result:
                    print(f"Error: {solver_result.error_message}")
                print(f"Search time: {solve_record.solve_time:.3f}s")
                
                print(f"\n📊 Learning Record:")
                print(f"   Failure recorded for future learning improvement")
                
                return 1
                
        except Exception as e:
            print(f"❌ Error in adaptive solve: {e}")
            return 1
    
    def learning_stats_command(self, args) -> int:
        """Show learning system statistics."""
        try:
            stats = self.adaptive_solver.get_learning_statistics()
            
            print("🎓 LEARNING SYSTEM STATISTICS")
            print("=" * 50)
            
            if stats['total_solves'] == 0:
                print("📚 No solve history available yet.")
                print("💡 Use 'adaptive-solve' command to start building learning data.")
                return 0
            
            print(f"📊 Overall Statistics:")
            print(f"   Total solves attempted: {stats['total_solves']}")
            print(f"   Successful solves: {stats['successful_solves']}")
            print(f"   Failed solves: {stats['failed_solves']}")
            print(f"   Success rate: {stats['success_rate']:.1%}")
            
            if stats['successful_solves'] > 0:
                print(f"   Average solve time: {stats['avg_solve_time']:.3f}s")
                print(f"   Average solution length: {stats['avg_solution_length']:.1f} moves")
            
            print(f"\n🧠 Learning Status:")
            if stats['learning_enabled']:
                print(f"   ✅ Learning system is ACTIVE")
                print(f"   📈 Providing adaptive depth recommendations")
            else:
                print(f"   ⏳ Learning system is BUILDING DATA")
                print(f"   📚 Need {5 - stats['total_solves']} more solves to activate learning")
            
            print(f"\n📈 Complexity Distribution:")
            for level, data in stats['complexity_distribution'].items():
                print(f"   {level}: {data['count']} solves ({data['success_rate']:.1%} success)")
            
            return 0
            
        except Exception as e:
            print(f"❌ Error getting learning statistics: {e}")
            return 1
    
    def suggest_depths_command(self, args) -> int:
        """Suggest optimal depths without solving."""
        try:
            # Detect input type and create cube
            input_type = self.detect_input_type(args.cube_state)
            
            print(f"🔍 Input detection: {input_type}")
            print(f"📝 Input: {args.cube_state}")
            print()
            
            if input_type == 'moves':
                # Parse and apply moves
                cleaned = args.cube_state.strip().upper().replace(' ', '')
                moves = []
                i = 0
                while i < len(cleaned):
                    if i < len(cleaned) - 1:
                        two_char = cleaned[i:i+2]
                        if re.match(r'^[RLUDFB][\'2]$', two_char):
                            moves.append(two_char)
                            i += 2
                            continue
                    
                    if re.match(r'^[RLUDFB]$', cleaned[i]):
                        moves.append(cleaned[i])
                        i += 1
                    else:
                        raise ValueError(f"Invalid move character: {cleaned[i]}")
                
                cube = CubeState()
                for move in moves:
                    cube.apply_move(move)
                print(f"✅ Applied {len(moves)} moves to create scrambled cube")
            else:
                cube = parse_cube_state(args.cube_state, args.format)
                print(f"✅ Parsed cube state successfully")
            
            # Get suggestions
            suggestions = self.adaptive_solver.suggest_optimal_depths(cube)
            
            print(f"\n🎯 DEPTH RECOMMENDATIONS")
            print("=" * 50)
            
            complexity = suggestions['complexity_analysis']
            print(f"🧠 Complexity Analysis:")
            print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   {complexity['description']}")
            
            if complexity['learning_data']['has_learning_data']:
                learning = complexity['learning_data']
                print(f"   🎓 Learning: {learning['confidence']:.1%} confidence from {learning['sample_size']} similar cases")
            
            print(f"\n📊 Recommended Depths:")
            rec = suggestions['recommended_depths']
            print(f"   Phase 1: {rec['phase1']} moves")
            print(f"   Phase 2: {rec['phase2']} moves")
            
            print(f"\n⚙️ Alternative Options:")
            for name, alt in suggestions['alternative_depths'].items():
                print(f"   {name.title()}: Phase1={alt['phase1']}, Phase2={alt['phase2']}")
                print(f"      {alt['description']}")
            
            print(f"\n⏱️ Estimated Performance:")
            time_est = suggestions['estimated_solve_time']
            print(f"   Estimated time: {time_est['estimated_seconds']:.1f}s")
            print(f"   Range: {time_est['range_min']:.1f}s - {time_est['range_max']:.1f}s")
            print(f"   Confidence: {time_est['confidence']}")
            
            success_est = suggestions['success_probability']
            print(f"   Success probability: {success_est['probability']:.1%}")
            print(f"   Based on: {success_est['based_on_samples']} similar cases ({success_est['confidence']} confidence)")
            
            print(f"\n💡 Usage:")
            rec_p1, rec_p2 = rec['phase1'], rec['phase2']
            print(f"   python -m src.cli adaptive-solve --cube-state \"{args.cube_state}\" --max-phase1-depth {rec_p1} --max-phase2-depth {rec_p2}")
            
            return 0
            
        except Exception as e:
            print(f"❌ Error suggesting depths: {e}")
            return 1

    def solve_interactive_adaptive(self, args) -> int:
        """Interactive adaptive solving mode."""
        print("\n🎮 Interactive Adaptive Cube Solver")
        print("=" * 50)
        print("This mode combines interactive input with adaptive learning.")
        print("The system will learn from each solve to improve future recommendations.")
        print()
        
        try:
            # Get cube state interactively
            cube = interactive_cube_input()
            
            print("✅ Cube state input complete!")
            
            # Check if already solved
            if cube.is_solved():
                print("🎉 Cube is already solved!")
                return 0
            
            # Use adaptive solver
            print(f"\n🧠 Starting adaptive solve with learning...")
            
            result = self.adaptive_solver.solve_with_learning(
                cube=cube,
                max_phase1_depth=args.max_phase1_depth,
                max_phase2_depth=args.max_phase2_depth,
                input_type="interactive",
                input_length=54,
                timeout=args.timeout
            )
            
            # Display results (similar to above)
            complexity = result['complexity_analysis']
            solve_record = result['solve_record']
            learning_applied = result['learning_applied']
            solver_result = result['result']
            
            print(f"\n🧠 Complexity Analysis:")
            print(f"   Level: {complexity['level']} (Score: {complexity['complexity_score']}/100)")
            print(f"   {complexity['description']}")
            
            if learning_applied:
                learning_data = complexity['learning_data']
                print(f"   🎓 Learning applied: {learning_data['confidence']:.1%} confidence")
            
            if solver_result and solver_result.success:
                print(f"\n🎉 Solution found!")
                print(f"Solution: {' '.join(solver_result.solution)}")
                print(f"Total moves: {solver_result.total_moves}")
                print(f"Solve time: {solve_record.solve_time:.3f}s")
                return 0
            else:
                print(f"\n❌ Failed to solve cube")
                return 1
                
        except Exception as e:
            print(f"❌ Error in interactive adaptive solve: {e}")
            return 1