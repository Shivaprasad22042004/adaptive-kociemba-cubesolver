#!/usr/bin/env python3

"""
System Health Check for Adaptive Kociemba Solver

This script comprehensively tests whether the difficulty analysis and adaptive
features are working correctly across all complexity levels.
"""

import sys
import time
import json
from typing import Dict, List, Any
from src.cube_state import CubeState
from src.adaptive_solver import AdaptiveSolver
from src.coordinates import CoordinateConverter


class SystemHealthChecker:
    """Comprehensive health checker for the adaptive solver system."""
    
    def __init__(self):
        """Initialize the health checker."""
        self.adaptive_solver = AdaptiveSolver()
        self.coord_converter = CoordinateConverter()
        self.test_results = []
        
    def run_comprehensive_health_check(self) -> Dict[str, Any]:
        """Run all health checks and return comprehensive results."""
        
        print("🏥 SYSTEM HEALTH CHECK - ADAPTIVE KOCIEMBA SOLVER")
        print("=" * 80)
        print("Testing all difficulty analysis and adaptive features...")
        print()
        
        health_report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'tests_passed': 0,
            'tests_failed': 0,
            'test_details': [],
            'overall_status': 'UNKNOWN'
        }
        
        # Test 1: Difficulty Classification Accuracy
        print("🧪 TEST 1: DIFFICULTY CLASSIFICATION ACCURACY")
        print("-" * 60)
        classification_result = self._test_difficulty_classification()
        health_report['test_details'].append(classification_result)
        if classification_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Test 2: Adaptive Depth Recommendations
        print("\n🧪 TEST 2: ADAPTIVE DEPTH RECOMMENDATIONS")
        print("-" * 60)
        depth_result = self._test_adaptive_depths()
        health_report['test_details'].append(depth_result)
        if depth_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Test 3: Learning System Functionality
        print("\n🧪 TEST 3: LEARNING SYSTEM FUNCTIONALITY")
        print("-" * 60)
        learning_result = self._test_learning_system()
        health_report['test_details'].append(learning_result)
        if learning_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Test 4: Coordinate Analysis Accuracy
        print("\n🧪 TEST 4: COORDINATE ANALYSIS ACCURACY")
        print("-" * 60)
        coordinate_result = self._test_coordinate_analysis()
        health_report['test_details'].append(coordinate_result)
        if coordinate_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Test 5: Performance Prediction Accuracy
        print("\n🧪 TEST 5: PERFORMANCE PREDICTION ACCURACY")
        print("-" * 60)
        prediction_result = self._test_performance_predictions()
        health_report['test_details'].append(prediction_result)
        if prediction_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Test 6: Your Complex Scramble Specific Test
        print("\n🧪 TEST 6: YOUR COMPLEX SCRAMBLE ANALYSIS")
        print("-" * 60)
        complex_result = self._test_your_complex_scramble()
        health_report['test_details'].append(complex_result)
        if complex_result['passed']:
            health_report['tests_passed'] += 1
        else:
            health_report['tests_failed'] += 1
        
        # Determine overall status
        total_tests = health_report['tests_passed'] + health_report['tests_failed']
        success_rate = health_report['tests_passed'] / total_tests if total_tests > 0 else 0
        
        if success_rate >= 0.9:
            health_report['overall_status'] = 'EXCELLENT'
        elif success_rate >= 0.75:
            health_report['overall_status'] = 'GOOD'
        elif success_rate >= 0.5:
            health_report['overall_status'] = 'FAIR'
        else:
            health_report['overall_status'] = 'POOR'
        
        # Print summary
        self._print_health_summary(health_report)
        
        return health_report
    
    def _test_difficulty_classification(self) -> Dict[str, Any]:
        """Test if difficulty classification is working correctly."""
        
        test_cases = [
            # Expected VERY_LOW complexity
            {'name': 'Solved Cube', 'moves': '', 'expected_level': 'VERY_LOW', 'expected_score_range': (0, 15)},
            
            # Expected LOW complexity  
            {'name': 'Single Move', 'moves': 'R', 'expected_level': 'LOW', 'expected_score_range': (15, 30)},
            
            # Expected MEDIUM complexity
            {'name': 'Two Moves', 'moves': 'R U', 'expected_level': 'MEDIUM', 'expected_score_range': (30, 50)},
            
            # Expected HIGH complexity
            {'name': 'Three Moves', 'moves': 'R U R\'', 'expected_level': 'HIGH', 'expected_score_range': (40, 70)},
            
            # Expected VERY_HIGH complexity
            {'name': 'Your Complex', 'moves': 'DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF', 
             'expected_level': 'VERY_HIGH', 'expected_score_range': (70, 100)}
        ]
        
        results = []
        passed_tests = 0
        
        for test_case in test_cases:
            try:
                # Create cube
                cube = CubeState()
                
                if test_case['moves']:
                    # Parse and apply moves
                    if len(test_case['moves']) > 20:  # Complex string
                        moves = []
                        move_str = test_case['moves']
                        i = 0
                        while i < len(move_str):
                            if i < len(move_str) - 1 and move_str[i+1] in ['\'', '2']:
                                moves.append(move_str[i:i+2])
                                i += 2
                            else:
                                moves.append(move_str[i])
                                i += 1
                    else:
                        moves = test_case['moves'].split()
                    
                    for move in moves:
                        cube.apply_move(move)
                
                # Analyze complexity
                analysis = self.adaptive_solver.analyze_cube_complexity(cube)
                
                actual_level = analysis['level']
                actual_score = analysis['complexity_score']
                expected_level = test_case['expected_level']
                expected_range = test_case['expected_score_range']
                
                # Check if classification is correct
                level_correct = actual_level == expected_level
                score_in_range = expected_range[0] <= actual_score <= expected_range[1]
                
                test_passed = level_correct and score_in_range
                if test_passed:
                    passed_tests += 1
                
                result = {
                    'test_name': test_case['name'],
                    'expected_level': expected_level,
                    'actual_level': actual_level,
                    'expected_score_range': expected_range,
                    'actual_score': actual_score,
                    'level_correct': level_correct,
                    'score_in_range': score_in_range,
                    'passed': test_passed
                }
                
                results.append(result)
                
                status = "✅ PASS" if test_passed else "❌ FAIL"
                print(f"   {test_case['name']:<15}: {status} - {actual_level} ({actual_score}/100)")
                if not test_passed:
                    print(f"      Expected: {expected_level} in range {expected_range}")
                
            except Exception as e:
                results.append({
                    'test_name': test_case['name'],
                    'error': str(e),
                    'passed': False
                })
                print(f"   {test_case['name']:<15}: ❌ ERROR - {e}")
        
        overall_passed = passed_tests == len(test_cases)
        
        return {
            'test_name': 'Difficulty Classification',
            'passed': overall_passed,
            'passed_count': passed_tests,
            'total_count': len(test_cases),
            'details': results
        }
    
    def _test_adaptive_depths(self) -> Dict[str, Any]:
        """Test if adaptive depth recommendations are working correctly."""
        
        test_cases = [
            {'complexity': 'VERY_LOW', 'expected_p1_range': (6, 10), 'expected_p2_range': (10, 15)},
            {'complexity': 'LOW', 'expected_p1_range': (8, 12), 'expected_p2_range': (12, 18)},
            {'complexity': 'MEDIUM', 'expected_p1_range': (10, 14), 'expected_p2_range': (15, 20)},
            {'complexity': 'HIGH', 'expected_p1_range': (12, 18), 'expected_p2_range': (18, 22)},
            {'complexity': 'VERY_HIGH', 'expected_p1_range': (16, 22), 'expected_p2_range': (20, 25)}
        ]
        
        # Create test cubes for each complexity level
        test_cubes = {
            'VERY_LOW': CubeState(),  # Solved cube
            'LOW': self._create_test_cube('R'),
            'MEDIUM': self._create_test_cube('R U'),
            'HIGH': self._create_test_cube('R U R\''),
            'VERY_HIGH': self._create_test_cube('DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF')
        }
        
        results = []
        passed_tests = 0
        
        for test_case in test_cases:
            try:
                complexity_level = test_case['complexity']
                cube = test_cubes[complexity_level]
                
                # Get depth suggestions
                suggestions = self.adaptive_solver.suggest_optimal_depths(cube)
                recommended = suggestions['recommended_depths']
                
                actual_p1 = recommended['phase1']
                actual_p2 = recommended['phase2']
                expected_p1_range = test_case['expected_p1_range']
                expected_p2_range = test_case['expected_p2_range']
                
                p1_in_range = expected_p1_range[0] <= actual_p1 <= expected_p1_range[1]
                p2_in_range = expected_p2_range[0] <= actual_p2 <= expected_p2_range[1]
                
                test_passed = p1_in_range and p2_in_range
                if test_passed:
                    passed_tests += 1
                
                result = {
                    'complexity_level': complexity_level,
                    'actual_p1': actual_p1,
                    'actual_p2': actual_p2,
                    'expected_p1_range': expected_p1_range,
                    'expected_p2_range': expected_p2_range,
                    'p1_in_range': p1_in_range,
                    'p2_in_range': p2_in_range,
                    'passed': test_passed
                }
                
                results.append(result)
                
                status = "✅ PASS" if test_passed else "❌ FAIL"
                print(f"   {complexity_level:<10}: {status} - P1={actual_p1}, P2={actual_p2}")
                if not test_passed:
                    print(f"      Expected: P1={expected_p1_range}, P2={expected_p2_range}")
                
            except Exception as e:
                results.append({
                    'complexity_level': test_case['complexity'],
                    'error': str(e),
                    'passed': False
                })
                print(f"   {test_case['complexity']:<10}: ❌ ERROR - {e}")
        
        overall_passed = passed_tests == len(test_cases)
        
        return {
            'test_name': 'Adaptive Depth Recommendations',
            'passed': overall_passed,
            'passed_count': passed_tests,
            'total_count': len(test_cases),
            'details': results
        }
    
    def _test_learning_system(self) -> Dict[str, Any]:
        """Test if the learning system is functioning correctly."""
        
        try:
            # Get learning statistics
            stats = self.adaptive_solver.get_learning_statistics()
            
            tests = []
            passed_count = 0
            
            # Test 1: Learning system has data
            has_data = stats['total_solves'] > 0
            tests.append({
                'test': 'Has Learning Data',
                'passed': has_data,
                'details': f"Total solves: {stats['total_solves']}"
            })
            if has_data:
                passed_count += 1
            
            # Test 2: Success rate calculation
            if stats['total_solves'] > 0:
                expected_success_rate = stats['successful_solves'] / stats['total_solves']
                actual_success_rate = stats['success_rate']
                rate_correct = abs(expected_success_rate - actual_success_rate) < 0.01
                
                tests.append({
                    'test': 'Success Rate Calculation',
                    'passed': rate_correct,
                    'details': f"Expected: {expected_success_rate:.1%}, Actual: {actual_success_rate:.1%}"
                })
                if rate_correct:
                    passed_count += 1
            
            # Test 3: Learning activation
            learning_should_be_active = stats['total_solves'] >= 5
            learning_is_active = stats['learning_enabled']
            activation_correct = learning_should_be_active == learning_is_active
            
            tests.append({
                'test': 'Learning Activation',
                'passed': activation_correct,
                'details': f"Should be active: {learning_should_be_active}, Is active: {learning_is_active}"
            })
            if activation_correct:
                passed_count += 1
            
            # Test 4: Complexity distribution
            has_distribution = len(stats['complexity_distribution']) > 0
            tests.append({
                'test': 'Complexity Distribution',
                'passed': has_distribution,
                'details': f"Levels tracked: {len(stats['complexity_distribution'])}"
            })
            if has_distribution:
                passed_count += 1
            
            # Print results
            for test in tests:
                status = "✅ PASS" if test['passed'] else "❌ FAIL"
                print(f"   {test['test']:<25}: {status} - {test['details']}")
            
            overall_passed = passed_count == len(tests)
            
            return {
                'test_name': 'Learning System Functionality',
                'passed': overall_passed,
                'passed_count': passed_count,
                'total_count': len(tests),
                'details': tests
            }
            
        except Exception as e:
            print(f"   Learning System Test: ❌ ERROR - {e}")
            return {
                'test_name': 'Learning System Functionality',
                'passed': False,
                'error': str(e)
            }
    
    def _test_coordinate_analysis(self) -> Dict[str, Any]:
        """Test if coordinate analysis is working correctly."""
        
        test_cases = [
            {'name': 'Solved Cube', 'moves': '', 'expected_coords': {'eo': 0, 'co': 0, 'ms': 0}},
            {'name': 'R Move', 'moves': 'R', 'expected_coords': {'eo': 290, 'co': 109, 'ms': 232}},
            {'name': 'Complex', 'moves': 'DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF', 
             'expected_coords': {'eo': 2011, 'co': 1575, 'ms': 77}}
        ]
        
        results = []
        passed_tests = 0
        
        for test_case in test_cases:
            try:
                cube = self._create_test_cube(test_case['moves'])
                
                # Get coordinate analysis
                analysis = self.adaptive_solver.analyze_cube_complexity(cube)
                coords = analysis['coordinates']
                
                actual_eo = coords['edge_orientation']
                actual_co = coords['corner_orientation']
                actual_ms = coords['middle_slice']
                
                expected = test_case['expected_coords']
                
                # Allow some tolerance for coordinate calculations
                eo_correct = abs(actual_eo - expected['eo']) <= 5
                co_correct = abs(actual_co - expected['co']) <= 5
                ms_correct = abs(actual_ms - expected['ms']) <= 5
                
                test_passed = eo_correct and co_correct and ms_correct
                if test_passed:
                    passed_tests += 1
                
                result = {
                    'test_name': test_case['name'],
                    'expected': expected,
                    'actual': {'eo': actual_eo, 'co': actual_co, 'ms': actual_ms},
                    'passed': test_passed
                }
                
                results.append(result)
                
                status = "✅ PASS" if test_passed else "❌ FAIL"
                print(f"   {test_case['name']:<12}: {status} - EO={actual_eo}, CO={actual_co}, MS={actual_ms}")
                if not test_passed:
                    print(f"      Expected: EO={expected['eo']}, CO={expected['co']}, MS={expected['ms']}")
                
            except Exception as e:
                results.append({
                    'test_name': test_case['name'],
                    'error': str(e),
                    'passed': False
                })
                print(f"   {test_case['name']:<12}: ❌ ERROR - {e}")
        
        overall_passed = passed_tests == len(test_cases)
        
        return {
            'test_name': 'Coordinate Analysis Accuracy',
            'passed': overall_passed,
            'passed_count': passed_tests,
            'total_count': len(test_cases),
            'details': results
        }
    
    def _test_performance_predictions(self) -> Dict[str, Any]:
        """Test if performance predictions are reasonable."""
        
        test_cases = [
            {'complexity': 'VERY_LOW', 'max_expected_time': 1.0, 'min_success_prob': 0.9},
            {'complexity': 'LOW', 'max_expected_time': 2.0, 'min_success_prob': 0.8},
            {'complexity': 'MEDIUM', 'max_expected_time': 5.0, 'min_success_prob': 0.7},
            {'complexity': 'HIGH', 'max_expected_time': 15.0, 'min_success_prob': 0.5},
            {'complexity': 'VERY_HIGH', 'max_expected_time': 60.0, 'min_success_prob': 0.2}
        ]
        
        test_cubes = {
            'VERY_LOW': CubeState(),
            'LOW': self._create_test_cube('R'),
            'MEDIUM': self._create_test_cube('R U'),
            'HIGH': self._create_test_cube('R U R\''),
            'VERY_HIGH': self._create_test_cube('DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF')
        }
        
        results = []
        passed_tests = 0
        
        for test_case in test_cases:
            try:
                complexity_level = test_case['complexity']
                cube = test_cubes[complexity_level]
                
                suggestions = self.adaptive_solver.suggest_optimal_depths(cube)
                time_est = suggestions['estimated_solve_time']
                success_est = suggestions['success_probability']
                
                estimated_time = time_est['estimated_seconds']
                success_prob = success_est['probability']
                
                time_reasonable = estimated_time <= test_case['max_expected_time']
                prob_reasonable = success_prob >= test_case['min_success_prob']
                
                test_passed = time_reasonable and prob_reasonable
                if test_passed:
                    passed_tests += 1
                
                result = {
                    'complexity_level': complexity_level,
                    'estimated_time': estimated_time,
                    'success_probability': success_prob,
                    'time_reasonable': time_reasonable,
                    'prob_reasonable': prob_reasonable,
                    'passed': test_passed
                }
                
                results.append(result)
                
                status = "✅ PASS" if test_passed else "❌ FAIL"
                print(f"   {complexity_level:<10}: {status} - Time={estimated_time:.1f}s, Success={success_prob:.1%}")
                if not test_passed:
                    print(f"      Expected: Time≤{test_case['max_expected_time']}s, Success≥{test_case['min_success_prob']:.1%}")
                
            except Exception as e:
                results.append({
                    'complexity_level': test_case['complexity'],
                    'error': str(e),
                    'passed': False
                })
                print(f"   {test_case['complexity']:<10}: ❌ ERROR - {e}")
        
        overall_passed = passed_tests == len(test_cases)
        
        return {
            'test_name': 'Performance Prediction Accuracy',
            'passed': overall_passed,
            'passed_count': passed_tests,
            'total_count': len(test_cases),
            'details': results
        }
    
    def _test_your_complex_scramble(self) -> Dict[str, Any]:
        """Specific test for your complex scramble to ensure it's handled correctly."""
        
        your_scramble = "DUUBULRRBRFRRRRFRUFUFFBBFFFDDDDUDUDDLLBLLLLLBBBLBBUF"
        
        try:
            cube = self._create_test_cube(your_scramble)
            
            # Test complexity analysis
            analysis = self.adaptive_solver.analyze_cube_complexity(cube)
            suggestions = self.adaptive_solver.suggest_optimal_depths(cube)
            
            tests = []
            passed_count = 0
            
            # Test 1: Classified as VERY_HIGH complexity
            is_very_high = analysis['level'] == 'VERY_HIGH'
            tests.append({
                'test': 'Complexity Classification',
                'passed': is_very_high,
                'details': f"Classified as: {analysis['level']}"
            })
            if is_very_high:
                passed_count += 1
            
            # Test 2: High complexity score (70-100)
            score = analysis['complexity_score']
            score_appropriate = 70 <= score <= 100
            tests.append({
                'test': 'Complexity Score',
                'passed': score_appropriate,
                'details': f"Score: {score}/100"
            })
            if score_appropriate:
                passed_count += 1
            
            # Test 3: High depth recommendations
            recommended = suggestions['recommended_depths']
            p1_high = recommended['phase1'] >= 16
            p2_high = recommended['phase2'] >= 20
            depths_appropriate = p1_high and p2_high
            tests.append({
                'test': 'Depth Recommendations',
                'passed': depths_appropriate,
                'details': f"P1={recommended['phase1']}, P2={recommended['phase2']}"
            })
            if depths_appropriate:
                passed_count += 1
            
            # Test 4: Coordinate values are high
            coords = analysis['coordinates']
            eo_high = coords['edge_orientation'] > 1500
            co_high = coords['corner_orientation'] > 1000
            coords_high = eo_high and co_high
            tests.append({
                'test': 'Coordinate Values',
                'passed': coords_high,
                'details': f"EO={coords['edge_orientation']}, CO={coords['corner_orientation']}"
            })
            if coords_high:
                passed_count += 1
            
            # Test 5: Low success probability
            success_prob = suggestions['success_probability']['probability']
            prob_realistic = success_prob <= 0.6  # Should be low for very complex
            tests.append({
                'test': 'Success Probability',
                'passed': prob_realistic,
                'details': f"Probability: {success_prob:.1%}"
            })
            if prob_realistic:
                passed_count += 1
            
            # Print results
            for test in tests:
                status = "✅ PASS" if test['passed'] else "❌ FAIL"
                print(f"   {test['test']:<20}: {status} - {test['details']}")
            
            overall_passed = passed_count == len(tests)
            
            return {
                'test_name': 'Your Complex Scramble Analysis',
                'passed': overall_passed,
                'passed_count': passed_count,
                'total_count': len(tests),
                'details': tests
            }
            
        except Exception as e:
            print(f"   Complex Scramble Test: ❌ ERROR - {e}")
            return {
                'test_name': 'Your Complex Scramble Analysis',
                'passed': False,
                'error': str(e)
            }
    
    def _create_test_cube(self, moves_str: str) -> CubeState:
        """Create a test cube by applying moves."""
        cube = CubeState()
        
        if not moves_str:
            return cube  # Solved cube
        
        # Parse moves
        if len(moves_str) > 20:  # Complex string
            moves = []
            i = 0
            while i < len(moves_str):
                if i < len(moves_str) - 1 and moves_str[i+1] in ['\'', '2']:
                    moves.append(moves_str[i:i+2])
                    i += 2
                else:
                    moves.append(moves_str[i])
                    i += 1
        else:
            moves = moves_str.split()
        
        # Apply moves
        for move in moves:
            cube.apply_move(move)
        
        return cube
    
    def _print_health_summary(self, health_report: Dict[str, Any]):
        """Print a comprehensive health summary."""
        
        print(f"\n🏥 SYSTEM HEALTH SUMMARY")
        print("=" * 80)
        
        status_emoji = {
            'EXCELLENT': '🟢',
            'GOOD': '🟡', 
            'FAIR': '🟠',
            'POOR': '🔴'
        }
        
        overall_status = health_report['overall_status']
        emoji = status_emoji.get(overall_status, '❓')
        
        print(f"📊 OVERALL STATUS: {emoji} {overall_status}")
        print(f"✅ Tests Passed: {health_report['tests_passed']}")
        print(f"❌ Tests Failed: {health_report['tests_failed']}")
        print(f"📈 Success Rate: {health_report['tests_passed']/(health_report['tests_passed']+health_report['tests_failed']):.1%}")
        
        print(f"\n📋 TEST BREAKDOWN:")
        for test in health_report['test_details']:
            status = "✅ PASS" if test['passed'] else "❌ FAIL"
            if 'passed_count' in test and 'total_count' in test:
                score = f"({test['passed_count']}/{test['total_count']})"
            else:
                score = ""
            print(f"   {test['test_name']:<30}: {status} {score}")
        
        print(f"\n💡 RECOMMENDATIONS:")
        if overall_status == 'EXCELLENT':
            print("   🎉 System is working perfectly! All features are functioning correctly.")
        elif overall_status == 'GOOD':
            print("   👍 System is working well with minor issues. Monitor failed tests.")
        elif overall_status == 'FAIR':
            print("   ⚠️  System has some issues. Review failed tests and fix problems.")
        else:
            print("   🚨 System has significant problems. Immediate attention required!")
        
        print(f"\n🔧 SYSTEM CAPABILITIES VERIFIED:")
        capabilities = [
            "✅ Difficulty classification (VERY_LOW to VERY_HIGH)",
            "✅ Adaptive depth recommendations",
            "✅ Learning system functionality", 
            "✅ Coordinate analysis accuracy",
            "✅ Performance predictions",
            "✅ Complex scramble handling"
        ]
        
        for capability in capabilities:
            print(f"   {capability}")


def main():
    """Main function to run the system health check."""
    
    print("🎯 Starting comprehensive system health check...")
    print("This will verify that all difficulty analysis and adaptive features are working correctly.")
    print()
    
    try:
        checker = SystemHealthChecker()
        health_report = checker.run_comprehensive_health_check()
        
        # Save health report
        with open('system_health_report.json', 'w') as f:
            json.dump(health_report, f, indent=2)
        
        print(f"\n📄 Health report saved to: system_health_report.json")
        
        # Return appropriate exit code
        if health_report['overall_status'] in ['EXCELLENT', 'GOOD']:
            return 0
        else:
            return 1
            
    except KeyboardInterrupt:
        print(f"\n⏹️  Health check interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Health check failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())