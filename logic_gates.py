"""
Logic Gates for Minecraft Redstone Circuits

This module provides a class-based system for building logic gates in Minecraft worlds.
All gates inherit from the LogicCircuit base class and can be composed together.

Gates define the block layout, while the RedstoneFactory handles world manipulation.
"""

from abc import ABC, abstractmethod
from typing import List, Tuple
import amulet
from amulet.api.block import Block
from amulet_nbt import StringTag


class LogicCircuit(ABC):
    """
    Base class for all logic circuits and gates.

    LogicCircuits define the block layout for a circuit at a specific position.
    They do not handle world manipulation - use RedstoneFactory to build circuits.

    Child classes populate the `blocks` list with RELATIVE coordinates during initialization.
    The blocks list stores (dx, dy, dz, Block) tuples where dx/dy/dz are offsets from origin.
    """

    def __init__(self, x: int, y: int, z: int):
        """
        Initialize a logic circuit at the specified origin.

        Args:
            x: X coordinate of the circuit origin
            y: Y coordinate of the circuit origin
            z: Z coordinate of the circuit origin
        """
        self.origin_x = x
        self.origin_y = y
        self.origin_z = z
        self.blocks: List[Tuple[int, int, int, Block]] = []  # Stores RELATIVE coordinates (dx, dy, dz, Block)
        self._dimensions_cache: Tuple[int, int, int] | None = None  # Cache for get_dimensions()
        # Child classes populate self.blocks in their __init__

    @abstractmethod
    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        """
        Get the absolute positions of all input points.

        Returns:
            List of (x, y, z) tuples for each input position
        """
        pass

    @abstractmethod
    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        """
        Get the absolute positions of all output points.

        Returns:
            List of (x, y, z) tuples for each output position
        """
        pass

    def get_blocks(self) -> List[Tuple[int, int, int, Block]]:
        """
        Get all blocks with ABSOLUTE world coordinates.

        Transforms relative block positions to absolute by adding origin coordinates.

        Returns:
            List of (x, y, z, Block) tuples with absolute world coordinates
        """
        return [
            (self.origin_x + dx, self.origin_y + dy, self.origin_z + dz, block)
            for dx, dy, dz, block in self.blocks
        ]

    def get_dimensions(self) -> Tuple[int, int, int]:
        """
        Get physical dimensions of the circuit (width, height, depth).

        Calculates the bounding box of the circuit based on the blocks list.
        The result is cached for efficiency.

        Returns:
            Tuple of (width, height, depth) in blocks
        """
        if self._dimensions_cache is None:
            if not self.blocks:
                self._dimensions_cache = (0, 0, 0)
            else:
                # Extract all coordinate values
                dx_values = [dx for dx, dy, dz, block in self.blocks]
                dy_values = [dy for dx, dy, dz, block in self.blocks]
                dz_values = [dz for dx, dy, dz, block in self.blocks]

                # Calculate dimensions as range + 1
                width = max(dx_values) - min(dx_values) + 1
                height = max(dy_values) - min(dy_values) + 1
                depth = max(dz_values) - min(dz_values) + 1

                self._dimensions_cache = (width, height, depth)

        return self._dimensions_cache

    def _add_block(self, dx: int, dy: int, dz: int, top: str = None):
        """
        Helper method to add a stone block with optional component on top.

        Adds a stone block at the specified position and optionally places
        a redstone component on top of it.

        Args:
            dx: X offset from origin
            dy: Y offset from origin
            dz: Z offset from origin
            top: Optional description of component on top. Examples:
                 - "torch" - redstone torch
                 - "wire" - redstone wire (no specific connections)
                 - "wire:NS" - redstone wire connecting North-South
                 - "wire:EW" - redstone wire connecting East-West
                 - "wire:NESW" - redstone wire connecting all directions
                 - None - nothing on top (plain block)
        """
        # Add the stone block
        stone = Block("minecraft", "stone")
        self.blocks.append((dx, dy, dz, stone))

        # Add component on top if specified
        if top is not None:
            if top == "torch":
                # Redstone torch on top
                torch = Block("minecraft", "redstone_torch", {
                    "lit": StringTag("true")
                })
                self.blocks.append((dx, dy + 1, dz, torch))

            elif top.startswith("wire"):
                # Parse wire connections (e.g., "wire:EW", "wire:NS", "wire:NESW")
                connections = top.split(":")[1] if ":" in top else ""

                # Default all sides to none
                wire_props = {
                    "north": StringTag("none"),
                    "south": StringTag("none"),
                    "east": StringTag("none"),
                    "west": StringTag("none"),
                    "power": StringTag("0")
                }

                # Set connections based on the specification
                if "N" in connections:
                    wire_props["north"] = StringTag("side")
                if "S" in connections:
                    wire_props["south"] = StringTag("side")
                if "E" in connections:
                    wire_props["east"] = StringTag("side")
                if "W" in connections:
                    wire_props["west"] = StringTag("side")

                wire = Block("minecraft", "redstone_wire", wire_props)
                self.blocks.append((dx, dy + 1, dz, wire))


class NOTGate(LogicCircuit):
    """
    NOT gate (Inverter)

    Truth table:
    A | Output
    --|-------
    0 |   1
    1 |   0

    Layout (3×2×2 blocks - width×height×depth):
    - Input: West side (redstone wire)
    - Output: North side (redstone wire)
    - Redstone torch on top of stone block creates NOT logic

    Note: Signal sources are external to the circuit.
    """

    def __init__(self, x: int, y: int, z: int):
        """
        Initialize a NOT gate at the specified origin.

        Args:
            x: X coordinate of the gate origin
            y: Y coordinate of the gate origin
            z: Z coordinate of the gate origin
        """
        super().__init__(x, y, z)

        # Build the NOT gate using helper method
        self._add_block(0, 0, 0, top="wire:EW")   # Input wire
        self._add_block(1, 0, 0)                  # Tower base
        self._add_block(1, 1, 0, top="torch")     # Torch on tower
        self._add_block(2, 1, 0, top="wire:EW")   # Output wire

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (-1, 0, 0)
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (3, 1, 0)  # Output
        ]


class NORGate(LogicCircuit):
    """
    NOR gate

    Truth table:
    A | B | Output
    --|---|-------
    0 | 0 |   1
    0 | 1 |   0
    1 | 0 |   0
    1 | 1 |   0

    Layout (3×3×2 blocks - width×height×depth):
    - Input A: West side (redstone wire)
    - Input B: East side (redstone wire)
    - Output: North side (redstone wire)
    - Two redstone torches on top of stone tower blocks create NOR logic

    Note: Signal sources are external to the circuit.
    """

    def __init__(self, x: int, y: int, z: int):
        """
        Initialize a NOR gate at the specified origin.

        Args:
            x: X coordinate of the gate origin
            y: Y coordinate of the gate origin
            z: Z coordinate of the gate origin
        """
        super().__init__(x, y, z)

        # Build the NOR gate using helper method
        # Base blocks with wires on top (Y=-1 stone, Y=0 wire)
        self._add_block(0, 0, 0, top="wire:EW")
        self._add_block(1, 0, 0)
        self._add_block(1, 1, 0, top="torch") 
        self._add_block(1, 1, 1, top="wire:NS")
        self._add_block(2, 0, 0, top="wire:EW")

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (-1, 0, 0),  # Input A
            (3, 0, 0)   # Input B
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (1, 1, 2)  # Output
        ]


class RedstoneFactory:
    """
    Factory class for building logic circuits in Minecraft worlds.

    The RedstoneFactory manages world manipulation and builds multiple circuits
    in a single world-loading session for efficiency.
    """

    def __init__(self, world_path: str, dimension: str = "minecraft:overworld"):
        """
        Initialize the factory.

        Args:
            world_path: Path to the Minecraft world save directory
            dimension: Minecraft dimension (default: "minecraft:overworld")
        """
        self.world_path = world_path
        self.dimension = dimension
        self.circuits: List[LogicCircuit] = []

    def add_circuit(self, circuit: LogicCircuit) -> "RedstoneFactory":
        """
        Add a circuit to be built.

        Args:
            circuit: LogicCircuit instance to build

        Returns:
            Self for method chaining
        """
        self.circuits.append(circuit)
        return self

    def build(self):
        """
        Build all added circuits in the Minecraft world.

        Loads the world once, places all blocks from all circuits, then saves.
        This is more efficient than building each circuit individually.
        """
        if not self.circuits:
            print("No circuits to build!")
            return

        # Load the world
        level = amulet.load_level(self.world_path)

        # Collect all blocks from all circuits
        total_blocks = 0
        for circuit in self.circuits:
            blocks = circuit.get_blocks()
            for x, y, z, block in blocks:
                level.set_version_block(
                    x, y, z,
                    self.dimension,
                    ("java", (1, 20, 1)),
                    block
                )
                total_blocks += 1

        # Save and close
        level.save()
        level.close()

        print(f"Successfully built {len(self.circuits)} circuit(s) with {total_blocks} blocks!")
