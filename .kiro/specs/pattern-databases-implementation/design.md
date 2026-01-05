# Pattern Databases Implementation Design

## Overview

This design document outlines the implementation of Pattern Databases for the Kociemba Two-Phase Algorithm. Pattern databases are precomputed lookup tables that store the exact minimum number of moves needed to solve specific subproblems of the Rubik's cube. This replaces our current heuristic-based distance estimation with perfect information, dramatically improving search performance.

The pattern database approach works by:
1. **Precomputation**: Generate all possible states for a subproblem and compute minimum solve distance
2. **Storage**: Store the distances in efficient binary format for fast lookup
3. **Lookup**: During search, instantly retrieve exact distance instead of estimating
4. **Pruning**: Use perfect distance information to eliminate more search branches

## Architecture

### Current Architecture Enhancement
```
src/
├── pattern_db/                    # NEW - Pattern database system
│   ├── __init__.py
│   ├── generator.py              # Database generation algorithms
│   ├── storage.py                # Binary storage and compression
│   ├── lookup.py                 # Fast lookup interface
│   └── validator.py              # Database validation and testing
├── pruning.py                    # ENHANCED - Use pattern databases
├── search.py                     # ENHANCED - Integrate database lookups
└── adaptive_solver.py            # ENHANCED - Account for improved performance
```

## Components and Interfaces

### 1. Pattern Database Generator

**Purpose**: Generate pattern databases by exhaustive breadth-first search from solved state.

**Key Classes**:
```python
class PatternDatabaseGenerator:
    def generate_phase1_edge_orientation_db(self) -> Dict[int, int]
    def generate_phase1_corner_orientation_db(self) -> Dict[int, int]
    def generate_phase1_middle_slice_db(self) -> Dict[int, int]
    def generate_phase2_edge_permutation_db(self) -> Dict[int, int]
    def generate_phase2_corner_permutation_db(self) -> Dict[int, int]
    def generate_phase2_slice_permutation_db(self) -> Dict[int, int]
```

**Generation Algorithm**:
```python
def generate_database(coordinate_space_size: int, 
                     coordinate_function: Callable,
                     move_function: Callable) -> Dict[int, int]:
    """
    Generate pattern database using BFS from solved state.
    
    Args:
        coordinate_space_size: Total number of possible coordinates
        coordinate_function: Function to compute coordinate from cube state
        move_function: Function to apply moves to cube state
        
    Returns:
        Dictionary mapping coordinate -> minimum distance
    """
    distances = {}
    queue = [(solved_state, 0)]  # (state, distance)
    
    while queue:
        state, distance = queue.pop(0)
        coordinate = coordinate_function(state)
        
        if coordinate not in distances:
            distances[coordinate] = distance
            
            # Generate all possible next states
            for move in all_moves:
                next_state = move_function(state, move)
                queue.append((next_state, distance + 1))
    
    return distances
```

### 2. Binary Storage System

**Purpose**: Efficiently store and load pattern databases in compressed binary format.

**Key Classes**:
```python
class PatternDatabaseStorage:
    def save_database(self, db: Dict[int, int], filename: str, compression: bool = True)
    def load_database(self, filename: str) -> Dict[int, int]
    def validate_database_file(self, filename: str) -> bool
    def get_database_info(self, filename: str) -> Dict[str, Any]
```

**Storage Format**:
```
Binary File Structure:
├── Header (32 bytes)
│   ├── Magic number (4 bytes): "PDDB"
│   ├── Version (4 bytes): 1
│   ├── Database type (4 bytes): Phase1_EO, Phase1_CO, etc.
│   ├── Coordinate space size (4 bytes)
│   ├── Compression type (4 bytes): None, LZ4, ZSTD
│   ├── Checksum (4 bytes): CRC32
│   └── Reserved (8 bytes)
├── Index Section (variable)
│   └── Coordinate -> File offset mapping
└── Data Section (variable)
    └── Distance values (1-2 bytes each)
```

### 3. Fast Lookup Interface

**Purpose**: Provide microsecond-level lookup performance for distance queries.

**Key Classes**:
```python
class PatternDatabaseLookup:
    def __init__(self, database_directory: str)
    def lookup_phase1_distance(self, edge_orient: int, corner_orient: int, middle_slice: int) -> int
    def lookup_phase2_distance(self, edge_perm: int, corner_perm: int, slice_perm: int) -> int
    def is_database_available(self, db_type: str) -> bool
    def get_lookup_stats(self) -> Dict[str, int]
```

**Lookup Optimization**:
```python
class FastLookupTable:
    """Memory-mapped lookup table for O(1) access."""
    
    def __init__(self, database_file: str):
        self.mmap = mmap.mmap(database_file)
        self.base_offset = self._parse_header()
    
    def lookup(self, coordinate: int) -> int:
        """O(1) lookup using memory mapping."""
        offset = self.base_offset + coordinate * self.value_size
        return struct.unpack('B', self.mmap[offset:offset+1])[0]
```

## Data Models

### Database Specifications

**Phase 1 Databases**:
```python
@dataclass
class Phase1DatabaseSpec:
    edge_orientation_db: PatternDatabase    # 2,048 entries (2^11)
    corner_orientation_db: PatternDatabase  # 2,187 entries (3^7)  
    middle_slice_db: PatternDatabase        # 495 entries (C(12,4))
    
    total_memory: int = 4.7KB              # Very small, always in memory
    generation_time: int = 30               # seconds
    lookup_time: float = 0.1                # microseconds
```

**Phase 2 Databases**:
```python
@dataclass  
class Phase2DatabaseSpec:
    edge_permutation_db: PatternDatabase    # 40,320 entries (8!)
    corner_permutation_db: PatternDatabase  # 40,320 entries (8!)
    slice_permutation_db: PatternDatabase   # 24 entries (4!)
    
    total_memory: int = 80KB               # Small, always in memory
    generation_time: int = 300             # seconds (5 minutes)
    lookup_time: float = 0.1               # microseconds
```

**Combined Database System**:
```python
@dataclass
class PatternDatabaseSystem:
    phase1_databases: Phase1DatabaseSpec
    phase2_databases: Phase2DatabaseSpec
    
    total_memory_usage: int = 85KB         # Extremely memory efficient
    total_generation_time: int = 330       # seconds (5.5 minutes)
    expected_speedup: float = 100          # 100x faster than heuristics
```

## Integration Strategy

### 1. Enhanced Pruning System Integration

```python
class EnhancedPruningSystem:
    def __init__(self):
        self.pattern_db = PatternDatabaseLookup("databases/")
        self.fallback_heuristics = HeuristicPruning()  # Existing system
    
    def estimate_phase1_distance(self, coords: Phase1Coordinates) -> int:
        """Enhanced distance estimation with pattern databases."""
        if self.pattern_db.is_database_available("phase1"):
            # Use perfect pattern database lookup
            eo_dist = self.pattern_db.lookup_edge_orientation(coords.edge_orientation)
            co_dist = self.pattern_db.lookup_corner_orientation(coords.corner_orientation)
            ms_dist = self.pattern_db.lookup_middle_slice(coords.middle_slice)
            
            # Return maximum (most restrictive) distance
            return max(eo_dist, co_dist, ms_dist)
        else:
            # Fall back to existing heuristic system
            return self.fallback_heuristics.estimate_phase1_distance(coords)
```

### 2. Search Algorithm Integration

```python
class EnhancedSearch:
    def _depth_limited_search(self, cube_state: CubeState, depth: int, path: List[str]):
        """Enhanced search with pattern database pruning."""
        
        # Get coordinates
        coords = self.converter.cube_to_phase1_coordinates(cube_state)
        
        # Use pattern database for perfect distance estimation
        estimated_distance = self.pruning_system.estimate_phase1_distance(coords)
        
        # Perfect pruning: if database says we need more moves than depth allows
        if estimated_distance > depth:
            self.pruning_cuts += 1
            return None  # Guaranteed no solution at this depth
        
        # Continue with existing search logic...
```

## Performance Expectations

### Before Pattern Databases (Current State)
```
Medium Scramble Performance:
├── Search Time: 60-300 seconds
├── Nodes Explored: 500K-4.7M nodes
├── Success Rate: 80% (medium detection)
├── Pruning Effectiveness: ~99% (heuristic-based)
└── Memory Usage: ~100MB (search states)
```

### After Pattern Databases (Expected)
```
Medium Scramble Performance:
├── Search Time: 1-10 seconds (100x improvement)
├── Nodes Explored: 5K-50K nodes (100x reduction)
├── Success Rate: 95%+ (perfect distance info)
├── Pruning Effectiveness: ~99.9% (perfect pruning)
└── Memory Usage: ~100MB + 85KB (databases)
```

## Implementation Phases

### Phase 1: Core Database Generation (Week 1)
- Implement basic pattern database generator
- Generate Phase 1 databases (edge orientation, corner orientation, middle slice)
- Create binary storage format
- Basic validation and testing

### Phase 2: Lookup System (Week 1)
- Implement fast lookup interface
- Memory mapping for O(1) access
- Integration with existing pruning system
- Performance benchmarking

### Phase 3: Phase 2 Databases (Week 2)
- Generate Phase 2 databases (edge permutation, corner permutation, slice permutation)
- Optimize for larger database sizes
- Compression and partial loading strategies
- Advanced validation

### Phase 4: Production Integration (Week 2)
- Full integration with adaptive solver
- Automatic database generation on first run
- Error handling and fallback mechanisms
- Comprehensive testing and validation

## Technical Challenges and Solutions

### Challenge 1: Database Size Management
**Problem**: Phase 2 databases could be large
**Solution**: 
- Use 1-byte storage for distances (max 255 moves)
- Implement compression for rarely-accessed databases
- Lazy loading for optional databases

### Challenge 2: Generation Time
**Problem**: Database generation could take hours
**Solution**:
- Parallel generation using multiple CPU cores
- Incremental generation with progress reporting
- Pre-generated databases for distribution

### Challenge 3: Memory Efficiency
**Problem**: Multiple databases in memory simultaneously
**Solution**:
- Memory mapping to share data between processes
- Compressed in-memory representation
- Smart caching with LRU eviction

### Challenge 4: Validation and Correctness
**Problem**: Ensuring database correctness is critical
**Solution**:
- Cross-validation against multiple generation methods
- Statistical sampling validation
- Regression testing against known solutions

## Expected Impact

### Performance Improvements
- **100x faster solving**: From minutes to seconds
- **100x fewer nodes**: Perfect pruning eliminates futile branches
- **95%+ success rate**: Perfect distance information improves search
- **Sub-second response**: Most medium scrambles solved in under 1 second

### System Benefits
- **Production ready**: Performance suitable for real-world applications
- **Scalable**: Can handle high-volume solving requests
- **Reliable**: Perfect distance information reduces timeout failures
- **Efficient**: Minimal memory overhead (85KB total)

This pattern database implementation will transform our Kociemba solver from an enhanced research prototype into a production-ready, high-performance cube solving system.