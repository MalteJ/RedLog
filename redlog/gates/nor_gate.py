"""
NOR Gate implementation
"""

from typing import List, Tuple
from redlog.core import LogicCircuit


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

    def __init__(self, x: int, y: int, z: int, rotation: int = 0):
        """
        Initialize a NOR gate at the specified origin.

        Args:
            x: X coordinate of the gate origin
            y: Y coordinate of the gate origin
            z: Z coordinate of the gate origin
            rotation: Rotation in degrees (0, 90, 180, 270) around Y axis
        """
        super().__init__(x, y, z, rotation)

        # Build the NOR gate using helper method
        self._add_block(0, 0, 0, top="wire:EW")
        self._add_block(1, 0, 0)
        self._add_block(1, 1, 0, top="torch")
        self._add_block(1, 1, 1, top="wire:NS")
        self._add_block(2, 0, 0, top="wire:EW")

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x - 1, self.origin_y, self.origin_z),  # Input A
            (self.origin_x + 3, self.origin_y, self.origin_z)   # Input B
        ]

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        return [
            (self.origin_x + 1, self.origin_y + 1, self.origin_z + 2)  # Output
        ]
