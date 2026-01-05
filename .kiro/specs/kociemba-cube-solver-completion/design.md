# Design Document

## Overview

This design document outlines the completion of the Kociemba Two-Phase Rubik's Cube Solver. The existing codebase provides a solid foundation with Phase 1 search working, comprehensive coordinate systems, and move table infrastructure. The primary focus is implementing Phase 2 search, integrating both phases into a complete solver, and adding performance optimizations and user interfaces.

The Kociemba algorithm works by splitting cube solving into two phases:
- **Phase 1**: Orient all edges and corners, get middle slice edges to middle slice (EO=0, CO=0, MS=0)
- **Phase 2**: Permute all pieces to final positions using restricted moves (EP=0, CP=0, SP=0)

## Architecture

### Current Architecture (Existing)
```
src/
├── cube_state.py          # ✅ Complete - Cube representation and moves
├── coordinates.py         # ✅ Complete - Phase 1 & 2 coordinate calculations  
├── move_parser.py         # ✅ Complete - Move notation parsing
├── move_tables.py         # ✅ Complete - Coordinate transition calculations
├── move_tables_simple.py  # ✅ Complete - Simplified move table implementation
└── search.py              # 🔄 Partial - Phase 1 complete, Phase 2 missing
```

### Enhanced Architecture (To Be Implemented)
```
src/
├── search.py              # Enhanced with Phase 2 search
├── solver.py              # NEW - Main solver interface
├── pruning.py             # NEW - Advanced pruning tables
├── cli.py                 # NEW - Command-line interface
└── utils.py               # NEW - Utility functions
```

## Components and Interfaces

### 1. Phase2Search Class (New Implementation)

**Purpose**: Implement Phase 2 search algorithm that operates within the G1 subgroup.

**Key Methods**:
```python
class Phase2Search:
    def __init__(self):
        # Initialize with Phase 2 allowed moves only
        self.allowed_moves = ['R', 'R'', 'R2', 'L', 'L'', 'L2', 
                             'U', 'U'', 'U2', 'D', 'D'', 'D2', 'F2', 'B2']
    
    def search(self, cube_state: CubeState, max_depth: int = 18) -> Optional[SearchResult]
    def _depth_limited_search(self, cube_state: CubeState, depth: int, path: List[str]) -> Optional[List[str]]
    def _is_phase2_solved(self, coords: Phase2Coordinates) -> bool
    def _estimate_phase2_distance(self, coords: Phase2Coordinates) -> int
```

**Design Decisions**:
- Uses iterative deepening like Phase 1 for optimal solutions
- Restricts moves to preserve Phase 1 properties
- Maximum depth of 18 moves (Phase 2 typically needs ≤18 moves)
- Implements similar pruning strategies as Phase 1

### 2. KociembaSolver Class (New Implementation)

**Purpose**: Main solver interface that coordinates both phases and provides the public API.

**Key Methods**:
```python
class KociembaSolver:
    def solve(self, cube_state: CubeState, max_phase1_depth: int = 12, 
              max_phase2_depth: int = 18) -> Optional[SolverResult]
    def solve_from_string(self, cube_string: str) -> Optional[SolverResult]
    def is_valid_cube(self, cube_state: CubeState) -> bool
    def get_solution_stats(self) -> Dict[str, Any]
```

**Integration Strategy**:
1. Validate input cube state
2. Execute Phase 1 search
3. If Phase 1 succeeds, execute Phase 2 search on resulting state
4. Combine solutions and verify complete solution
5. Return comprehensive result with statistics

### 3. Enhanced Pruning System

**Purpose**: Improve search performance through better pruning heuristics.

**Components**:
- **Distance Estimators**: Better heuristics for minimum moves needed
- **Move Ordering**: Try more promising moves first
- **Symmetry Detection**: Avoid exploring equivalent positions
- **Cache Optimization**: Improve hit rates and memory usage

**Implementation**:
```python
class PruningSystem:
    def estimate_phase1_distance(self, coords: Phase1Coordinates) -> int
    def estimate_phase2_distance(self, coords: Phase2Coordinates) -> int
    def order_moves(self, current_state: CubeState, available_moves: List[str]) -> List[str]
    def is_redundant_position(self, coords: Any, move_history: List[str]) -> bool
```

### 4. Command-Line Interface

**Purpose**: Provide user-friendly access to the solver functionality.

**Features**:
- Interactive cube input (face-by-face or scramble sequence)
- Solution display with move count and timing
- Validation of cube states
- Example usage and help system

**Interface Design**:
```bash
# Solve from scramble sequence
python -m src.cli solve --scramble "R U R' U' F R F'"

# Solve from cube state description
python -m src.cli solve --interactive

# Validate cube state
python -m src.cli validate --cube-state "..."

# Performance testing
python -m src.cli benchmark --count 100
```

## Data Models

### SolverResult (New)
```python
@dataclass
class SolverResult:
    solution: List[str]           # Complete move sequence
    phase1_solution: List[str]    # Phase 1 moves only
    phase2_solution: List[str]    # Phase 2 moves only
    total_moves: int              # Total move count
    phase1_depth: int             # Phase 1 search depth
    phase2_depth: int             # Phase 2 search depth
    solve_time: float             # Total solving time
    phase1_time: float            # Phase 1 solving time
    phase2_time: float            # Phase 2 solving time
    nodes_searched: int           # Total nodes explored
    is_optimal: bool              # Whether solution is optimal
```

### Enhanced SearchResult
```python
@dataclass
class SearchResult:
    solution: List[str]
    depth: int
    nodes_searched: int
    time_taken: float
    phase: int
    pruning_effectiveness: float  # NEW - Pruning statistics
    cache_hit_rate: float         # NEW - Cache performance
```

## Error Handling

### Input Validation
- **Invalid Cube States**: Check for impossible configurations (wrong sticker counts, unsolvable states)
- **Invalid Moves**: Validate move notation before processing
- **Malformed Input**: Handle parsing errors gracefully

### Search Failures
- **Phase 1 Timeout**: Return partial results with diagnostic information
- **Phase 2 Timeout**: Provide Phase 1 solution with failure reason
- **Memory Limits**: Implement cache size limits and cleanup

### Recovery Strategies
- **Fallback Depths**: Automatically increase search depth on failure
- **Alternative Algorithms**: Switch to different search strategies if needed
- **Graceful Degradation**: Return best partial solution found

## Testing Strategy

### Unit Testing
- **Coordinate Calculations**: Test all coordinate conversions with known values
- **Move Applications**: Verify all 18 moves work correctly
- **Search Algorithms**: Test both phases with various cube states
- **Edge Cases**: Test solved cubes, impossible states, malformed input

### Integration Testing
- **End-to-End Solving**: Test complete solving pipeline
- **Performance Testing**: Measure solving times for various scramble lengths
- **Stress Testing**: Test with many random scrambles
- **Regression Testing**: Ensure existing functionality remains working

### Test Data
- **Known Solutions**: Use cubes with predetermined optimal solutions
- **Benchmark Scrambles**: Standard test cases from cubing community
- **Edge Cases**: Superflip, checkerboard patterns, worst-case scenarios
- **Random Scrambles**: Generated test cases with various difficulties

## Performance Considerations

### Search Optimization
- **Iterative Deepening**: Find shortest solutions first
- **Pruning Tables**: Pre-compute distance estimates for common positions
- **Move Ordering**: Try more effective moves first
- **Symmetry Reduction**: Avoid exploring equivalent positions

### Memory Management
- **Cache Size Limits**: Prevent unlimited memory growth
- **Garbage Collection**: Clean up unused search states
- **Coordinate Compression**: Use efficient data structures
- **Table Precomputation**: Balance memory vs. computation time

### Scalability
- **Parallel Search**: Potential for multi-threaded search (future enhancement)
- **Progressive Deepening**: Provide intermediate results
- **Timeout Handling**: Graceful handling of long searches
- **Resource Monitoring**: Track memory and CPU usage

## Security and Validation

### Input Sanitization
- **Move Validation**: Ensure only valid moves are processed
- **State Validation**: Check cube states are physically possible
- **String Parsing**: Safely handle user input without code injection
- **Resource Limits**: Prevent denial-of-service through excessive computation

### Data Integrity
- **Solution Verification**: Always verify solutions work correctly
- **Coordinate Consistency**: Ensure coordinate calculations are deterministic
- **State Preservation**: Maintain original cube state during solving
- **Error Propagation**: Clear error reporting without information leakage

## Future Enhancements

### Algorithm Improvements
- **Advanced Pruning**: Implement pattern databases for better pruning
- **Symmetry Exploitation**: Use cube symmetries to reduce search space
- **Alternative Algorithms**: Support for other solving methods (CFOP, Roux)
- **Optimal Solving**: Guarantee optimal solutions within reasonable time

### User Experience
- **GUI Interface**: Graphical cube input and visualization
- **Mobile Support**: Adapt interface for mobile devices
- **Solution Animation**: Show step-by-step solving process
- **Learning Mode**: Explain why each move is chosen

### Performance
- **Parallel Processing**: Multi-threaded search implementation
- **GPU Acceleration**: Use GPU for coordinate calculations
- **Distributed Solving**: Network-based solving for complex cases
- **Real-time Solving**: Sub-second solving for competition use