"""
Circuit Graph - Composite circuit container for building complex logic

This module provides the Circuit class for composing multiple gates and sub-circuits
into a logical graph structure before placement and routing.
"""

from typing import List, Tuple, Dict, Optional
from .circuit import LogicCircuit, Port, Rotation


class Connection:
    """Represents a wire connection between two ports."""

    def __init__(self, source: Port, target: Port):
        """
        Create a connection between two ports.

        Args:
            source: Output port
            target: Input port
        """
        self.source = source
        self.target = target

    def __repr__(self):
        return f"Connection({self.source} -> {self.target})"


class Circuit(LogicCircuit):
    """
    Composite circuit container for building complex logic circuits.

    Circuit allows you to:
    - Add child gates and sub-circuits
    - Connect outputs to inputs
    - Define external interface (inputs/outputs)
    - Build hierarchical, composable designs

    Example:
        circuit = Circuit(name="XOR")
        not1 = circuit.add_logic(NOTGate())
        not2 = circuit.add_logic(NOTGate())
        nor1 = circuit.add_logic(NORGate())

        circuit.connect(not1.outputs[0], nor1.inputs[0])
        circuit.connect(not2.outputs[0], nor1.inputs[1])

        circuit.add_input(not1.inputs[0], "A")
        circuit.add_input(not2.inputs[0], "B")
        circuit.add_output(nor1.outputs[0], "Y")
    """

    def __init__(self, name: str = "Circuit", x: int = None, y: int = None, z: int = None, rotation: Rotation | int = Rotation.NONE):
        """
        Initialize a circuit container.

        Args:
            name: Name of the circuit
            x: X coordinate (optional, for placed circuits)
            y: Y coordinate (optional, for placed circuits)
            z: Z coordinate (optional, for placed circuits)
            rotation: Rotation around Y axis
        """
        super().__init__(x, y, z, rotation)
        self.name = name
        self._children: List[LogicCircuit] = []
        self._connections: List[Connection] = []
        self._external_inputs: Dict[str, Port] = {}  # name -> Port
        self._external_outputs: Dict[str, Port] = {}  # name -> Port

    def add_logic(self, circuit: LogicCircuit) -> LogicCircuit:
        """
        Add a gate or sub-circuit to this circuit.

        Args:
            circuit: LogicCircuit instance (gate or sub-circuit)

        Returns:
            The added circuit (for chaining and connection)
        """
        self._children.append(circuit)
        return circuit

    def connect(self, source: Port, target: Port):
        """
        Connect an output port to an input port.

        Args:
            source: Output port from a child circuit
            target: Input port of a child circuit

        Raises:
            ValueError: If ports are invalid
        """
        if source.port_type != "output":
            raise ValueError(f"Source must be an output port, got {source.port_type}")
        if target.port_type != "input":
            raise ValueError(f"Target must be an input port, got {target.port_type}")

        connection = Connection(source, target)
        self._connections.append(connection)

    def add_input(self, internal_port: Port, name: str):
        """
        Expose an internal input as an external circuit input.

        Args:
            internal_port: Input port from a child circuit
            name: Name for this external input
        """
        if internal_port.port_type != "input":
            raise ValueError(f"Can only expose input ports, got {internal_port.port_type}")
        self._external_inputs[name] = internal_port

    def add_output(self, internal_port: Port, name: str):
        """
        Expose an internal output as an external circuit output.

        Args:
            internal_port: Output port from a child circuit
            name: Name for this external output
        """
        if internal_port.port_type != "output":
            raise ValueError(f"Can only expose output ports, got {internal_port.port_type}")
        self._external_outputs[name] = internal_port

    def get_input_positions(self) -> List[Tuple[int, int, int]]:
        """Get absolute input positions (delegated to internal ports)."""
        positions = []
        for name in sorted(self._external_inputs.keys()):
            port = self._external_inputs[name]
            parent_positions = port.parent.get_input_positions()
            positions.append(parent_positions[port.index])
        return positions

    def get_output_positions(self) -> List[Tuple[int, int, int]]:
        """Get absolute output positions (delegated to internal ports)."""
        positions = []
        for name in sorted(self._external_outputs.keys()):
            port = self._external_outputs[name]
            parent_positions = port.parent.get_output_positions()
            positions.append(parent_positions[port.index])
        return positions

    def get_input_names(self) -> List[str]:
        """Get names of external inputs."""
        return sorted(self._external_inputs.keys())

    def get_output_names(self) -> List[str]:
        """Get names of external outputs."""
        return sorted(self._external_outputs.keys())

    def flatten(self) -> List[LogicCircuit]:
        """
        Flatten the circuit hierarchy to a list of atomic gates.

        Returns:
            List of all gates (recursively flattened)
        """
        gates = []
        for child in self._children:
            if isinstance(child, Circuit):
                # Recursively flatten sub-circuits
                gates.extend(child.flatten())
            else:
                # Atomic gate
                gates.append(child)
        return gates

    def get_connections(self) -> List[Connection]:
        """
        Get all connections in this circuit.

        Returns:
            List of Connection objects
        """
        return self._connections.copy()

    def to_mermaid(self) -> str:
        """
        Export circuit graph to Mermaid diagram format.

        Returns:
            Mermaid diagram as string
        """
        lines = ["graph LR"]

        # Add nodes for each child
        node_ids = {}
        for i, child in enumerate(self._children):
            node_id = f"node{i}"
            node_ids[id(child)] = node_id

            if isinstance(child, Circuit):
                # Sub-circuit
                lines.append(f"    {node_id}[\"{child.name}\"]")
                lines.append(f"    style {node_id} fill:#e1f5ff,stroke:#01579b")
            else:
                # Atomic gate
                gate_type = child.__class__.__name__
                lines.append(f"    {node_id}[\"{gate_type}\"]")
                lines.append(f"    style {node_id} fill:#fff9c4,stroke:#f57f17")

        # Add connections
        for conn in self._connections:
            source_id = node_ids[id(conn.source.parent)]
            target_id = node_ids[id(conn.target.parent)]
            label = f"{conn.source.name}->{conn.target.name}"
            lines.append(f"    {source_id} -->|{label}| {target_id}")

        # Add external inputs
        if self._external_inputs:
            for name, port in self._external_inputs.items():
                target_id = node_ids[id(port.parent)]
                lines.append(f"    IN_{name}([{name}]) --> {target_id}")
                lines.append(f"    style IN_{name} fill:#c8e6c9,stroke:#2e7d32")

        # Add external outputs
        if self._external_outputs:
            for name, port in self._external_outputs.items():
                source_id = node_ids[id(port.parent)]
                lines.append(f"    {source_id} --> OUT_{name}([{name}])")
                lines.append(f"    style OUT_{name} fill:#ffccbc,stroke:#d84315")

        return "\n".join(lines)

    def __repr__(self):
        return f"Circuit({self.name}, {len(self._children)} children, {len(self._connections)} connections)"
