# FoxGraph Feature & Improvement TODO Roadmap

## Goal Description
Provide a prioritized, actionable roadmap of improvements based on the current state of FoxGraph (`backend/src/backend/main.py`, `backend/src/GraphSystem/*`, and `frontend/src/lib/*`). No code changes will be made until you pick which items to implement.

```mermaid
flowchart LR
  P1["P1: Execution Engine & Safety"] --> P2["P2: Node Library & Port Types"]
  P2 --> P3["P3: Canvas & UX Polish"]
  P3 --> P4["P4: Persistence & Testing"]
```

---

## User Review Required

> [!IMPORTANT]
> Pick the numbered items below that you want to implement first. You can approve a single item (e.g., `#1, #2`), an entire priority tier (e.g., `All P1`), or ask to adjust scope before any code is written.

---

## Proposed TODO List

### P1 — Execution Engine & Correctness (High Impact)

- [ ] **1. Multi-output-safe edge propagation (`edges` or `PortConnection`)**
  - Currently `Port.connectedNode: list[str]` only stores the upstream node ID, and `main.py` hardcodes `if downStreamPort.name == "result":`.
  - Switch to either passing Svelte Flow's `edges` array alongside `nodes` to `POST /api/v1/run` or storing `{ node_id, port }` on `connectedNode`.
  - Pull upstream values using `outputs[src_id][src_port]`, supporting fan-out and multi-output nodes cleanly.
- [ ] **2. Extract execution engine into `GraphSystem/Executor.py`**
  - Move `_SortNodes` and the execution loop out of `backend/src/backend/main.py` into a dedicated `Executor` module so `main.py` only handles HTTP routing and validation.
  - Add proper `CycleError` handling (return HTTP `400` with a clear message), missing node-ID validation, and missing `id` validation before indexing `parsed_nodes`.
- [ ] **3. Port lookup helper & consistent `execute()` contract**
  - Add `Node.get_port(name, direction)` in `BaseNode.py` to remove fragile index access (`self.ports[0]`, `self.ports[2]`).
  - Standardize every node's `execute()` to return `dict[str, Any]` (or consistently update its output ports and return the raw value) and handle `None` explicitly instead of `val or 0.0`.
- [ ] **4. Execution error reporting & UI feedback**
  - Surface backend errors (cycles, type mismatches, division by zero, network errors) in a non-intrusive toast/banner on `FlowCanvas.svelte` instead of only logging to `console.error`.
  - Highlight the failing node on the canvas when execution fails.

---

### P2 — Node Library & Connections

- [ ] **5. Connection type validation (`isValidConnection`)**
  - Prevent invalid wires on the frontend (e.g., connecting a `bool` or `string` output to a `float` input, self-connections, or duplicate edges on a single-input port).
  - Allow safe numeric coercions if desired (e.g., `int` → `float`).
- [ ] **6. Core node library expansion**
  - Math: `SubtractNode`, `MultiplyNode`, `DivideNode` (with divide-by-zero handling).
  - Logic/Conditionals: `CompareNode`, `AndNode`/`OrNode`/`NotNode`, `IfElseNode` (multiple outputs or branching).
  - Strings & Display: `ConstantStringNode`, `ConcatNode`, `OutputFloatNode`, `OutputBoolNode`, `OutputStringNode` (or a generic `OutputNode` supporting all types).
- [ ] **7. Auto-register nodes via decorator or subclass discovery**
  - Replace the manual `NODE_REGISTRY` dict in `main.py` with a `@register_node` decorator (or automatic registry module) so adding a new node class automatically exposes it in `/api/v1/NodesInfo` and `/api/v1/run`.
- [X] **8. Node categories & search in the Sidebar**
  - Add a `category: str` field on `Node` (e.g. `"Math"`, `"Constants"`, `"Output"`, `"Logic"`).
  - Add a search input and collapsible category groups in `Sidebar.svelte` so the palette stays easy to navigate as nodes grow.

---

### P3 — Canvas & UX Polish

- [ ] **9. Live execution feedback on nodes & edges**
  - Show animated edges or a subtle status border (idle / running / success / error) on nodes after clicking **▶ Run**.
  - Optionally add a "Run Automatically" toggle that re-executes the graph whenever a constant changes or an edge connects.
- [ ] **10. Inline editing & node deletion ergonomics**
  - Allow deleting selected nodes/edges cleanly with `Backspace`/`Delete` and add a quick-action duplicate/delete toolbar (`NodeToolbar` from `@xyflow/svelte`).
  - Let `BaseNode` display current/computed port values on hover or inline (for easier debugging without needing an `OutputNode` on every wire).
- [ ] **11. Modernize theme & dark/light toggle**
  - Unify colors across `Sidebar`, `FlowCanvas`, `BaseNode`, `ConstantNode`, and `OutputNode` with CSS custom properties (`:root` variables).
  - Complete the existing `TODO.md` item: modernize the sidebar styling further (node icons, colored type dots matching the canvas handles).
- [ ] **12. Keyboard shortcuts**
  - `Ctrl+Enter` / `Cmd+Enter` to run the graph.
  - `Space` or `/` to open the node palette drawer (closing with `Escape` is already supported).

---

### P4 — Persistence, Architecture & Testing

- [ ] **13. Save & Load graphs (JSON + `localStorage`)**
  - Export the current `{ nodes, edges, viewport }` as a downloadable `.json` file and import it back onto the canvas.
  - Auto-save the active graph to `localStorage` so refreshing the browser doesn't wipe the user's canvas.
- [ ] **14. Backend unit tests (`pytest`)**
  - Add tests covering `TopologicalSorter` ordering, cycle detection, disconnected nodes, value propagation, and each node's `execute()` method.
  - Add FastAPI `TestClient` tests for `/api/v1/NodesInfo` and `/api/v1/run`.
- [ ] **15. Sync existing `TODO.md` with chosen items**
  - Update `/home/moharram/Desktop/Projects/FoxGraph/TODO.md` to track the selected tasks and mark completed ones (e.g., sidebar redesign).

---

## Verification Plan
Once you select which items to implement, each item will be verified with:
- **Backend**: `cd backend && uv run python -c "..."` (or `pytest` once item `#14` is approved) and live endpoint checks.
- **Frontend**: `cd frontend && npm run check && npm run build`.
- **Manual**: Dragging/connecting nodes on the canvas, clicking **▶ Run**, and confirming visual feedback and output values match.
