<script lang="ts">
  import {
    Handle,
    Position,
    useSvelteFlow,
    type NodeProps,
    type Node,
  } from "@xyflow/svelte";
  import type { NodeDefinition } from "../api/nodes";

  interface ReplaceRule {
    find: string;
    replace: string;
  }

  let {
    id,
    data,
    selected = false,
  }: NodeProps<Node<NodeDefinition>> = $props();

  const { updateNodeData } = useSvelteFlow();

  const FIELD_OPTIONS = [
    { value: "all", label: "All fields" },
    { value: "name", label: "Symbol name" },
    { value: "parent", label: "Parent" },
    { value: "customPropertyName", label: "Custom property name" },
    { value: "customPropertyValue", label: "Custom property value" },
    { value: "element", label: "Raw XML element" },
  ];

  let inputPort = $derived(
    data.ports.find((p) => p.direction === "Input") ?? data.ports[0],
  );
  let outputPort = $derived(
    data.ports.find((p) => p.direction === "Output") ?? data.ports[1],
  );

  let savedRules = $derived(
    Array.isArray(data.rules) ? (data.rules as ReplaceRule[]) : [],
  );
  let savedField = $derived(
    typeof data.target_field === "string" ? data.target_field : "all",
  );
  let savedCaseSensitive = $derived(
    data.case_sensitive === undefined ? true : Boolean(data.case_sensitive),
  );
  let replaceCount = $derived(
    typeof data.replace_count === "number" ? data.replace_count : null,
  );

  let isOpen = $state(false);
  let draftRules = $state<ReplaceRule[]>([]);
  let draftField = $state("all");
  let draftCaseSensitive = $state(true);

  function openOverlay(event: MouseEvent) {
    const target = event.target as HTMLElement | null;
    if (target?.closest(".svelte-flow__handle")) return;

    draftRules =
      savedRules.length > 0
        ? savedRules.map((r) => ({ ...r }))
        : [{ find: "", replace: "" }];
    draftField = savedField;
    draftCaseSensitive = savedCaseSensitive;
    isOpen = true;
  }

  function closeOverlay() {
    isOpen = false;
  }

  function addRule() {
    draftRules = [...draftRules, { find: "", replace: "" }];
  }

  function removeRule(index: number) {
    draftRules = draftRules.filter((_, i) => i !== index);
  }

  function applyRules() {
    const cleaned = draftRules.filter((r) => r.find !== "");
    updateNodeData(id, {
      rules: cleaned,
      target_field: draftField,
      case_sensitive: draftCaseSensitive,
    });
    isOpen = false;
  }

  function onKeyDown(event: KeyboardEvent) {
    if (event.key === "Escape" && isOpen) {
      closeOverlay();
    }
  }

  function portal(node: HTMLElement) {
    document.body.appendChild(node);
    return {
      destroy() {
        node.remove();
      },
    };
  }
</script>

<svelte:window onkeydown={onKeyDown} />

<!-- svelte-ignore a11y_click_events_have_key_events -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<div class="replace-node" class:selected onclick={openOverlay}>
  <div class="node-header">
    <div class="node-icon" aria-hidden="true">⇄</div>
    <div class="node-title-group">
      <div class="node-title">{data.name}</div>
      <div class="node-subtitle">Click to configure</div>
    </div>
  </div>

  <div class="node-body">
    <div class="summary-row">
      <span class="rule-pill">
        {savedRules.length} rule{savedRules.length === 1 ? "" : "s"} ·
        {savedField}
      </span>
      {#if replaceCount !== null}
        <span class="replace-count">
          {replaceCount} replaced
        </span>
      {/if}
    </div>

    {#if savedRules.length > 0}
      <div class="rule-preview-list">
        {#each savedRules.slice(0, 3) as rule, i (i)}
          <div class="rule-preview">
            <span class="rule-find">"{rule.find}"</span>
            <span class="rule-arrow">→</span>
            <span class="rule-val">"{rule.replace}"</span>
          </div>
        {/each}
        {#if savedRules.length > 3}
          <div class="more-rules">+{savedRules.length - 3} more…</div>
        {/if}
      </div>
    {:else}
      <p class="empty-hint">No rules — passes dict unchanged.</p>
    {/if}
  </div>

  <div class="ports-section">
    {#if inputPort}
      <div class="port-row left">
        <Handle
          type="target"
          position={Position.Left}
          id={`in:${inputPort.name}`}
          style="--port-color: var(--port-dict);"
        />
        <span class="port-name">{inputPort.name}</span>
        <span class="port-badge">{inputPort.type}</span>
      </div>
    {/if}

    {#if outputPort}
      <div class="port-row right">
        <span class="port-badge">{outputPort.type}</span>
        <span class="port-name">{outputPort.name}</span>
        <Handle
          type="source"
          position={Position.Right}
          id={`out:${outputPort.name}`}
          style="--port-color: var(--port-dict);"
        />
      </div>
    {/if}
  </div>
</div>

{#if isOpen}
  <!-- svelte-ignore a11y_click_events_have_key_events -->
  <!-- svelte-ignore a11y_no_static_element_interactions -->
  <div class="modal-backdrop" use:portal onclick={closeOverlay}>
    <div
      class="modal-panel"
      role="dialog"
      aria-modal="true"
      aria-label="Configure Bulk Find and Replace"
      tabindex="-1"
      onclick={(e) => e.stopPropagation()}
    >
      <div class="modal-header">
        <div>
          <h3>Bulk Find &amp; Replace</h3>
          <p>{data.name} ({id})</p>
        </div>
        <button
          type="button"
          class="close-btn"
          onclick={closeOverlay}
          aria-label="Close"
        >
          ×
        </button>
      </div>

      <div class="modal-options">
        <label class="field-inline">
          <span>Target field</span>
          <select class="rule-select" bind:value={draftField}>
            {#each FIELD_OPTIONS as opt (opt.value)}
              <option value={opt.value}>{opt.label}</option>
            {/each}
          </select>
        </label>

        <label class="checkbox-label">
          <input type="checkbox" bind:checked={draftCaseSensitive} />
          Case sensitive
        </label>
      </div>

      <div class="rules-list">
        {#if draftRules.length === 0}
          <p class="empty-hint">No replacement rules added.</p>
        {/if}

        <div class="rule-headings">
          <span>Find</span>
          <span></span>
          <span>Replace with</span>
          <span></span>
        </div>

        {#each draftRules as rule, i (i)}
          <div class="rule-editor">
            <input
              class="rule-input"
              type="text"
              bind:value={rule.find}
              placeholder="Text to find..."
            />
            <span class="arrow-sep" aria-hidden="true">→</span>
            <input
              class="rule-input"
              type="text"
              bind:value={rule.replace}
              placeholder="Replacement..."
            />
            <button
              type="button"
              class="remove-btn"
              onclick={() => removeRule(i)}
              aria-label="Remove rule"
            >
              ×
            </button>
          </div>
        {/each}

        <button type="button" class="add-rule-btn" onclick={addRule}>
          + Add replace rule
        </button>
      </div>

      <div class="modal-footer">
        <button type="button" class="btn-secondary" onclick={closeOverlay}>
          Cancel
        </button>
        <button type="button" class="btn-primary" onclick={applyRules}>
          Apply Rules
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .replace-node {
    width: 245px;
    background: var(--color-surface);
    color: var(--color-text-strong);
    border: 1.5px solid var(--color-border);
    border-radius: 12px;
    cursor: pointer;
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

  .replace-node:hover {
    border-color: var(--color-border-hover);
    box-shadow:
      0 6px 16px rgb(var(--ink-rgb) / 0.1),
      0 2px 4px rgb(var(--ink-rgb) / 0.06);
  }

  .replace-node.selected {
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
    width: 30px;
    height: 30px;
    border-radius: 8px;
    background: var(--port-bool);
    color: var(--color-on-accent);
    font-size: 15px;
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
  }

  .node-subtitle {
    font-size: 10.5px;
    color: var(--color-text-muted);
  }

  .node-body {
    padding: 10px 12px;
    border-bottom: 1px solid var(--color-surface-sunken);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .summary-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .rule-pill {
    font-size: 10.5px;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 999px;
    color: var(--port-bool);
    background: color-mix(in srgb, var(--port-bool) 14%, transparent);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .replace-count {
    font-size: 11px;
    font-weight: 600;
    color: var(--color-text-secondary);
    flex-shrink: 0;
  }

  .rule-preview-list {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .rule-preview {
    font-size: 11px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: var(--color-text-body);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .rule-find {
    color: var(--color-danger);
  }

  .rule-arrow {
    color: var(--color-text-muted);
    margin: 0 3px;
  }

  .rule-val {
    color: var(--color-success-strong);
  }

  .more-rules {
    font-size: 10.5px;
    color: var(--color-text-muted);
  }

  .empty-hint {
    margin: 0;
    font-size: 11.5px;
    color: var(--color-text-muted);
  }

  .ports-section {
    display: flex;
    justify-content: space-between;
    align-items: center;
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
    color: var(--port-dict);
    background: color-mix(in srgb, var(--port-dict) 12%, transparent);
    text-transform: lowercase;
  }

  .replace-node :global(.svelte-flow__handle) {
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

  .replace-node :global(.svelte-flow__handle-left) {
    left: -6px;
  }

  .replace-node :global(.svelte-flow__handle-right) {
    right: -6px;
  }

  .replace-node :global(.svelte-flow__handle:hover) {
    transform: translateY(-50%) scale(1.25);
    background: var(--port-color, var(--color-accent));
    box-shadow: 0 0 0 3px
      color-mix(in srgb, var(--port-color, var(--color-accent)) 25%, transparent);
  }

  /* --- Modal Overlay (portaled to document.body) --- */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 1000;
    background: rgb(var(--ink-rgb) / 0.45);
    backdrop-filter: blur(3px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
    font-family:
      system-ui,
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      sans-serif;
  }

  .modal-panel {
    width: min(600px, 100%);
    max-height: 85vh;
    background: var(--color-surface);
    color: var(--color-text);
    border: 1px solid var(--color-border-subtle);
    border-radius: 14px;
    box-shadow: 0 24px 60px rgb(var(--ink-rgb) / 0.28);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .modal-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
    padding: 16px 20px;
    border-bottom: 1px solid var(--color-surface-sunken);
  }

  .modal-header h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    color: var(--color-text);
  }

  .modal-header p {
    margin: 2px 0 0;
    font-size: 12px;
    color: var(--color-text-muted);
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }

  .close-btn {
    width: 30px;
    height: 30px;
    border: none;
    border-radius: 7px;
    background: transparent;
    color: var(--color-text-muted);
    font-size: 20px;
    line-height: 1;
    cursor: pointer;
  }

  .close-btn:hover {
    background: var(--color-surface-sunken);
    color: var(--color-text);
  }

  .modal-options {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 12px;
    padding: 12px 20px;
    background: var(--color-surface-muted);
    border-bottom: 1px solid var(--color-surface-sunken);
  }

  .field-inline {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--color-text-body);
  }

  .checkbox-label {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12.5px;
    color: var(--color-text-body);
    cursor: pointer;
  }

  .rules-list {
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    overflow-y: auto;
  }

  .rule-headings,
  .rule-editor {
    display: grid;
    grid-template-columns: 1fr 20px 1fr 30px;
    gap: 8px;
    align-items: center;
  }

  .rule-headings {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--color-text-muted);
  }

  .arrow-sep {
    text-align: center;
    color: var(--color-text-muted);
    font-weight: 600;
  }

  .rule-select,
  .rule-input {
    padding: 7px 9px;
    border: 1.5px solid var(--color-border);
    border-radius: 7px;
    background: var(--color-surface);
    color: var(--color-text);
    font-size: 12.5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    outline: none;
    box-sizing: border-box;
    min-width: 0;
  }

  .rule-select:focus,
  .rule-input:focus {
    border-color: var(--port-bool);
  }

  .remove-btn {
    width: 30px;
    height: 30px;
    border: none;
    border-radius: 7px;
    background: transparent;
    color: var(--color-text-muted);
    font-size: 18px;
    cursor: pointer;
  }

  .remove-btn:hover {
    background: var(--color-danger-bg);
    color: var(--color-danger);
  }

  .add-rule-btn {
    align-self: flex-start;
    margin-top: 4px;
    padding: 7px 12px;
    border: 1.5px dashed var(--color-border);
    border-radius: 7px;
    background: var(--color-surface-muted);
    color: var(--color-text-secondary);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
  }

  .add-rule-btn:hover {
    border-color: var(--port-bool);
    color: var(--color-text);
  }

  .modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 14px 20px;
    border-top: 1px solid var(--color-surface-sunken);
    background: var(--color-surface-muted);
  }

  .btn-secondary,
  .btn-primary {
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-secondary {
    border: 1px solid var(--color-border);
    background: var(--color-surface);
    color: var(--color-text-secondary);
  }

  .btn-secondary:hover {
    background: var(--color-surface-sunken);
  }

  .btn-primary {
    border: none;
    background: var(--port-bool);
    color: var(--color-on-accent);
  }

  .btn-primary:hover {
    opacity: 0.92;
  }
</style>
