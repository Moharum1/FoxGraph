from typing import Any
from pydantic import Field
from GraphSystem.AgentClient import DEFAULT_NVIDIA_MODEL, run_agent
import asyncio
from GraphSystem.BaseNode import Node, Port, PortTypes, PortDirection, RenderMode


class AddNode(Node):
    category: str = "Math"
    name: str = "Add Numbers"
    type: str = "math_add"
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="a", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0, connectedNode=[]),
        Port(name="b", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0, connectedNode=[]),
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT, connectedNode=[]),
    ])

    async def execute(self) -> Any:
        self.ports[2].value = (self.ports[0].value or 0.0) + (self.ports[1].value or 0.0)
        return self.ports[2].value

class ConstantFloatNode(Node):
    category: str = "Constants"
    name: str = "Constant Float"
    type: str = "constant_float"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT, value=0.0),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantIntNode(Node):
    category: str = "Constants"
    name: str = "Constant Int"
    type: str = "constant_int"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.INT, direction=PortDirection.OUTPUT, value=0),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantBoolNode(Node):
    category: str = "Constants"
    name: str = "Constant Bool"
    type: str = "constant_bool"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.BOOL, direction=PortDirection.OUTPUT, value=False),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantStringNode(Node):
    category: str = "Constants"
    name: str = "Constant String"
    type: str = "constant_string"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.STRING, direction=PortDirection.OUTPUT, value=""),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class XmlFileUploadNode(Node):
    category: str = "Input"
    name: str = "XML File Upload"
    type: str = "file_upload_xml"
    render_mode: RenderMode = RenderMode.CUSTOM
    filename: str = ""
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.STRING, direction=PortDirection.OUTPUT, value=""),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class AgentNode(Node):
    category: str = "AI"
    name: str = "AI Agent"
    type: str = "ai_agent"
    render_mode: RenderMode = RenderMode.CUSTOM
    agent_name: str = "Assistant"
    model: str = DEFAULT_NVIDIA_MODEL
    system_prompt: str = ""
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="prompt", type=PortTypes.STRING, direction=PortDirection.INPUT, value=""),
        Port(name="context", type=PortTypes.STRING, direction=PortDirection.INPUT, value=""),
        Port(name="result", type=PortTypes.STRING, direction=PortDirection.OUTPUT, value=""),
    ])

    def _build_input(self) -> str:
        prompt = self.ports[0].value or ""
        context = self.ports[1].value or ""
        if context:
            return f"Context:\n{context}\n\nPrompt:\n{prompt}"
        return prompt

    async def execute_async(self) -> Any:
        output = await run_agent(
            name=self.agent_name,
            prompt=self._build_input(),
            instructions=self.system_prompt,
            model=self.model,
        )
        self.ports[2].value = output
        return output

    async def execute(self) -> Any:
        return await self.execute_async()


class OutputIntNode(Node):
    category: str = "Output"
    name: str = "Integer Output"
    type: str = "output_int"
    render_mode: RenderMode = RenderMode.OUTPUT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.INT, direction=PortDirection.INPUT, value=None),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class OutputStringNode(Node):
    category: str = "Output"
    name: str = "String Output"
    type: str = "output_string"
    render_mode: RenderMode = RenderMode.OUTPUT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.STRING, direction=PortDirection.INPUT, value=None),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value
