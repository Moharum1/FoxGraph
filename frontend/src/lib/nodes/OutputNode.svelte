<script lang="ts">
  import { Handle, Position, type NodeProps, type Node } from "@xyflow/svelte";
  import { marked } from "marked";
  import DOMPurify from "dompurify";
  import type { NodeDefinition, PortType } from "../api/nodes";
  import { getNodeClickHandler } from "../nodeContext";

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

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

  let inputPort = $derived(
    data.ports.find((p) => p.direction === "Input") ?? data.ports[0],
  );

  let portColor = $derived(
    inputPort
      ? (portColors[inputPort.type] ?? "var(--color-text-muted)")
      : "var(--color-text-muted)",
  );

  let isObject = $derived(
    typeof inputPort?.value === "object" && inputPort?.value !== null,
  );
  let isString = $derived(inputPort?.type === "string" || isObject);
  let isEmpty = $derived(
    inputPort?.value === null ||
      inputPort?.value === undefined ||
      (inputPort?.type === "string" && inputPort.value === ""),
  );

  let displayValue = $derived(
    isEmpty
      ? "—"
      : isObject
        ? JSON.stringify(inputPort?.value, null, 2)
        : String(inputPort?.value),
  );

  let renderedMarkdown = $derived.by(() => {
    if (!isString || isEmpty) return "";
    const rawHtml = marked.parse(displayValue, {
      async: false,
      breaks: true,
      gfm: true,
    });
    return DOMPurify.sanitize(rawHtml);
  });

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
      {#if isString && !isEmpty}
        <div class="markdown-preview nodrag nopan">
          {@html renderedMarkdown}
        </div>
      {:else}
        <div class="value-display" class:empty={isEmpty}>
          {displayValue}
        </div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .output-node {
    min-width: 190px;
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

  .output-node:hover {
    border-color: var(--color-border-hover);
    box-shadow:
      0 6px 16px rgb(var(--ink-rgb) / 0.1),
      0 2px 4px rgb(var(--ink-rgb) / 0.06);
  }

  .output-node.selected {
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
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: var(--port-color, var(--color-info));
    color: var(--color-on-accent);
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
    color: var(--port-color, var(--color-info));
    background: color-mix(
      in srgb,
      var(--port-color, var(--color-info)) 14%,
      transparent
    );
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
    border: 1.5px solid var(--color-border-subtle);
    border-radius: 7px;
    background: var(--color-surface-sunken);
    color: var(--color-text);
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
    color: var(--color-border-hover);
    font-weight: 500;
  }

  .markdown-preview {
    width: 100%;
    max-width: 360px;
    max-height: 280px;
    margin: 0;
    padding: 10px 12px;
    border: 1.5px solid var(--color-border-subtle);
    border-radius: 7px;
    background: var(--color-surface-sunken);
    color: var(--color-text);
    font-size: 12.5px;
    font-family:
      system-ui,
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      sans-serif;
    line-height: 1.5;
    word-break: break-word;
    overflow: auto;
    box-sizing: border-box;
    user-select: text;
    text-align: left;
  }

  .markdown-preview :global(> :first-child) {
    margin-top: 0;
  }

  .markdown-preview :global(> :last-child) {
    margin-bottom: 0;
  }

  .markdown-preview :global(h1),
  .markdown-preview :global(h2),
  .markdown-preview :global(h3),
  .markdown-preview :global(h4) {
    margin: 0.7em 0 0.35em;
    font-weight: 600;
    color: var(--color-text);
    line-height: 1.3;
  }

  .markdown-preview :global(h1) {
    font-size: 1.25em;
  }

  .markdown-preview :global(h2) {
    font-size: 1.12em;
  }

  .markdown-preview :global(h3) {
    font-size: 1.03em;
  }

  .markdown-preview :global(p) {
    margin: 0.4em 0;
  }

  .markdown-preview :global(ul),
  .markdown-preview :global(ol) {
    margin: 0.4em 0;
    padding-left: 1.35em;
  }

  .markdown-preview :global(code) {
    padding: 1px 4px;
    border-radius: 4px;
    background: var(--color-surface);
    border: 1px solid var(--color-border-subtle);
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.9em;
  }

  .markdown-preview :global(pre) {
    margin: 0.5em 0;
    padding: 8px 10px;
    border-radius: 6px;
    background: var(--color-surface);
    border: 1px solid var(--color-border-subtle);
    overflow-x: auto;
  }

  .markdown-preview :global(pre code) {
    padding: 0;
    border: none;
    background: transparent;
  }

  .markdown-preview :global(blockquote) {
    margin: 0.5em 0;
    padding: 2px 10px;
    border-left: 3px solid var(--port-string);
    color: var(--color-text-secondary);
  }

  .markdown-preview :global(a) {
    color: var(--color-info);
  }

  .markdown-preview :global(table) {
    width: 100%;
    border-collapse: collapse;
    margin: 0.5em 0;
    font-size: 0.92em;
  }

  .markdown-preview :global(th),
  .markdown-preview :global(td) {
    padding: 4px 6px;
    border: 1px solid var(--color-border);
    text-align: left;
  }

  .markdown-preview :global(th) {
    background: var(--color-surface);
    font-weight: 600;
  }

  .output-node :global(.svelte-flow__handle) {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: var(--color-surface);
    border: 2px solid var(--port-color, var(--color-info));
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
    background: var(--port-color, var(--color-accent));
    box-shadow: 0 0 0 3px
      color-mix(
        in srgb,
        var(--port-color, var(--color-accent)) 25%,
        transparent
      );
  }
</style>
