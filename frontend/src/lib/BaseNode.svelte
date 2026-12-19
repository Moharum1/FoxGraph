<script lang="ts">
  import { Handle, Position, type NodeProps, type Node } from "@xyflow/svelte";
  import type { NodeDefinition, PortType } from "./api/nodes";
  import { getNodeClickHandler } from "./nodeContext";

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

  const onNodeClick = getNodeClickHandler();

  let inputs = $derived(data.ports.filter((p) => p.direction === "Input"));
  let outputs = $derived(data.ports.filter((p) => p.direction === "Output"));

  const portColors: Record<PortType, string> = {
    int: "#3b82f6",
    float: "#06b6d4",
    string: "#10b981",
    bool: "#f59e0b",
    list: "#8b5cf6",
    dict: "#ec4899",
  };

  function handleCenterClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle")) return;
    onNodeClick?.(id, data, event);
  }

  function getPortColor(type: PortType): string {
    return portColors[type] ?? "#64748b";
  }

  function getBadgeSymbol(type: string): string {
    if (type.includes("add")) return "+";
    if (type.includes("sub")) return "−";
    if (type.includes("mul")) return "×";
    if (type.includes("div")) return "÷";
    return "⚡";
  }
</script>

<div class="n8n-node" class:selected>
  <div class="node-header">
    <div class="node-icon" aria-hidden="true">
      {getBadgeSymbol(data.type)}
    </div>
    <div class="node-title-group">
      <div class="node-title">{data.name}</div>
      <div class="node-subtitle">{data.type}</div>
    </div>
  </div>

  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <!-- svelte-ignore a11y_no_static_element_interactions -->
  <div
    class="node-body"
    class:clickable={Boolean(onNodeClick)}
    onclick={handleCenterClick}
  >
    <div class="ports-column inputs">
      {#each inputs as port (port.name)}
        <div class="port-row left">
          <Handle
            type="target"
            position={Position.Left}
            id={`in:${port.name}`}
            style={`--port-color: ${getPortColor(port.type)};`}
          />
          <span class="port-name">{port.name}</span>
          <span
            class="port-badge"
            style={`--port-color: ${getPortColor(port.type)};`}
          >
            {port.type}
          </span>
        </div>
      {/each}
    </div>

    <div class="ports-column outputs">
      {#each outputs as port (port.name)}
        <div class="port-row right">
          <span
            class="port-badge"
            style={`--port-color: ${getPortColor(port.type)};`}
          >
            {port.type}
          </span>
          <span class="port-name">{port.name}</span>
          <Handle
            type="source"
            position={Position.Right}
            id={`out:${port.name}`}
            style={`--port-color: ${getPortColor(port.type)};`}
          />
        </div>
      {/each}
    </div>
  </div>
</div>

<style>
  .n8n-node {
    min-width: 220px;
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
      box-shadow 0.15s ease,
      transform 0.15s ease;
  }

  .n8n-node:hover {
    border-color: #94a3b8;
    box-shadow:
      0 6px 16px rgba(15, 23, 42, 0.1),
      0 2px 4px rgba(15, 23, 42, 0.06);
  }

  .n8n-node.selected {
    border-color: #ff6d5a;
    box-shadow:
      0 0 0 3px rgba(255, 109, 90, 0.22),
      0 8px 20px rgba(15, 23, 42, 0.12);
  }

  .node-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-bottom: 1px solid #f1f5f9;
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 10px 10px 0 0;
  }

  .node-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: linear-gradient(135deg, #ff6d5a 0%, #f04e3e 100%);
    color: #ffffff;
    font-size: 16px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 2px 4px rgba(240, 78, 62, 0.25);
  }

  .node-title-group {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .node-title {
    font-size: 13px;
    font-weight: 600;
    color: #0f172a;
    line-height: 1.25;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .node-subtitle {
    font-size: 10.5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: #64748b;
    line-height: 1.3;
  }

  .node-body {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding: 8px 0 10px;
  }

  .node-body.clickable {
    cursor: pointer;
  }

  .ports-column {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
  }

  .port-row {
    position: relative;
    display: flex;
    align-items: center;
    gap: 6px;
    min-height: 24px;
    padding: 2px 12px;
    font-size: 12px;
  }

  .port-row.right {
    justify-content: flex-end;
  }

  .port-name {
    font-weight: 500;
    color: #334155;
  }

  .port-badge {
    font-size: 10px;
    font-weight: 600;
    line-height: 1;
    padding: 2px 5px;
    border-radius: 4px;
    color: var(--port-color, #64748b);
    background: color-mix(in srgb, var(--port-color, #64748b) 12%, transparent);
    text-transform: lowercase;
  }

  .n8n-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #ffffff;
    border: 2px solid var(--port-color, #64748b);
    transition:
      transform 0.12s ease,
      background-color 0.12s ease,
      box-shadow 0.12s ease;
  }

  .n8n-node :global(.svelte-flow__handle-left) {
    left: -6px;
  }

  .n8n-node :global(.svelte-flow__handle-right) {
    right: -6px;
  }

  .n8n-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, #ff6d5a);
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, #ff6d5a) 25%, transparent);
  }
</style>
