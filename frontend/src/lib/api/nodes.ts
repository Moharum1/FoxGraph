import axios from "axios";

export type PortType = "int" | "float" | "string" | "bool" | "list" | "dict" | "xml";
export type PortDirection = "Input" | "Output";
export type render_mode = "standard" | "constant" | "output" | "custom";

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export interface PortDefinition {
  name: string;
  type: PortType;
  direction: PortDirection;
  value: unknown;
  connectedNode: string[];
}

export interface NodeDefinition extends Record<string, unknown> {
  id: string;
  category: string;
  name: string;
  type: string;
  render_mode: render_mode;
  ports: PortDefinition[];
}

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export type RunGraphResponse = Record<string, NodeDefinition>;

export async function fetchNodesInfo(): Promise<NodeDefinition[]> {
  const response = await apiClient.get<NodeDefinition[]>("/api/v1/NodesInfo");
  return response.data;
}

export interface RunStreamHandlers {
  onNodeStart?: (nodeId: string) => void;
  onNodeUpdate: (node: NodeDefinition) => void;
}

export async function runGraphStream(
  nodes: NodeDefinition[],
  handlers: RunStreamHandlers,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/run`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
    body: JSON.stringify(nodes),
  });

  if (!response.ok || !response.body) {
    throw new Error(`HTTP ${response.status}: ${await response.text()}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true }).replaceAll("\r\n", "\n");

    // SSE events are separated by a blank line (\n\n)
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? ""; // keep any incomplete trailing chunk

    for (const rawEvent of events) {
      let eventName = "message";
      const dataLines: string[] = [];

      for (const line of rawEvent.split("\n")) {
        if (line.startsWith("event:")) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataLines.push(line.slice(5).trim());
        }
      }

      if (dataLines.length === 0) continue;

      const parsed = JSON.parse(dataLines.join("\n"));

      if (eventName === "current_node_exec" && typeof parsed === "string") {
        handlers.onNodeStart?.(parsed);
      } else if (eventName === "execution_update") {
        handlers.onNodeUpdate(parsed as NodeDefinition);
      }
    }
  }
}

// export async function runGraph(
//   nodes: NodeDefinition[],
// ): Promise<RunGraphResponse> {
//   const response = await apiClient.post<RunGraphResponse>("/api/v1/run", nodes);
//   return response.data;
// }
