from typing import Any
from pydantic import Field
from GraphSystem.BaseNode import Node, Port, PortTypes, PortDirection, RenderMode


class AddNode(Node):
    name: str = "Add Numbers"
    type: str = "math_add"
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="a", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0),
        Port(name="b", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0),
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT),
    ])

    def execute(self) -> Any:
        return (self.ports[0].value or 0.0) + (self.ports[1].value or 0.0)


class ConstantFloatNode(Node):
    name: str = "Constant Float"
    type: str = "constant_float"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT, value=0.0),
    ])

    def execute(self) -> Any:
        return self.ports[0].value


class ConstantIntNode(Node):
    name: str = "Constant Int"
    type: str = "constant_int"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.INT, direction=PortDirection.OUTPUT, value=0),
    ])

    def execute(self) -> Any:
        return self.ports[0].value


class ConstantBoolNode(Node):
    name: str = "Constant Bool"
    type: str = "constant_bool"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.BOOL, direction=PortDirection.OUTPUT, value=False),
    ])

    def execute(self) -> Any:
        return self.ports[0].value
