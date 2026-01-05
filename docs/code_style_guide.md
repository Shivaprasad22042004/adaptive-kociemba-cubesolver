# Code Style Guide for Kociemba Cube Solver

## Overview

This document outlines the coding standards and best practices used in the Kociemba Cube Solver project. Following these guidelines ensures consistency, maintainability, and readability across the codebase.

## Table of Contents

1. [General Principles](#general-principles)
2. [Python Style Guidelines](#python-style-guidelines)
3. [Documentation Standards](#documentation-standards)
4. [Type Hints](#type-hints)
5. [Error Handling](#error-handling)
6. [Testing Standards](#testing-standards)
7. [Performance Considerations](#performance-considerations)

## General Principles

### Code Quality Priorities

1. **Correctness**: Code must work correctly for all valid inputs
2. **Readability**: Code should be self-documenting and easy to understand
3. **Maintainability**: Code should be easy to modify and extend
4. **Performance**: Code should be efficient but not at the expense of clarity
5. **Testability**: Code should be designed to be easily testable

### Design Principles

- **Single Responsibility**: Each class and method should have one clear purpose
- **Open/Closed**: Open for extension, closed for modification
- **Dependency Inversion**: Depend on abstractions, not concretions
- **Don't Repeat Yourself (DRY)**: Avoid code duplication
- **Keep It Simple (KISS)**: Prefer simple solutions over complex ones

## Python Style Guidelines

### PEP 8 Compliance

We follow [PEP 8](https://pep8.org/) with the following specific guidelines:

#### Line Length
- Maximum line length: 100 characters (slightly longer than PEP 8's 79 for readability)
- Break long lines at logical points
- Use parentheses for line continuation when possible

```python
# Good
result = solver.solve(
    cube_state, 
    max_phase1_depth=12, 
    max_phase2_depth=18
)

# Avoid
result = solver.solve(cube_state, max_phase1_depth=12, max_phase2_depth=18, verbose=True, timeout=30)
```

#### Naming Conventions

- **Classes**: PascalCase (`KociembaSolver`, `SearchResult`)
- **Functions/Methods**: snake_case (`solve_cube`, `get_statistics`)
- **Variables**: snake_case (`cube_state`, `max_depth`)
- **Constants**: UPPER_SNAKE_CASE (`MAX_SEARCH_DEPTH`, `DEFAULT_TIMEOUT`)
- **Private methods**: Leading underscore (`_calculate_distance`, `_validate_input`)

#### Import Organization

```python
# Standard library imports
import time
import sys
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

# Third-party imports
# (none in this project currently)

# Local imports
from src.cube_state import CubeState
from src.coordinates import CoordinateConverter
```

### Code Structure

#### Class Organization

```python
class ExampleClass:
    """Class docstring."""
    
    # Class variables
    DEFAULT_VALUE = 10
    
    def __init__(self, param: int) -> None:
        """Constructor docstring."""
        # Instance variables
        self.param = param
        self._private_var = 0
    
    # Public methods
    def public_method(self) -> int:
        """Public method docstring."""
        return self._private_method()
    
    # Private methods
    def _private_method(self) -> int:
        """Private method docstring."""
        return self.param * 2
    
    # Special methods last
    def __str__(self) -> str:
        return f"ExampleClass(param={self.param})"
```

#### Method Organization

1. Constructor (`__init__`)
2. Public methods (alphabetically ordered)
3. Private methods (alphabetically ordered)
4. Special methods (`__str__`, `__repr__`, etc.)

## Documentation Standards

### Docstring Format

We use Google-style docstrings for consistency:

```python
def solve_cube(cube_state: CubeState, max_depth: int = 12) -> SolverResult:
    """
    Solve a scrambled cube using the Kociemba algorithm.
    
    This method performs a complete two-phase solve of the provided cube state.
    It includes comprehensive error handling and returns detailed results.
    
    Args:
        cube_state: The scrambled cube to solve. Must be a valid, solvable cube.
        max_depth: Maximum search depth (default: 12). Higher values increase
                  solve time but improve success rate.
    
    Returns:
        SolverResult containing the solution and detailed statistics.
        The result includes timing information, move counts, and error details.
    
    Raises:
        ValueError: If cube_state is None or invalid.
        
    Example:
        >>> solver = KociembaSolver()
        >>> cube = CubeState()
        >>> cube.apply_move("R")
        >>> result = solver.solve_cube(cube)
        >>> if result.success:
        ...     print(f"Solution: {' '.join(result.solution)}")
    """
```

### Documentation Requirements

#### Classes
- Purpose and responsibility
- Key attributes and their meanings
- Usage examples
- Relationship to other classes

#### Methods
- Purpose and behavior
- All parameters with types and descriptions
- Return value with type and description
- Exceptions that may be raised
- Usage examples for complex methods
- Performance characteristics for critical methods

#### Modules
- Overview of module purpose
- List of main classes and functions
- Usage examples
- Dependencies and relationships

### Comments

#### When to Comment

- **Algorithm explanations**: Complex algorithms need step-by-step explanations
- **Business logic**: Why certain decisions were made
- **Performance optimizations**: Why specific optimizations were chosen
- **Workarounds**: Temporary fixes or unusual solutions

#### Comment Style

```python
# Single line comments use hash and space
# Multiple single-line comments for longer explanations

def complex_algorithm(data: List[int]) -> int:
    """Complex algorithm with detailed comments."""
    
    # Phase 1: Initialize data structures
    # We use a dictionary for O(1) lookups during the main loop
    lookup_table = {}
    
    # Phase 2: Main processing loop
    # This loop implements the core algorithm described in the paper
    # by Smith et al. (2020) - see references in docs/
    for item in data:
        # Check if we've seen this value before
        if item in lookup_table:
            # Handle duplicate case - this is the optimization
            # that reduces complexity from O(n²) to O(n)
            continue
        
        # Process new item
        lookup_table[item] = process_item(item)
    
    return sum(lookup_table.values())
```

## Type Hints

### Required Type Hints

All public methods and functions must have complete type hints:

```python
from typing import List, Optional, Dict, Any, Tuple, Union

def process_data(
    input_data: List[str], 
    options: Optional[Dict[str, Any]] = None
) -> Tuple[bool, Optional[str]]:
    """Process input data with optional configuration."""
    # Implementation here
    pass
```

### Complex Types

Use type aliases for complex types:

```python
from typing import List, Dict, Tuple

# Type aliases for clarity
MoveSequence = List[str]
CoordinateTuple = Tuple[int, int, int]
StatsDictionary = Dict[str, Union[int, float, str]]

def analyze_solution(moves: MoveSequence) -> StatsDictionary:
    """Analyze a move sequence and return statistics."""
    pass
```

### Generic Types

Use generics appropriately:

```python
from typing import TypeVar, Generic, List

T = TypeVar('T')

class SearchResult(Generic[T]):
    """Generic search result container."""
    
    def __init__(self, result: T, metadata: Dict[str, Any]) -> None:
        self.result = result
        self.metadata = metadata
```

## Error Handling

### Exception Hierarchy

```python
class KociembaError(Exception):
    """Base exception for Kociemba solver errors."""
    pass

class InvalidCubeError(KociembaError):
    """Raised when cube state is invalid or unsolvable."""
    pass

class SearchTimeoutError(KociembaError):
    """Raised when search exceeds time limit."""
    pass

class CoordinateError(KociembaError):
    """Raised when coordinate calculations fail."""
    pass
```

### Error Handling Patterns

#### Defensive Programming

```python
def solve_cube(cube_state: Optional[CubeState]) -> SolverResult:
    """Solve cube with comprehensive input validation."""
    
    # Input validation
    if cube_state is None:
        return SolverResult.create_error("Cube state cannot be None")
    
    if not isinstance(cube_state, CubeState):
        return SolverResult.create_error(
            f"Expected CubeState, got {type(cube_state).__name__}"
        )
    
    # Validation
    if not cube_state.validate():
        return SolverResult.create_error("Invalid cube state")
    
    # Main logic with error handling
    try:
        result = self._perform_solve(cube_state)
        return result
    except Exception as e:
        return SolverResult.create_error(f"Solve failed: {e}")
```

#### Result Objects vs Exceptions

For expected failures, use result objects:

```python
@dataclass
class SolverResult:
    success: bool
    solution: List[str]
    error_message: Optional[str]
    
    @classmethod
    def create_success(cls, solution: List[str]) -> 'SolverResult':
        return cls(success=True, solution=solution, error_message=None)
    
    @classmethod
    def create_error(cls, message: str) -> 'SolverResult':
        return cls(success=False, solution=[], error_message=message)
```

For unexpected failures, use exceptions:

```python
def calculate_coordinates(cube: CubeState) -> Coordinates:
    """Calculate coordinates - raises exception on failure."""
    if not cube.validate():
        raise InvalidCubeError("Cannot calculate coordinates for invalid cube")
    
    # Calculation logic that might raise other exceptions
    return coordinates
```

## Testing Standards

### Test Organization

```python
import unittest
from unittest.mock import Mock, patch
from src.solver import KociembaSolver
from src.cube_state import CubeState

class TestKociembaSolver(unittest.TestCase):
    """Test cases for KociembaSolver class."""
    
    def setUp(self) -> None:
        """Set up test fixtures."""
        self.solver = KociembaSolver()
        self.solved_cube = CubeState()
    
    def test_solve_solved_cube(self) -> None:
        """Test solving an already solved cube."""
        result = self.solver.solve(self.solved_cube)
        
        self.assertTrue(result.success)
        self.assertEqual(result.solution, [])
        self.assertEqual(result.total_moves, 0)
    
    def test_solve_invalid_cube(self) -> None:
        """Test solving an invalid cube state."""
        invalid_cube = Mock(spec=CubeState)
        invalid_cube.validate.return_value = False
        
        result = self.solver.solve(invalid_cube)
        
        self.assertFalse(result.success)
        self.assertIn("invalid", result.error_message.lower())
```

### Test Categories

1. **Unit Tests**: Test individual methods and classes
2. **Integration Tests**: Test component interactions
3. **Performance Tests**: Test performance characteristics
4. **Edge Case Tests**: Test boundary conditions and error cases

### Test Naming

- Test methods: `test_<method_name>_<scenario>`
- Test classes: `Test<ClassName>`
- Test files: `test_<module_name>.py`

## Performance Considerations

### Optimization Guidelines

1. **Profile First**: Use profiling to identify bottlenecks
2. **Algorithmic Improvements**: Focus on algorithm efficiency over micro-optimizations
3. **Caching**: Use caching for expensive computations
4. **Memory Management**: Be mindful of memory usage in long-running operations

### Performance Patterns

#### Caching

```python
from functools import lru_cache

class CoordinateCalculator:
    def __init__(self):
        self._cache = {}
    
    @lru_cache(maxsize=1000)
    def calculate_expensive_coordinate(self, state: str) -> int:
        """Calculate coordinate with caching."""
        # Expensive calculation here
        return result
```

#### Lazy Evaluation

```python
class SearchEngine:
    def __init__(self):
        self._move_tables = None
    
    @property
    def move_tables(self):
        """Lazy initialization of move tables."""
        if self._move_tables is None:
            self._move_tables = self._initialize_move_tables()
        return self._move_tables
```

### Memory Management

- Use generators for large datasets
- Clear caches periodically in long-running applications
- Monitor memory usage in performance-critical code
- Use appropriate data structures (sets for membership, dicts for lookups)

## Code Review Checklist

### Before Submitting Code

- [ ] All methods have type hints
- [ ] All public methods have docstrings
- [ ] Complex algorithms have explanatory comments
- [ ] Error handling is comprehensive
- [ ] Tests cover new functionality
- [ ] Performance impact has been considered
- [ ] Code follows naming conventions
- [ ] No obvious code duplication
- [ ] Imports are organized correctly
- [ ] Line length is within limits

### Review Criteria

1. **Correctness**: Does the code work as intended?
2. **Clarity**: Is the code easy to understand?
3. **Consistency**: Does it follow project conventions?
4. **Completeness**: Are edge cases handled?
5. **Performance**: Are there obvious performance issues?
6. **Testability**: Can the code be easily tested?

## Tools and Automation

### Recommended Tools

- **Type Checking**: mypy
- **Linting**: flake8 or pylint
- **Formatting**: black
- **Import Sorting**: isort
- **Testing**: pytest
- **Coverage**: coverage.py

### Pre-commit Configuration

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
        language_version: python3.8
  
  - repo: https://github.com/pycqa/isort
    rev: 5.10.1
    hooks:
      - id: isort
  
  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8
```

This style guide ensures consistency and quality across the Kociemba Cube Solver codebase. Following these guidelines will make the code more maintainable, readable, and professional.