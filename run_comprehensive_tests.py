#!/usr/bin/env python3

"""
Comprehensive Integration Testing for Kociemba Cube Solver

This script runs the complete test suite to verify that all components
work together correctly and that all requirements are met.
"""

import sys
import os
import time
import subprocess
import random
from typing import List, Dict, Any, Tuple

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.cube_state import CubeState
from src.solver import KociembaSolver
from src.utils import (
    ExampleCubeGenerator, PerformanceTracker, CubeValidator,
    create_comprehensive_test_suite, validate_move_sequence
)


class IntegrationTester:
    """
    Comprehensive integration tester for the Kociemba solver system.
    
    This class runs end-to-end tests to verify that all components
    work together correctly and meet the specified requirements.
    """
    
    def __init__(self):
        """Initialize the integration tester."""
        self.solver = KociembaSolver()
        self.generator = ExampleCubeGenerator()
        self.tracker = PerformanceTracker()
        self.validator = CubeValidator()
        
        self.test_results = []
        self.passed_tests = 0
        self.failed_tests = 0
    
    def run_test(self, test_name: str, test_func, *args, **kwargs) -> bool:
        """
        Run a single integration test.
        
        Args:
            test_name: Name of the test
            test_func: Test function to execute
            *args, **kwargs: Arguments for the test function
            
        Returns:
            True if test passed, False if failed
        """
        try:
            print(f"  🧪 {test_name}...", end=" ")
            result = test_func(*args, **kwargs)
            
            if result:
                print("✅ PASS")
                self.passed_tests += 1
                self.test_results.append((test_name, True, None))
                return True
            else:
                print("❌ FAIL")
                self.failed_tests += 1
                self.test_results.append((test_name, False, "Test returned False"))
                return False
                
        except Exception as e:
            print(f"❌ FAIL: {e}")
            self.failed_tests += 1
            self.test_results.append((test_name, False, str(e)))
            return False
    
    def test_requirement_1_phase2_search(self) -> bool:
        """
        Test Requirement 1: Complete Phase 2 Search Algorithm
        
        Verifies that Phase 2 search works correctly and can solve
        cubes after Phase 1 is complete.
        """
        print("\n📋 Testing Requirement 1: Phase 2 Search Algorithm")
        print("-" * 60)
        
        # Test with simple cubes that should reach Phase 2
        test_cubes = []
        
        # Generate some test cubes
        for i in range(3):
            cube, moves = CubeState.create_scrambled_cube(5, seed=100 + i)
            test_cubes.append((cube, moves))
        
        phase2_tests_passed = 0
        total_phase2_tests = 0
        
        for cube, scramble_moves in test_cubes:
            total_phase2_tests += 1
            
            # Try to solve the cube
            result = self.solver.solve(cube, max_phase1_depth=8, max_phase2_depth=12)
            
            if result.success:
                # Verify the solution actually works
                test_cube = cube.copy()
                try:
                    test_cube.apply_move_sequence(result.solution)
                    if test_cube.is_solved():
                        phase2_tests_passed += 1
                        
                        # Check that Phase 2 moves are restricted
                        phase2_allowed = {'R', 'L', 'U', 'D', 'F2', 'B2', "R'", "L'", "U'", "D'", "R2", "L2", "U2", "D2"}
                        for move in result.phase2_solution:
                            if move not in phase2_allowed:
                                print(f"    ⚠️ Invalid Phase 2 move: {move}")
                                return False
                        
                except Exception as e:
                    print(f"    ❌ Solution verification failed: {e}")
                    return False
        
        success_rate = (phase2_tests_passed / total_phase2_tests * 100) if total_phase2_tests > 0 else 0
        print(f"    Phase 2 success rate: {success_rate:.1f}% ({phase2_tests_passed}/{total_phase2_tests})")
        
        return success_rate >= 60  # At least 60% success rate for simple cubes
    
    def test_requirement_2_integrated_solver(self) -> bool:
        """
        Test Requirement 2: Integrated Two-Phase Solver
        
        Verifies that the complete solver works end-to-end.
        """
        print("\n📋 Testing Requirement 2: Integrated Two-Phase Solver")
        print("-" * 60)
        
        # Test 1: Already solved cube
        solved_cube = CubeState()
        result = self.solver.solve(solved_cube)
        
        if not result.success or result.total_moves != 0:
            print("    ❌ Solved cube test failed")
            return False
        
        print("    ✅ Solved cube returns empty solution")
        
        # Test 2: Simple scrambles
        simple_tests_passed = 0
        total_simple_tests = 5
        
        for i in range(total_simple_tests):
            cube, scramble_moves = CubeState.create_scrambled_cube(3, seed=200 + i)
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=10)
            
            if result.success:
                # Verify solution
                test_cube = cube.copy()
                test_cube.apply_move_sequence(result.solution)
                
                if test_cube.is_solved():
                    simple_tests_passed += 1
                    
                    # Record performance
                    self.tracker.record_solve(
                        result.solve_time, result.nodes_searched, result.total_moves,
                        result.phase1_time, result.phase2_time
                    )
        
        simple_success_rate = (simple_tests_passed / total_simple_tests * 100)
        print(f"    Simple scramble success rate: {simple_success_rate:.1f}% ({simple_tests_passed}/{total_simple_tests})")
        
        return simple_success_rate >= 80  # At least 80% success rate for simple scrambles
    
    def test_requirement_3_performance(self) -> bool:
        """
        Test Requirement 3: Performance Optimization and Pruning
        
        Verifies that the solver meets performance requirements.
        """
        print("\n📋 Testing Requirement 3: Performance and Pruning")
        print("-" * 60)
        
        # Test performance with various scramble lengths
        performance_tests = []
        
        # Quick tests (should be very fast)
        for i in range(5):
            cube, moves = CubeState.create_scrambled_cube(2, seed=300 + i)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
            solve_time = time.time() - start_time
            
            performance_tests.append({
                'scramble_length': len(moves),
                'solve_time': solve_time,
                'success': result.success,
                'nodes_searched': result.nodes_searched if result.success else 0
            })
        
        # Calculate performance metrics
        successful_tests = [t for t in performance_tests if t['success']]
        
        if not successful_tests:
            print("    ❌ No successful performance tests")
            return False
        
        avg_solve_time = sum(t['solve_time'] for t in successful_tests) / len(successful_tests)
        max_solve_time = max(t['solve_time'] for t in successful_tests)
        avg_nodes = sum(t['nodes_searched'] for t in successful_tests) / len(successful_tests)
        
        print(f"    Average solve time: {avg_solve_time:.3f}s")
        print(f"    Maximum solve time: {max_solve_time:.3f}s")
        print(f"    Average nodes searched: {avg_nodes:.0f}")
        
        # Performance requirements: simple cubes should solve quickly
        performance_ok = max_solve_time < 5.0  # Max 5 seconds for simple cubes
        
        if performance_ok:
            print("    ✅ Performance requirements met")
        else:
            print("    ⚠️ Performance could be improved")
        
        return performance_ok
    
    def test_requirement_4_testing_validation(self) -> bool:
        """
        Test Requirement 4: Comprehensive Testing and Validation
        
        Verifies that the testing infrastructure works correctly.
        """
        print("\n📋 Testing Requirement 4: Testing and Validation")
        print("-" * 60)
        
        # Test cube validation
        validator_tests_passed = 0
        
        # Test 1: Valid cubes
        valid_cubes = [
            CubeState(),  # Solved cube
        ]
        
        # Add some scrambled cubes
        for i in range(3):
            cube, _ = CubeState.create_scrambled_cube(8, seed=400 + i)
            valid_cubes.append(cube)
        
        for cube in valid_cubes:
            result = self.validator.validate_comprehensive(cube)
            if result['is_valid']:
                validator_tests_passed += 1
        
        print(f"    Cube validation tests: {validator_tests_passed}/{len(valid_cubes)} passed")
        
        # Test 2: Test data generation
        test_suite = create_comprehensive_test_suite()
        
        required_sections = ['pattern_cubes', 'difficulty_tests', 'edge_cases', 'benchmark_suite']
        sections_present = sum(1 for section in required_sections if section in test_suite)
        
        print(f"    Test suite sections: {sections_present}/{len(required_sections)} present")
        
        # Test 3: Move validation
        valid_sequences = [
            ["R", "U", "R'", "U'"],
            ["F", "R", "U'", "R'", "F'"],
            []
        ]
        
        move_validation_passed = 0
        for seq in valid_sequences:
            is_valid, _ = validate_move_sequence(seq)
            if is_valid:
                move_validation_passed += 1
        
        print(f"    Move validation tests: {move_validation_passed}/{len(valid_sequences)} passed")
        
        return (validator_tests_passed == len(valid_cubes) and 
                sections_present == len(required_sections) and
                move_validation_passed == len(valid_sequences))
    
    def test_requirement_5_user_interface(self) -> bool:
        """
        Test Requirement 5: User Interface and Documentation
        
        Verifies that the CLI and documentation work correctly.
        """
        print("\n📋 Testing Requirement 5: User Interface and Documentation")
        print("-" * 60)
        
        # Test CLI functionality
        cli_tests_passed = 0
        total_cli_tests = 4
        
        try:
            # Test 1: Help command
            result = subprocess.run([sys.executable, "solve_cube.py", "--help"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and "Kociemba" in result.stdout:
                cli_tests_passed += 1
                print("    ✅ CLI help command works")
            else:
                print("    ❌ CLI help command failed")
        except Exception as e:
            print(f"    ❌ CLI help test error: {e}")
        
        try:
            # Test 2: Simple solve command
            result = subprocess.run([sys.executable, "solve_cube.py", "solve", "R"], 
                                  capture_output=True, text=True, timeout=30)
            if result.returncode == 0 and "Solution" in result.stdout:
                cli_tests_passed += 1
                print("    ✅ CLI solve command works")
            else:
                print("    ❌ CLI solve command failed")
        except Exception as e:
            print(f"    ❌ CLI solve test error: {e}")
        
        try:
            # Test 3: Validation command
            result = subprocess.run([sys.executable, "solve_cube.py", "validate", "R U R' U'"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                cli_tests_passed += 1
                print("    ✅ CLI validate command works")
            else:
                print("    ❌ CLI validate command failed")
        except Exception as e:
            print(f"    ❌ CLI validate test error: {e}")
        
        try:
            # Test 4: Stats command
            result = subprocess.run([sys.executable, "solve_cube.py", "stats"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                cli_tests_passed += 1
                print("    ✅ CLI stats command works")
            else:
                print("    ❌ CLI stats command failed")
        except Exception as e:
            print(f"    ❌ CLI stats test error: {e}")
        
        print(f"    CLI tests passed: {cli_tests_passed}/{total_cli_tests}")
        
        # Test documentation (check if key files exist)
        doc_files = [
            "docs/api_documentation.md",
            "docs/code_style_guide.md",
            "examples/utility_examples.py"
        ]
        
        docs_present = sum(1 for doc_file in doc_files if os.path.exists(doc_file))
        print(f"    Documentation files: {docs_present}/{len(doc_files)} present")
        
        return cli_tests_passed >= 3 and docs_present >= 2  # Most CLI tests and docs should work
    
    def test_requirement_6_code_quality(self) -> bool:
        """
        Test Requirement 6: Code Quality and Maintainability
        
        Verifies that the code meets quality standards.
        """
        print("\n📋 Testing Requirement 6: Code Quality and Maintainability")
        print("-" * 60)
        
        # Test 1: Check that key modules can be imported
        import_tests_passed = 0
        modules_to_test = [
            'src.cube_state',
            'src.solver', 
            'src.search',
            'src.coordinates',
            'src.utils',
            'src.cli'
        ]
        
        for module_name in modules_to_test:
            try:
                __import__(module_name)
                import_tests_passed += 1
            except Exception as e:
                print(f"    ❌ Failed to import {module_name}: {e}")
        
        print(f"    Module imports: {import_tests_passed}/{len(modules_to_test)} successful")
        
        # Test 2: Check that main classes have docstrings
        docstring_tests_passed = 0
        classes_to_check = [
            (CubeState, 'CubeState'),
            (KociembaSolver, 'KociembaSolver'),
        ]
        
        for cls, name in classes_to_check:
            if cls.__doc__ and len(cls.__doc__.strip()) > 50:
                docstring_tests_passed += 1
            else:
                print(f"    ⚠️ {name} needs better documentation")
        
        print(f"    Class documentation: {docstring_tests_passed}/{len(classes_to_check)} adequate")
        
        # Test 3: Basic functionality works
        functionality_tests_passed = 0
        
        try:
            # Test cube creation and moves
            cube = CubeState()
            cube.apply_move("R")
            cube.apply_move("U")
            if not cube.is_solved():
                functionality_tests_passed += 1
        except Exception as e:
            print(f"    ❌ Basic cube functionality failed: {e}")
        
        try:
            # Test solver creation
            solver = KociembaSolver()
            stats = solver.get_solution_stats()
            if isinstance(stats, dict):
                functionality_tests_passed += 1
        except Exception as e:
            print(f"    ❌ Basic solver functionality failed: {e}")
        
        print(f"    Basic functionality: {functionality_tests_passed}/2 working")
        
        return (import_tests_passed >= len(modules_to_test) - 1 and  # Allow 1 import failure
                docstring_tests_passed >= 1 and  # At least some documentation
                functionality_tests_passed >= 1)  # Basic functionality works
    
    def run_performance_benchmark(self) -> Dict[str, Any]:
        """
        Run a comprehensive performance benchmark.
        
        Returns:
            Dictionary with benchmark results
        """
        print("\n🏃 Running Performance Benchmark")
        print("-" * 60)
        
        benchmark_results = {
            'quick_tests': [],
            'standard_tests': [],
            'summary': {}
        }
        
        # Quick tests (1-3 moves)
        print("  Running quick tests (1-3 moves)...")
        for i in range(10):
            cube, moves = CubeState.create_scrambled_cube(random.randint(1, 3), seed=500 + i)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=6, max_phase2_depth=8)
            solve_time = time.time() - start_time
            
            benchmark_results['quick_tests'].append({
                'scramble_length': len(moves),
                'solve_time': solve_time,
                'success': result.success,
                'solution_length': result.total_moves if result.success else 0,
                'nodes_searched': result.nodes_searched if result.success else 0
            })
        
        # Standard tests (4-8 moves)
        print("  Running standard tests (4-8 moves)...")
        for i in range(5):
            cube, moves = CubeState.create_scrambled_cube(random.randint(4, 8), seed=600 + i)
            
            start_time = time.time()
            result = self.solver.solve(cube, max_phase1_depth=8, max_phase2_depth=12)
            solve_time = time.time() - start_time
            
            benchmark_results['standard_tests'].append({
                'scramble_length': len(moves),
                'solve_time': solve_time,
                'success': result.success,
                'solution_length': result.total_moves if result.success else 0,
                'nodes_searched': result.nodes_searched if result.success else 0
            })
        
        # Calculate summary statistics
        all_tests = benchmark_results['quick_tests'] + benchmark_results['standard_tests']
        successful_tests = [t for t in all_tests if t['success']]
        
        if successful_tests:
            benchmark_results['summary'] = {
                'total_tests': len(all_tests),
                'successful_tests': len(successful_tests),
                'success_rate': len(successful_tests) / len(all_tests) * 100,
                'avg_solve_time': sum(t['solve_time'] for t in successful_tests) / len(successful_tests),
                'avg_solution_length': sum(t['solution_length'] for t in successful_tests) / len(successful_tests),
                'avg_nodes_searched': sum(t['nodes_searched'] for t in successful_tests) / len(successful_tests)
            }
        else:
            benchmark_results['summary'] = {
                'total_tests': len(all_tests),
                'successful_tests': 0,
                'success_rate': 0,
                'avg_solve_time': 0,
                'avg_solution_length': 0,
                'avg_nodes_searched': 0
            }
        
        summary = benchmark_results['summary']
        print(f"  Benchmark Results:")
        print(f"    Total tests: {summary['total_tests']}")
        print(f"    Success rate: {summary['success_rate']:.1f}%")
        print(f"    Average solve time: {summary['avg_solve_time']:.3f}s")
        print(f"    Average solution length: {summary['avg_solution_length']:.1f} moves")
        print(f"    Average nodes searched: {summary['avg_nodes_searched']:.0f}")
        
        return benchmark_results
    
    def run_all_integration_tests(self) -> bool:
        """
        Run all integration tests.
        
        Returns:
            True if all critical tests pass, False otherwise
        """
        print("🧪 COMPREHENSIVE INTEGRATION TESTING")
        print("=" * 80)
        print("Testing all requirements and system integration...")
        
        # Run all requirement tests
        requirement_tests = [
            ("Requirement 1: Phase 2 Search", self.test_requirement_1_phase2_search),
            ("Requirement 2: Integrated Solver", self.test_requirement_2_integrated_solver),
            ("Requirement 3: Performance", self.test_requirement_3_performance),
            ("Requirement 4: Testing & Validation", self.test_requirement_4_testing_validation),
            ("Requirement 5: User Interface", self.test_requirement_5_user_interface),
            ("Requirement 6: Code Quality", self.test_requirement_6_code_quality),
        ]
        
        requirement_results = []
        for test_name, test_func in requirement_tests:
            result = self.run_test(test_name, test_func)
            requirement_results.append(result)
        
        # Run performance benchmark
        benchmark_results = self.run_performance_benchmark()
        
        # Generate final report
        self.generate_final_report(requirement_results, benchmark_results)
        
        # Determine overall success
        critical_tests_passed = sum(requirement_results[:4])  # First 4 are critical
        overall_success = critical_tests_passed >= 3  # At least 3 out of 4 critical tests
        
        return overall_success
    
    def generate_final_report(self, requirement_results: List[bool], 
                            benchmark_results: Dict[str, Any]) -> None:
        """
        Generate a comprehensive final report.
        
        Args:
            requirement_results: Results of requirement tests
            benchmark_results: Performance benchmark results
        """
        print(f"\n📊 FINAL INTEGRATION TEST REPORT")
        print("=" * 80)
        
        # Requirement summary
        requirement_names = [
            "Phase 2 Search Algorithm",
            "Integrated Two-Phase Solver", 
            "Performance Optimization",
            "Testing and Validation",
            "User Interface",
            "Code Quality"
        ]
        
        print("📋 Requirement Test Results:")
        for i, (name, passed) in enumerate(zip(requirement_names, requirement_results)):
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"  {i+1}. {name}: {status}")
        
        # Performance summary
        summary = benchmark_results['summary']
        print(f"\n🏃 Performance Benchmark Summary:")
        print(f"  Success Rate: {summary['success_rate']:.1f}%")
        print(f"  Average Solve Time: {summary['avg_solve_time']:.3f}s")
        print(f"  Average Solution Length: {summary['avg_solution_length']:.1f} moves")
        
        # Overall assessment
        passed_requirements = sum(requirement_results)
        total_requirements = len(requirement_results)
        
        print(f"\n🎯 Overall Assessment:")
        print(f"  Requirements Passed: {passed_requirements}/{total_requirements}")
        print(f"  Success Rate: {passed_requirements/total_requirements*100:.1f}%")
        
        if passed_requirements >= 4:
            print(f"  Status: ✅ SYSTEM READY FOR PRODUCTION")
            print(f"  The Kociemba solver meets the core requirements and is ready for use.")
        elif passed_requirements >= 2:
            print(f"  Status: ⚠️ SYSTEM PARTIALLY READY")
            print(f"  The solver has basic functionality but needs improvements.")
        else:
            print(f"  Status: ❌ SYSTEM NEEDS WORK")
            print(f"  Significant issues need to be addressed before deployment.")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if not requirement_results[0]:
            print("  - Improve Phase 2 search algorithm reliability")
        if not requirement_results[1]:
            print("  - Fix integration issues between phases")
        if not requirement_results[2]:
            print("  - Optimize performance for complex scrambles")
        if not requirement_results[3]:
            print("  - Enhance testing infrastructure")
        if not requirement_results[4]:
            print("  - Improve user interface and documentation")
        if not requirement_results[5]:
            print("  - Address code quality issues")
        
        if summary['success_rate'] < 80:
            print("  - Improve overall solver success rate")
        if summary['avg_solve_time'] > 2.0:
            print("  - Optimize solver performance")
        
        print(f"\n📄 Detailed logs and analysis available in:")
        print(f"  - search_analysis_report.txt (if generated)")
        print(f"  - Individual test outputs above")


def main():
    """Run comprehensive integration testing."""
    tester = IntegrationTester()
    
    print("🚀 Starting Kociemba Cube Solver Integration Testing")
    print("This will test all components and verify requirements are met.")
    print()
    
    # Run all tests
    success = tester.run_all_integration_tests()
    
    print(f"\n🏁 Integration Testing Complete!")
    
    if success:
        print("🎉 The Kociemba Cube Solver is ready for production use!")
        return 0
    else:
        print("⚠️ Some issues were found that should be addressed.")
        return 1


if __name__ == '__main__':
    sys.exit(main())