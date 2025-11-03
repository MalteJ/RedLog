"""
Redstone Factory for Building Circuits

This module provides the RedstoneFactory class for building circuits in Minecraft worlds.
"""

from typing import List, TYPE_CHECKING
import amulet

if TYPE_CHECKING:
    from .circuit import LogicCircuit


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
        self.circuits: List["LogicCircuit"] = []

    def add_circuit(self, circuit: "LogicCircuit") -> "RedstoneFactory":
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
