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
  import type { NodeDefinition } from "./api/nodes";
  import BaseNode from "./BaseNode.svelte";
  import ConstantNode from "./ConstantNode.svelte";

  const nodeTypes: NodeTypes = {
    BaseNode,
    ConstantNode,
  };

  const { screenToFlowPosition } = useSvelteFlow();

  let nodes = $state.raw<Node[]>([]);
  let edges = $state.raw<Edge[]>([]);
  let nextId = 1;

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

    const newNode: Node<NodeDefinition> = {
      id: `node-${nextId++}`,
      type: nodeDef.render_mode === "constant" ? "ConstantNode" : "BaseNode",
      position,
      data: nodeDef,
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
  <SvelteFlow
    bind:nodes
    bind:edges
    {nodeTypes}
    class="overview"
    proOptions={{ hideAttribution: true }}
  >
    <Background patternColor="#aaa" gap={16} />
    <Controls />
    <MiniMap zoomable pannable height={120} />
  </SvelteFlow>
</div>

<style>
  .canvas-wrapper {
    flex: 1;
    height: 100%;
    min-width: 0;
  }
</style>
