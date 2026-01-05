#!/usr/bin/env python3

"""
Enhanced Solver for Complex Scrambles

This module implements optimizations specifically for handling complex scrambles
that require deeper search and specialized strategies.
"""

import time
from typing import Optional, List, Dict, Any
from src.adaptive_solver import AdaptiveSolver
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter


class EnhancedComplexSolver(AdaptiveSolver):
    """
    Enhanced solver optimized for complex scrambles with deeper search capabilities.
    """
    
    def __init__(self, data_file: str = "solve_history.json"):
        """Initialize the enhanced complex solver."""
        super().__init__(data_file)
        
        # Enhanced parameters for complex cases
        self.extreme_phase1_depth = 22  # Increased from 18
        self.extreme_phase2_depth = 30  # Increased from 25
        self.extreme_timeout_multiplier = 3.0  # 3x longer timeouts
        
        # Progressive deepening parameters
        self.use_progressive_deepening = True
        self.progressive_depth_increment = 2
        
    def analyze_cube_complexity(self, cube: CubeState) -> Dict[str, Any]:
        """Enhanced complexity analysis with better detection for extreme cases."""
        
        # Get base complexity analysis
        complexity = super().analyze_cube_complexity(cube)
        
        # Enhanced complexity scoring for better extreme case detection
        coords = complexity['coordinates']
        enhanced_score = complexity['complexity_score']
        
        # Additional complexity factors for extreme cases
        if coords.get('edge_orientation', 0) > 2000:  # Very high edge orientation
            enhanced_score += 15
        if coords.get('corner_orientation', 0) > 2000:  # Very high corner orientation
            enhanced_score += 15
        if coords.get('middle_slice', 0) > 400:  # Very high middle slice
            enhanced_score += 20
        
        # Check for pattern-specific complexity indicators
        if self._is_high_entropy_pattern(coords):
            enhanced_score += 25
            complexity['pattern_type'] = 'HIGH_ENTROPY'
        elif self._is_superflip_like(coords):
            enhanced_score += 20
            complexity['pattern_type'] = 'SUPERFLIP_LIKE'
        else:
            complexity['pattern_type'] = 'STANDARD'
        
        # Update complexity level with enhanced scoring
        if enhanced_score >= 90:
            complexity['level'] = "EXTREME_PLUS"
            complexity['recommended_phase1_depth'] = self.extreme_phase1_depth
            complexity['recommended_phase2_depth'] = self.extreme_phase2_depth
        elif enhanced_score >= 75:
            complexity['level'] = "EXTREME"
            complexity['recommended_phase1_depth'] = 20
            complexity['recommended_phase2_depth'] = 28
        elif enhanced_score >= 60:
            complexity['level'] = "VERY_HARD"
            complexity['recommended_phase1_depth'] = 18
            complexity['recommended_phase2_depth'] = 25
        elif enhanced_score >= 40:
            complexity['level'] = "HARD"
            complexity['recommended_phase1_depth'] = 15
            complexity['recommended_phase2_depth'] = 22
        elif enhanced_score >= 20:
            complexity['level'] = "MEDIUM"
            complexity['recommended_phase1_depth'] = 13
            complexity['recommended_phase2_depth'] = 19
        else:
            complexity['level'] = "EASY"
            complexity['recommended_phase1_depth'] = 10
            complexity['recommended_phase2_depth'] = 15
        
        complexity['enhanced_score'] = enhanced_score
        return complexity
    
    def _is_high_entropy_pattern(self, coords: Dict[str, int]) -> bool:
        """Detect high-entropy patterns that require special handling."""
        eo = coords.get('edge_orientation', 0)
        co = coords.get('corner_orientation', 0)
        ms = coords.get('middle_slice', 0)
        
        # High entropy if multiple coordinates are significantly scrambled
        high_entropy_indicators = 0
        if eo > 1500:
            high_entropy_indicators += 1
        if co > 1500:
            high_entropy_indicators += 1
        if ms > 300:
            high_entropy_indicators += 1
        
        return high_entropy_indicators >= 2
    
    def _is_superflip_like(self, coords: Dict[str, int]) -> bool:
        """Detect superflip-like patterns."""
        eo = coords.get('edge_orientation', 0)
        co = coords.get('corner_orientation', 0)
        
        # Superflip-like: high edge orientation, low corner orientation
        return eo > 1000 and co < 100
    
    def _calculate_dynamic_timeout(self, complexity: Dict[str, Any]) -> float:
        """Enhanced timeout calculation for complex cases."""
        
        base_timeout = super()._calculate_dynamic_timeout(complexity)
        level = complexity['level']
        
        # Apply extreme case multipliers
        if level == "EXTREME_PLUS":
            timeout_multiplier = self.extreme_timeout_multiplier * 1.5  # 4.5x
        elif level == "EXTREME":
            timeout_multiplier = self.extreme_timeout_multiplier  # 3x
        elif level == "VERY_HARD":
            timeout_multiplier = 2.0
        else:
            timeout_multiplier = 1.0
        
        # Pattern-specific timeout adjustments
        pattern_type = complexity.get('pattern_type', 'STANDARD')
        if pattern_type == 'HIGH_ENTROPY':
            timeout_multiplier *= 1.5
        elif pattern_type == 'SUPERFLIP_LIKE':
            timeout_multiplier *= 1.3
        
        enhanced_timeout = base_timeout * timeout_multiplier
        
        # Ensure reasonable bounds (5 minutes to 15 minutes for extreme cases)
        enhanced_timeout = max(300.0, min(900.0, enhanced_timeout))
        
        return enhanced_timeout
    
    def solve_with_progressive_deepening(self, cube: CubeState, 
                                       max_phase1_depth: Optional[int] = None,
                                       max_phase2_depth: Optional[int] = None,
                                       timeout: Optional[float] = None) -> Dict[str, Any]:
        """
        Solve with progressive deepening for complex cases.
        
        This method tries multiple depth configurations, starting with lower depths
        and progressively increasing until a solution is found or timeout.
        """
        
        # Analyze complexity
        complexity = self.analyze_cube_complexity(cube)
        
        # Determine if progressive deepening should be used
        if not self.use_progressive_deepening or complexity['level'] not in ['EXTREME', 'EXTREME_PLUS', 'VERY_HARD']:
            # Use standard solving for non-extreme cases
            return self.solve_with_learning(cube, max_phase1_depth, max_phase2_depth, timeout=timeout)
        
        print(f"🚀 Using Progressive Deepening for {complexity['level']} complexity")
        
        # Calculate timeout
        if timeout is None:
            timeout = self._calculate_dynamic_timeout(complexity)
        
        # Progressive deepening parameters
        if max_phase1_depth is None:
            max_phase1_depth = complexity['recommended_phase1_depth']
        if max_phase2_depth is None:
            max_phase2_depth = complexity['recommended_phase2_depth']
        
        start_time = time.time()
        
        # Try progressively deeper searches
        depth_attempts = [
            (max_phase1_depth - 4, max_phase2_depth - 6),  # Conservative start
            (max_phase1_depth - 2, max_phase2_depth - 3),  # Moderate
            (max_phase1_depth, max_phase2_depth),          # Recommended
            (max_phase1_depth + 2, max_phase2_depth + 3),  # Extended
            (max_phase1_depth + 4, max_phase2_depth + 6),  # Maximum
        ]
        
        for i, (p1_depth, p2_depth) in enumerate(depth_attempts):
            elapsed = time.time() - start_time
            remaining_timeout = timeout - elapsed
            
            if remaining_timeout <= 30:  # Need at least 30s for attempt
                print(f"   ⏰ Insufficient time remaining for depth attempt {i+1}")
                break
            
            # Allocate timeout proportionally
            attempt_timeout = remaining_timeout / (len(depth_attempts) - i)
            
            print(f"   🎯 Progressive attempt {i+1}/{len(depth_attempts)}: P1={p1_depth}, P2={p2_depth}, timeout={attempt_timeout:.1f}s")
            
            try:
                result = self.solve_with_learning(
                    cube, 
                    max_phase1_depth=p1_depth,
                    max_phase2_depth=p2_depth,
                    timeout=attempt_timeout
                )
                
                # Check if we got a solution
                if result and 'result' in result:
                    result_obj = result['result']
                    if hasattr(result_obj, 'solution') and len(result_obj.solution) > 0:
                        print(f"   ✅ Progressive deepening SUCCESS at attempt {i+1}!")
                        return result
                
            except Exception as e:
                print(f"   ⚠️  Progressive attempt {i+1} failed: {e}")
                continue
        
        print(f"   ❌ Progressive deepening exhausted all attempts")
        
        # Return the last attempt result (even if failed)
        return self.solve_with_learning(cube, max_phase1_depth, max_phase2_depth, timeout=30)
    
    def solve_complex_scramble(self, cube: CubeState, 
                             use_progressive: bool = True,
                             max_timeout: float = 600.0) -> Dict[str, Any]:
        """
        Main method for solving complex scrambles with all optimizations enabled.
        
        Args:
            cube: Cube state to solve
            use_progressive: Whether to use progressive deepening
            max_timeout: Maximum timeout in seconds (default: 10 minutes)
            
        Returns:
            Solve result dictionary
        """
        
        print(f"🔥 ENHANCED COMPLEX SOLVER ENGAGED")
        print(f"   Max timeout: {max_timeout/60:.1f} minutes")
        print(f"   Progressive deepening: {'ENABLED' if use_progressive else 'DISABLED'}")
        
        start_time = time.time()
        
        # Analyze complexity with enhanced detection
        complexity = self.analyze_cube_complexity(cube)
        
        print(f"   📊 Enhanced Complexity Analysis:")
        print(f"      Level: {complexity['level']} (Enhanced Score: {complexity['enhanced_score']}/100)")
        print(f"      Pattern Type: {complexity.get('pattern_type', 'STANDARD')}")
        print(f"      Recommended Depths: P1={complexity['recommended_phase1_depth']}, P2={complexity['recommended_phase2_depth']}")
        
        # Use progressive deepening for extreme cases
        if use_progressive and complexity['level'] in ['EXTREME', 'EXTREME_PLUS', 'VERY_HARD']:
            result = self.solve_with_progressive_deepening(
                cube, 
                timeout=min(max_timeout, self._calculate_dynamic_timeout(complexity))
            )
        else:
            # Use enhanced standard solving
            result = self.solve_with_learning(
                cube,
                max_phase1_depth=complexity['recommended_phase1_depth'],
                max_phase2_depth=complexity['recommended_phase2_depth'],
                timeout=min(max_timeout, self._calculate_dynamic_timeout(complexity))
            )
        
        total_time = time.time() - start_time
        
        # Enhanced result analysis
        if result and 'result' in result:
            result_obj = result['result']
            if hasattr(result_obj, 'solution') and len(result_obj.solution) > 0:
                print(f"   🎉 COMPLEX SCRAMBLE SOLVED!")
                print(f"      Solution length: {len(result_obj.solution)} moves")
                print(f"      Total time: {total_time:.2f}s")
                print(f"      Complexity handled: {complexity['level']}")
            else:
                print(f"   ❌ Complex scramble solving failed")
                print(f"      Time spent: {total_time:.2f}s")
                print(f"      Complexity: {complexity['level']}")
        
        return result


def test_enhanced_solver():
    """Quick test of the enhanced solver."""
    
    print("🧪 Testing Enhanced Complex Solver")
    print("=" * 50)
    
    solver = EnhancedComplexSolver()
    
    # Test with a known complex scramble
    test_scramble = "R U R' U' R' F R F' U R U' R' U R U' R'"
    
    cube = CubeState()
    for move in test_scramble.split():
        cube.apply_move(move)
    
    print(f"Test scramble: {test_scramble}")
    print(f"Scramble length: {len(test_scramble.split())} moves")
    
    result = solver.solve_complex_scramble(cube, max_timeout=300)  # 5 minute max
    
    if result and 'result' in result:
        result_obj = result['result']
        if hasattr(result_obj, 'solution') and len(result_obj.solution) > 0:
            print(f"✅ Enhanced solver SUCCESS!")
            print(f"Solution: {' '.join(result_obj.solution)}")
        else:
            print(f"❌ Enhanced solver failed")
    
    return result


if __name__ == "__main__":
    test_enhanced_solver()