"""
Logic Circuit Base Class

This module provides the base class for all logic circuits and gates.
"""

from abc import ABC, abstractmethod
from typing import List, Tuple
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

    def __init__(self, x: int, y: int, z: int, rotation: int = 0):
        """
        Initialize a logic circuit at the specified origin.

        Args:
            x: X coordinate of the circuit origin
            y: Y coordinate of the circuit origin
            z: Z coordinate of the circuit origin
            rotation: Rotation in degrees (0, 90, 180, 270) around Y axis
        """
        self.origin_x = x
        self.origin_y = y
        self.origin_z = z
        self.rotation = rotation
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

    def _rotate_coords(self, dx: int, dy: int, dz: int) -> Tuple[int, int, int]:
        """
        Rotate coordinates around Y axis based on self.rotation.

        Args:
            dx: X offset
            dy: Y offset
            dz: Z offset

        Returns:
            Rotated (dx, dy, dz) tuple
        """
        if self.rotation == 0:
            return (dx, dy, dz)
        elif self.rotation == 90:
            # 90° clockwise: (x, y, z) -> (z, y, -x)
            return (dz, dy, -dx)
        elif self.rotation == 180:
            # 180°: (x, y, z) -> (-x, y, -z)
            return (-dx, dy, -dz)
        elif self.rotation == 270:
            # 270° clockwise: (x, y, z) -> (-z, y, x)
            return (-dz, dy, dx)
        else:
            raise ValueError(f"Invalid rotation: {self.rotation}. Must be 0, 90, 180, or 270.")

    def _rotate_wire_connections(self, connections: str) -> str:
        """
        Rotate wire connections (NESW) based on self.rotation.

        Args:
            connections: String containing N, E, S, W

        Returns:
            Rotated connection string
        """
        if self.rotation == 0:
            return connections

        # Map each direction to rotated direction
        rotation_map = {
            90: {'N': 'E', 'E': 'S', 'S': 'W', 'W': 'N'},
            180: {'N': 'S', 'E': 'W', 'S': 'N', 'W': 'E'},
            270: {'N': 'W', 'E': 'N', 'S': 'E', 'W': 'S'}
        }

        if self.rotation not in rotation_map:
            raise ValueError(f"Invalid rotation: {self.rotation}")

        rotated = ''.join(rotation_map[self.rotation].get(c, c) for c in connections)
        return rotated

    def _add_block(self, dx: int, dy: int, dz: int, top: str = None):
        """
        Helper method to add a stone block with optional component on top.

        Adds a stone block at the specified position and optionally places
        a redstone component on top of it. Applies rotation automatically.

        Args:
            dx: X offset from origin (before rotation)
            dy: Y offset from origin
            dz: Z offset from origin (before rotation)
            top: Optional description of component on top. Examples:
                 - "torch" - redstone torch
                 - "wire" - redstone wire (no specific connections)
                 - "wire:NS" - redstone wire connecting North-South
                 - "wire:EW" - redstone wire connecting East-West
                 - "wire:NESW" - redstone wire connecting all directions
                 - None - nothing on top (plain block)
        """
        # Apply rotation to coordinates
        rdx, rdy, rdz = self._rotate_coords(dx, dy, dz)

        # Add the stone block
        stone = Block("minecraft", "stone")
        self.blocks.append((rdx, rdy, rdz, stone))

        # Add component on top if specified
        if top is not None:
            if top == "torch":
                # Redstone torch on top
                torch = Block("minecraft", "redstone_torch", {
                    "lit": StringTag("true")
                })
                # Rotate the top position as well
                top_rdx, top_rdy, top_rdz = self._rotate_coords(dx, dy + 1, dz)
                self.blocks.append((top_rdx, top_rdy, top_rdz, torch))

            elif top.startswith("wire"):
                # Parse wire connections (e.g., "wire:EW", "wire:NS", "wire:NESW")
                connections = top.split(":")[1] if ":" in top else ""

                # Rotate the wire connections
                rotated_connections = self._rotate_wire_connections(connections)

                # Default all sides to none
                wire_props = {
                    "north": StringTag("none"),
                    "south": StringTag("none"),
                    "east": StringTag("none"),
                    "west": StringTag("none"),
                    "power": StringTag("0")
                }

                # Set connections based on the rotated specification
                if "N" in rotated_connections:
                    wire_props["north"] = StringTag("side")
                if "S" in rotated_connections:
                    wire_props["south"] = StringTag("side")
                if "E" in rotated_connections:
                    wire_props["east"] = StringTag("side")
                if "W" in rotated_connections:
                    wire_props["west"] = StringTag("side")

                wire = Block("minecraft", "redstone_wire", wire_props)
                # Rotate the top position as well
                top_rdx, top_rdy, top_rdz = self._rotate_coords(dx, dy + 1, dz)
                self.blocks.append((top_rdx, top_rdy, top_rdz, wire))
