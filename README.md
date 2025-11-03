# RedLog - Minecraft Redstone Builder

A Python tool for building redstone logic circuits in Minecraft Java Edition save files offline. Features a clean class-based architecture for creating and composing logic gates programmatically.

## Requirements

- Python 3.12 (recommended for best compatibility with amulet-core)
- Minecraft Java Edition savegame

## Installation

1. Create and activate a virtual environment:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

The easiest way to get started is to use the configuration file:

1. Edit `world-path.txt` with your world path and coordinates:
```
C:\Users\mail\AppData\Roaming\.minecraft\saves\MyWorld

100,64,200
```

2. Run the example script:
```bash
python example_usage.py
```

## Architecture Overview

RedLog uses a clean separation of concerns:

- **LogicCircuit** - Base class that defines block layout as data
  - Circuits store blocks with **relative coordinates** (offsets from origin)
  - Child classes populate `self.blocks` list in their `__init__` constructor
  - Circuits are relocatable by changing origin coordinates

- **RedstoneFactory** - Handles world manipulation and building
  - Loads world once, places all blocks from all circuits, then saves
  - Efficient batch building for multiple circuits
  - Supports method chaining for elegant syntax

**Key Design Principles:**
- Gates are lightweight data structures (no world access)
- Relative coordinate system makes circuits easily relocatable
- Direct instantiation - developers create gate objects directly
- Factory pattern enables efficient batch operations

## Available Gates

Currently implemented:

| Gate | Inputs | Description |
|------|--------|-------------|
| `NORGate` | 2 | Inverted OR - outputs ON only when both inputs are OFF |

**Note:** NOR is a universal gate - any boolean function can be built using only NOR gates. Additional gates will be added to the library over time.

## Basic Usage

### Single Gate

```python
from logic_gates import RedstoneFactory, NORGate

# Create factory with world path
world_path = "C:/Users/mail/AppData/Roaming/.minecraft/saves/TestWorld"
factory = RedstoneFactory(world_path)

# Create NOR gate directly (gate is just data - no world access)
nor_gate = NORGate(x=100, y=64, z=200)

# Add to factory and build
factory.add_circuit(nor_gate).build()

print(f"NOR gate built at ({nor_gate.origin_x}, {nor_gate.origin_y}, {nor_gate.origin_z})")
print(f"Input A: {nor_gate.get_input_positions()[0]}")
print(f"Input B: {nor_gate.get_input_positions()[1]}")
print(f"Output: {nor_gate.get_output_positions()[0]}")
```

### Multiple Gates (Efficient!)

Build multiple gates in one operation:

```python
from logic_gates import RedstoneFactory, NORGate

world_path = "C:/Users/mail/AppData/Roaming/.minecraft/saves/TestWorld"
factory = RedstoneFactory(world_path)

# Create 5 NOR gates spaced 10 blocks apart
for i in range(5):
    gate = NORGate(x=100 + (i * 10), y=64, z=200)
    factory.add_circuit(gate)

# Build all gates in one operation (efficient - single world load/save)
factory.build()
```

### Method Chaining

The RedstoneFactory supports elegant method chaining:

```python
from logic_gates import RedstoneFactory, NORGate

# Build multiple circuits with clean syntax
(RedstoneFactory(world_path)
    .add_circuit(NORGate(x=100, y=64, z=200))
    .add_circuit(NORGate(x=100, y=64, z=210))
    .add_circuit(NORGate(x=100, y=64, z=220))
    .build())
```

### Reading Configuration File

Use the helper function from `example_usage.py`:

```python
from logic_gates import RedstoneFactory, NORGate

def read_world_config(config_path: str = "world-path.txt"):
    """Read world path and default coordinates from config file."""
    with open(config_path, 'r') as f:
        lines = f.readlines()
        world_path = lines[0].strip()
        coords = lines[2].strip().split(',')
        x, y, z = int(coords[0]), int(coords[1]), int(coords[2])
    return world_path, x, y, z

# Use it
world_path, x, y, z = read_world_config()
factory = RedstoneFactory(world_path)
factory.add_circuit(NORGate(x, y, z)).build()
```

## NOR Gate Details

### Truth Table

| A | B | Output |
|---|---|--------|
| 0 | 0 | 1      |
| 0 | 1 | 0      |
| 1 | 0 | 0      |
| 1 | 1 | 0      |

### Layout

The NOR gate has a compact footprint (3 wide × 3 high × 2 deep):
- **Input A**: West side (redstone wire)
- **Input B**: East side (redstone wire)
- **Output**: North side (redstone wire)
- Two redstone torches mounted on top of stone tower blocks create the NOR logic

**Note**: Signal sources (levers, buttons, torches, etc.) are external to the circuit and must be placed separately.

### Testing the Gate

1. Build the gate using the examples above
2. Open your Minecraft world
3. Find the gate at the coordinates you specified
4. Place external signal sources (levers, redstone torches, etc.) to power the input wires
5. Test different input combinations to verify the truth table
6. Observe the output redstone wire power

## Creating Custom Circuits

You can create your own custom circuits by inheriting from the `LogicCircuit` base class:

```python
from logic_gates import LogicCircuit, RedstoneFactory
from amulet.api.block import Block
from amulet_nbt import StringTag
from typing import List, Tuple

class MyCustomCircuit(LogicCircuit):
    """
    Custom circuit example.

    The constructor populates self.blocks with RELATIVE coordinates.
    """

    def __init__(self, x: int, y: int, z: int):
        """Initialize circuit at origin (x, y, z)."""
        super().__init__(x, y, z)

        # Add blocks with RELATIVE coordinates (dx, dy, dz)
        # These are offsets from the origin (x, y, z)

        # Use helper to add blocks with components on top
        # The helper automatically creates both the stone block AND the component
        self._add_block(0, -1, 0, top="wire:EW")  # Stone + E-W wire on top
        self._add_block(1, -1, 0, top="torch")    # Stone + torch on top
        self._add_block(2, -1, 0, top=None)       # Plain stone block (nothing on top)

        # You can also add blocks manually if needed
        torch = Block("minecraft", "redstone_torch", {
            "lit": StringTag("true")
        })
        self.blocks.append((0, 0, 0, torch))

        # Add redstone wire at +1 X (relative: 1, 0, 0)
        wire = Block("minecraft", "redstone_wire", {
            "east": StringTag("none"),
            "west": StringTag("side"),
            "north": StringTag("none"),
            "south": StringTag("none"),
            "power": StringTag("15")
        })
        self.blocks.append((1, 0, 0, wire))

        # Add more blocks with relative coordinates...

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        """Return ABSOLUTE input positions."""
        return [
            (self.origin_x - 1, self.origin_y, self.origin_z)
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        """Return ABSOLUTE output positions."""
        return [
            (self.origin_x + 1, self.origin_y, self.origin_z)
        ]

# Use your custom circuit with RedstoneFactory
circuit = MyCustomCircuit(x=100, y=64, z=200)
factory = RedstoneFactory(world_path)
factory.add_circuit(circuit).build()
```

### Key Points for Custom Circuits

1. **Constructor-based building**: All block placement logic goes in `__init__`
2. **Relative coordinates**: Store blocks as `(dx, dy, dz, block)` offsets from origin
3. **Use `self.blocks.append()`**: Add each block to the list with relative coords
4. **Block helper**: Use `self._add_block(dx, dy, dz, top="...")` - automatically creates stone + component
5. **Top parameter**:
   - "torch" - Adds stone block + redstone torch on top
   - "wire:EW" - Adds stone block + wire connecting East-West
   - "wire:NS" - Adds stone block + wire connecting North-South
   - "wire:NESW" - Adds stone block + wire connecting all four directions
   - None - Adds just the stone block (no component)
6. **Automatic component creation**: Helper parses `top` and creates both blocks automatically
7. **Absolute positions**: `get_input_positions()` and `get_output_positions()` return lists of absolute coords
8. **No world access**: Circuits don't interact with world files - that's RedstoneFactory's job

## How the Coordinate System Works

The coordinate system makes circuits relocatable:

```python
# Inside your circuit's __init__:
self.blocks.append((0, 0, 0, torch))    # Relative: torch at origin
self.blocks.append((1, 0, 0, wire))     # Relative: wire at +1 X
self.blocks.append((0, 0, 1, lever))    # Relative: lever at +1 Z

# When RedstoneFactory calls get_blocks():
def get_blocks(self):
    return [
        (self.origin_x + dx, self.origin_y + dy, self.origin_z + dz, block)
        for dx, dy, dz, block in self.blocks
    ]

# If origin is (100, 64, 200), actual positions are:
# - torch at (100, 64, 200)
# - wire at (101, 64, 200)
# - lever at (100, 64, 201)

# Change origin to (500, 80, 300) and the same circuit relocates perfectly!
```

## Important Notes

- **Always backup your world** before running any scripts
- Make sure Minecraft is **closed** when running scripts
- The Y coordinate should be a valid ground level (typically 60-80 for overworld)
- NOR gate requires 3×3×2 space (width×height×depth) - ensure you have enough clearance
- Signal sources (levers, buttons, torches) are external - place them separately to power inputs
- Stone blocks provide solid surfaces for redstone components (wires, torches, repeaters, etc.)
- Blocks use relative coordinates internally for easy relocation
- The `_add_block()` helper automatically creates both the stone block and component on top
- The `top` parameter (e.g., "wire:EW", "torch") documents circuit design

## Troubleshooting

- If you get import errors, make sure you've activated the virtual environment
- If the world doesn't load, check that the path is correct and points to a valid Minecraft save folder
- Make sure you have write permissions for the savegame folder
- If blocks don't appear, verify the coordinates are in loaded chunks
- Check that Y coordinate is valid for the dimension (0-319 in 1.20.1)

## Example Scripts

See `example_usage.py` for complete working examples:
- `example_single_nor_gate()` - Build one gate
- `example_multiple_nor_gates()` - Build 5 gates efficiently
- `example_loop_create_gates()` - Create gates in a loop
- `example_method_chaining()` - Elegant method chaining syntax
- `example_test_truth_table()` - Build a gate for testing

## Future Development

Planned additions:
- Additional logic gates (NOT, AND, OR, NAND, XOR, XNOR)
- Wire connection utilities
- Multi-gate circuit composition
- Circuit templates and patterns
- Interactive circuit testing tools
