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

  let fileInput: HTMLInputElement | undefined = $state();
  let errorMsg = $state<string | null>(null);

  let outputPorts = $derived(
    data.ports.filter((p) => p.direction === "Output"),
  );

  let xmlPort = $derived(outputPorts.find((p) => p.name === "xml"));
  let symbolsPort = $derived(outputPorts.find((p) => p.name === "symbols"));

  let filename = $derived(
    typeof data.filename === "string" ? data.filename : "",
  );

  let xmlLength = $derived(
    typeof xmlPort?.value === "string" ? xmlPort.value.length : 0,
  );

  let symbolCount = $derived(
    symbolsPort?.value && typeof symbolsPort.value === "object"
      ? Object.keys(symbolsPort.value as Record<string, unknown>).length
      : 0,
  );

  function getPortColor(type: PortType): string {
    return portColors[type] ?? "var(--color-text-muted)";
  }

  function isXmlFile(file: File): boolean {
    const lowerName = file.name.toLowerCase();
    if (!lowerName.endsWith(".xml")) return false;
    return (
      file.type === "" ||
      file.type === "text/xml" ||
      file.type === "application/xml"
    );
  }

  function applyFile(file: File) {
    if (!isXmlFile(file)) {
      errorMsg = "Only .xml files are allowed.";
      return;
    }

    errorMsg = null;
    const reader = new FileReader();
    reader.onload = () => {
      const content = typeof reader.result === "string" ? reader.result : "";
      updateNodeData(id, (node) => {
        const current = node.data as NodeDefinition;
        return {
          filename: file.name,
          ports: current.ports.map((port) => {
            if (port.direction === "Output" && port.name === "xml") {
              return { ...port, value: content };
            }
            if (port.direction === "Output" && port.name === "symbols") {
              return { ...port, value: {} };
            }
            return port;
          }),
        };
      });
    };
    reader.onerror = () => {
      errorMsg = "Failed to read file.";
    };
    reader.readAsText(file);
  }

  function onFileChange(event: Event) {
    const input = event.currentTarget as HTMLInputElement;
    const file = input.files?.[0];
    if (file) {
      applyFile(file);
    }
    input.value = "";
  }

  function onDropFile(event: DragEvent) {
    event.preventDefault();
    event.stopPropagation();
    const file = event.dataTransfer?.files?.[0];
    if (file) {
      applyFile(file);
    }
  }

  function clearFile() {
    errorMsg = null;
    updateNodeData(id, (node) => {
      const current = node.data as NodeDefinition;
      return {
        filename: "",
        ports: current.ports.map((port) => {
          if (port.direction === "Output" && port.name === "xml") {
            return { ...port, value: "" };
          }
          if (port.direction === "Output" && port.name === "symbols") {
            return { ...port, value: {} };
          }
          return port;
        }),
      };
    });
  }

  function handleNodeClick(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle, button, input")) return;
    onNodeClick?.(id, data, event);
  }
</script>

<!-- svelte-ignore a11y_click_events_have_key_events -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div class="upload-node" class:selected onclick={handleNodeClick}>
  <div class="node-header">
    <div class="node-icon" aria-hidden="true">XML</div>
    <div class="node-title-group">
      <div class="node-title">{data.name}</div>
      <div class="node-subtitle">{data.type}</div>
    </div>
  </div>

  <div
    class="upload-section"
    ondragover={(e) => e.preventDefault()}
    ondrop={onDropFile}
  >
    <input
      bind:this={fileInput}
      type="file"
      accept=".xml,text/xml,application/xml"
      class="hidden-input"
      onchange={onFileChange}
    />

    {#if filename}
      <div class="file-chip nodrag nopan">
        <span class="file-name" title={filename}>{filename}</span>
        <button
          type="button"
          class="clear-btn"
          onclick={clearFile}
          aria-label="Remove uploaded file"
        >
          ×
        </button>
      </div>
      <div class="file-meta">
        {xmlLength} chars · {symbolCount} symbols
      </div>
    {:else}
      <button
        type="button"
        class="upload-btn nodrag nopan"
        onclick={() => fileInput?.click()}
      >
        Choose .xml file
      </button>
    {/if}

    {#if errorMsg}
      <p class="error-text">{errorMsg}</p>
    {/if}
  </div>

  <div class="ports-section">
    {#each outputPorts as port (port.name)}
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

<style>
  .upload-node {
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

  .upload-node:hover {
    border-color: var(--color-border-hover);
    box-shadow:
      0 6px 16px rgb(var(--ink-rgb) / 0.1),
      0 2px 4px rgb(var(--ink-rgb) / 0.06);
  }

  .upload-node.selected {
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
    background: var(--port-xml);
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
    flex-direction: column;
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

  .node-subtitle {
    font-size: 10.5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: var(--color-text-muted);
    line-height: 1.3;
  }

  .upload-section {
    padding: 10px 12px;
    border-bottom: 1px solid var(--color-surface-sunken);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .hidden-input {
    display: none;
  }

  .upload-btn {
    width: 100%;
    padding: 8px 10px;
    border: 1.5px dashed var(--color-border);
    border-radius: 8px;
    background: var(--color-surface-muted);
    color: var(--color-text-secondary);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition:
      border-color 0.15s ease,
      color 0.15s ease,
      background-color 0.15s ease;
  }

  .upload-btn:hover {
    border-color: var(--port-xml);
    color: var(--color-text);
    background: var(--color-surface);
  }

  .file-chip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    padding: 6px 8px;
    border: 1px solid var(--color-border-subtle);
    border-radius: 7px;
    background: var(--color-surface-sunken);
  }

  .file-name {
    font-size: 12px;
    font-weight: 600;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: var(--color-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 160px;
  }

  .clear-btn {
    width: 20px;
    height: 20px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: var(--color-text-muted);
    font-size: 15px;
    line-height: 1;
    cursor: pointer;
    flex-shrink: 0;
  }

  .clear-btn:hover {
    background: var(--color-danger-bg);
    color: var(--color-danger);
  }

  .file-meta {
    font-size: 11px;
    color: var(--color-text-muted);
  }

  .error-text {
    margin: 0;
    font-size: 11px;
    color: var(--color-danger);
  }

  .ports-section {
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 8px 0 10px;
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
    color: var(--port-color, var(--port-xml));
    background: color-mix(in srgb, var(--port-color, var(--port-xml)) 12%, transparent);
    text-transform: lowercase;
  }

  .upload-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: var(--color-surface);
    border: 2px solid var(--port-color, var(--port-xml));
    transition:
      transform 0.12s ease,
      background-color 0.12s ease,
      box-shadow 0.12s ease;
  }

  .upload-node :global(.svelte-flow__handle-right) {
    right: -6px;
  }

  .upload-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, var(--color-accent));
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, var(--color-accent)) 25%, transparent);
  }
</style>
