import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from GraphSystem import (
    AddNode,
    ConstantBoolNode,
    ConstantFloatNode,
    ConstantIntNode,
)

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
    return [
        AddNode.JsonSchema(),
        ConstantFloatNode.JsonSchema(),
        ConstantIntNode.JsonSchema(),
        ConstantBoolNode.JsonSchema(),
    ]


def run(host: str = "127.0.0.1", port: int = 8000, reload: bool = True) -> None:
    uvicorn.run("backend.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    run()
