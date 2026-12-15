from typing import Any
from pydantic import Field
from GraphSystem.BaseNode import Node, Port, PortTypes, PortDirection

class AddNode(Node):
    name: str = "Add Numbers"
    type: str = "math_add"
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="a", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0),
        Port(name="b", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0),
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT),
    ])

    def execute(self) -> Any:
        # Logic goes here
        pass