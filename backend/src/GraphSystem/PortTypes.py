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

class PortDirection(str, Enum):
    """
    Define the direction of data flow through a port.
    """
    INPUT = "Input"
    OUTPUT = "Output"