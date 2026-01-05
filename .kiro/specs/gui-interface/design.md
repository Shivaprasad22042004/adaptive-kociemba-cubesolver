# Design Document

## Overview

This design document outlines the implementation of a graphical user interface (GUI) for the Kociemba Two-Phase Rubik's Cube Solver. The GUI will be built using Python's Tkinter framework, which is included in the standard library and provides excellent cross-platform compatibility without additional dependencies.

The design follows a Model-View-Controller (MVC) architecture pattern, separating the GUI logic from the existing solver logic while providing a clean, intuitive interface for users to interact with the powerful Kociemba algorithm.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GUI Application Layer                    │
├─────────────────────────────────────────────────────────────┤
│  MainWindow  │  InputPanel  │  ResultsPanel  │  SettingsPanel │
├─────────────────────────────────────────────────────────────┤
│                    GUI Controller Layer                     │
├─────────────────────────────────────────────────────────────┤
│              Existing Solver Core (Unchanged)               │
│  KociembaSolver  │  CubeState  │  SearchEngine  │  CLI       │
└─────────────────────────────────────────────────────────────┘
```

### Framework Selection: Tkinter

**Rationale for Tkinter:**
- **Zero Dependencies**: Included with Python standard library
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Mature and Stable**: Well-tested and documented
- **Sufficient Features**: Adequate for our interface requirements
- **Consistent with Project**: Maintains the project's minimal dependency approach

### Critical Architectural Patterns

#### 1. Lazy Initialization Pattern
To prevent the GUI from blocking during startup, the expensive solver initialization is deferred until first use:
- GUI starts immediately with `solver = None`
- First solve attempt triggers background solver initialization
- Subsequent solves use the cached solver instance
- User sees immediate GUI response with "Initializing..." feedback

#### 2. Thread-Safe GUI Operations
All long-running operations use background threads with safe GUI communication:
- `threading.Thread` for solver operations
- `queue.Queue` for thread-safe result communication  
- `root.after()` for polling results without blocking GUI
- Proper thread cleanup and cancellation handling

#### 3. Progressive Solving Strategy
Multi-tiered approach ensures both speed and reliability:
- **Attempt 1**: Quick Kociemba solve (5s timeout, standard depth)
- **Attempt 2**: Deep Kociemba solve (25s timeout, increased depth)  
- **Attempt 3**: Pure-Python fallback solver (guaranteed solution)

### Design Patterns

1. **Model-View-Controller (MVC)**:
   - **Model**: Existing solver classes (KociembaSolver, CubeState)
   - **View**: Tkinter GUI components
   - **Controller**: GUI controller classes that coordinate between view and model

2. **Observer Pattern**: For progress updates and status changes
3. **Command Pattern**: For undo/redo functionality in history
4. **Factory Pattern**: For creating different input parsers

## Components and Interfaces

### 1. Main Application Components

#### 1.1 CubeSolverGUI (Main Application Class)
```python
class CubeSolverGUI:
    """Main GUI application controller with lazy initialization."""
    
    def __init__(self):
        self.root = tk.Tk()
        # Lazy initialization - solvers created on first use
        self.kociemba_solver = None
        self.fallback_solver = None
        self.settings = GUISettings()
        self.history = SolveHistory()
        # Thread-safe communication
        self.result_queue = queue.Queue()
        self.solve_thread = None
        
    def run(self) -> None:
        """Start the GUI application."""
        
    def setup_ui(self) -> None:
        """Initialize and configure all UI components."""
        
    def _initialize_solvers(self) -> None:
        """Lazy initialization of solver instances."""
        
    def _solve_worker(self, scramble: str) -> None:
        """Background thread worker for solve operations."""
        
    def _check_result_queue(self) -> None:
        """Poll result queue and update GUI safely."""
```

#### 1.2 MainWindow (Primary UI Container)
```python
class MainWindow:
    """Main window container managing all panels."""
    
    def __init__(self, parent, controller):
        self.controller = controller
        self.input_panel = InputPanel(parent, controller)
        self.results_panel = ResultsPanel(parent, controller)
        self.settings_panel = SettingsPanel(parent, controller)
        self.status_bar = StatusBar(parent, controller)
```

### 2. Input Components

#### 2.1 InputPanel
```python
class InputPanel:
    """Handles user input for scrambles and cube states."""
    
    def __init__(self, parent, controller):
        self.input_mode = tk.StringVar(value="scramble")  # "scramble" or "state"
        self.input_text = tk.StringVar()
        
    def create_widgets(self) -> None:
        """Create input mode selection and text entry widgets."""
        
    def validate_input(self, input_text: str) -> Tuple[bool, str]:
        """Validate user input based on selected mode."""
        
    def on_solve_clicked(self) -> None:
        """Handle solve button click event."""
```

#### 2.2 InputValidator
```python
class InputValidator:
    """Validates different types of cube input."""
    
    @staticmethod
    def validate_scramble(scramble: str) -> Tuple[bool, str]:
        """Validate move sequence input."""
        
    @staticmethod
    def validate_cube_state(state: str) -> Tuple[bool, str]:
        """Validate 54-character cube state input."""
```

### 3. Results and Display Components

#### 3.1 ResultsPanel
```python
class ResultsPanel:
    """Displays solve results and solution information."""
    
    def __init__(self, parent, controller):
        self.solution_text = tk.Text(parent, state='readonly')
        self.stats_frame = tk.Frame(parent)
        
    def display_solution(self, result: SolverResult) -> None:
        """Display the complete solution with formatting."""
        
    def display_error(self, error_message: str) -> None:
        """Display error messages with helpful suggestions."""
        
    def clear_results(self) -> None:
        """Clear previous results from display."""
```

#### 3.2 ProgressDialog
```python
class ProgressDialog:
    """Modal dialog showing solve progress."""
    
    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.progress_var = tk.StringVar()
        self.cancel_requested = False
        
    def update_progress(self, phase: str, message: str) -> None:
        """Update progress display with current phase info."""
        
    def show_cancellable(self) -> None:
        """Show dialog with cancel option."""
```

### 4. Configuration and Settings

#### 4.1 SettingsPanel
```python
class SettingsPanel:
    """Manages solver configuration settings."""
    
    def __init__(self, parent, controller):
        self.phase1_depth = tk.IntVar(value=12)
        self.phase2_depth = tk.IntVar(value=18)
        self.auto_complexity = tk.BooleanVar(value=True)
        
    def create_settings_widgets(self) -> None:
        """Create settings controls and validation."""
        
    def save_settings(self) -> None:
        """Save current settings to persistent storage."""
        
    def reset_to_defaults(self) -> None:
        """Reset all settings to default values."""
```

#### 4.2 GUISettings
```python
class GUISettings:
    """Manages persistent GUI settings."""
    
    def __init__(self):
        self.settings_file = "gui_settings.json"
        self.default_settings = {
            "phase1_depth": 12,
            "phase2_depth": 18,
            "auto_complexity": True,
            "window_geometry": "800x600",
            "theme": "default"
        }
        
    def load_settings(self) -> Dict[str, Any]:
        """Load settings from file or return defaults."""
        
    def save_settings(self, settings: Dict[str, Any]) -> None:
        """Save settings to persistent storage."""
```

### 5. History and State Management

#### 5.1 SolveHistory
```python
class SolveHistory:
    """Manages history of recent solves."""
    
    def __init__(self, max_entries: int = 50):
        self.history: List[HistoryEntry] = []
        self.max_entries = max_entries
        
    def add_solve(self, input_data: str, result: SolverResult) -> None:
        """Add a completed solve to history."""
        
    def get_recent_solves(self, count: int = 10) -> List[HistoryEntry]:
        """Get most recent solve entries."""
        
    def clear_history(self) -> None:
        """Clear all history entries."""
```

#### 5.2 HistoryEntry
```python
@dataclass
class HistoryEntry:
    """Single solve history entry."""
    timestamp: datetime
    input_type: str  # "scramble" or "state"
    input_data: str
    solution: List[str]
    solve_time: float
    total_moves: int
    success: bool
```

### 6. Threading and Async Operations

#### 6.1 Thread-Safe Architecture
```python
class ThreadSafeGUI:
    """Implements thread-safe GUI communication pattern."""
    
    def __init__(self):
        self.result_queue = queue.Queue()
        self.solve_thread = None
        
    def start_solve_thread(self, scramble: str) -> None:
        """Start background solve with thread-safe communication."""
        self.solve_thread = threading.Thread(
            target=self._solve_worker,
            args=(scramble,),
            daemon=True
        )
        self.solve_thread.start()
        # Start polling for results
        self.root.after(100, self._check_result_queue)
        
    def _solve_worker(self, scramble: str) -> None:
        """Worker function implementing progressive solving strategy."""
        try:
            # Lazy initialization
            if self.kociemba_solver is None:
                self.result_queue.put({'status': 'Initializing Kociemba solver...'})
                self.kociemba_solver = KociembaSolver()
                
            # Progressive solving attempts
            solution = self._attempt_progressive_solve(scramble)
            self.result_queue.put({'solution': solution, 'status': 'complete'})
            
        except Exception as e:
            self.result_queue.put({'error': str(e)})
            
    def _check_result_queue(self) -> None:
        """Thread-safe result polling using root.after()."""
        try:
            result = self.result_queue.get_nowait()
            self._handle_result(result)
        except queue.Empty:
            if self.solve_thread and self.solve_thread.is_alive():
                self.root.after(100, self._check_result_queue)
```

#### 6.2 Progressive Solving Implementation
```python
def _attempt_progressive_solve(self, scramble: str) -> str:
    """Implements the three-tier solving strategy."""
    
    # Attempt 1: Quick Kociemba
    try:
        self.result_queue.put({'status': 'Attempt 1: Kociemba (quick)...'})
        return self.kociemba_solver.solve(scramble, max_depth=18, timeout=5)
    except Exception:
        pass
        
    # Attempt 2: Deep Kociemba  
    try:
        self.result_queue.put({'status': 'Attempt 2: Kociemba (deep)...'})
        return self.kociemba_solver.solve(scramble, max_depth=22, timeout=25)
    except Exception:
        pass
        
    # Attempt 3: Fallback solver
    try:
        self.result_queue.put({'status': 'Attempt 3: Fallback solver...'})
        if self.fallback_solver is None:
            self.fallback_solver = FallbackSolver()
        return self.fallback_solver.solve(scramble)
    except Exception as e:
        raise Exception(f"All solvers failed: {e}")
```

## Data Models

### GUI-Specific Data Structures

#### InputData
```python
@dataclass
class InputData:
    """Structured input data from GUI."""
    input_type: str  # "scramble" or "state"
    raw_input: str
    parsed_moves: Optional[List[str]] = None
    cube_state: Optional[CubeState] = None
    is_valid: bool = False
    validation_message: str = ""
```

#### GUIResult
```python
@dataclass
class GUIResult:
    """Extended result data for GUI display."""
    solver_result: SolverResult
    input_data: InputData
    complexity_analysis: Dict[str, Any]
    display_formatted_solution: str
    performance_summary: str
```

## Error Handling

### Error Categories and Handling Strategy

1. **Input Validation Errors**:
   - Invalid move sequences
   - Malformed cube states
   - Empty or whitespace-only input
   - **Handling**: Show inline validation messages with suggestions

2. **Solver Errors**:
   - Unsolvable cube states
   - Timeout during solve
   - Memory or computational limits
   - **Handling**: Display error dialogs with retry options

3. **System Errors**:
   - File I/O errors for settings
   - Threading exceptions
   - Unexpected crashes
   - **Handling**: Log errors and show graceful degradation messages

### Error Display Components

```python
class ErrorHandler:
    """Centralized error handling for GUI."""
    
    @staticmethod
    def show_validation_error(parent, message: str) -> None:
        """Show inline validation error."""
        
    @staticmethod
    def show_solver_error(parent, error: str, suggestions: List[str]) -> None:
        """Show solver error with actionable suggestions."""
        
    @staticmethod
    def show_system_error(parent, error: Exception) -> None:
        """Show system error with fallback options."""
```

## Testing Strategy

### Unit Testing Approach

1. **GUI Component Testing**:
   - Mock Tkinter components for isolated testing
   - Test input validation logic
   - Test settings persistence
   - Test history management

2. **Integration Testing**:
   - Test GUI-to-solver integration
   - Test threading and async operations
   - Test error handling flows
   - Test complete user workflows

3. **UI Testing Framework**:
   ```python
   class GUITestCase(unittest.TestCase):
       """Base class for GUI testing."""
       
       def setUp(self):
           self.root = tk.Tk()
           self.root.withdraw()  # Hide during testing
           
       def tearDown(self):
           self.root.destroy()
   ```

### Manual Testing Scenarios

1. **Input Validation Testing**:
   - Valid and invalid scramble sequences
   - Valid and invalid cube states
   - Edge cases and boundary conditions

2. **Solve Operation Testing**:
   - Simple scrambles (quick solve)
   - Complex scrambles (long solve with progress)
   - Timeout scenarios
   - Cancellation during solve

3. **Settings and Persistence Testing**:
   - Settings save/load functionality
   - Default value restoration
   - Invalid settings handling

## Performance Considerations

### GUI Responsiveness

1. **Lazy Initialization Strategy**:
   - GUI starts in <1 second without solver loading
   - Expensive solver initialization deferred to first use
   - Clear user feedback during background initialization
   - Solver instances cached after first initialization

2. **Thread-Safe Operations**:
   - All solve operations run in background threads using `threading.Thread`
   - GUI communication via `queue.Queue` for thread safety
   - Result polling with `root.after()` to avoid blocking
   - Proper thread cleanup and cancellation handling

3. **Progressive Solving Performance**:
   - Quick attempts first (5s timeout) for simple scrambles
   - Deep attempts (25s timeout) for complex scrambles  
   - Pure-Python fallback ensures guaranteed completion
   - Clear indication of which solver provided the solution

4. **Memory Management**:
   - Limit history entries to prevent memory growth
   - Clean up temporary GUI objects and threads
   - Efficient text widget updates for large solutions

### Fallback Solver Integration

#### Pure-Python Fallback Strategy
```python
class FallbackSolverManager:
    """Manages fallback solver integration."""
    
    def __init__(self):
        self.fallback_available = self._check_fallback_availability()
        
    def _check_fallback_availability(self) -> bool:
        """Check if magiccube fallback is available."""
        try:
            from magiccube.cube import Cube
            from magiccube.solver import BasicSolver
            return True
        except ImportError:
            return False
            
    def create_fallback_solver(self):
        """Create fallback solver instance."""
        if not self.fallback_available:
            raise ImportError("Fallback solver not available. Install with: pip install magiccube")
        return MagicCubeFallbackSolver()
```

#### Dependency Management
- **Primary**: Existing Kociemba solver (optimal but may fail)
- **Fallback**: `magiccube` library (pure-Python, guaranteed solution)
- **Installation**: `pip install magiccube` for fallback capability
- **Graceful Degradation**: Clear messaging when fallback unavailable

### Resource Usage

```python
class PerformanceMonitor:
    """Monitor GUI performance and resource usage."""
    
    def __init__(self):
        self.start_time = time.time()
        self.solve_times = []
        
    def track_solve_time(self, solve_time: float) -> None:
        """Track solve operation timing."""
        
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get current performance statistics."""
```

## Deployment and Distribution

### Packaging Strategy

1. **Standalone Executable**:
   - Use PyInstaller to create executable files
   - Include all dependencies and assets
   - Support Windows, macOS, and Linux

2. **Installation Package**:
   - Create setup.py with GUI dependencies
   - Include desktop shortcuts and file associations
   - Provide uninstall functionality

### File Structure

```
src/
├── gui/
│   ├── __init__.py
│   ├── main_app.py          # CubeSolverGUI main class
│   ├── components/
│   │   ├── __init__.py
│   │   ├── input_panel.py   # InputPanel and validation
│   │   ├── results_panel.py # ResultsPanel and display
│   │   ├── settings_panel.py# SettingsPanel and config
│   │   └── progress_dialog.py# ProgressDialog
│   ├── models/
│   │   ├── __init__.py
│   │   ├── gui_models.py    # GUI-specific data models
│   │   └── settings.py      # Settings management
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── validators.py    # Input validation utilities
│   │   ├── formatters.py    # Result formatting utilities
│   │   └── threading_utils.py# Threading helpers
│   └── resources/
│       ├── icons/           # Application icons
│       └── styles/          # Theme and styling files
├── solver.py                # Existing solver (unchanged)
├── cube_state.py           # Existing cube state (unchanged)
└── cli.py                  # Existing CLI (unchanged)
```

This design provides a comprehensive, user-friendly GUI interface while maintaining clean separation from the existing solver logic and ensuring excellent performance and reliability.