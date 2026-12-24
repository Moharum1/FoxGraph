<script lang="ts">
  import {
    Handle,
    Position,
    useSvelteFlow,
    type NodeProps,
    type Node,
  } from "@xyflow/svelte";
  import type { NodeDefinition, PortType } from "../api/nodes";
  import { getNodeClickHandler } from "../nodeContext";

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

  const { updateNodeData } = useSvelteFlow();
  const onNodeClick = getNodeClickHandler();

  const portColors: Record<PortType, string> = {
    int: "var(--port-int)",
    float: "var(--port-float)",
    string: "var(--port-string)",
    bool: "var(--port-bool)",
    list: "var(--port-list)",
    dict: "var(--port-dict)",
    xml: "var(--port-xml)",
  };

  let inputs = $derived(data.ports.filter((p) => p.direction === "Input"));
  let outputs = $derived(data.ports.filter((p) => p.direction === "Output"));

  let agentName = $derived(
    typeof data.agent_name === "string" ? data.agent_name : "Assistant",
  );
  let model = $derived(
    typeof data.model === "string"
      ? data.model
      : "nvidia/nemotron-3.5-lightning-30b-a3b",
  );
  let systemPrompt = $derived(
    typeof data.system_prompt === "string" ? data.system_prompt : "",
  );

  function updateField(
    field: "agent_name" | "model" | "system_prompt",
    event: Event,
  ) {
    const value = (
      event.currentTarget as HTMLInputElement | HTMLTextAreaElement
    ).value;
    updateNodeData(id, { [field]: value });
  }

  function getPortColor(type: PortType): string {
    return portColors[type] ?? "var(--color-text-muted)";
  }

  function handleNodeClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle, input, textarea, select"))
      return;
    onNodeClick?.(id, data, event);
  }
</script>

<!-- svelte-ignore a11y_click_events_have_key_events -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div class="agent-node" class:selected onclick={handleNodeClick}>
  <div class="node-header">
    <div class="node-icon" aria-hidden="true">AI</div>
    <div class="node-title-group">
      <div class="node-title">{agentName || data.name}</div>
      <div class="node-subtitle">{model}</div>
    </div>
  </div>

  <div class="config-section nodrag nopan">
    <label class="field">
      <span class="field-label">Agent Name</span>
      <input
        class="field-input"
        type="text"
        value={agentName}
        oninput={(e) => updateField("agent_name", e)}
        placeholder="Assistant"
      />
    </label>

    <label class="field">
      <span class="field-label">Model</span>
      <input
        class="field-input"
        type="text"
        value={model}
        oninput={(e) => updateField("model", e)}
        placeholder="nvidia/nemotron-3.5-lightning-30b-a3b"
      />
    </label>

    <label class="field">
      <span class="field-label">System Prompt</span>
      <textarea
        class="field-textarea"
        rows="3"
        value={systemPrompt}
        oninput={(e) => updateField("system_prompt", e)}
        placeholder="Describe what this agent should do..."></textarea>
    </label>
  </div>

  <div class="ports-section">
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
  .agent-node {
    width: 260px;
    background: var(--color-surface);
    color: var(--color-text-strong);
    border: 1.5px solid var(--color-border);
    border-radius: 12px;
    box-shadow:
      0 2px 6px rgb(var(--ink-rgb) / 0.06),
      0 1px 2px rgb(var(--ink-rgb) / 0.04);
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

  .agent-node:hover {
    border-color: var(--color-border-hover);
    box-shadow:
      0 6px 16px rgb(var(--ink-rgb) / 0.1),
      0 2px 4px rgb(var(--ink-rgb) / 0.06);
  }

  .agent-node.selected {
    border-color: var(--color-accent);
    box-shadow:
      0 0 0 3px rgb(var(--accent-rgb) / 0.22),
      0 8px 20px rgb(var(--ink-rgb) / 0.12);
  }

  .node-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-bottom: 1px solid var(--color-surface-sunken);
    background: linear-gradient(
      180deg,
      var(--color-surface) 0%,
      var(--color-surface-muted) 100%
    );
    border-radius: 10px 10px 0 0;
  }

  .node-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    background: linear-gradient(
      135deg,
      var(--port-list) 0%,
      var(--color-info) 100%
    );
    color: var(--color-on-accent);
    font-size: 12px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .node-title-group {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .node-title {
    font-size: 13px;
    font-weight: 600;
    color: var(--color-text);
    line-height: 1.25;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .node-subtitle {
    font-size: 10.5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: var(--color-text-muted);
    line-height: 1.3;
  }

  .config-section {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 10px 12px;
    border-bottom: 1px solid var(--color-surface-sunken);
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .field-label {
    font-size: 10.5px;
    font-weight: 600;
    color: var(--color-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }

  .field-input,
  .field-textarea {
    width: 100%;
    padding: 6px 8px;
    border: 1.5px solid var(--color-border-subtle);
    border-radius: 7px;
    background: var(--color-surface-muted);
    color: var(--color-text);
    font-size: 12px;
    font-family: inherit;
    box-sizing: border-box;
    outline: none;
    transition:
      border-color 0.15s ease,
      background-color 0.15s ease;
  }

  .field-textarea {
    resize: vertical;
    min-height: 54px;
    line-height: 1.35;
  }

  .field-input:focus,
  .field-textarea:focus {
    border-color: var(--port-list);
    background: var(--color-surface);
  }

  .ports-section {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 8px 0 10px;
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
    color: var(--color-text-body);
  }

  .port-badge {
    font-size: 10px;
    font-weight: 600;
    line-height: 1;
    padding: 2px 5px;
    border-radius: 4px;
    color: var(--port-color, var(--color-text-muted));
    background: color-mix(
      in srgb,
      var(--port-color, var(--color-text-muted)) 12%,
      transparent
    );
    text-transform: lowercase;
  }

  .agent-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: var(--color-surface);
    border: 2px solid var(--port-color, var(--color-text-muted));
    transition:
      transform 0.12s ease,
      background-color 0.12s ease,
      box-shadow 0.12s ease;
  }

  .agent-node :global(.svelte-flow__handle-left) {
    left: -6px;
  }

  .agent-node :global(.svelte-flow__handle-right) {
    right: -6px;
  }

  .agent-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, var(--color-accent));
    box-shadow: 0 0 0 3px
      color-mix(
        in srgb,
        var(--port-color, var(--color-accent)) 25%,
        transparent
      );
  }
</style>
