# Development Guide

Developer documentation for contributing to RedLog.

## Table of Contents

- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Adding New Gates](#adding-new-gates)
- [The `_add_block()` Helper](#the-_add_block-helper)
- [Rotation System](#rotation-system)
- [Code Conventions](#code-conventions)
- [Testing](#testing)
- [Development Workflow](#development-workflow)

## Architecture

RedLog uses a clean separation of concerns with two main components:

### 1. LogicCircuit (Data)

**Location:** `redlog/core/circuit.py`

The `LogicCircuit` base class defines **what** blocks to place:

- Stores blocks as **relative coordinates** (offsets from origin)
- Provides `_add_block()` helper for adding blocks with components
- Handles automatic rotation around Y axis
- Abstract methods require child classes to define I/O positions

**Key Methods:**
- `__init__(x, y, z, rotation)` - Initialize circuit at origin
- `get_blocks()` - Transform relative to absolute coordinates
- `get_dimensions()` - Calculate bounding box (cached)
- `_add_block(dx, dy, dz, top)` - Add stone block with component
- `_rotate_coords(dx, dy, dz)` - Rotate coordinates
- `_rotate_wire_connections(connections)` - Rotate NESW strings

### 2. RedstoneFactory (Behavior)

**Location:** `redlog/core/factory.py`

The `RedstoneFactory` handles **how** to build circuits:

- Loads Minecraft world once
- Places all blocks from all circuits
- Saves and closes world
- Efficient batch processing

**Key Methods:**
- `__init__(world_path, dimension)` - Setup factory
- `add_circuit(circuit)` - Add circuit to build queue
- `build()` - Execute build (load → place → save)

### Design Principles

1. **Separation of Concerns** - Circuits define structure, factory handles I/O
2. **Relative Coordinates** - Circuits are relocatable
3. **Rotation Support** - All gates auto-rotate via helper
4. **Batch Processing** - Build multiple circuits in one world load
5. **Method Chaining** - Fluent API for clean code

## Project Structure

```
RedLog/
├── redlog/                    # Main package
│   ├── __init__.py           # Exports: LogicCircuit, RedstoneFactory
│   ├── core/                 # Core framework
│   │   ├── __init__.py       # Exports: LogicCircuit, RedstoneFactory
│   │   ├── circuit.py        # LogicCircuit base class (250 lines)
│   │   └── factory.py        # RedstoneFactory (80 lines)
│   └── gates/                # Gate implementations
│       ├── __init__.py       # Exports: NOTGate, NORGate
│       ├── not_gate.py       # NOT gate (50 lines)
│       └── nor_gate.py       # NOR gate (60 lines)
├── examples/                 # Usage examples
│   ├── __init__.py
│   ├── basic_usage.py        # 7 example functions
│   └── world-path.txt        # Config file
├── tests/                    # Unit tests (TODO)
├── .gitignore               # Python gitignore
├── setup.py                 # Package installer
├── requirements.txt         # Dependencies
├── README.md                # User documentation
├── QUICK_START.md           # 3-minute setup guide
└── DEVELOPMENT.md           # This file
```

## Adding New Gates

### Step 1: Create Gate File

Create `redlog/gates/your_gate.py`:

```python
"""
YOUR Gate implementation
"""

from typing import List, Tuple
from redlog.core import LogicCircuit, Rotation, ComponentType, WireConnection


class YourGate(LogicCircuit):
    """
    YOUR gate description.

    Truth table:
    A | B | Output
    --|---|-------
    0 | 0 |   ?
    0 | 1 |   ?
    1 | 0 |   ?
    1 | 1 |   ?

    Layout (W×H×D blocks):
    - Describe your gate layout
    - Input/output positions
    - Key components

    Note: Signal sources are external to the circuit.
    """

    def __init__(self, x: int, y: int, z: int, rotation: Rotation | int = Rotation.NONE):
        """
        Initialize gate at the specified origin.

        Args:
            x: X coordinate of the gate origin
            y: Y coordinate of the gate origin
            z: Z coordinate of the gate origin
            rotation: Rotation around Y axis (Rotation enum or int)
        """
        super().__init__(x, y, z, rotation)

        # Build your gate using _add_block() with type-safe enums
        # Use RELATIVE coordinates (offsets from origin)
        self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)
        self._add_block(1, 0, 0, ComponentType.TORCH)
        # ... more blocks

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        """Return ABSOLUTE input positions."""
        return [
            (self.origin_x - 1, self.origin_y, self.origin_z),
            # ... more inputs
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        """Return ABSOLUTE output positions."""
        return [
            (self.origin_x + 3, self.origin_y, self.origin_z),
            # ... more outputs
        ]
```

### Step 2: Export the Gate

Add to `redlog/gates/__init__.py`:

```python
from .your_gate import YourGate

__all__ = ["NOTGate", "NORGate", "YourGate"]
```

### Step 3: Add Example

Add example to `examples/basic_usage.py`:

```python
def example_your_gate():
    """Example: Build YOUR gate"""
    world_path, x, y, z = read_world_config()
    factory = RedstoneFactory(world_path)

    gate = YourGate(x, y, z)
    factory.add_circuit(gate).build()

    print(f"YOUR gate built at ({x}, {y}, {z})")
    print(f"Dimensions: {gate.get_dimensions()}")
```

### Step 4: Test

```bash
cd examples
python basic_usage.py  # Uncomment your example
```

Check in Minecraft!

## The `_add_block()` Helper

This is the main method for building gates. It handles both the block and rotation automatically using type-safe enums.

### Signature

```python
def _add_block(
    self,
    dx: int,
    dy: int,
    dz: int,
    top: ComponentType = None,
    wire_connection: WireConnection = None
)
```

### Parameters

- `dx, dy, dz` - **Relative** coordinates (offsets from origin)
- `top` - Component type to place on top (ComponentType enum)
- `wire_connection` - Wire connection pattern (WireConnection enum, required if top is WIRE)

### Supported Components

**ComponentType enum:**
| Value | Result |
|-------|--------|
| `None` | Just stone block |
| `ComponentType.TORCH` | Stone + redstone torch on top |
| `ComponentType.WIRE` | Stone + redstone wire (requires wire_connection) |

**WireConnection enum (used with ComponentType.WIRE):**
| Value | Result |
|-------|--------|
| `WireConnection.EAST_WEST` | Wire connecting East-West |
| `WireConnection.NORTH_SOUTH` | Wire connecting North-South |
| `WireConnection.ALL` | Wire connecting all 4 directions (NESW) |
| `WireConnection.NONE` | Wire with no specific connections |

### How It Works

1. Takes your relative coordinates `(dx, dy, dz)`
2. Applies rotation transformation
3. Adds stone block at rotated position
4. If `top` specified:
   - Creates component at `(dx, dy+1, dz)`
   - Rotates wire connections if needed
   - Adds to blocks list

### Example

```python
# In your gate's __init__:
self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)   # Input wire
self._add_block(1, 0, 0)                                                  # Tower base
self._add_block(1, 1, 0, ComponentType.TORCH)                             # Torch on tower
self._add_block(2, 1, 0, ComponentType.WIRE, WireConnection.EAST_WEST)   # Output wire

# Creates:
# - Stone at (0, 0, 0), wire at (0, 1, 0)
# - Stone at (1, 0, 0)
# - Stone at (1, 1, 0), torch at (1, 2, 0)
# - Stone at (2, 1, 0), wire at (2, 2, 0)

# Benefits of enums:
# - Type safety: Your IDE will catch typos
# - Autocomplete: See all available options
# - Compile-time checking: Errors caught before runtime
```

## Rotation System

All gates support rotation via the `rotation` parameter.

### How Rotation Works

**Coordinate Transformation:**

```python
# 0° (no rotation)
(x, y, z) → (x, y, z)

# 90° clockwise
(x, y, z) → (z, y, -x)

# 180°
(x, y, z) → (-x, y, -z)

# 270° clockwise
(x, y, z) → (-z, y, x)
```

**Wire Connection Rotation:**

```python
# NESW rotates clockwise
0°:   N → N, E → E, S → S, W → W
90°:  N → E, E → S, S → W, W → N
180°: N → S, E → W, S → N, W → E
270°: N → W, E → N, S → E, W → S
```

### Testing Rotation

Always test your gate at all 4 rotations using the Rotation enum:

```python
# Test all rotations with type-safe enums
from redlog.core import Rotation

rotations = [Rotation.NONE, Rotation.CLOCKWISE_90, Rotation.CLOCKWISE_180, Rotation.CLOCKWISE_270]
for i, rot in enumerate(rotations):
    gate = YourGate(x + (i * 10), y, z, rotation=rot)
    factory.add_circuit(gate)
factory.build()

# Or use integers for backwards compatibility
for rot in [0, 90, 180, 270]:
    gate = YourGate(x + rot, y, z, rotation=rot)
    factory.add_circuit(gate)
factory.build()
```

Check that:
- ✅ Gate builds without errors
- ✅ Dimensions make sense
- ✅ Inputs/outputs are at correct positions
- ✅ Wire connections are correct

## Code Conventions

### Style

- **PEP 8** compliance
- **Type hints** on all function signatures
- **Docstrings** for all public methods
- **Comments** for complex logic

### Naming

- **Classes**: `PascalCase` (e.g., `NOTGate`, `RedstoneFactory`)
- **Functions/methods**: `snake_case` (e.g., `get_dimensions`, `add_block`)
- **Private methods**: `_leading_underscore` (e.g., `_rotate_coords`)
- **Constants**: `UPPER_CASE` (if needed)

### Imports

```python
# Standard library
from abc import ABC, abstractmethod
from typing import List, Tuple

# Third-party
import amulet
from amulet.api.block import Block
from amulet_nbt import StringTag

# Local
from redlog.core import LogicCircuit
```

### Documentation

Every gate should have:

1. **Module docstring** - Brief description
2. **Class docstring** - Truth table, layout, notes
3. **Method docstrings** - Args, returns, description

Example:

```python
"""
AND Gate implementation

This module provides the AND logic gate.
"""

class ANDGate(LogicCircuit):
    """
    AND gate - outputs ON only when ALL inputs are ON.

    Truth table:
    A | B | Output
    --|---|-------
    0 | 0 |   0
    0 | 1 |   0
    1 | 0 |   0
    1 | 1 |   1

    Layout (3×3×2 blocks):
    - Input A: West
    - Input B: East
    - Output: North

    Note: Signal sources are external.
    """
```

## Testing

### Manual Testing

1. Create gate instance
2. Check dimensions
3. Build in test world
4. Verify in Minecraft

```python
gate = YourGate(0, 64, 0)
print(f"Dimensions: {gate.get_dimensions()}")
print(f"Blocks: {len(gate.blocks)}")
print(f"Inputs: {gate.get_input_positions()}")
print(f"Outputs: {gate.get_output_positions()}")
```

### Rotation Testing

```python
# Test all 4 rotations
for i, rot in enumerate([0, 90, 180, 270]):
    gate = YourGate(i * 10, 64, 0, rotation=rot)
    factory.add_circuit(gate)
factory.build()
```

### Unit Tests (TODO)

Future: Add to `tests/` directory

```python
def test_not_gate_dimensions():
    gate = NOTGate(0, 0, 0)
    assert gate.get_dimensions() == (3, 3, 1)

def test_not_gate_rotation():
    gate = NOTGate(0, 0, 0, rotation=90)
    assert gate.get_dimensions() == (1, 3, 3)
```

## Development Workflow

### Setup Development Environment

```bash
# Clone repo
git clone <repo-url>
cd RedLog

# Create venv
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install in editable mode
pip install -e .
```

### Making Changes

1. **Create feature branch** (if using git)
   ```bash
   git checkout -b feature/and-gate
   ```

2. **Make changes** to code
   - Add/modify files in `redlog/gates/`
   - Update `__init__.py` exports
   - Add examples if needed

3. **Test locally**
   ```bash
   cd examples
   python basic_usage.py
   ```

4. **Check in Minecraft**
   - Load world
   - Verify gates work correctly
   - Test all rotations

5. **Commit changes** (if using git)
   ```bash
   git add .
   git commit -m "Add AND gate implementation"
   ```

### Code Review Checklist

Before submitting:

- [ ] Code follows PEP 8
- [ ] All methods have type hints
- [ ] All public APIs have docstrings
- [ ] Gate has truth table in docstring
- [ ] Tested at all 4 rotations
- [ ] Added example to `examples/`
- [ ] Updated `gates/__init__.py`
- [ ] No hardcoded paths
- [ ] Works with different world paths

## Common Patterns

### Simple Inverter Pattern

```python
# Input → Tower → Torch → Output (using type-safe enums)
self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)
self._add_block(1, 0, 0)
self._add_block(1, 1, 0, ComponentType.TORCH)
self._add_block(2, 1, 0, ComponentType.WIRE, WireConnection.EAST_WEST)
```

### Two-Input Logic

```python
# Input A (west) and Input B (east) → Logic → Output (north)
self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)  # Input A
self._add_block(2, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)  # Input B
self._add_block(1, 0, 0)                                                 # Logic block
self._add_block(1, 1, 0, ComponentType.TORCH)                            # Logic component
self._add_block(1, 1, 1, ComponentType.WIRE, WireConnection.NORTH_SOUTH)  # Output
```

### Repeater Pattern

```python
# Coming soon: repeater with delay
self._add_block(0, 0, 0, top="repeater:N:2")  # Future feature
```

## Questions?

If you have questions about development:

1. Check this guide first
2. Look at existing gates (`not_gate.py`, `nor_gate.py`)
3. Review `core/circuit.py` for base class details
4. Check `examples/basic_usage.py` for usage patterns

---

**Happy coding! 🚀**
