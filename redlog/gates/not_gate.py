"""
NOT Gate (Inverter) implementation
"""

from typing import List, Tuple
from redlog.core import LogicCircuit, Rotation, ComponentType, WireConnection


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
    - Output: East side (redstone wire)
    - Redstone torch on top of stone block creates NOT logic

    Note: Signal sources are external to the circuit.
    """

    def __init__(self, x: int = None, y: int = None, z: int = None, rotation: Rotation | int = Rotation.NONE):
        """
        Initialize a NOT gate at the specified origin.

        Args:
            x: X coordinate of the gate origin (None for position-free)
            y: Y coordinate of the gate origin (None for position-free)
            z: Z coordinate of the gate origin (None for position-free)
            rotation: Rotation around Y axis (Rotation enum or int)
        """
        super().__init__(x, y, z, rotation)

        # Build the NOT gate using helper method with type-safe enums
        self._add_block(0, 0, 0, ComponentType.WIRE, WireConnection.EAST_WEST)   # Input wire
        self._add_block(1, 0, 0)                                                  # Tower base
        self._add_block(1, 1, 0, ComponentType.TORCH)                             # Torch on tower
        self._add_block(2, 1, 0, ComponentType.WIRE, WireConnection.EAST_WEST)   # Output wire

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x - 1, self.origin_y, self.origin_z)
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x + 3, self.origin_y + 1, self.origin_z)  # Output
        ]

    def get_input_names(self) -> List[str]:
        return ["A"]

    def get_output_names(self) -> List[str]:
        return ["Y"]
