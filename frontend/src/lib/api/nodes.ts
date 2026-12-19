import axios from "axios";

export type PortType = "int" | "float" | "string" | "bool" | "list" | "dict";
export type PortDirection = "Input" | "Output";
export type render_mode = "standard" | "constant" | "custom"

export interface PortDefinition {
  name: string;
  type: PortType;
  direction: PortDirection;
  value: unknown;
  connectedNode: string[];
}

export interface NodeDefinition extends Record<string, unknown> {
  id: string;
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

export interface ParsedNodeResult {
  class: string;
  data: NodeDefinition;
}

export interface RunGraphResponse {
  count: number;
  nodes: ParsedNodeResult[];
}

export async function fetchNodesInfo(): Promise<NodeDefinition[]> {
  const response = await apiClient.get<NodeDefinition[]>("/api/v1/NodesInfo");
  return response.data;
}

export async function runGraph(
  nodes: NodeDefinition[],
): Promise<RunGraphResponse> {
  const response = await apiClient.post<RunGraphResponse>("/api/v1/run", nodes);
  return response.data;
}
