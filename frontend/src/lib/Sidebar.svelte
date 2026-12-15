<script lang="ts">
  import { onMount } from "svelte";
  import { fetchNodesInfo, type NodeDefinition } from "./api/nodes";

  let paletteNodes = $state<NodeDefinition[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);

  async function loadNodes() {
    loading = true;
    error = null;
    try {
      paletteNodes = await fetchNodesInfo();
    } catch (err) {
      error = err instanceof Error ? err.message : "Failed to load nodes";
    } finally {
      loading = false;
    }
  }

  onMount(loadNodes);

  function onDragStart(event: DragEvent, node: NodeDefinition) {
    if (!event.dataTransfer) return;
    event.dataTransfer.setData("application/foxgraph-node", JSON.stringify(node));
    event.dataTransfer.effectAllowed = "move";
  }
</script>

<aside class="sidebar">
  <div class="sidebar-header">
    <h2>Nodes</h2>
    <p>Drag onto the canvas</p>
  </div>

  {#if loading}
    <p class="status">Loading nodes...</p>
  {:else if error}
    <div class="error-box">
      <p>{error}</p>
      <button type="button" onclick={loadNodes}>Retry</button>
    </div>
  {:else}
    <div class="node-list">
      {#each paletteNodes as node (node.type)}
        <div
          class="dnd-node"
          role="button"
          tabindex="0"
          draggable="true"
          ondragstart={(event) => onDragStart(event, node)}
        >
          <span class="node-label">{node.name}</span>
          <span class="node-desc">
            {node.type} · {node.ports.length} ports
          </span>
        </div>
      {/each}
    </div>
  {/if}
</aside>

<style>
  .sidebar {
    width: 240px;
    height: 100%;
    background: #ffffff;
    border-left: 1px solid #e2e8f0;
    padding: 16px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    gap: 14px;
    font-family: system-ui, -apple-system, sans-serif;
    user-select: none;
    overflow-y: auto;
  }

  .sidebar-header h2 {
    margin: 0;
    font-size: 15px;
    font-weight: 600;
    color: #0f172a;
  }

  .sidebar-header p {
    margin: 4px 0 0;
    font-size: 12px;
    color: #64748b;
  }

  .status {
    margin: 0;
    font-size: 13px;
    color: #64748b;
  }

  .error-box {
    padding: 10px 12px;
    border: 1px solid #fecaca;
    border-radius: 8px;
    background: #fef2f2;
    color: #991b1b;
    font-size: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .error-box p {
    margin: 0;
  }

  .error-box button {
    align-self: flex-start;
    padding: 4px 10px;
    border: 1px solid #fca5a5;
    border-radius: 6px;
    background: #ffffff;
    color: #991b1b;
    font-size: 12px;
    cursor: pointer;
  }

  .node-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .dnd-node {
    padding: 10px 12px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #f8fafc;
    cursor: grab;
    display: flex;
    flex-direction: column;
    gap: 2px;
    transition:
      border-color 0.15s ease,
      background-color 0.15s ease,
      box-shadow 0.15s ease;
  }

  .dnd-node:hover {
    border-color: #3b82f6;
    background: #eff6ff;
    box-shadow: 0 2px 6px rgba(59, 130, 246, 0.12);
  }

  .dnd-node:active {
    cursor: grabbing;
  }

  .node-label {
    font-size: 13px;
    font-weight: 600;
    color: #1e293b;
  }

  .node-desc {
    font-size: 11px;
    color: #64748b;
  }
</style>
