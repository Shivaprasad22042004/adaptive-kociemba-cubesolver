#!/usr/bin/env python3

"""
Adaptive Solver with Learning and Enhanced Heuristics

This module implements an intelligent solving system that learns from previous
solves and adapts its behavior based on historical data and real-time feedback.
"""

import json
import os
import time
import threading
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import statistics

from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
from src.solver import KociembaSolver


@dataclass
class SolveRecord:
    """Record of a solve attempt with all relevant metrics."""
    timestamp: str
    complexity_score: int
    complexity_level: str
    edge_orientation: int
    corner_orientation: int
    middle_slice: int
    phase1_depth_used: int
    phase2_depth_used: int
    success: bool
    solve_time: float
    nodes_searched: int
    actual_solution_length: int
    timeout_occurred: bool
    partial_solution: List[str]
    input_type: str  # 'moves' or 'state'
    input_length: int  # number of moves or 54 for state


@dataclass
class PartialSolution:
    """Represents a partial solution found during timeout."""
    phase1_solution: List[str]
    phase2_solution: List[str]
    total_moves: int
    nodes_searched: int
    time_spent: float
    phase1_complete: bool
    phase2_complete: bool
    best_phase1_depth: int
    progress_description: str


class AdaptiveSolver:
    """
    Enhanced solver with learning capabilities and smart resource management.
    """
    
    def __init__(self, data_file: str = "solve_history.json"):
        """Initialize the adaptive solver."""
        self.solver = KociembaSolver()
        self.coord_converter = CoordinateConverter()
        self.data_file = data_file
        self.solve_history: List[SolveRecord] = []
        self.load_history()
        
        # Learning parameters
        self.min_samples_for_learning = 5
        self.confidence_threshold = 0.7
        
        # Timeout and progress tracking
        self.current_solve_start_time = 0
        self.progress_callback = None
        self.should_stop = False
        
    def load_history(self):
        """Load solve history from file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.solve_history = [SolveRecord(**record) for record in data]
                print(f"📚 Loaded {len(self.solve_history)} historical solve records")
            except Exception as e:
                print(f"⚠️ Could not load solve history: {e}")
                self.solve_history = []
        else:
            print("📚 No previous solve history found - starting fresh")
    
    def save_history(self):
        """Save solve history to file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump([asdict(record) for record in self.solve_history], f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save solve history: {e}")
    
    def analyze_cube_complexity(self, cube: CubeState) -> Dict[str, Any]:
        """
        Enhanced complexity analysis with learning-based depth prediction.
        """
        try:
            # Get Phase 1 coordinates
            coords = self.coord_converter.cube_to_phase1_coordinates(cube)
            
            edge_orientation = coords.edge_orientation
            corner_orientation = coords.corner_orientation 
            middle_slice = coords.middle_slice
            
            # Calculate base complexity score
            complexity_score = 0
            
            # Edge orientation complexity (0-30 points)
            if edge_orientation > 1500:
                complexity_score += 30
            elif edge_orientation > 500:
                complexity_score += 20
            elif edge_orientation > 100:
                complexity_score += 10
            
            # Corner orientation complexity (0-30 points)  
            if corner_orientation > 1500:
                complexity_score += 30
            elif corner_orientation > 500:
                complexity_score += 20
            elif corner_orientation > 100:
                complexity_score += 10
                
            # Middle slice complexity (0-40 points)
            if middle_slice > 300:
                complexity_score += 40
            elif middle_slice > 100:
                complexity_score += 25
            elif middle_slice > 20:
                complexity_score += 15
            
            # Get learned recommendations
            learned_depths = self._get_learned_depths(complexity_score, edge_orientation, 
                                                    corner_orientation, middle_slice)
            
            # Enhanced complexity level determination with improved medium detection
            if complexity_score >= 75:  # Raised threshold for very high
                level = "VERY_HIGH"
                base_phase1 = 18
                base_phase2 = 22
                description = "Extremely complex scramble"
            elif complexity_score >= 60:  # Raised threshold for high
                level = "HIGH" 
                base_phase1 = 15
                base_phase2 = 20
                description = "Complex scramble"
            elif complexity_score >= 20:  # Lowered threshold for better medium detection
                level = "MEDIUM"
                # Enhanced base depths for medium cases to improve success rate
                base_phase1 = 13  # Increased from 12
                base_phase2 = 19  # Increased from 18
                description = "Moderate scramble (enhanced depths)"
            elif complexity_score >= 8:   # Lowered threshold for low
                level = "LOW"
                base_phase1 = 10
                base_phase2 = 15
                description = "Simple scramble"
            else:
                level = "VERY_LOW"
                base_phase1 = 8
                base_phase2 = 12
                description = "Very simple scramble"
            
            # Apply learning adjustments
            if learned_depths['has_learning_data']:
                recommended_phase1 = learned_depths['recommended_phase1']
                recommended_phase2 = learned_depths['recommended_phase2']
                confidence = learned_depths['confidence']
                description += f" (ML-adjusted, confidence: {confidence:.1%})"
            else:
                recommended_phase1 = base_phase1
                recommended_phase2 = base_phase2
                description += " (base heuristics)"
            
            return {
                'complexity_score': complexity_score,
                'level': level,
                'description': description,
                'recommended_phase1_depth': recommended_phase1,
                'recommended_phase2_depth': recommended_phase2,
                'base_phase1_depth': base_phase1,
                'base_phase2_depth': base_phase2,
                'learning_data': learned_depths,
                'coordinates': {
                    'edge_orientation': edge_orientation,
                    'corner_orientation': corner_orientation,
                    'middle_slice': middle_slice
                }
            }
            
        except Exception as e:
            # Fallback to medium complexity
            return {
                'complexity_score': 35,
                'level': "MEDIUM",
                'description': f"Analysis failed ({e}) - using medium settings",
                'recommended_phase1_depth': 12,
                'recommended_phase2_depth': 18,
                'base_phase1_depth': 12,
                'base_phase2_depth': 18,
                'learning_data': {'has_learning_data': False},
                'coordinates': {},
                'error': str(e)
            }
    
    def _get_learned_depths(self, complexity_score: int, eo: int, co: int, ms: int) -> Dict[str, Any]:
        """
        Use historical data to predict optimal depths for similar scrambles.
        """
        if len(self.solve_history) < self.min_samples_for_learning:
            return {
                'has_learning_data': False,
                'reason': f'Insufficient data ({len(self.solve_history)} < {self.min_samples_for_learning})'
            }
        
        # Find similar scrambles (within complexity score range)
        similar_scrambles = []
        score_tolerance = 15  # Allow ±15 points difference
        
        for record in self.solve_history:
            if (abs(record.complexity_score - complexity_score) <= score_tolerance and
                record.success):
                
                # Calculate coordinate similarity
                coord_similarity = self._calculate_coordinate_similarity(
                    eo, co, ms, record.edge_orientation, record.corner_orientation, record.middle_slice
                )
                
                if coord_similarity > 0.5:  # At least 50% similar
                    similar_scrambles.append((record, coord_similarity))
        
        if len(similar_scrambles) < 3:  # Need at least 3 similar cases
            return {
                'has_learning_data': False,
                'reason': f'Too few similar cases ({len(similar_scrambles)} < 3)'
            }
        
        # Weight by similarity and recency
        weighted_phase1_depths = []
        weighted_phase2_depths = []
        total_weight = 0
        
        for record, similarity in similar_scrambles:
            # Recency weight (more recent = higher weight)
            days_ago = (datetime.now() - datetime.fromisoformat(record.timestamp)).days
            recency_weight = max(0.1, 1.0 - (days_ago / 30))  # Decay over 30 days
            
            # Combined weight
            weight = similarity * recency_weight
            
            weighted_phase1_depths.append(record.phase1_depth_used * weight)
            weighted_phase2_depths.append(record.phase2_depth_used * weight)
            total_weight += weight
        
        if total_weight == 0:
            return {'has_learning_data': False, 'reason': 'Zero total weight'}
        
        # Calculate weighted averages
        avg_phase1 = sum(weighted_phase1_depths) / total_weight
        avg_phase2 = sum(weighted_phase2_depths) / total_weight
        
        # Add safety margin (10% increase)
        recommended_phase1 = max(8, int(avg_phase1 * 1.1))
        recommended_phase2 = max(12, int(avg_phase2 * 1.1))
        
        # Calculate confidence based on sample size and consistency
        confidence = min(0.95, len(similar_scrambles) / 10)  # Max 95% confidence
        
        return {
            'has_learning_data': True,
            'recommended_phase1': recommended_phase1,
            'recommended_phase2': recommended_phase2,
            'confidence': confidence,
            'sample_size': len(similar_scrambles),
            'avg_phase1_raw': avg_phase1,
            'avg_phase2_raw': avg_phase2,
            'similar_cases': len(similar_scrambles)
        }
    
    def _calculate_coordinate_similarity(self, eo1: int, co1: int, ms1: int, 
                                       eo2: int, co2: int, ms2: int) -> float:
        """Calculate similarity between two sets of coordinates (0-1 scale)."""
        # Normalize coordinates to 0-1 scale
        eo_sim = 1.0 - min(1.0, abs(eo1 - eo2) / 2048)  # EO max is ~2048
        co_sim = 1.0 - min(1.0, abs(co1 - co2) / 2187)  # CO max is 2187
        ms_sim = 1.0 - min(1.0, abs(ms1 - ms2) / 495)   # MS max is 495
        
        # Weighted average (MS is most important for complexity)
        return (eo_sim * 0.3 + co_sim * 0.3 + ms_sim * 0.4)
    
    def solve_with_learning(self, cube: CubeState, max_phase1_depth: Optional[int] = None,
                          max_phase2_depth: Optional[int] = None, 
                          input_type: str = "unknown", input_length: int = 0,
                          progress_callback=None, timeout: Optional[float] = None) -> Dict[str, Any]:
        """
        Solve cube with learning and enhanced timeout handling.
        """
        self.current_solve_start_time = time.time()
        self.progress_callback = progress_callback
        self.should_stop = False
        
        # Analyze complexity
        complexity = self.analyze_cube_complexity(cube)
        
        # Determine depths to use with enhanced tuning for medium cases
        if max_phase1_depth is None:
            base_phase1 = complexity['recommended_phase1_depth']
            phase1_depth = self._calculate_enhanced_depth(
                base_phase1, complexity, phase='phase1'
            )
        else:
            phase1_depth = max_phase1_depth
            
        if max_phase2_depth is None:
            base_phase2 = complexity['recommended_phase2_depth']
            phase2_depth = self._calculate_enhanced_depth(
                base_phase2, complexity, phase='phase2'
            )
        else:
            phase2_depth = max_phase2_depth
        
        # Dynamic timeout scaling based on complexity
        if timeout is None:
            timeout = self._calculate_dynamic_timeout(complexity)
        
        print(f"🎯 Enhanced solving parameters:")
        print(f"   Complexity: {complexity['level']} ({complexity['complexity_score']}/100)")
        print(f"   Depths: Phase1={phase1_depth}, Phase2={phase2_depth}")
        print(f"   Dynamic timeout: {timeout:.1f}s")
        
        # Start solving with timeout handling
        solve_start = time.time()
        partial_solution = None
        
        try:
            # Attempt solve with progress tracking
            result = self._solve_with_progress_tracking(
                cube, phase1_depth, phase2_depth, timeout
            )
            
            solve_time = time.time() - solve_start
            success = result.success if hasattr(result, 'success') else False
            
            # Record the solve attempt
            record = SolveRecord(
                timestamp=datetime.now().isoformat(),
                complexity_score=complexity['complexity_score'],
                complexity_level=complexity['level'],
                edge_orientation=complexity['coordinates'].get('edge_orientation', 0),
                corner_orientation=complexity['coordinates'].get('corner_orientation', 0),
                middle_slice=complexity['coordinates'].get('middle_slice', 0),
                phase1_depth_used=phase1_depth,
                phase2_depth_used=phase2_depth,
                success=success,
                solve_time=solve_time,
                nodes_searched=getattr(result, 'nodes_searched', 0),
                actual_solution_length=len(getattr(result, 'solution', [])),
                timeout_occurred=solve_time >= timeout * 0.95,  # Close to timeout
                partial_solution=getattr(result, 'solution', []),
                input_type=input_type,
                input_length=input_length
            )
            
            self.solve_history.append(record)
            self.save_history()
            
            return {
                'result': result,
                'complexity_analysis': complexity,
                'solve_record': record,
                'learning_applied': complexity['learning_data']['has_learning_data']
            }
            
        except Exception as e:
            solve_time = time.time() - solve_start
            
            # Record failed attempt
            record = SolveRecord(
                timestamp=datetime.now().isoformat(),
                complexity_score=complexity['complexity_score'],
                complexity_level=complexity['level'],
                edge_orientation=complexity['coordinates'].get('edge_orientation', 0),
                corner_orientation=complexity['coordinates'].get('corner_orientation', 0),
                middle_slice=complexity['coordinates'].get('middle_slice', 0),
                phase1_depth_used=phase1_depth,
                phase2_depth_used=phase2_depth,
                success=False,
                solve_time=solve_time,
                nodes_searched=0,
                actual_solution_length=0,
                timeout_occurred=True,
                partial_solution=[],
                input_type=input_type,
                input_length=input_length
            )
            
            self.solve_history.append(record)
            self.save_history()
            
            return {
                'result': None,
                'complexity_analysis': complexity,
                'solve_record': record,
                'error': str(e),
                'learning_applied': complexity['learning_data']['has_learning_data']
            }
    
    def _calculate_dynamic_timeout(self, complexity: Dict[str, Any]) -> float:
        """
        Enhanced dynamic timeout calculation with progressive scaling.
        
        Args:
            complexity: Complexity analysis dictionary
            
        Returns:
            Appropriate timeout in seconds
        """
        level = complexity['level']
        score = complexity['complexity_score']
        
        # Enhanced base timeouts for better medium-level performance
        base_timeouts = {
            'VERY_LOW': 15.0,   # Simple cases
            'LOW': 30.0,        # Increased from 25s to 30s
            'MEDIUM': 60.0,     # Doubled from 30s to 60s for Phase 1
            'HIGH': 90.0,       # Increased from 60s to 90s
            'VERY_HIGH': 150.0  # Increased from 120s to 150s
        }
        
        base_timeout = base_timeouts.get(level, 60.0)
        
        # Complexity-score-based scaling within each level
        if level == 'MEDIUM':
            # Enhanced scaling for medium cases (25-55 score range)
            if score >= 50:
                timeout_multiplier = 1.4  # 84s for high-medium
            elif score >= 40:
                timeout_multiplier = 1.2  # 72s for mid-medium  
            elif score >= 30:
                timeout_multiplier = 1.0  # 60s for low-medium
            else:
                timeout_multiplier = 0.8  # 48s for very-low-medium
        elif level == 'HIGH':
            # Scale within high range (55-70 score)
            if score >= 65:
                timeout_multiplier = 1.3  # 117s for very-high
            elif score >= 60:
                timeout_multiplier = 1.1  # 99s for high-high
            else:
                timeout_multiplier = 1.0  # 90s for low-high
        elif level == 'VERY_HIGH':
            # Scale within very high range (70+ score)
            if score >= 85:
                timeout_multiplier = 1.5  # 225s for extreme cases
            elif score >= 75:
                timeout_multiplier = 1.2  # 180s for very-high
            else:
                timeout_multiplier = 1.0  # 150s for high
        else:
            timeout_multiplier = 1.0
        
        # Learning-based adaptive adjustments
        if complexity['learning_data']['has_learning_data']:
            learning = complexity['learning_data']
            confidence = learning['confidence']
            
            # Analyze historical performance for this complexity level
            similar_records = [r for r in self.solve_history 
                             if r.complexity_level == level and 
                             abs(r.complexity_score - score) <= 10]
            
            if len(similar_records) >= 3 and confidence > 0.6:
                success_rate = sum(1 for r in similar_records if r.success) / len(similar_records)
                avg_solve_time = statistics.mean([r.solve_time for r in similar_records if r.success])
                
                # If success rate is low, increase timeout
                if success_rate < 0.5:
                    timeout_multiplier *= 1.5  # 50% more time for struggling cases
                elif success_rate < 0.7:
                    timeout_multiplier *= 1.2  # 20% more time for moderate cases
                
                # If historical solves took longer, adjust accordingly
                if avg_solve_time > base_timeout * 0.8:
                    time_based_multiplier = min(2.0, avg_solve_time / base_timeout)
                    timeout_multiplier = max(timeout_multiplier, time_based_multiplier)
        
        # Progressive timeout increases for failed attempts
        failed_attempts = len([r for r in self.solve_history[-5:] 
                              if not r.success and r.complexity_level == level])
        if failed_attempts >= 2:
            progressive_multiplier = 1.0 + (failed_attempts * 0.2)  # +20% per recent failure
            timeout_multiplier *= progressive_multiplier
        
        final_timeout = base_timeout * timeout_multiplier
        
        # Enhanced bounds for better performance
        final_timeout = max(15.0, min(300.0, final_timeout))  # Allow up to 5 minutes for extreme cases
        
        return final_timeout
    
    def _calculate_enhanced_depth(self, base_depth: int, complexity: Dict[str, Any], 
                                phase: str) -> int:
        """
        Calculate enhanced depth with progressive boosts for medium cases.
        
        Args:
            base_depth: Base recommended depth
            complexity: Complexity analysis dictionary
            phase: 'phase1' or 'phase2'
            
        Returns:
            Enhanced depth value
        """
        level = complexity['level']
        score = complexity['complexity_score']
        
        # Enhanced depth boosts for better medium-level performance
        if level == 'MEDIUM':
            # Progressive depth boosts based on complexity score within medium range
            if phase == 'phase1':
                if score >= 50:
                    depth_boost = 4  # +4 for high-medium cases
                elif score >= 40:
                    depth_boost = 3  # +3 for mid-medium cases
                elif score >= 30:
                    depth_boost = 3  # +3 for low-medium cases
                else:
                    depth_boost = 2  # +2 for very-low-medium cases
            else:  # phase2
                if score >= 50:
                    depth_boost = 5  # +5 for high-medium cases
                elif score >= 40:
                    depth_boost = 4  # +4 for mid-medium cases
                elif score >= 30:
                    depth_boost = 4  # +4 for low-medium cases
                else:
                    depth_boost = 3  # +3 for very-low-medium cases
        elif level == 'HIGH':
            # Moderate boosts for high complexity
            depth_boost = 2 if phase == 'phase1' else 3
        elif level == 'VERY_HIGH':
            # Conservative boosts for very high complexity (already deep)
            depth_boost = 1 if phase == 'phase1' else 2
        else:
            # Minimal boosts for low complexity
            depth_boost = 1 if phase == 'phase1' else 1
        
        # Apply historical success rate adjustments
        if complexity['learning_data']['has_learning_data']:
            similar_records = [r for r in self.solve_history 
                             if r.complexity_level == level and 
                             abs(r.complexity_score - score) <= 15]
            
            if len(similar_records) >= 3:
                success_rate = sum(1 for r in similar_records if r.success) / len(similar_records)
                
                # If historical success rate is low, add more depth
                if success_rate < 0.4:
                    depth_boost += 2  # Struggling cases need more depth
                elif success_rate < 0.6:
                    depth_boost += 1  # Moderate cases need slight boost
        
        # Progressive depth increases for recent failures
        recent_failures = [r for r in self.solve_history[-10:] 
                          if not r.success and r.complexity_level == level]
        if len(recent_failures) >= 3:
            failure_boost = min(3, len(recent_failures) // 2)  # Max +3 for failures
            depth_boost += failure_boost
        
        enhanced_depth = base_depth + depth_boost
        
        # Ensure reasonable bounds
        if phase == 'phase1':
            enhanced_depth = max(8, min(22, enhanced_depth))  # Phase 1 bounds: 8-22
        else:
            enhanced_depth = max(12, min(30, enhanced_depth))  # Phase 2 bounds: 12-30
        
        return enhanced_depth
    
    def _solve_with_progress_tracking(self, cube: CubeState, phase1_depth: int, 
                                    phase2_depth: int, timeout: float):
        """Enhanced solve with progress tracking and timeout handling."""
        # Use the existing solver with enhanced timeout handling
        try:
            # Calculate phase-specific timeouts (60% for Phase 1, 40% for Phase 2)
            phase1_timeout = timeout * 0.6
            phase2_timeout = timeout * 0.4
            
            # Use enhanced solver with proper timeout distribution
            result = self._solve_with_enhanced_timeouts(
                cube, phase1_depth, phase2_depth, phase1_timeout, phase2_timeout
            )
            return result
        except Exception as e:
            # Handle timeout or other errors gracefully
            print(f"   ⚠️ Solver error: {e}")
            return None
    
    def _solve_with_enhanced_timeouts(self, cube: CubeState, phase1_depth: int, 
                                    phase2_depth: int, phase1_timeout: float, 
                                    phase2_timeout: float):
        """
        Solve with enhanced timeout handling for each phase.
        
        Args:
            cube: Cube state to solve
            phase1_depth: Maximum Phase 1 depth
            phase2_depth: Maximum Phase 2 depth  
            phase1_timeout: Timeout for Phase 1 in seconds
            phase2_timeout: Timeout for Phase 2 in seconds
            
        Returns:
            SolverResult or None if failed
        """
        import time
        
        start_time = time.time()
        
        try:
            # Phase 1 with enhanced timeout
            print(f"🎯 Starting Kociemba solve...")
            print(f"   Max Phase 1 depth: {phase1_depth}")
            print(f"   Max Phase 2 depth: {phase2_depth}")
            print(f"   Phase 1 timeout: {phase1_timeout:.1f}s")
            print(f"   Phase 2 timeout: {phase2_timeout:.1f}s")
            
            # Phase 1 search with proper timeout
            phase1_start = time.time()
            phase1_result = self.solver.search_engine.phase1_search.search(
                cube, phase1_depth, phase1_timeout
            )
            phase1_time = time.time() - phase1_start
            
            if phase1_result is None:
                solve_time = time.time() - start_time
                return type('SolverResult', (), {
                    'success': False,
                    'solution': [],
                    'phase1_solution': [],
                    'phase2_solution': [],
                    'total_moves': 0,
                    'phase1_depth': 0,
                    'phase2_depth': 0,
                    'solve_time': solve_time,
                    'phase1_time': phase1_time,
                    'phase2_time': 0.0,
                    'nodes_searched': getattr(self.solver.search_engine.phase1_search, 'nodes_searched', 0),
                    'is_optimal': False,
                    'error_message': f"Phase 1 failed: No solution found within {phase1_depth} moves and {phase1_timeout:.1f}s"
                })()
            
            print(f"✅ Phase 1 complete: {len(phase1_result.solution)} moves")
            print(f"   Solution: {' '.join(phase1_result.solution)}")
            
            # Apply Phase 1 solution
            phase1_solved_cube = cube.copy()
            for move in phase1_result.solution:
                phase1_solved_cube.apply_move(move)
            
            # Check if completely solved after Phase 1
            if phase1_solved_cube.is_solved():
                solve_time = time.time() - start_time
                print(f"🎉 Cube solved after Phase 1 only!")
                
                return type('SolverResult', (), {
                    'success': True,
                    'solution': phase1_result.solution,
                    'phase1_solution': phase1_result.solution,
                    'phase2_solution': [],
                    'total_moves': len(phase1_result.solution),
                    'phase1_depth': phase1_result.depth,
                    'phase2_depth': 0,
                    'solve_time': solve_time,
                    'phase1_time': phase1_time,
                    'phase2_time': 0.0,
                    'nodes_searched': phase1_result.nodes_searched,
                    'is_optimal': True,
                    'error_message': None
                })()
            
            # Phase 2 search with proper timeout
            phase2_start = time.time()
            phase2_result = self.solver.search_engine.phase2_search.search(
                phase1_solved_cube, phase2_depth, phase2_timeout
            )
            phase2_time = time.time() - phase2_start
            
            if phase2_result is None:
                solve_time = time.time() - start_time
                return type('SolverResult', (), {
                    'success': False,
                    'solution': phase1_result.solution,
                    'phase1_solution': phase1_result.solution,
                    'phase2_solution': [],
                    'total_moves': len(phase1_result.solution),
                    'phase1_depth': phase1_result.depth,
                    'phase2_depth': 0,
                    'solve_time': solve_time,
                    'phase1_time': phase1_time,
                    'phase2_time': phase2_time,
                    'nodes_searched': phase1_result.nodes_searched + getattr(self.solver.search_engine.phase2_search, 'nodes_searched', 0),
                    'is_optimal': False,
                    'error_message': f"Phase 2 failed: No solution found within {phase2_depth} moves and {phase2_timeout:.1f}s"
                })()
            
            print(f"✅ Phase 2 complete: {len(phase2_result.solution)} moves")
            print(f"   Solution: {' '.join(phase2_result.solution)}")
            
            # Combine solutions
            complete_solution = phase1_result.solution + phase2_result.solution
            solve_time = time.time() - start_time
            
            print(f"🎉 Complete solution found!")
            print(f"   Total moves: {len(complete_solution)}")
            print(f"   Phase 1: {len(phase1_result.solution)} moves")
            print(f"   Phase 2: {len(phase2_result.solution)} moves")
            print(f"   Solve time: {solve_time:.3f}s")
            
            return type('SolverResult', (), {
                'success': True,
                'solution': complete_solution,
                'phase1_solution': phase1_result.solution,
                'phase2_solution': phase2_result.solution,
                'total_moves': len(complete_solution),
                'phase1_depth': phase1_result.depth,
                'phase2_depth': phase2_result.depth,
                'solve_time': solve_time,
                'phase1_time': phase1_time,
                'phase2_time': phase2_time,
                'nodes_searched': phase1_result.nodes_searched + phase2_result.nodes_searched,
                'is_optimal': len(complete_solution) <= 22,
                'error_message': None
            })()
            
        except Exception as e:
            solve_time = time.time() - start_time
            return type('SolverResult', (), {
                'success': False,
                'solution': [],
                'phase1_solution': [],
                'phase2_solution': [],
                'total_moves': 0,
                'phase1_depth': 0,
                'phase2_depth': 0,
                'solve_time': solve_time,
                'phase1_time': 0.0,
                'phase2_time': 0.0,
                'nodes_searched': 0,
                'is_optimal': False,
                'error_message': f"Unexpected error during solve: {str(e)}"
            })()
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """Get statistics about the learning system."""
        if not self.solve_history:
            return {'total_solves': 0, 'message': 'No solve history available'}
        
        successful_solves = [r for r in self.solve_history if r.success]
        failed_solves = [r for r in self.solve_history if not r.success]
        
        stats = {
            'total_solves': len(self.solve_history),
            'successful_solves': len(successful_solves),
            'failed_solves': len(failed_solves),
            'success_rate': len(successful_solves) / len(self.solve_history) if self.solve_history else 0,
            'avg_solve_time': statistics.mean([r.solve_time for r in successful_solves]) if successful_solves else 0,
            'avg_solution_length': statistics.mean([r.actual_solution_length for r in successful_solves]) if successful_solves else 0,
            'complexity_distribution': {},
            'learning_enabled': len(self.solve_history) >= self.min_samples_for_learning
        }
        
        # Complexity distribution
        for record in self.solve_history:
            level = record.complexity_level
            if level not in stats['complexity_distribution']:
                stats['complexity_distribution'][level] = {'count': 0, 'success_rate': 0}
            stats['complexity_distribution'][level]['count'] += 1
        
        # Calculate success rates by complexity
        for level in stats['complexity_distribution']:
            level_records = [r for r in self.solve_history if r.complexity_level == level]
            level_successes = [r for r in level_records if r.success]
            stats['complexity_distribution'][level]['success_rate'] = (
                len(level_successes) / len(level_records) if level_records else 0
            )
        
        return stats
    
    def suggest_optimal_depths(self, cube: CubeState) -> Dict[str, Any]:
        """
        Suggest optimal depths for a given cube without solving it.
        """
        complexity = self.analyze_cube_complexity(cube)
        
        suggestions = {
            'complexity_analysis': complexity,
            'recommended_depths': {
                'phase1': complexity['recommended_phase1_depth'],
                'phase2': complexity['recommended_phase2_depth']
            },
            'alternative_depths': {
                'conservative': {
                    'phase1': complexity['recommended_phase1_depth'] - 2,
                    'phase2': complexity['recommended_phase2_depth'] - 2,
                    'description': 'Faster but lower success chance'
                },
                'aggressive': {
                    'phase1': complexity['recommended_phase1_depth'] + 3,
                    'phase2': complexity['recommended_phase2_depth'] + 3,
                    'description': 'Higher success chance but slower'
                }
            },
            'estimated_solve_time': self._estimate_solve_time(complexity),
            'success_probability': self._estimate_success_probability(complexity)
        }
        
        return suggestions
    
    def _estimate_solve_time(self, complexity: Dict[str, Any]) -> Dict[str, float]:
        """Estimate solve time based on complexity and historical data."""
        base_times = {
            'VERY_LOW': 0.1,
            'LOW': 0.5,
            'MEDIUM': 2.0,
            'HIGH': 10.0,
            'VERY_HIGH': 30.0
        }
        
        level = complexity['level']
        base_time = base_times.get(level, 5.0)
        
        # Adjust based on historical data
        similar_records = [r for r in self.solve_history 
                          if r.complexity_level == level and r.success]
        
        if similar_records:
            historical_avg = statistics.mean([r.solve_time for r in similar_records])
            adjusted_time = (base_time + historical_avg) / 2
        else:
            adjusted_time = base_time
        
        return {
            'estimated_seconds': adjusted_time,
            'range_min': adjusted_time * 0.3,
            'range_max': adjusted_time * 3.0,
            'confidence': 'high' if similar_records else 'low'
        }
    
    def _estimate_success_probability(self, complexity: Dict[str, Any]) -> Dict[str, float]:
        """Estimate success probability based on complexity and historical data."""
        base_probabilities = {
            'VERY_LOW': 0.98,
            'LOW': 0.95,
            'MEDIUM': 0.85,
            'HIGH': 0.70,
            'VERY_HIGH': 0.40
        }
        
        level = complexity['level']
        base_prob = base_probabilities.get(level, 0.70)
        
        # Adjust based on historical data
        similar_records = [r for r in self.solve_history 
                          if r.complexity_level == level]
        
        if len(similar_records) >= 3:
            historical_success_rate = sum(1 for r in similar_records if r.success) / len(similar_records)
            adjusted_prob = (base_prob + historical_success_rate) / 2
        else:
            adjusted_prob = base_prob
        
        return {
            'probability': adjusted_prob,
            'confidence': 'high' if len(similar_records) >= 5 else 'medium' if similar_records else 'low',
            'based_on_samples': len(similar_records)
        }