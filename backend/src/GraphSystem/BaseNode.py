from abc import ABC, abstractmethod
from typing import Any, List
from pydantic import BaseModel, Field
from GraphSystem.PortTypes import PortTypes, PortDirection, RenderMode

class Port(BaseModel):
    """
    Represents a single input or output port on a node.
    """
    name: str
    type: PortTypes
    direction: PortDirection
    value: Any = None

class Node(BaseModel, ABC):
    """
    Represents a single node in the graph.
    """
    name: str
    type: str
    render_mode: RenderMode = RenderMode.STANDARD
    ports: List[Port] = Field(default_factory=list)


    @classmethod
    def JsonSchema(cls) -> dict[str, Any]:
        """
        Generate JSON schema for the node type.
        """
        return cls().model_dump(mode="json")

    @abstractmethod
    def execute(self) -> Any:
        """
        Execute the node's logic.
        """
        pass