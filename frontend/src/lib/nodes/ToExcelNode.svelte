<script lang="ts">
  import {
    Handle,
    Position,
    useSvelteFlow,
    type NodeProps,
    type Node,
  } from "@xyflow/svelte";
  import type { NodeDefinition } from "../api/nodes";
  import { getNodeClickHandler } from "../nodeContext";

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

  const { updateNodeData } = useSvelteFlow();
  const onNodeClick = getNodeClickHandler();

  let inputPort = $derived(
    data.ports.find((p) => p.direction === "Input") ?? data.ports[0],
  );

  let filename = $derived(
    typeof data.filename === "string" && data.filename
      ? data.filename
      : "hmi_export.xlsx",
  );

  let fileBase64 = $derived(
    typeof data.file_base64 === "string" ? data.file_base64 : "",
  );

  let rowCount = $derived(
    typeof data.row_count === "number" ? data.row_count : 0,
  );

  function onFilenameInput(event: Event) {
    const value = (event.currentTarget as HTMLInputElement).value;
    updateNodeData(id, { filename: value });
  }

  function downloadExcel() {
    if (!fileBase64) return;
    const binary = atob(fileBase64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
      bytes[i] = binary.charCodeAt(i);
    }
    const blob = new Blob([bytes], {
      type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename.endsWith(".xlsx") ? filename : `${filename}.xlsx`;
    a.click();
    URL.revokeObjectURL(url);
  }

  function handleNodeClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle, button, input")) return;
    onNodeClick?.(id, data, event);
  }
</script>

{#if inputPort}
  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <!-- svelte-ignore a11y_no_static_element_interactions -->
  <div class="excel-node" class:selected onclick={handleNodeClick}>
    <div class="node-header">
      <div class="node-icon" aria-hidden="true">XLS</div>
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
        style="--port-color: var(--port-dict);"
      />

      <label class="field nodrag nopan">
        <span class="field-label">Filename</span>
        <input
          class="field-input"
          type="text"
          value={filename}
          oninput={onFilenameInput}
          placeholder="hmi_export.xlsx"
        />
      </label>

      {#if fileBase64}
        <div class="status-row">
          <span class="row-count">{rowCount} row{rowCount === 1 ? "" : "s"} ready</span>
          <button
            type="button"
            class="download-btn nodrag nopan"
            onclick={downloadExcel}
          >
            Download .xlsx
          </button>
        </div>
      {:else}
        <p class="hint-text">Run the graph to generate Excel.</p>
      {/if}
    </div>
  </div>
{/if}

<style>
  .excel-node {
    min-width: 220px;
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

  .excel-node:hover {
    border-color: var(--color-border-hover);
    box-shadow:
      0 6px 16px rgb(var(--ink-rgb) / 0.1),
      0 2px 4px rgb(var(--ink-rgb) / 0.06);
  }

  .excel-node.selected {
    border-color: var(--color-accent);
    box-shadow:
      0 0 0 3px rgb(var(--accent-rgb) / 0.22),
      0 8px 20px rgb(var(--ink-rgb) / 0.12);
  }

  .node-header {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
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
    height: 28px;
    border-radius: 8px;
    background: var(--color-success-strong);
    color: var(--color-on-accent);
    font-size: 10px;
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
    color: var(--color-text);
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
    color: var(--port-dict);
    background: color-mix(in srgb, var(--port-dict) 14%, transparent);
    text-transform: lowercase;
    flex-shrink: 0;
  }

  .node-body {
    position: relative;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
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

  .field-input {
    width: 100%;
    padding: 6px 8px;
    border: 1.5px solid var(--color-border-subtle);
    border-radius: 7px;
    background: var(--color-surface-muted);
    color: var(--color-text);
    font-size: 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    box-sizing: border-box;
    outline: none;
  }

  .field-input:focus {
    border-color: var(--color-success-strong);
    background: var(--color-surface);
  }

  .status-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .row-count {
    font-size: 11px;
    font-weight: 600;
    color: var(--color-text-secondary);
  }

  .download-btn {
    padding: 6px 10px;
    border: none;
    border-radius: 6px;
    background: var(--color-success-strong);
    color: var(--color-on-accent);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.15s ease;
  }

  .download-btn:hover {
    opacity: 0.9;
  }

  .hint-text {
    margin: 0;
    font-size: 11px;
    color: var(--color-text-muted);
  }

  .excel-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: var(--color-surface);
    border: 2px solid var(--port-color, var(--port-dict));
    transition:
      transform 0.12s ease,
      background-color 0.12s ease,
      box-shadow 0.12s ease;
  }

  .excel-node :global(.svelte-flow__handle-left) {
    left: -6px;
  }

  .excel-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, var(--color-accent));
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, var(--color-accent)) 25%, transparent);
  }
</style>
