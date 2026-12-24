import inspect
from typing import Any
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from GraphSystem.PortTypes import PortDirection
from fastapi.sse import EventSourceResponse, ServerSentEvent
from graphlib import CycleError, TopologicalSorter
from GraphSystem import (
    AddNode,
    AgentNode,
    BulkReplaceNode,
    ConstantBoolNode,
    ConstantFloatNode,
    ConstantIntNode,
    ConstantStringNode,
    Node,
    OutputIntNode,
    OutputStringNode,
    HMIFileUploadNode,
    QueryNode,
    ToExcelNode,
)

NODE_REGISTRY: dict[str, type[Node]] = {
    "math_add": AddNode,
    "constant_float": ConstantFloatNode,
    "constant_int": ConstantIntNode,
    "constant_bool": ConstantBoolNode,
    "constant_string": ConstantStringNode,
    "hmi_file_upload": HMIFileUploadNode,
    "ai_agent": AgentNode,
    "output_int": OutputIntNode,
    "output_string": OutputStringNode,
    "query_dict": QueryNode,
    "bulk_replace": BulkReplaceNode,
    "to_excel": ToExcelNode,
}

app = FastAPI(title="FoxGraph Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/api/v1/NodesInfo")
async def nodes_info():
    return [cls.JsonSchema() for cls in NODE_REGISTRY.values()]


@app.post("/api/v1/run", response_class=EventSourceResponse)
async def run_graph(raw_nodes: list[dict[str, Any]]):
    parsed_nodes: dict[str, Node] = {}

    for raw_node in raw_nodes:
        node_type = raw_node.get("type")
        node_cls = NODE_REGISTRY.get(node_type) if isinstance(node_type, str) else None
        if node_cls is None:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown node type: {node_type!r}",
            )
        try:
            parsed_nodes[raw_node["id"]] = node_cls.model_validate(raw_node)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors()) from exc

    ordered_nodes = await _SortNodes(list(parsed_nodes.values()))

    # UPSTREAM DATA FLOW
    for node_id in ordered_nodes:
        node = parsed_nodes[node_id]
        for port in node.ports:
            if port.direction == PortDirection.INPUT:
                for dependecy in port.connectedNode:
                    for up_port in parsed_nodes[dependecy].ports:
                        if up_port.direction == PortDirection.OUTPUT and node.id in up_port.connectedNode:
                            port.value = up_port.value

        yield ServerSentEvent(
            event="current_node_exec",
            data=node_id
        )
        # EXECUTION
        if hasattr(node, "execute_async"):
            await node.execute_async()
        else:
            result = node.execute()
            if inspect.isawaitable(result):
                await result

        # YIELD TO FRONTEND
        yield ServerSentEvent(
            event="execution_update",
            data=node.model_dump(mode="json")
        )

async def _SortNodes(nodes: list[Node]) -> list[str]:
    ts: TopologicalSorter[str] = TopologicalSorter()
    for node in nodes:
        deps = [
            dependency
            for port in node.ports
            if port.direction == PortDirection.INPUT
            for dependency in port.connectedNode
        ]
        ts.add(node.id, *deps)
    return list(ts.static_order())


def run(host: str = "127.0.0.1", port: int = 8000, reload: bool = True) -> None:
    uvicorn.run("backend.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    run()
