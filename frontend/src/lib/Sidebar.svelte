<script lang="ts">
  import { onMount } from "svelte";
  import { fetchNodesInfo, type NodeDefinition } from "./api/nodes";

  let paletteNodes = $state<NodeDefinition[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let isOpen = $state(false);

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

  function toggleMenu() {
    isOpen = !isOpen;
  }

  function closeMenu() {
    isOpen = false;
  }

  function onDragStart(event: DragEvent, node: NodeDefinition) {
    if (!event.dataTransfer) return;
    event.dataTransfer.setData("application/foxgraph-node", JSON.stringify(node));
    event.dataTransfer.effectAllowed = "move";
  }

  function onKeyDown(event: KeyboardEvent) {
    if (event.key === "Escape" && isOpen) {
      closeMenu();
    }
  }
</script>

<svelte:window onkeydown={onKeyDown} />

<button
  type="button"
  class="orb-toggle"
  class:open={isOpen}
  onclick={toggleMenu}
  aria-label={isOpen ? "Close node panel" : "Open node panel"}
  aria-expanded={isOpen}
  title={isOpen ? "Close nodes" : "Nodes"}
>
  <span class="orb-icon" aria-hidden="true">{isOpen ? "×" : "+"}</span>
</button>

<aside class="sidebar" class:open={isOpen} aria-hidden={!isOpen}>
  <div class="sidebar-header">
    <div>
      <h2>Nodes</h2>
      <p>Drag onto the canvas</p>
    </div>
    <button
      type="button"
      class="close-btn"
      onclick={closeMenu}
      aria-label="Close node panel"
    >
      ×
    </button>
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
          tabindex={isOpen ? 0 : -1}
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
  .orb-toggle {
    position: fixed;
    top: 50%;
    right: 0;
    z-index: 30;
    width: 48px;
    height: 48px;
    padding: 0;
    border: 2px solid #ffffff;
    border-radius: 50%;
    background: linear-gradient(135deg, #ff6d5a 0%, #f04e3e 100%);
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(240, 78, 62, 0.38);
    transform: translate(50%, -50%) scale(1);
    transition:
      transform 0.25s cubic-bezier(0.22, 1, 0.36, 1),
      right 0.28s cubic-bezier(0.22, 1, 0.36, 1),
      box-shadow 0.2s ease;
  }

  .orb-toggle:hover {
    transform: translate(-14px, -50%) scale(1.18);
    box-shadow: 0 10px 28px rgba(240, 78, 62, 0.5);
  }

  .orb-toggle:active {
    transform: translate(-14px, -50%) scale(1.06);
  }

  .orb-toggle.open {
    right: 260px;
    transform: translate(50%, -50%) scale(0.92);
  }

  .orb-toggle.open:hover {
    transform: translate(50%, -50%) scale(1.08);
  }

  .orb-icon {
    font-size: 22px;
    font-weight: 600;
    line-height: 1;
    margin-top: -1px;
  }

  .sidebar {
    position: fixed;
    top: 0;
    right: 0;
    z-index: 20;
    width: 260px;
    height: 100vh;
    background: rgba(255, 255, 255, 0.96);
    backdrop-filter: blur(10px);
    border-left: 1px solid #e2e8f0;
    box-shadow: -8px 0 28px rgba(15, 23, 42, 0.1);
    padding: 18px 16px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    gap: 14px;
    font-family: system-ui, -apple-system, sans-serif;
    user-select: none;
    overflow-y: auto;
    transform: translateX(100%);
    opacity: 0;
    pointer-events: none;
    transition:
      transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
      opacity 0.2s ease;
  }

  .sidebar.open {
    transform: translateX(0);
    opacity: 1;
    pointer-events: auto;
  }

  .sidebar-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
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

  .close-btn {
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: #64748b;
    font-size: 20px;
    line-height: 1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      background-color 0.15s ease,
      color 0.15s ease;
  }

  .close-btn:hover {
    background: #f1f5f9;
    color: #0f172a;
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
