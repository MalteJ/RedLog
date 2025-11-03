"""
Example usage of Logic Gates with RedstoneFactory

This script demonstrates how to use logic gate classes with the RedstoneFactory
to build redstone circuits in Minecraft worlds.
"""

from redlog.core import RedstoneFactory, Rotation
from redlog.gates import NOTGate, NORGate


def read_world_config(config_path: str = "world-path.txt"):
    """
    Read world path and default coordinates from config file.

    Args:
        config_path: Path to the config file

    Returns:
        Tuple of (world_path, x, y, z)
    """
    with open(config_path, 'r') as f:
        lines = f.readlines()
        world_path = lines[0].strip()
        coords = lines[2].strip().split(',')
        x, y, z = int(coords[0]), int(coords[1]), int(coords[2])
    return world_path, x, y, z


def example_single_not_gate():
    """
    Example 1: Build a single NOT gate using RedstoneFactory
    """
    print("Example 1: Building a single NOT gate")

    # Read world configuration
    world_path, x, y, z = read_world_config()

    # Create factory
    factory = RedstoneFactory(world_path)

    # Create NOT gate
    not_gate = NOTGate(x, y, z)

    # Add to factory and build
    factory.add_circuit(not_gate).build()

    print(f"NOT gate built at ({x}, {y}, {z})")
    print(f"  Input position: {not_gate.get_input_positions()[0]}")
    print(f"  Output position: {not_gate.get_output_positions()[0]}")
    print(f"  Dimensions (W×H×D): {not_gate.get_dimensions()}")


def example_single_nor_gate():
    """
    Example 2: Build a single NOR gate using RedstoneFactory
    """
    print("Example 2: Building a single NOR gate")

    # Read world configuration
    world_path, x, y, z = read_world_config()

    # Create factory
    factory = RedstoneFactory(world_path)

    # Create NOR gate (gates are just data - no world access needed!)
    nor_gate = NORGate(x+4, y+1, z)

    # Add to factory and build
    factory.add_circuit(nor_gate).build()

    print(f"NOR gate built at ({x}, {y}, {z})")
    print(f"  Input A position: {nor_gate.get_input_positions()[0]}")
    print(f"  Input B position: {nor_gate.get_input_positions()[1]}")
    print(f"  Output position: {nor_gate.get_output_positions()[0]}")
    print(f"  Dimensions (W×H×D): {nor_gate.get_dimensions()}")


def example_multiple_nor_gates():
    """
    Example 3: Build multiple NOR gates in a line - efficiently!
    """
    print("\nExample 3: Building multiple NOR gates in a line")

    world_path, x, y, z = read_world_config()

    # Create factory
    factory = RedstoneFactory(world_path)

    # Create 5 NOR gates spaced 10 blocks apart
    gates = []
    for i in range(5):
        gate = NORGate(x + (i * 10), y, z)
        gates.append(gate)
        factory.add_circuit(gate)
        print(f"NOR gate {i+1} at ({gate.origin_x}, {gate.origin_y}, {gate.origin_z})")

    # Build all gates in one operation!
    print("\nBuilding all gates...")
    factory.build()


def example_loop_create_gates():
    """
    Example 4: Create multiple NOR gates in a loop
    """
    print("\nExample 4: Creating NOR gates in a loop")

    world_path, x, y, z = read_world_config()

    # Create factory
    factory = RedstoneFactory(world_path)

    # Create gates by directly instantiating NORGate
    for i in range(3):
        # Space gates 15 blocks apart along the Z axis
        gate = NORGate(x, y, z + (i * 15))
        factory.add_circuit(gate)
        print(f"NOR gate {i+1} at ({gate.origin_x}, {gate.origin_y}, {gate.origin_z})")

    # Build all at once
    factory.build()


def example_method_chaining():
    """
    Example 5: Demonstrate method chaining with RedstoneFactory
    """
    print("\nExample 5: Method chaining for elegant syntax")

    world_path, x, y, z = read_world_config()

    # Build multiple gates with elegant method chaining
    (RedstoneFactory(world_path)
        .add_circuit(NORGate(x, y, z))
        .add_circuit(NORGate(x, y, z + 10))
        .add_circuit(NORGate(x, y, z + 20))
        .build())

    print(f"Built 3 NOR gates using method chaining!")


def example_test_truth_table():
    """
    Example 6: Build a NOR gate for testing its truth table
    """
    print("\nExample 6: Building NOR gate for truth table testing")
    print("\nNOR Gate Truth Table:")
    print("A | B | Output")
    print("--|---|-------")
    print("0 | 0 |   1")
    print("0 | 1 |   0")
    print("1 | 0 |   0")
    print("1 | 1 |   0")

    world_path, x, y, z = read_world_config()

    # Create and build a NOR gate
    factory = RedstoneFactory(world_path)
    nor_gate = NORGate(x, y, z)
    factory.add_circuit(nor_gate).build()

    print(f"\nNOR gate built at ({x}, {y}, {z})")
    print("Place external signal sources (levers, torches) to test the truth table!")


def example_rotation():
    """
    Example 7: Build gates with different rotations using type-safe enums
    """
    print("\nExample 7: Building gates with rotation")

    world_path, x, y, z = read_world_config()
    factory = RedstoneFactory(world_path)

    # Create 4 NOT gates with different rotations using Rotation enum
    print("\nBuilding NOT gates at different rotations:")
    rotations = [
        (Rotation.NONE, "0°"),
        (Rotation.CLOCKWISE_90, "90°"),
        (Rotation.CLOCKWISE_180, "180°"),
        (Rotation.CLOCKWISE_270, "270°")
    ]

    for i, (rotation, label) in enumerate(rotations):
        gate = NOTGate(x + (i * 10), y, z, rotation=rotation)
        factory.add_circuit(gate)
        print(f"  {label} rotation at ({gate.origin_x}, {gate.origin_y}, {gate.origin_z})")

    # Build all gates
    factory.build()
    print("\nAll gates built with different orientations!")


if __name__ == "__main__":
    print("=" * 60)
    print("Logic Gates Example Usage - RedstoneFactory Pattern")
    print("=" * 60)

    # Uncomment the example you want to run:

    # Example 1: Build a single NOT gate
    example_single_not_gate()

    # Example 2: Build a single NOR gate
    example_single_nor_gate()

    # Example 3: Build multiple NOR gates in a line (efficient!)
    # example_multiple_nor_gates()

    # Example 4: Loop create gates
    # example_loop_create_gates()

    # Example 5: Method chaining
    # example_method_chaining()

    # Example 6: Test truth table
    # example_test_truth_table()

    # Example 7: Rotation
    # example_rotation()

    print("\nUncomment one of the example functions above to run it!")
    print("Edit the world-path.txt file to set your world and coordinates.")
    print("\nNOTE: Currently implemented gates: NOT, NOR")
    print("  - Gates are lightweight data structures (no world_path)")
    print("  - RedstoneFactory handles all world manipulation")
    print("  - Build multiple circuits efficiently in one operation")
    print("  - Blocks list is populated during gate initialization")
    print("  - Signal sources (levers, torches) are external to circuits")
