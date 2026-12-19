<script lang="ts">
  import {
    Handle,
    Position,
    type NodeProps,
    type Node,
  } from "@xyflow/svelte";
  import type { NodeDefinition, PortType } from "./api/nodes";
  import { getNodeClickHandler } from "./nodeContext";

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

  const onNodeClick = getNodeClickHandler();

  const portColors: Record<PortType, string> = {
    int: "#3b82f6",
    float: "#06b6d4",
    string: "#10b981",
    bool: "#f59e0b",
    list: "#8b5cf6",
    dict: "#ec4899",
  };

  let inputPort = $derived(
    data.ports.find((p) => p.direction === "Input") ?? data.ports[0],
  );

  let portColor = $derived(
    inputPort ? (portColors[inputPort.type] ?? "#64748b") : "#64748b",
  );

  let displayValue = $derived(
    inputPort?.value === null || inputPort?.value === undefined
      ? "—"
      : String(inputPort.value),
  );

  function handleNodeClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle")) return;
    onNodeClick?.(id, data, event);
  }
</script>

{#if inputPort}
  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <!-- svelte-ignore a11y_no_static_element_interactions -->
  <div
    class="output-node"
    class:selected
    style={`--port-color: ${portColor};`}
    onclick={handleNodeClick}
  >
    <div class="node-header">
      <div class="node-icon" aria-hidden="true">↗</div>
      <div class="node-title-group">
        <div class="node-title">{data.name}</div>
        <span class="port-badge">{inputPort.type}</span>
      </div>
    </div>

    <div class="node-body">
      <Handle
        type="target"
        position={Position.Left}
        id={`in:${inputPort.name}`}
        style={`--port-color: ${portColor};`}
      />
      <div class="value-display" class:empty={inputPort.value === null || inputPort.value === undefined}>
        {displayValue}
      </div>
    </div>
  </div>
{/if}

<style>
  .output-node {
    min-width: 190px;
    background: #ffffff;
    color: #1e293b;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    box-shadow:
      0 2px 6px rgba(15, 23, 42, 0.06),
      0 1px 2px rgba(15, 23, 42, 0.04);
    font-family:
      system-ui,
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      sans-serif;
    transition:
      border-color 0.15s ease,
      box-shadow 0.15s ease;
  }

  .output-node:hover {
    border-color: #94a3b8;
    box-shadow:
      0 6px 16px rgba(15, 23, 42, 0.1),
      0 2px 4px rgba(15, 23, 42, 0.06);
  }

  .output-node.selected {
    border-color: #ff6d5a;
    box-shadow:
      0 0 0 3px rgba(255, 109, 90, 0.22),
      0 8px 20px rgba(15, 23, 42, 0.12);
  }

  .node-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    border-bottom: 1px solid #f1f5f9;
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 10px 10px 0 0;
  }

  .node-icon {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: var(--port-color, #3b82f6);
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .node-title-group {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex: 1;
    min-width: 0;
  }

  .node-title {
    font-size: 12.5px;
    font-weight: 600;
    color: #0f172a;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .port-badge {
    font-size: 10px;
    font-weight: 600;
    line-height: 1;
    padding: 2px 5px;
    border-radius: 4px;
    color: var(--port-color, #3b82f6);
    background: color-mix(in srgb, var(--port-color, #3b82f6) 14%, transparent);
    text-transform: lowercase;
    flex-shrink: 0;
  }

  .node-body {
    position: relative;
    padding: 10px 12px;
    display: flex;
    align-items: center;
  }

  .value-display {
    width: 100%;
    padding: 8px 10px;
    border: 1.5px solid #e2e8f0;
    border-radius: 7px;
    background: #f1f5f9;
    color: #0f172a;
    font-size: 16px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-weight: 700;
    text-align: center;
    box-sizing: border-box;
    min-height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    user-select: text;
  }

  .value-display.empty {
    color: #94a3b8;
    font-weight: 500;
  }

  .output-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #ffffff;
    border: 2px solid var(--port-color, #3b82f6);
    transition:
      transform 0.12s ease,
      background-color 0.12s ease,
      box-shadow 0.12s ease;
  }

  .output-node :global(.svelte-flow__handle-left) {
    left: -6px;
  }

  .output-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, #ff6d5a);
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, #ff6d5a) 25%, transparent);
  }
</style>
