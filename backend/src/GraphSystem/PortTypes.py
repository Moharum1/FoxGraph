from enum import Enum

class PortTypes(str, Enum):
    """
    Define the types of data that can be passed through a port.
    """
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    BOOL = "bool"
    LIST = "list"
    DICT = "dict"
    XML = "xml"

class PortDirection(str, Enum):
    """
    Define the direction of data flow through a port.
    """
    INPUT = "Input"
    OUTPUT = "Output"

class RenderMode(str, Enum):
    """
    Define the types of nodes.
    """
    STANDARD = "standard"  # Generic FoxNode (inputs left, outputs right)
    CONSTANT = "constant"  # Inline value editor based on output port type
    OUTPUT = "output"      # Read-only display node (input port only)
    CUSTOM = "custom"      # Looks up a dedicated Svelte component by node.type