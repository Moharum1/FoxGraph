<script lang="ts">
  import { SvelteFlowProvider } from "@xyflow/svelte";
  import "@xyflow/svelte/dist/style.css";
  import FlowCanvas from "./lib/FlowCanvas.svelte";
  import Sidebar from "./lib/Sidebar.svelte";
</script>

<SvelteFlowProvider>
  <main class="layout">
    <FlowCanvas />
    <Sidebar />
  </main>
</SvelteFlowProvider>

<style>
  .layout {
    display: flex;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
  }
</style>
