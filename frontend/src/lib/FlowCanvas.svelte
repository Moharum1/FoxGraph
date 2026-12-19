<script lang="ts">
  import {
    SvelteFlow,
    Background,
    Controls,
    MiniMap,
    useSvelteFlow,
    type Edge,
    type Node,
    type NodeTypes,
  } from "@xyflow/svelte";
  import { runGraph, type NodeDefinition } from "./api/nodes";
  import { setNodeClickHandler } from "./nodeContext";
  import BaseNode from "./BaseNode.svelte";
  import ConstantNode from "./ConstantNode.svelte";
  import OutputNode from "./OutputNode.svelte";
  import XmlFileUploadNode from "./XmlFileUploadNode.svelte";
  import AgentNode from "./AgentNode.svelte";

  const nodeTypes: NodeTypes = {
    BaseNode,
    ConstantNode,
    OutputNode,
    file_upload_xml: XmlFileUploadNode,
    ai_agent: AgentNode,
  };

  const { screenToFlowPosition } = useSvelteFlow();

  let nodes = $state.raw<Node[]>([]);
  let edges = $state.raw<Edge[]>([]);
  let nextId = 1;
  let isRunning = $state(false);

  function buildNodePayload(id: string, data: NodeDefinition): NodeDefinition {
    const ports = data.ports.map((port) => {
      const connectedNode =
        port.direction === "Input"
          ? edges
              .filter(
                (edge) =>
                  edge.target === id && edge.targetHandle === `in:${port.name}`,
              )
              .map((edge) => edge.source)
          : edges
              .filter(
                (edge) =>
                  edge.source === id &&
                  edge.sourceHandle === `out:${port.name}`,
              )
              .map((edge) => edge.target);

      return {
        ...port,
        connectedNode,
      };
    });

    return {
      ...data,
      id,
      ports,
    };
  }

  function dumpNodeJson(id: string, data: NodeDefinition) {
    const payload = buildNodePayload(id, data);
    console.log(JSON.stringify(payload, null, 2));
    return payload;
  }

  async function handleRun() {
    if (isRunning) return;
    isRunning = true;
    try {
      const payloads = nodes.map((node) =>
        buildNodePayload(node.id, node.data as NodeDefinition),
      );
      const result = await runGraph(payloads);
      console.log("Run result:", result);

      nodes = nodes.map((node) => {
        const updated = result[node.id];
        if (!updated) return node;
        return {
          ...node,
          data: updated,
        };
      });
    } catch (err) {
      console.error("Failed to run graph:", err);
    } finally {
      isRunning = false;
    }
  }

  setNodeClickHandler(dumpNodeJson);

  function onDragOver(event: DragEvent) {
    event.preventDefault();
    if (event.dataTransfer) {
      event.dataTransfer.dropEffect = "move";
    }
  }

  function onDrop(event: DragEvent) {
    event.preventDefault();
    const raw = event.dataTransfer?.getData("application/foxgraph-node");
    if (!raw) return;

    const nodeDef: NodeDefinition = JSON.parse(raw);
    const position = screenToFlowPosition({
      x: event.clientX,
      y: event.clientY,
    });

    const nodeId = `node-${nextId++}`;
    const nodeType =
      nodeDef.render_mode === "constant"
        ? "ConstantNode"
        : nodeDef.render_mode === "output"
          ? "OutputNode"
          : nodeDef.render_mode === "custom" && nodeDef.type in nodeTypes
            ? nodeDef.type
            : "BaseNode";
    const newNode: Node<NodeDefinition> = {
      id: nodeId,
      type: nodeType,
      position,
      data: {
        ...nodeDef,
        id: nodeId,
        ports: nodeDef.ports.map((port) => ({
          ...port,
          connectedNode: port.connectedNode ?? [],
        })),
      },
      origin: [0.5, 0.5],
    };

    nodes = [...nodes, newNode];
  }
</script>

<div
  class="canvas-wrapper"
  role="application"
  ondragover={onDragOver}
  ondrop={onDrop}
>
  <button
    type="button"
    class="run-button"
    onclick={handleRun}
    disabled={isRunning}
  >
    {isRunning ? "Running..." : "▶ Run"}
  </button>
  <SvelteFlow
    bind:nodes
    bind:edges
    {nodeTypes}
    class="overview"
    proOptions={{ hideAttribution: true }}
  >
    <Background patternColor="var(--color-canvas-dot)" gap={16} />
    <Controls />
    <MiniMap zoomable pannable height={120} />
  </SvelteFlow>
</div>

<style>
  .canvas-wrapper {
    position: relative;
    flex: 1;
    height: 100%;
    min-width: 0;
  }

  .run-button {
    position: absolute;
    top: 16px;
    left: 16px;
    z-index: 10;
    padding: 8px 18px;
    border: none;
    border-radius: 8px;
    background: linear-gradient(135deg, var(--color-run) 0%, var(--color-run-strong) 100%);
    color: var(--color-on-accent);
    font-family: system-ui, -apple-system, sans-serif;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 2px 8px rgb(var(--run-rgb) / 0.35);
    transition:
      transform 0.12s ease,
      box-shadow 0.15s ease,
      opacity 0.15s ease;
  }

  .run-button:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgb(var(--run-rgb) / 0.45);
  }

  .run-button:active:not(:disabled) {
    transform: translateY(0);
  }

  .run-button:disabled {
    opacity: 0.7;
    cursor: wait;
  }
</style>
