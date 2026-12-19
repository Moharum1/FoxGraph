import { getContext, setContext } from "svelte";
import type { NodeDefinition } from "./api/nodes";

export type NodeClickHandler = (
  id: string,
  data: NodeDefinition,
  event: MouseEvent
) => void;

const NODE_CLICK_KEY = Symbol("foxgraph-node-click");

export function setNodeClickHandler(handler: NodeClickHandler): void {
  setContext(NODE_CLICK_KEY, handler);
}

export function getNodeClickHandler(): NodeClickHandler | undefined {
  return getContext<NodeClickHandler | undefined>(NODE_CLICK_KEY);
}

