# Kociemba Two-Phase Algorithm - Problem Definition

## The Problem We're Solving

**Goal**: Given any scrambled 3x3 Rubik's cube, find a sequence of moves to solve it in optimal or near-optimal number of moves.

**Constraints**:
- Must work for any valid cube state
- Should find solutions in reasonable time (seconds, not minutes)
- Should produce relatively short solutions (typically 20-25 moves)

## Why This Is Hard

1. **State Space**: A 3x3 cube has ~4.3 × 10^19 possible states
2. **Branching Factor**: From any state, there are 18 possible moves
3. **Optimal Solutions**: Can be up to 20 moves long (God's Number)
4. **Brute Force**: Would take far too long to search all possibilities

## Kociemba's Brilliant Solution: Two-Phase Approach

Instead of trying to solve the cube directly, Kociemba splits the problem into two phases:

### Phase 1: Reach the "Good" Subgroup
**Goal**: Transform any cube state into a state where:
- All edges are oriented correctly (no flipped edges)
- All corners are oriented correctly (no twisted corners)  
- The middle slice edges are in the middle slice (but can be permuted)

**Why This Helps**: This reduces the problem from ~4.3 × 10^19 states to ~1.98 × 10^10 states

### Phase 2: Solve Within the "Good" Subgroup
**Goal**: From a Phase 1 solved state, completely solve the cube using only moves that preserve Phase 1 properties.

**Allowed Moves in Phase 2**: Only R, R', R2, L, L', L2, U, U', U2, D, D', D2, F2, B2 (18 moves → 10 moves)

## How Our Implementation Works

### 1. Coordinate System (✅ COMPLETE)
We represent cube states using 6 coordinates:

**Phase 1 Coordinates**:
- Edge Orientation (0-2047): Which edges are flipped
- Corner Orientation (0-2186): Which corners are twisted
- Middle Slice (0-494): Which edges are in middle slice positions

**Phase 2 Coordinates**:
- Edge Permutation (0-40319): How non-middle edges are arranged
- Corner Permutation (0-40319): How corners are arranged
- Slice Permutation (0-23): How middle slice edges are arranged

### 2. Move Tables (✅ COMPLETE)
We can efficiently calculate how coordinates change when moves are applied.

### 3. Search Algorithm (🔄 NEXT)
**Phase 1 Search**:
1. Start with scrambled cube coordinates
2. Try all possible move sequences
3. Stop when we reach (EO=0, CO=0, MS=0)
4. Use pruning to avoid exploring hopeless branches

**Phase 2 Search**:
1. Start with Phase 1 solution
2. Try sequences of allowed Phase 2 moves
3. Stop when we reach (EP=0, CP=0, SP=0)
4. Use pruning for efficiency

## Example Walkthrough

Let's say we have a scrambled cube with coordinates:
- Phase 1: EO=1500, CO=800, MS=200
- Phase 2: EP=25000, CP=15000, SP=12

**Phase 1 Search**:
- Try move sequences: R, U, RU, UR, RUR', etc.
- For each sequence, calculate new coordinates
- Stop when we find a sequence that gives EO=0, CO=0, MS=0
- Let's say we find: R U R' D R D' → Phase 1 solved

**Phase 2 Search**:
- Start from the Phase 1 solved state
- Try allowed moves: R, R2, U, U2, D, D2, F2, B2, etc.
- Stop when we find EP=0, CP=0, SP=0
- Let's say we find: R2 U2 R2 D2 → Completely solved

**Final Solution**: R U R' D R D' R2 U2 R2 D2 (10 moves)

## Key Insights

1. **Two-Phase Reduction**: By splitting into phases, we make an impossible problem tractable
2. **Coordinate Representation**: Instead of tracking 54 stickers, we track 6 numbers
3. **Pruning**: We can estimate minimum moves needed and skip hopeless branches
4. **Move Restrictions**: Phase 2 only allows moves that preserve Phase 1 properties

## What We Need to Implement Next

**Search Algorithm Components**:
1. **Breadth-First Search** or **Iterative Deepening** for both phases
2. **Pruning Tables** to estimate minimum distance to goal
3. **Move Generation** that respects phase constraints
4. **Solution Assembly** that combines Phase 1 + Phase 2 solutions

The coordinate system and move tables we've built provide the foundation for this search algorithm.