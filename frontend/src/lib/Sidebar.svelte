<script lang="ts">
  import { onMount } from "svelte";
  import { fetchNodesInfo, type NodeDefinition } from "./api/nodes";

  let paletteNodes = $state<NodeDefinition[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let isOpen = $state(false);
  let selectedCategory = $state("All");

  const CurrentCategory = "All";
  const UNCATEGORIZED = "Uncategorized";

  function categoryOf(node: NodeDefinition): string {
    return node.category?.trim() || UNCATEGORIZED;
  }

  let categories = $derived([
    CurrentCategory,
    ...Array.from(new Set(paletteNodes.map(categoryOf))).sort(),
  ]);

  let filteredNodes = $derived(
    selectedCategory === CurrentCategory
      ? paletteNodes
      : paletteNodes.filter((node) => categoryOf(node) === selectedCategory),
  );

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
    <div class="category-bar" role="tablist" aria-label="Node categories">
      {#each categories as category (category)}
        <button
          type="button"
          role="tab"
          class="category-chip"
          class:active={selectedCategory === category}
          aria-selected={selectedCategory === category}
          onclick={() => (selectedCategory = category)}
        >
          {category}
        </button>
      {/each}
    </div>

    <div class="node-list">
      {#if filteredNodes.length === 0}
        <p class="status">No nodes in this category.</p>
      {/if}
      {#each filteredNodes as node (node.type)}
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
    border: 2px solid var(--color-surface);
    border-radius: 50%;
    background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-accent-strong) 100%);
    color: var(--color-on-accent);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 6px 20px rgb(var(--accent-strong-rgb) / 0.38);
    transform: translate(50%, -50%) scale(1);
    transition:
      transform 0.25s cubic-bezier(0.22, 1, 0.36, 1),
      right 0.28s cubic-bezier(0.22, 1, 0.36, 1),
      box-shadow 0.2s ease;
  }

  .orb-toggle:hover {
    transform: translate(-14px, -50%) scale(1.18);
    box-shadow: 0 10px 28px rgb(var(--accent-strong-rgb) / 0.5);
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
    background: rgb(var(--white-rgb) / 0.96);
    backdrop-filter: blur(10px);
    border-left: 1px solid var(--color-border-subtle);
    box-shadow: -8px 0 28px rgb(var(--ink-rgb) / 0.1);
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
    color: var(--color-text);
  }

  .sidebar-header p {
    margin: 4px 0 0;
    font-size: 12px;
    color: var(--color-text-muted);
  }

  .close-btn {
    width: 28px;
    height: 28px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: var(--color-text-muted);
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
    background: var(--color-surface-sunken);
    color: var(--color-text);
  }

  .status {
    margin: 0;
    font-size: 13px;
    color: var(--color-text-muted);
  }

  .error-box {
    padding: 10px 12px;
    border: 1px solid var(--color-danger-border);
    border-radius: 8px;
    background: var(--color-danger-bg);
    color: var(--color-danger);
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
    border: 1px solid var(--color-danger-border-strong);
    border-radius: 6px;
    background: var(--color-surface);
    color: var(--color-danger);
    font-size: 12px;
    cursor: pointer;
  }

  .category-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .category-chip {
    padding: 4px 10px;
    border: 1px solid var(--color-border);
    border-radius: 999px;
    background: var(--color-surface);
    color: var(--color-text-secondary);
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    transition:
      background-color 0.15s ease,
      border-color 0.15s ease,
      color 0.15s ease;
  }

  .category-chip:hover {
    border-color: var(--color-accent);
    color: var(--color-accent-strong);
  }

  .category-chip.active {
    background: var(--color-accent);
    border-color: var(--color-accent);
    color: var(--color-on-accent);
  }

  .node-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .dnd-node {
    padding: 10px 12px;
    border: 1px solid var(--color-border);
    border-radius: 8px;
    background: var(--color-surface-muted);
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
    border-color: var(--color-info);
    background: var(--color-info-soft);
    box-shadow: 0 2px 6px rgb(var(--info-rgb) / 0.12);
  }

  .dnd-node:active {
    cursor: grabbing;
  }

  .node-label {
    font-size: 13px;
    font-weight: 600;
    color: var(--color-text-strong);
  }

  .node-desc {
    font-size: 11px;
    color: var(--color-text-muted);
  }
</style>
