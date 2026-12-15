import axios from "axios";

export type PortType = "int" | "float" | "string" | "bool" | "list" | "dict";
export type PortDirection = "Input" | "Output";
export type render_mode = "standard" | "constant" | "custom"

export interface PortDefinition {
  id: string;
  name: string;
  type: PortType;
  direction: PortDirection;
  value: unknown;
}

export interface NodeDefinition extends Record<string, unknown> {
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

export async function fetchNodesInfo(): Promise<NodeDefinition[]> {
  const response = await apiClient.get<NodeDefinition[]>("/api/v1/NodesInfo");
  return response.data;
}
