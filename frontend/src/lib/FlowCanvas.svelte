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
  import { runGraphStream, type NodeDefinition } from "./api/nodes";
  import { setNodeClickHandler } from "./nodeContext";
  import BaseNode from "./nodes/BaseNode.svelte";
  import ConstantNode from "./nodes/ConstantNode.svelte";
  import OutputNode from "./nodes/OutputNode.svelte";
  import HMIFileUploadNode from "./nodes/HMIFileUploadNode.svelte";
  import AgentNode from "./nodes/AgentNode.svelte";
  import ToExcelNode from "./nodes/ToExcelNode.svelte";
  import QueryNode from "./nodes/QueryNode.svelte";
  import BulkReplaceNode from "./nodes/BulkReplaceNode.svelte";

  const nodeTypes: NodeTypes = {
    BaseNode,
    ConstantNode,
    OutputNode,
    hmi_file_upload: HMIFileUploadNode,
    ai_agent: AgentNode,
    query_dict: QueryNode,
    bulk_replace: BulkReplaceNode,
    to_excel: ToExcelNode,
  };

  const { screenToFlowPosition } = useSvelteFlow();

  let nodes = $state.raw<Node[]>([]);
  let edges = $state.raw<Edge[]>([]);
  let nextId = 1;
  let isRunning = $state(false);
  let nodeMenu = $state<{ nodeId: string; x: number; y: number } | null>(null);
  let canvasEl: HTMLDivElement | undefined = $state();

  function deleteNode(nodeId: string) {
    nodes = nodes.filter((n) => n.id !== nodeId);
    edges = edges.filter((e) => e.source !== nodeId && e.target !== nodeId);
    nodeMenu = null;
  }

  function closeMenu() {
    nodeMenu = null;
  }

  function openNodeMenu(nodeId: string, event: MouseEvent | TouchEvent) {
    event.preventDefault();
    const target = event.target as HTMLElement | null;
    if (
      target?.closest("input, textarea, select, button, .svelte-flow__handle")
    ) {
      return;
    }
    if (!canvasEl) return;
    const rect = canvasEl.getBoundingClientRect();
    const clientX =
      "clientX" in event ? event.clientX : (event.touches[0]?.clientX ?? 0);
    const clientY =
      "clientY" in event ? event.clientY : (event.touches[0]?.clientY ?? 0);

    nodeMenu = {
      nodeId,
      x: clientX - rect.left,
      y: clientY - rect.top,
    };
  }

  function onKeyDown(event: KeyboardEvent) {
    if (event.key === "Escape" && nodeMenu) {
      closeMenu();
    }
  }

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

  // function dumpNodeJson(id: string, data: NodeDefinition) {
  //   const payload = buildNodePayload(id, data);
  //   console.log(JSON.stringify(payload, null, 2));
  //   return payload;
  // }

  function setNodeRunningClass(activeId: string | null) {
    nodes = nodes.map((n) => ({
      ...n,
      class: n.id === activeId ? "node-running" : "",
    }));
  }

  async function handleRun() {
    if (isRunning) return;
    isRunning = true;
    try {
      const payloads = nodes.map((node) =>
        buildNodePayload(node.id, node.data as NodeDefinition),
      );
      await runGraphStream(payloads, {
        onNodeStart(nodeId) {
          setNodeRunningClass(nodeId);
        },
        onNodeUpdate(updatedNode) {
          nodes = nodes.map((n) =>
            n.id === updatedNode.id
              ? { ...n, data: updatedNode, class: "" }
              : n,
          );
        },
      });
    } catch (err) {
      console.error("Failed to run graph:", err);
    } finally {
      setNodeRunningClass(null);
      isRunning = false;
    }
  }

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

<svelte:window onkeydown={onKeyDown} />

<div
  bind:this={canvasEl}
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

  {#if nodeMenu}
    <div
      class="node-menu"
      role="menu"
      style={`left: ${nodeMenu.x}px; top: ${nodeMenu.y}px;`}
    >
      <button
        type="button"
        role="menuitem"
        class="node-menu-item danger"
        onclick={() => nodeMenu && deleteNode(nodeMenu.nodeId)}
      >
        Delete Node
      </button>
    </div>
  {/if}

  <SvelteFlow
    bind:nodes
    bind:edges
    {nodeTypes}
    deleteKey={["Delete", "Backspace"]}
    onnodecontextmenu={({ node, event }) => openNodeMenu(node.id, event)}
    onpaneclick={closeMenu}
    onpanecontextmenu={closeMenu}
    onmovestart={closeMenu}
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
    background: linear-gradient(
      135deg,
      var(--color-run) 0%,
      var(--color-run-strong) 100%
    );
    color: var(--color-on-accent);
    font-family:
      system-ui,
      -apple-system,
      sans-serif;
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

  .node-menu {
    position: absolute;
    z-index: 40;
    min-width: 140px;
    padding: 4px;
    border: 1px solid var(--color-border-subtle);
    border-radius: 8px;
    background: var(--color-surface);
    box-shadow:
      0 8px 24px rgb(var(--ink-rgb) / 0.14),
      0 2px 6px rgb(var(--ink-rgb) / 0.08);
    font-family:
      system-ui,
      -apple-system,
      sans-serif;
  }

  .node-menu-item {
    width: 100%;
    padding: 7px 10px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: var(--color-text);
    font-size: 12.5px;
    font-weight: 600;
    text-align: left;
    cursor: pointer;
    transition: background-color 0.12s ease;
  }

  .node-menu-item.danger {
    color: var(--color-danger);
  }

  .node-menu-item.danger:hover {
    background: var(--color-danger-bg);
  }
</style>
