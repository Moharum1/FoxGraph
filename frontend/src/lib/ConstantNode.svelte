<script lang="ts">
  import {
    Handle,
    Position,
    useSvelteFlow,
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

  const { updateNodeData } = useSvelteFlow();
  const onNodeClick = getNodeClickHandler();

  const portColors: Record<PortType, string> = {
    int: "#3b82f6",
    float: "#06b6d4",
    string: "#10b981",
    bool: "#f59e0b",
    list: "#8b5cf6",
    dict: "#ec4899",
  };

  let outputPort = $derived(
    data.ports.find((p) => p.direction === "Output") ?? data.ports[0],
  );

  let portColor = $derived(
    outputPort ? (portColors[outputPort.type] ?? "#64748b") : "#64748b",
  );

  function setPortValue(nextValue: unknown) {
    if (!outputPort) return;
    const portName = outputPort.name;
    const portDirection = outputPort.direction;
    updateNodeData(id, (node) => {
      const currentData = node.data as NodeDefinition;
      return {
        ports: currentData.ports.map((port) =>
          port.name === portName && port.direction === portDirection
            ? { ...port, value: nextValue }
            : port,
        ),
      };
    });
  }

  function onNumberInput(event: Event) {
    if (!outputPort) return;
    const raw = (event.currentTarget as HTMLInputElement).value.trim();
    if (raw === "") {
      if (event.type === "change") {
        setPortValue(0);
      }
      return;
    }
    if (raw === "-") return;

    const parsed =
      outputPort.type === "int"
        ? Number.parseInt(raw, 10)
        : Number.parseFloat(raw);
    if (!Number.isNaN(parsed)) {
      setPortValue(parsed);
    }
  }

  function onTextInput(event: Event) {
    const raw = (event.currentTarget as HTMLInputElement).value;
    setPortValue(raw);
  }

  function handleNodeClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle, input")) return;
    onNodeClick?.(id, data, event);
  }

  function toggleBool(event: MouseEvent) {
    const nextValue = !Boolean(outputPort?.value);
    setPortValue(nextValue);
    if (outputPort) {
      const updatedPorts = data.ports.map((port) =>
        port.name === outputPort.name && port.direction === outputPort.direction
          ? { ...port, value: nextValue }
          : port,
      );
      onNodeClick?.(id, { ...data, ports: updatedPorts }, event);
    }
  }
</script>

{#if outputPort?.type === "bool"}
  {@const isOn = Boolean(outputPort.value)}
  <div class="bool-wrapper">
    <button
      type="button"
      class="bool-node nodrag nopan"
      class:on={isOn}
      class:selected
      onclick={toggleBool}
      aria-pressed={isOn}
      title={`${data.name}: ${isOn ? "True" : "False"} (click to toggle)`}
    >
      <span class="bool-indicator" aria-hidden="true"></span>
      <span class="bool-value">{isOn ? "TRUE" : "FALSE"}</span>
    </button>

    <Handle
      type="source"
      position={Position.Right}
      id={`out:${outputPort.name}`}
      style={`--port-color: ${isOn ? "#10b981" : portColor};`}
    />

    <div class="bool-caption">{data.name}</div>
  </div>
{:else if outputPort}
  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <!-- svelte-ignore a11y_no_static_element_interactions -->
  <div
    class="const-node"
    class:selected
    style={`--port-color: ${portColor};`}
    onclick={handleNodeClick}
  >
    <div class="node-header">
      <div class="node-icon" aria-hidden="true">
        {outputPort.type === "int"
          ? "#"
          : outputPort.type === "float"
            ? ".0"
            : "T"}
      </div>
      <div class="node-title-group">
        <div class="node-title">{data.name}</div>
        <span class="port-badge">{outputPort.type}</span>
      </div>
    </div>

    <div class="node-body">
      {#if outputPort.type === "float" || outputPort.type === "int"}
        <input
          class="value-input nodrag nopan"
          type="number"
          step={outputPort.type === "int" ? "1" : "any"}
          value={outputPort.value ?? 0}
          oninput={onNumberInput}
          onchange={onNumberInput}
          aria-label={data.name}
        />
      {:else}
        <input
          class="value-input nodrag nopan"
          type="text"
          value={String(outputPort.value ?? "")}
          oninput={onTextInput}
          aria-label={data.name}
        />
      {/if}

      <Handle
        type="source"
        position={Position.Right}
        id={`out:${outputPort.name}`}
        style={`--port-color: ${portColor};`}
      />
    </div>
  </div>
{/if}

<style>
  /* --- Numeric / Text Constant Node (n8n card style) --- */
  .const-node {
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

  .const-node:hover {
    border-color: #94a3b8;
    box-shadow:
      0 6px 16px rgba(15, 23, 42, 0.1),
      0 2px 4px rgba(15, 23, 42, 0.06);
  }

  .const-node.selected {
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
    background: var(--port-color, #06b6d4);
    color: #ffffff;
    font-size: 13px;
    font-weight: 700;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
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
    color: var(--port-color, #64748b);
    background: color-mix(in srgb, var(--port-color, #64748b) 14%, transparent);
    text-transform: lowercase;
    flex-shrink: 0;
  }

  .node-body {
    position: relative;
    padding: 10px 12px;
    display: flex;
    align-items: center;
  }

  .value-input {
    width: 100%;
    padding: 6px 8px;
    border: 1.5px solid #cbd5e1;
    border-radius: 7px;
    background: #f8fafc;
    color: #0f172a;
    font-size: 13px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-weight: 600;
    outline: none;
    box-sizing: border-box;
    transition:
      border-color 0.15s ease,
      background-color 0.15s ease,
      box-shadow 0.15s ease;
  }

  .value-input:focus {
    border-color: var(--port-color, #06b6d4);
    background: #ffffff;
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, #06b6d4) 18%, transparent);
  }

  /* --- Boolean Round Toggle Node --- */
  .bool-wrapper {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    font-family:
      system-ui,
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      sans-serif;
  }

  .bool-node {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    border: 2px solid #cbd5e1;
    background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%);
    color: #64748b;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 4px;
    cursor: pointer;
    box-shadow:
      0 3px 10px rgba(15, 23, 42, 0.08),
      0 1px 2px rgba(15, 23, 42, 0.05);
    transition:
      transform 0.14s ease,
      border-color 0.15s ease,
      background 0.15s ease,
      color 0.15s ease,
      box-shadow 0.15s ease;
  }

  .bool-node:hover {
    transform: scale(1.04);
    border-color: #94a3b8;
  }

  .bool-node:active {
    transform: scale(0.96);
  }

  .bool-node.on {
    border-color: #10b981;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #ffffff;
    box-shadow:
      0 4px 14px rgba(16, 185, 129, 0.35),
      0 1px 3px rgba(15, 23, 42, 0.08);
  }

  .bool-node.selected {
    border-color: #ff6d5a;
    box-shadow:
      0 0 0 3px rgba(255, 109, 90, 0.25),
      0 6px 16px rgba(15, 23, 42, 0.12);
  }

  .bool-indicator {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #cbd5e1;
    transition:
      background-color 0.15s ease,
      box-shadow 0.15s ease;
  }

  .bool-node.on .bool-indicator {
    background: #ffffff;
    box-shadow: 0 0 8px rgba(255, 255, 255, 0.85);
  }

  .bool-value {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.04em;
  }

  .bool-caption {
    margin-top: 6px;
    font-size: 11px;
    font-weight: 600;
    color: #475569;
    white-space: nowrap;
  }

  /* --- Output Handle Styling --- */
  .const-node :global(.svelte-flow__handle),
  .bool-wrapper :global(.svelte-flow__handle) {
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

  .const-node :global(.svelte-flow__handle-right) {
    right: -6px;
  }

  .bool-wrapper :global(.svelte-flow__handle-right) {
    top: 36px;
    right: -6px;
  }

  .const-node :global(.svelte-flow__handle:hover),
  .bool-wrapper :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, #ff6d5a);
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, #ff6d5a) 25%, transparent);
  }
</style>
