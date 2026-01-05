#!/usr/bin/env python3

"""
Code Quality Validation for Kociemba Cube Solver

This script validates code quality, documentation, and adherence to best practices
across the entire Kociemba cube solver codebase.
"""

import sys
import os
import ast
import inspect
from typing import List, Dict, Any, Tuple

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


class CodeQualityValidator:
    """
    Comprehensive code quality validator for the Kociemba solver.
    
    This class checks various aspects of code quality including:
    - Documentation completeness
    - Type hints usage
    - Code structure and organization
    - Error handling patterns
    - Best practices adherence
    """
    
    def __init__(self):
        """Initialize the code quality validator."""
        self.issues = []
        self.warnings = []
        self.passed_checks = 0
        self.total_checks = 0
    
    def validate_module_documentation(self, module_path: str) -> Dict[str, Any]:
        """
        Validate documentation quality for a Python module.
        
        Args:
            module_path: Path to the Python module file
            
        Returns:
            Dictionary with documentation analysis results
        """
        try:
            with open(module_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Check module docstring
            module_docstring = ast.get_docstring(tree)
            has_module_doc = module_docstring is not None and len(module_docstring.strip()) > 20
            
            # Find all classes and functions
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            
            # Check class documentation
            documented_classes = 0
            for cls in classes:
                if ast.get_docstring(cls) and len(ast.get_docstring(cls).strip()) > 20:
                    documented_classes += 1
            
            # Check function documentation
            documented_functions = 0
            public_functions = [f for f in functions if not f.name.startswith('_')]
            for func in public_functions:
                if ast.get_docstring(func) and len(ast.get_docstring(func).strip()) > 20:
                    documented_functions += 1
            
            # Check type hints
            functions_with_hints = 0
            for func in functions:
                has_return_hint = func.returns is not None
                has_arg_hints = any(arg.annotation is not None for arg in func.args.args)
                if has_return_hint or has_arg_hints:
                    functions_with_hints += 1
            
            return {
                'module_path': module_path,
                'has_module_docstring': has_module_doc,
                'total_classes': len(classes),
                'documented_classes': documented_classes,
                'total_functions': len(functions),
                'public_functions': len(public_functions),
                'documented_functions': documented_functions,
                'functions_with_type_hints': functions_with_hints,
                'class_doc_rate': documented_classes / len(classes) * 100 if classes else 100,
                'function_doc_rate': documented_functions / len(public_functions) * 100 if public_functions else 100,
                'type_hint_rate': functions_with_hints / len(functions) * 100 if functions else 100
            }
            
        except Exception as e:
            return {
                'module_path': module_path,
                'error': str(e),
                'has_module_docstring': False,
                'total_classes': 0,
                'documented_classes': 0,
                'total_functions': 0,
                'public_functions': 0,
                'documented_functions': 0,
                'functions_with_type_hints': 0,
                'class_doc_rate': 0,
                'function_doc_rate': 0,
                'type_hint_rate': 0
            }
    
    def validate_import_structure(self) -> Dict[str, Any]:
        """
        Validate the import structure and dependencies.
        
        Returns:
            Dictionary with import analysis results
        """
        modules_to_check = [
            'src/cube_state.py',
            'src/solver.py',
            'src/search.py',
            'src/coordinates.py',
            'src/utils.py',
            'src/cli.py',
            'src/pruning.py'
        ]
        
        import_results = {
            'successful_imports': 0,
            'failed_imports': 0,
            'import_details': []
        }
        
        for module_path in modules_to_check:
            if not os.path.exists(module_path):
                import_results['import_details'].append({
                    'module': module_path,
                    'status': 'missing',
                    'error': 'File does not exist'
                })
                import_results['failed_imports'] += 1
                continue
            
            try:
                # Convert path to module name
                module_name = module_path.replace('/', '.').replace('.py', '')
                __import__(module_name)
                
                import_results['import_details'].append({
                    'module': module_path,
                    'status': 'success',
                    'error': None
                })
                import_results['successful_imports'] += 1
                
            except Exception as e:
                import_results['import_details'].append({
                    'module': module_path,
                    'status': 'failed',
                    'error': str(e)
                })
                import_results['failed_imports'] += 1
        
        return import_results
    
    def validate_error_handling(self) -> Dict[str, Any]:
        """
        Validate error handling patterns across the codebase.
        
        Returns:
            Dictionary with error handling analysis
        """
        try:
            # Test basic error handling in key components
            from src.cube_state import CubeState
            from src.solver import KociembaSolver
            from src.utils import validate_move_sequence
            
            error_handling_tests = []
            
            # Test 1: Invalid move handling
            try:
                cube = CubeState()
                cube.apply_move("INVALID")
                error_handling_tests.append({
                    'test': 'Invalid move handling',
                    'status': 'failed',
                    'reason': 'Should have raised an exception'
                })
            except Exception:
                error_handling_tests.append({
                    'test': 'Invalid move handling',
                    'status': 'passed',
                    'reason': 'Correctly raised exception for invalid move'
                })
            
            # Test 2: Move sequence validation
            is_valid, error = validate_move_sequence(["INVALID"])
            if not is_valid and error:
                error_handling_tests.append({
                    'test': 'Move sequence validation',
                    'status': 'passed',
                    'reason': 'Correctly identified invalid move sequence'
                })
            else:
                error_handling_tests.append({
                    'test': 'Move sequence validation',
                    'status': 'failed',
                    'reason': 'Did not properly validate move sequence'
                })
            
            # Test 3: Solver error handling
            solver = KociembaSolver()
            # Test with invalid cube (this should be handled gracefully)
            try:
                import numpy as np
                invalid_state = np.ones((6, 9), dtype=np.int8) * 10  # Invalid colors
                invalid_cube = CubeState(invalid_state)
                result = solver.solve(invalid_cube)
                
                if not result.success and result.error_message:
                    error_handling_tests.append({
                        'test': 'Solver invalid cube handling',
                        'status': 'passed',
                        'reason': 'Correctly handled invalid cube state'
                    })
                else:
                    error_handling_tests.append({
                        'test': 'Solver invalid cube handling',
                        'status': 'failed',
                        'reason': 'Did not properly handle invalid cube state'
                    })
            except Exception as e:
                error_handling_tests.append({
                    'test': 'Solver invalid cube handling',
                    'status': 'failed',
                    'reason': f'Unexpected exception: {e}'
                })
            
            passed_tests = sum(1 for test in error_handling_tests if test['status'] == 'passed')
            
            return {
                'total_tests': len(error_handling_tests),
                'passed_tests': passed_tests,
                'success_rate': passed_tests / len(error_handling_tests) * 100,
                'test_details': error_handling_tests
            }
            
        except Exception as e:
            return {
                'error': f'Error during error handling validation: {e}',
                'total_tests': 0,
                'passed_tests': 0,
                'success_rate': 0,
                'test_details': []
            }
    
    def validate_performance_patterns(self) -> Dict[str, Any]:
        """
        Validate performance-related code patterns.
        
        Returns:
            Dictionary with performance analysis
        """
        performance_checks = []
        
        try:
            # Check if caching is implemented
            from src.search import SearchEngine
            
            engine = SearchEngine()
            if hasattr(engine, 'cache') or 'cache' in str(type(engine)):
                performance_checks.append({
                    'check': 'Caching implementation',
                    'status': 'passed',
                    'details': 'Search engine appears to have caching'
                })
            else:
                performance_checks.append({
                    'check': 'Caching implementation',
                    'status': 'warning',
                    'details': 'No obvious caching implementation found'
                })
            
            # Check if pruning is implemented
            try:
                from src.pruning import PruningSystem
                performance_checks.append({
                    'check': 'Pruning system',
                    'status': 'passed',
                    'details': 'Pruning system module exists'
                })
            except ImportError:
                performance_checks.append({
                    'check': 'Pruning system',
                    'status': 'failed',
                    'details': 'Pruning system module not found'
                })
            
            # Check if performance monitoring exists
            from src.utils import PerformanceTracker
            tracker = PerformanceTracker()
            if hasattr(tracker, 'record_solve'):
                performance_checks.append({
                    'check': 'Performance monitoring',
                    'status': 'passed',
                    'details': 'Performance tracking capabilities exist'
                })
            else:
                performance_checks.append({
                    'check': 'Performance monitoring',
                    'status': 'failed',
                    'details': 'Performance tracking not properly implemented'
                })
            
        except Exception as e:
            performance_checks.append({
                'check': 'Performance validation',
                'status': 'error',
                'details': f'Error during validation: {e}'
            })
        
        passed_checks = sum(1 for check in performance_checks if check['status'] == 'passed')
        
        return {
            'total_checks': len(performance_checks),
            'passed_checks': passed_checks,
            'success_rate': passed_checks / len(performance_checks) * 100 if performance_checks else 0,
            'check_details': performance_checks
        }
    
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """
        Run comprehensive code quality validation.
        
        Returns:
            Dictionary with complete validation results
        """
        print("🔍 COMPREHENSIVE CODE QUALITY VALIDATION")
        print("=" * 70)
        
        validation_results = {
            'documentation': {},
            'imports': {},
            'error_handling': {},
            'performance': {},
            'summary': {}
        }
        
        # 1. Documentation validation
        print("\n📚 Validating Documentation Quality...")
        
        modules_to_check = [
            'src/cube_state.py',
            'src/solver.py', 
            'src/search.py',
            'src/coordinates.py',
            'src/utils.py',
            'src/cli.py'
        ]
        
        doc_results = []
        for module_path in modules_to_check:
            if os.path.exists(module_path):
                result = self.validate_module_documentation(module_path)
                doc_results.append(result)
                
                print(f"  {os.path.basename(module_path)}:")
                print(f"    Module docstring: {'✅' if result['has_module_docstring'] else '❌'}")
                print(f"    Class documentation: {result['class_doc_rate']:.1f}% ({result['documented_classes']}/{result['total_classes']})")
                print(f"    Function documentation: {result['function_doc_rate']:.1f}% ({result['documented_functions']}/{result['public_functions']})")
                print(f"    Type hints: {result['type_hint_rate']:.1f}% ({result['functions_with_type_hints']}/{result['total_functions']})")
        
        validation_results['documentation'] = {
            'modules_checked': len(doc_results),
            'module_results': doc_results,
            'avg_class_doc_rate': sum(r['class_doc_rate'] for r in doc_results) / len(doc_results) if doc_results else 0,
            'avg_function_doc_rate': sum(r['function_doc_rate'] for r in doc_results) / len(doc_results) if doc_results else 0,
            'avg_type_hint_rate': sum(r['type_hint_rate'] for r in doc_results) / len(doc_results) if doc_results else 0
        }
        
        # 2. Import structure validation
        print(f"\n📦 Validating Import Structure...")
        
        import_results = self.validate_import_structure()
        validation_results['imports'] = import_results
        
        print(f"  Successful imports: {import_results['successful_imports']}")
        print(f"  Failed imports: {import_results['failed_imports']}")
        
        for detail in import_results['import_details']:
            status_icon = "✅" if detail['status'] == 'success' else "❌"
            print(f"    {status_icon} {detail['module']}")
            if detail['error']:
                print(f"      Error: {detail['error']}")
        
        # 3. Error handling validation
        print(f"\n🛡️ Validating Error Handling...")
        
        error_results = self.validate_error_handling()
        validation_results['error_handling'] = error_results
        
        if 'error' not in error_results:
            print(f"  Error handling tests: {error_results['passed_tests']}/{error_results['total_tests']} passed")
            print(f"  Success rate: {error_results['success_rate']:.1f}%")
            
            for test in error_results['test_details']:
                status_icon = "✅" if test['status'] == 'passed' else "❌"
                print(f"    {status_icon} {test['test']}: {test['reason']}")
        else:
            print(f"  ❌ Error during validation: {error_results['error']}")
        
        # 4. Performance patterns validation
        print(f"\n⚡ Validating Performance Patterns...")
        
        perf_results = self.validate_performance_patterns()
        validation_results['performance'] = perf_results
        
        print(f"  Performance checks: {perf_results['passed_checks']}/{perf_results['total_checks']} passed")
        print(f"  Success rate: {perf_results['success_rate']:.1f}%")
        
        for check in perf_results['check_details']:
            if check['status'] == 'passed':
                icon = "✅"
            elif check['status'] == 'warning':
                icon = "⚠️"
            else:
                icon = "❌"
            print(f"    {icon} {check['check']}: {check['details']}")
        
        # 5. Generate summary
        doc_score = validation_results['documentation']['avg_function_doc_rate']
        import_score = (import_results['successful_imports'] / 
                       (import_results['successful_imports'] + import_results['failed_imports']) * 100
                       if (import_results['successful_imports'] + import_results['failed_imports']) > 0 else 0)
        error_score = error_results.get('success_rate', 0)
        perf_score = perf_results['success_rate']
        
        overall_score = (doc_score + import_score + error_score + perf_score) / 4
        
        validation_results['summary'] = {
            'documentation_score': doc_score,
            'import_score': import_score,
            'error_handling_score': error_score,
            'performance_score': perf_score,
            'overall_score': overall_score
        }
        
        # Print summary
        print(f"\n📊 CODE QUALITY SUMMARY")
        print("=" * 40)
        print(f"Documentation Quality: {doc_score:.1f}%")
        print(f"Import Structure: {import_score:.1f}%")
        print(f"Error Handling: {error_score:.1f}%")
        print(f"Performance Patterns: {perf_score:.1f}%")
        print(f"Overall Quality Score: {overall_score:.1f}%")
        
        if overall_score >= 80:
            print(f"\n🎉 EXCELLENT CODE QUALITY!")
            print("The codebase meets high quality standards.")
        elif overall_score >= 60:
            print(f"\n✅ GOOD CODE QUALITY")
            print("The codebase is well-structured with room for improvement.")
        elif overall_score >= 40:
            print(f"\n⚠️ MODERATE CODE QUALITY")
            print("The codebase needs improvements in several areas.")
        else:
            print(f"\n❌ POOR CODE QUALITY")
            print("Significant improvements needed across multiple areas.")
        
        return validation_results


def main():
    """Run comprehensive code quality validation."""
    validator = CodeQualityValidator()
    results = validator.run_comprehensive_validation()
    
    # Determine exit code based on overall quality
    overall_score = results['summary']['overall_score']
    
    if overall_score >= 60:
        print(f"\n🎯 Code quality validation PASSED")
        return 0
    else:
        print(f"\n⚠️ Code quality validation needs attention")
        return 1


if __name__ == '__main__':
    sys.exit(main())