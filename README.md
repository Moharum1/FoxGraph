# FoxGraph

A visual node-based graph editor for building, inspecting, and executing data/AI workflows — with a **Svelte 5 + Svelte Flow** frontend and a **FastAPI + Pydantic** backend featuring live **Server-Sent Events (SSE)** execution updates.

---

## Architecture

```mermaid
flowchart LR
  UI["Frontend (Svelte 5 + @xyflow/svelte)"] -- "GET /api/v1/NodesInfo" --> API["Backend (FastAPI + Uvicorn)"]
  UI -- "POST /api/v1/run (SSE)" --> API
  API -- "event: current_node_exec / execution_update" --> UI
  API --> GS["GraphSystem (Nodes + Topological Execution)"]
  GS --> HMI["HMI_Parsing (lxml)"]
  GS --> AI["AgentClient (OpenAI Agents SDK / NVIDIA NIM)"]
  GS --> XLS["Excel Export (pandas + openpyxl)"]
```

### Project Structure

```text
FoxGraph/
├── backend/
│   ├── pyproject.toml
│   ├── .env.example
│   └── src/
│       ├── backend/
│       │   ├── __init__.py       # Entry point (`uv run backend`)
│       │   ├── main.py           # FastAPI app, NODE_REGISTRY, SSE /api/v1/run
│       │   └── HMI_Parsing.py    # XML & EmbeddedSymbol/CustomProperty extraction
│       └── GraphSystem/
│           ├── BaseNode.py       # Pydantic `Node` and `Port` base models
│           ├── PortTypes.py      # PortTypes, PortDirection, RenderMode enums
│           ├── Test.py           # Built-in node implementations
│           └── AgentClient.py    # NVIDIA NIM OpenAI Agents SDK client
└── frontend/
    ├── package.json
    └── src/
        ├── app.css               # :root color tokens + running node border animation
        ├── App.svelte            # Full-screen layout (FlowCanvas + floating Sidebar)
        └── lib/
            ├── FlowCanvas.svelte # Canvas, drag-and-drop, SSE runner, right-click delete
            ├── Sidebar.svelte    # Edge-orb slide-over palette with category filters
            ├── nodeContext.ts    # Svelte context for shared node click handler
            ├── api/nodes.ts      # Axios client + fetch() SSE stream parser
            └── nodes/
                ├── BaseNode.svelte
                ├── ConstantNode.svelte
                ├── OutputNode.svelte
                ├── HMIFileUploadNode.svelte
                ├── AgentNode.svelte
                ├── QueryNode.svelte
                ├── BulkReplaceNode.svelte
                └── ToExcelNode.svelte
```

---

## Available Nodes

| Category | Node Name | `type` | Render Mode | Inputs | Outputs |
| --- | --- | --- | --- | --- | --- |
| **Constants** | Constant Float | `constant_float` | `constant` | — | `result: float` |
| **Constants** | Constant Int | `constant_int` | `constant` | — | `result: int` |
| **Constants** | Constant Bool | `constant_bool` | `constant` | — | `result: bool` |
| **Constants** | Constant String | `constant_string` | `constant` | — | `result: string` |
| **Math** | Add Numbers | `math_add` | `standard` | `a: float`, `b: float` | `result: float` |
| **Input** | HMI File Upload | `hmi_file_upload` | `custom` | — | `xml: xml`, `symbols: dict` |
| **Data** | Query Dict | `query_dict` | `custom` | `data: dict` | `result: dict` |
| **Data** | Bulk Find & Replace | `bulk_replace` | `custom` | `data: dict` | `result: dict` |
| **AI** | AI Agent | `ai_agent` | `custom` | `prompt: string`, `context: string` | `result: string` |
| **Output** | Integer Output | `output_int` | `output` | `value: int` | — |
| **Output** | String Output | `output_string` | `output` | `value: string` | — |
| **Output** | To Excel | `to_excel` | `custom` | `symbols: dict` | — |

---

## Getting Started

### 1. Backend Setup

```bash
cd backend
cp .env.example .env
# Edit backend/.env and set your NVIDIA_API_KEY (required only for AI Agent nodes)
uv run backend
```

The backend runs on `http://127.0.0.1:8000` with auto-reload enabled.

#### Environment Variables (`backend/.env`)

```env
NVIDIA_API_KEY=your_nvidia_api_key_here
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (default `http://localhost:5173`).

---

## UI Controls

- **Open Node Palette**: Hover the floating coral orb on the right edge of the screen and click it (press `Escape` or click `×` to close).
- **Filter Nodes**: Click category chips (`All`, `AI`, `Constants`, `Data`, `Input`, `Math`, `Output`).
- **Add Nodes**: Drag any node card from the sidebar onto the canvas.
- **Delete Nodes**: Select a node and press `Delete` / `Backspace`, or right-click the node and choose **Delete Node**.
- **Run Graph**: Click **▶ Run** in the top-left corner. While executing, the active node displays an animated spinning green border.
- **Configure Data Nodes**: Click a **Query Dict** or **Bulk Find & Replace** node to open its modal configuration overlay.

---

## Running Samples

### Sample 1: `GET /api/v1/NodesInfo`

```bash
curl http://127.0.0.1:8000/api/v1/NodesInfo
```

### Sample 2: Add Two Numbers (SSE via `curl`)

```bash
curl -N -X POST http://127.0.0.1:8000/api/v1/run \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '[
    {
      "id": "node-1",
      "category": "Constants",
      "name": "Constant Int",
      "type": "constant_int",
      "render_mode": "constant",
      "ports": [
        { "name": "result", "type": "int", "direction": "Output", "value": 5, "connectedNode": ["node-3"] }
      ]
    },
    {
      "id": "node-2",
      "category": "Constants",
      "name": "Constant Int",
      "type": "constant_int",
      "render_mode": "constant",
      "ports": [
        { "name": "result", "type": "int", "direction": "Output", "value": 7, "connectedNode": ["node-3"] }
      ]
    },
    {
      "id": "node-3",
      "category": "Math",
      "name": "Add Numbers",
      "type": "math_add",
      "render_mode": "standard",
      "ports": [
        { "name": "a", "type": "float", "direction": "Input", "value": 0, "connectedNode": ["node-1"] },
        { "name": "b", "type": "float", "direction": "Input", "value": 0, "connectedNode": ["node-2"] },
        { "name": "result", "type": "float", "direction": "Output", "value": null, "connectedNode": ["node-4"] }
      ]
    },
    {
      "id": "node-4",
      "category": "Output",
      "name": "Integer Output",
      "type": "output_int",
      "render_mode": "output",
      "ports": [
        { "name": "value", "type": "int", "direction": "Input", "value": null, "connectedNode": ["node-3"] }
      ]
    }
  ]'
```

Example SSE stream output:

```text
event: current_node_exec
data: "node-1"

event: execution_update
data: {"id":"node-1","name":"Constant Int",...,"ports":[{"name":"result","value":5,...}]}

...

event: execution_update
data: {"id":"node-4","name":"Integer Output",...,"ports":[{"name":"value","value":12,...}]}
```

### Sample 3: HMI XML → Query → Bulk Replace → Excel

1. Drag **HMI File Upload**, **Query Dict**, **Bulk Find & Replace**, and **To Excel** onto the canvas.
2. Upload an `.xml` HMI file containing `<EmbeddedSymbol>` elements into **HMI File Upload**.
3. Wire:
   - `HMI File Upload (out:symbols)` → `Query Dict (in:data)`
   - `Query Dict (out:result)` → `Bulk Find & Replace (in:data)`
   - `Bulk Find & Replace (out:result)` → `To Excel (in:symbols)`
4. Click **Query Dict** to filter symbols (e.g., `customPropertyName equals "MA"` or `parent contains "Pump"`).
5. Click **Bulk Find & Replace** to add rules (e.g., `09OD003` → `10OD005`).
6. Click **▶ Run**, then click **Download .xlsx** on the **To Excel** node.

### Sample 4: Direct Python Test (Query + Bulk Replace + Excel)

```bash
cd backend && uv run python -c "
import asyncio
from backend.main import QueryNode, BulkReplaceNode, ToExcelNode

symbols = {
    'Pump_09OD003': {
        'name': 'Pump_09OD003',
        'parent': 'Pump',
        'customProperties': {
            'PrevWindow': {'value': 'U09OD003', 'mode': 'Text'},
            'MA': {'value': 'IADAS.09OD003.MA', 'mode': 'Expression'},
        },
        'element': '<EmbeddedSymbol Name=\"Pump_09OD003\"/>',
    }
}

async def main():
    q = QueryNode(
        id='q1',
        filters=[{'field': 'customPropertyName', 'operator': 'equals', 'value': 'MA'}],
    )
    q.ports[0].value = symbols
    await q.execute()

    br = BulkReplaceNode(
        id='r1',
        target_field='all',
        rules=[{'find': '09OD003', 'replace': '10OD005'}],
    )
    br.ports[0].value = q.ports[1].value
    await br.execute()

    xls = ToExcelNode(id='x1')
    xls.ports[0].value = br.ports[1].value
    await xls.execute()

    print('Matched:', q.match_count, '| Replaced:', br.replace_count, '| Excel rows:', xls.row_count)

asyncio.run(main())
"
```

---

## Development Checks

```bash
# Frontend type check & production build
cd frontend && npm run check && npm run build

# Backend import check
cd backend && uv run python -c "import backend.main; print('OK')"
```
