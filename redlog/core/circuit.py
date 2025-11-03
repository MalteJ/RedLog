"""
Logic Circuit Base Class

This module provides the base class for all logic circuits and gates.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Tuple
from amulet.api.block import Block
from amulet_nbt import StringTag


class Rotation(Enum):
    """
    Rotation angles for circuits around the Y axis.

    Attributes:
        NONE: No rotation (0°)
        CLOCKWISE_90: 90° clockwise rotation
        CLOCKWISE_180: 180° rotation
        CLOCKWISE_270: 270° clockwise rotation (same as 90° counter-clockwise)
    """
    NONE = 0
    CLOCKWISE_90 = 90
    CLOCKWISE_180 = 180
    CLOCKWISE_270 = 270


class WireConnection(Enum):
    """
    Wire connection patterns for redstone wire.

    Attributes:
        NONE: No connections (dot)
        NORTH_SOUTH: Connects North-South
        EAST_WEST: Connects East-West
        ALL: Connects all four directions (NESW)
    """
    NONE = ""
    NORTH_SOUTH = "NS"
    EAST_WEST = "EW"
    ALL = "NESW"


class ComponentType(Enum):
    """
    Types of redstone components that can be placed on top of blocks.

    Attributes:
        TORCH: Redstone torch
        WIRE: Redstone wire with specified connections (use with WireConnection)
    """
    TORCH = "torch"
    WIRE = "wire"


class Port:
    """
    Represents an input or output port on a logic circuit.

    Ports are connection points that can be wired together in a circuit graph.
    Each port has a name and belongs to a parent circuit.
    """

    def __init__(self, parent: "LogicCircuit", name: str, port_type: str, index: int):
        """
        Initialize a port.

        Args:
            parent: The LogicCircuit this port belongs to
            name: Human-readable name for the port
            port_type: Either "input" or "output"
            index: Index in the parent's input/output list
        """
        self.parent = parent
        self.name = name
        self.port_type = port_type
        self.index = index

    def __repr__(self):
        return f"Port({self.parent.__class__.__name__}.{self.name})"


class LogicCircuit(ABC):
    """
    Base class for all logic circuits and gates.

    LogicCircuits define the block layout for a circuit at a specific position.
    They do not handle world manipulation - use RedstoneFactory to build circuits.

    Child classes populate the `blocks` list with RELATIVE coordinates during initialization.
    The blocks list stores (dx, dy, dz, Block) tuples where dx/dy/dz are offsets from origin.
    """

    def __init__(self, x: int = None, y: int = None, z: int = None, rotation: Rotation | int = Rotation.NONE):
        """
        Initialize a logic circuit at the specified origin.

        Args:
            x: X coordinate of the circuit origin (None for position-free logical circuits)
            y: Y coordinate of the circuit origin (None for position-free logical circuits)
            z: Z coordinate of the circuit origin (None for position-free logical circuits)
            rotation: Rotation around Y axis (Rotation enum or int for backwards compatibility)
        """
        self.origin_x = x
        self.origin_y = y
        self.origin_z = z
        # Accept both Rotation enum and int for backwards compatibility
        if isinstance(rotation, Rotation):
            self.rotation = rotation.value
        else:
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

    @abstractmethod
    def get_input_names(self) -> List[str]:
        """
        Get the names of all input ports.

        Returns:
            List of input port names in the same order as get_input_positions()
        """
        pass

    @abstractmethod
    def get_output_names(self) -> List[str]:
        """
        Get the names of all output ports.

        Returns:
            List of output port names in the same order as get_output_positions()
        """
        pass

    def input(self, name: str) -> Port:
        """
        Get an input port by name.

        Args:
            name: Name of the input port

        Returns:
            Port object

        Raises:
            AssertionError: If port name not found
        """
        names = self.get_input_names()
        assert name in names, f"Input port '{name}' not found in {self.__class__.__name__}. Available: {names}"
        index = names.index(name)
        return Port(self, name, "input", index)

    def output(self, name: str) -> Port:
        """
        Get an output port by name.

        Args:
            name: Name of the output port

        Returns:
            Port object

        Raises:
            AssertionError: If port name not found
        """
        names = self.get_output_names()
        assert name in names, f"Output port '{name}' not found in {self.__class__.__name__}. Available: {names}"
        index = names.index(name)
        return Port(self, name, "output", index)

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

    def _add_block(
        self,
        dx: int,
        dy: int,
        dz: int,
        top: ComponentType = None,
        wire_connection: WireConnection = None
    ):
        """
        Helper method to add a white concrete block with optional component on top.

        Adds a white concrete block at the specified position and optionally places
        a redstone component on top of it. Applies rotation automatically.

        Args:
            dx: X offset from origin (before rotation)
            dy: Y offset from origin
            dz: Z offset from origin (before rotation)
            top: Optional component to place on top (ComponentType enum)
            wire_connection: Wire connection pattern (WireConnection enum, required if top is WIRE)

        Examples:
            self._add_block(0, 0, 0, ComponentType.TORCH)
            self._add_block(1, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)
            self._add_block(2, 0, 0)  # Just white concrete block
        """
        # Apply rotation to coordinates
        rdx, rdy, rdz = self._rotate_coords(dx, dy, dz)

        # Add the white concrete block
        concrete = Block("minecraft", "white_concrete")
        self.blocks.append((rdx, rdy, rdz, concrete))

        # Add component on top if specified
        if top is not None:
            if top == ComponentType.TORCH:
                # Redstone torch on top
                torch = Block("minecraft", "redstone_torch", {
                    "lit": StringTag("true")
                })
                # Rotate the top position as well
                top_rdx, top_rdy, top_rdz = self._rotate_coords(dx, dy + 1, dz)
                self.blocks.append((top_rdx, top_rdy, top_rdz, torch))

            elif top == ComponentType.WIRE:
                if wire_connection is None:
                    raise ValueError("wire_connection must be specified when top is ComponentType.WIRE")

                # Get the connection string
                connections = wire_connection.value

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
