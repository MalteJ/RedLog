"""
NOR Gate implementation
"""

from typing import List, Tuple
from redlog.core import LogicCircuit, Rotation, ComponentType, WireConnection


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

    def __init__(self, x: int = None, y: int = None, z: int = None, rotation: Rotation | int = Rotation.NONE):
        """
        Initialize a NOR gate at the specified origin.

        Args:
            x: X coordinate of the gate origin (None for position-free)
            y: Y coordinate of the gate origin (None for position-free)
            z: Z coordinate of the gate origin (None for position-free)
            rotation: Rotation around Y axis (Rotation enum or int)
        """
        super().__init__(x, y, z, rotation)

        # Build the NOR gate using helper method with type-safe enums
        self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)
        self._add_block(1, 0, 0)
        self._add_block(1, 1, 0, ComponentType.TORCH)
        self._add_block(1, 1, 1, ComponentType.WIRE, WireConnection.NORTH_SOUTH)
        self._add_block(2, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x - 1, self.origin_y, self.origin_z),  # Input A
            (self.origin_x + 3, self.origin_y, self.origin_z)   # Input B
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x + 1, self.origin_y + 1, self.origin_z + 2)  # Output
        ]

    def get_input_names(self) -> List[str]:
        return ["A", "B"]

    def get_output_names(self) -> List[str]:
        return ["Y"]
