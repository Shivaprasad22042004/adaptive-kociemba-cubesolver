# Kociemba Cube Solver API Documentation

## Overview

The Kociemba Cube Solver is a comprehensive implementation of the Kociemba two-phase algorithm for solving 3x3 Rubik's cubes. This documentation provides detailed information about the API, usage patterns, and examples.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Core Classes](#core-classes)
3. [Data Structures](#data-structures)
4. [Usage Examples](#usage-examples)
5. [Error Handling](#error-handling)
6. [Performance Considerations](#performance-considerations)
7. [CLI Reference](#cli-reference)

## Quick Start

```python
from src.solver import KociembaSolver
from src.cube_state import CubeState

# Create solver instance
solver = KociembaSolver()

# Create and scramble a cube
cube = CubeState()
cube.apply_move("R")
cube.apply_move("U")
cube.apply_move("R'")
cube.apply_move("U'")

# Solve the cube
result = solver.solve(cube)

if result.success:
    print(f"Solution: {' '.join(result.solution)}")
    print(f"Total moves: {result.total_moves}")
    print(f"Solve time: {result.solve_time:.3f}s")
else:
    print(f"Solve failed: {result.error_message}")
```

## Core Classes

### KociembaSolver

The main solver class that coordinates Phase 1 and Phase 2 searches.

#### Constructor

```python
solver = KociembaSolver()
```

Creates a new solver instance with default settings.

#### Methods

##### solve(cube_state, max_phase1_depth=12, max_phase2_depth=18)

Solves a scrambled cube using the Kociemba two-phase algorithm.

**Parameters:**
- `cube_state` (CubeState): The scrambled cube to solve
- `max_phase1_depth` (int, optional): Maximum search depth for Phase 1 (default: 12)
- `max_phase2_depth` (int, optional): Maximum search depth for Phase 2 (default: 18)

**Returns:**
- `SolverResult`: Comprehensive result containing solution and statistics

**Example:**
```python
result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=15)
```

##### is_valid_cube(cube_state)

Validates that a cube state is physically possible and solvable.

**Parameters:**
- `cube_state` (CubeState): Cube state to validate

**Returns:**
- `bool`: True if valid and solvable, False otherwise

**Example:**
```python
if solver.is_valid_cube(cube):
    result = solver.solve(cube)
```

##### get_solution_stats()

Returns comprehensive solver statistics.

**Returns:**
- `Dict[str, Any]`: Dictionary containing performance statistics

**Example:**
```python
stats = solver.get_solution_stats()
print(f"Success rate: {stats['success_rate_percent']}%")
print(f"Average solve time: {stats['average_solve_time']:.3f}s")
```

### CubeState

Represents the state of a 3x3 Rubik's cube.

#### Constructor

```python
cube = CubeState()  # Creates solved cube
```

#### Methods

##### apply_move(move)

Applies a single move to the cube.

**Parameters:**
- `move` (str): Move in standard notation (R, U, F, etc.)

**Example:**
```python
cube.apply_move("R")
cube.apply_move("U'")
cube.apply_move("R2")
```

##### is_solved()

Checks if the cube is in solved state.

**Returns:**
- `bool`: True if solved, False otherwise

##### copy()

Creates a copy of the cube state.

**Returns:**
- `CubeState`: New cube instance with same state

##### validate()

Validates the cube state for physical consistency.

**Returns:**
- `bool`: True if valid, False otherwise

##### create_scrambled_cube(length, seed=None)

Static method to create a randomly scrambled cube.

**Parameters:**
- `length` (int): Number of random moves to apply
- `seed` (int, optional): Random seed for reproducible scrambles

**Returns:**
- `Tuple[CubeState, List[str]]`: Scrambled cube and list of moves applied

**Example:**
```python
cube, moves = CubeState.create_scrambled_cube(15, seed=42)
print(f"Scramble: {' '.join(moves)}")
```

## Data Structures

### SolverResult

Comprehensive result of a solve operation.

**Attributes:**
- `solution` (List[str]): Complete move sequence
- `phase1_solution` (List[str]): Phase 1 moves only
- `phase2_solution` (List[str]): Phase 2 moves only
- `total_moves` (int): Total number of moves
- `phase1_depth` (int): Phase 1 search depth
- `phase2_depth` (int): Phase 2 search depth
- `solve_time` (float): Total solve time in seconds
- `phase1_time` (float): Phase 1 solve time in seconds
- `phase2_time` (float): Phase 2 solve time in seconds
- `nodes_searched` (int): Total search nodes explored
- `is_optimal` (bool): Whether solution is considered optimal
- `success` (bool): Whether solve was successful
- `error_message` (Optional[str]): Error message if failed

### SearchResult

Result of a single phase search operation.

**Attributes:**
- `solution` (List[str]): Move sequence for this phase
- `depth` (int): Search depth where solution was found
- `nodes_searched` (int): Number of nodes explored
- `time_taken` (float): Time taken for search in seconds
- `phase` (int): Phase number (1 or 2)

## Usage Examples

### Basic Solving

```python
from src.solver import KociembaSolver
from src.cube_state import CubeState

solver = KociembaSolver()

# Solve a specific scramble
cube = CubeState()
scramble = ["R", "U", "R'", "U'", "F", "R", "F'"]
for move in scramble:
    cube.apply_move(move)

result = solver.solve(cube)
if result.success:
    print(f"Scramble: {' '.join(scramble)}")
    print(f"Solution: {' '.join(result.solution)}")
    print(f"Moves: {result.total_moves}")
```

### Batch Processing

```python
import time

solver = KociembaSolver()
scrambles = [
    ["R", "U", "R'", "U'"],
    ["F", "R", "U'", "R'", "F'"],
    ["R", "U", "R'", "F", "R", "F'"]
]

results = []
for i, scramble in enumerate(scrambles):
    cube = CubeState()
    for move in scramble:
        cube.apply_move(move)
    
    result = solver.solve(cube)
    results.append(result)
    
    print(f"Scramble {i+1}: {result.total_moves} moves, {result.solve_time:.3f}s")

# Get overall statistics
stats = solver.get_solution_stats()
print(f"\\nOverall success rate: {stats['success_rate_percent']}%")
```

### Performance Testing

```python
import random

solver = KociembaSolver()
test_count = 50
successful = 0
total_time = 0

for i in range(test_count):
    # Generate random scramble
    cube, scramble = CubeState.create_scrambled_cube(15, seed=i)
    
    # Solve with time limit
    start_time = time.time()
    result = solver.solve(cube, max_phase1_depth=10, max_phase2_depth=12)
    solve_time = time.time() - start_time
    
    total_time += solve_time
    
    if result.success:
        successful += 1
        print(f"Test {i+1}: ✅ {result.total_moves} moves ({solve_time:.3f}s)")
    else:
        print(f"Test {i+1}: ❌ Failed ({solve_time:.3f}s)")

print(f"\\nResults: {successful}/{test_count} successful ({successful/test_count*100:.1f}%)")
print(f"Average time: {total_time/test_count:.3f}s")
```

## Error Handling

The solver uses comprehensive error handling and never raises exceptions from the main solve method. All errors are captured in the `SolverResult.error_message` field.

### Common Error Scenarios

1. **Invalid Cube State**
   ```python
   result = solver.solve(invalid_cube)
   if not result.success:
       print(f"Error: {result.error_message}")
       # Output: "Invalid cube state: cube is not solvable"
   ```

2. **Search Timeout**
   ```python
   result = solver.solve(difficult_cube, max_phase1_depth=5)
   if not result.success:
       print(f"Error: {result.error_message}")
       # Output: "Phase 1 failed: No solution found within 5 moves"
   ```

3. **Verification Failure**
   ```python
   # Rare case where solution doesn't actually solve the cube
   if not result.success and "verification failed" in result.error_message:
       print("Internal solver error - please report this bug")
   ```

### Best Practices

1. **Always check success flag**
   ```python
   result = solver.solve(cube)
   if result.success:
       # Use result.solution
       pass
   else:
       # Handle error using result.error_message
       pass
   ```

2. **Validate cubes before solving**
   ```python
   if solver.is_valid_cube(cube):
       result = solver.solve(cube)
   else:
       print("Invalid cube state")
   ```

3. **Use appropriate depth limits**
   ```python
   # For quick results, use lower limits
   result = solver.solve(cube, max_phase1_depth=8, max_phase2_depth=10)
   
   # For guaranteed solutions, use higher limits
   result = solver.solve(cube, max_phase1_depth=15, max_phase2_depth=20)
   ```

## Performance Considerations

### Search Depth Limits

- **Phase 1**: Typically solved in ≤12 moves. Higher limits increase solve time exponentially.
- **Phase 2**: Typically solved in ≤18 moves. Can go up to 20+ for difficult cases.

### Memory Usage

- The solver uses caching for coordinate transitions
- Memory usage grows with the number of unique positions encountered
- Cache is automatically managed and has reasonable size limits

### Optimization Tips

1. **Use appropriate depth limits for your use case**
2. **Reuse solver instances to benefit from caching**
3. **Validate cubes before solving to avoid unnecessary work**
4. **Monitor solve times and adjust limits accordingly**

## CLI Reference

The solver includes a comprehensive command-line interface.

### Basic Commands

```bash
# Solve a specific scramble
python -m src.cli solve "R U R' U'"

# Interactive mode
python -m src.cli interactive

# Run benchmarks
python -m src.cli benchmark --count 20

# Validate cube state
python -m src.cli validate "R U R' U'"
```

### Advanced Options

```bash
# Solve with custom depth limits
python -m src.cli solve "R U R' U'" --phase1-depth 10 --phase2-depth 15

# Verbose output
python -m src.cli solve "R U R' U'" --verbose

# JSON output for programmatic use
python -m src.cli solve "R U R' U'" --json

# Custom benchmark parameters
python -m src.cli benchmark --count 50 --length 20 --phase1-depth 8
```

### Interactive Mode Commands

When in interactive mode, you can use these commands:

- `help` or `h`: Show help information
- `stats`: Show solver statistics
- `quit`, `exit`, or `q`: Exit the program
- Any scramble sequence: Solve the scramble

## Move Notation

The solver uses standard Rubik's cube notation:

- **Face turns**: R, L, U, D, F, B (90° clockwise)
- **Inverse turns**: R', L', U', D', F', B' (90° counterclockwise)
- **Double turns**: R2, L2, U2, D2, F2, B2 (180°)

### Examples

- `R U R' U'`: Right, Up, Right inverse, Up inverse
- `F R U' R' F'`: Front, Right, Up inverse, Right inverse, Front inverse
- `R2 D2 F2`: Right double, Down double, Front double

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure you're running from the project root directory
   - Use `python -m src.cli` instead of direct script execution

2. **Slow Solving**
   - Reduce depth limits for faster results
   - Check if cube state is valid before solving

3. **Memory Issues**
   - Create new solver instances periodically for long-running applications
   - Monitor memory usage during batch processing

### Getting Help

- Check the error message in `SolverResult.error_message`
- Use verbose mode in CLI for detailed output
- Validate cube states before solving
- Report bugs with minimal reproduction cases

## Version Information

This documentation is for the Kociemba Cube Solver implementation. The solver implements the standard Kociemba two-phase algorithm with modern optimizations and comprehensive error handling.