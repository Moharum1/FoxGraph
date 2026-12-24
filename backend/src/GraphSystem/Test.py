import base64
import copy
import io
import json
import re
from typing import Any
import pandas as pd
from pydantic import Field
from GraphSystem.AgentClient import DEFAULT_NVIDIA_MODEL, run_agent
import asyncio
from GraphSystem.BaseNode import Node, Port, PortTypes, PortDirection, RenderMode
from backend.HMI_Parsing import parse_xml, extract_embedded_symbols

class AddNode(Node):
    category: str = "Math"
    name: str = "Add Numbers"
    type: str = "math_add"
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="a", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0, connectedNode=[]),
        Port(name="b", type=PortTypes.FLOAT, direction=PortDirection.INPUT, value=0.0, connectedNode=[]),
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT, connectedNode=[]),
    ])

    async def execute(self) -> Any:
        self.ports[2].value = (self.ports[0].value or 0.0) + (self.ports[1].value or 0.0)
        return self.ports[2].value

class ConstantFloatNode(Node):
    category: str = "Constants"
    name: str = "Constant Float"
    type: str = "constant_float"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.FLOAT, direction=PortDirection.OUTPUT, value=0.0),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantIntNode(Node):
    category: str = "Constants"
    name: str = "Constant Int"
    type: str = "constant_int"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.INT, direction=PortDirection.OUTPUT, value=0),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantBoolNode(Node):
    category: str = "Constants"
    name: str = "Constant Bool"
    type: str = "constant_bool"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.BOOL, direction=PortDirection.OUTPUT, value=False),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ConstantStringNode(Node):
    category: str = "Constants"
    name: str = "Constant String"
    type: str = "constant_string"
    render_mode: RenderMode = RenderMode.CONSTANT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="result", type=PortTypes.STRING, direction=PortDirection.OUTPUT, value=""),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class HMIFileUploadNode(Node):
    category: str = "Input"
    name: str = "HMI File Upload"
    type: str = "hmi_file_upload"
    render_mode: RenderMode = RenderMode.CUSTOM
    filename: str = ""
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="xml", type=PortTypes.XML, direction=PortDirection.OUTPUT, value=""),
        Port(name="symbols", type=PortTypes.DICT, direction=PortDirection.OUTPUT, value={}),
    ])

    async def execute(self) -> Any:
        xml_port = next((p for p in self.ports if p.name == "xml"), None)
        symbols_port = next((p for p in self.ports if p.name == "symbols"), None)
        if not xml_port or not symbols_port:
            return None

        raw = xml_port.value
        if isinstance(raw, str) and raw.lstrip("\ufeff \t\r\n").startswith("<"):
            symbols = extract_embedded_symbols(raw)
            symbols_port.value = symbols
            return symbols
        return symbols_port.value


class AgentNode(Node):
    category: str = "AI"
    name: str = "AI Agent"
    type: str = "ai_agent"
    render_mode: RenderMode = RenderMode.CUSTOM
    agent_name: str = "Assistant"
    model: str = DEFAULT_NVIDIA_MODEL
    system_prompt: str = ""
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="prompt", type=PortTypes.STRING, direction=PortDirection.INPUT, value=""),
        Port(name="context", type=PortTypes.STRING, direction=PortDirection.INPUT, value=""),
        Port(name="result", type=PortTypes.STRING, direction=PortDirection.OUTPUT, value=""),
    ])

    def _build_input(self) -> str:
        prompt = self.ports[0].value or ""
        context = self.ports[1].value or ""
        if context:
            return f"Context:\n{context}\n\nPrompt:\n{prompt}"
        return prompt

    async def execute_async(self) -> Any:
        output = await run_agent(
            name=self.agent_name,
            prompt=self._build_input(),
            instructions=self.system_prompt,
            model=self.model,
        )
        self.ports[2].value = output
        return output

    async def execute(self) -> Any:
        return await self.execute_async()


class OutputIntNode(Node):
    category: str = "Output"
    name: str = "Integer Output"
    type: str = "output_int"
    render_mode: RenderMode = RenderMode.OUTPUT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.INT, direction=PortDirection.INPUT, value=None),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class OutputStringNode(Node):
    category: str = "Output"
    name: str = "String Output"
    type: str = "output_string"
    render_mode: RenderMode = RenderMode.OUTPUT
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="value", type=PortTypes.STRING, direction=PortDirection.INPUT, value=None),
    ])

    async def execute(self) -> Any:
        return self.ports[0].value


class ToExcelNode(Node):
    category: str = "Output"
    name: str = "To Excel"
    type: str = "to_excel"
    render_mode: RenderMode = RenderMode.CUSTOM
    filename: str = "hmi_export.xlsx"
    file_base64: str = ""
    row_count: int = 0
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="symbols", type=PortTypes.DICT, direction=PortDirection.INPUT, value={}),
    ])

    async def execute(self) -> Any:
        raw_symbols = self.ports[0].value
        symbols: dict[str, Any] = raw_symbols if isinstance(raw_symbols, dict) else {}

        rows = []
        for key, item in symbols.items():
            if not isinstance(item, dict):
                continue
            custom_props = item.get("customProperties", {})
            for key, value in custom_props.items():
                rows.append({
                    "Name": item.get("name", key),
                    "Parent": item.get("parent", ""),
                    "Custom Property Name": key,
                    "Custom Property Value": value['value'],
                })

        df = pd.DataFrame(rows, columns=["Name", "Parent", "Custom Property Name", "Custom Property Value"])

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="EmbeddedSymbols", index=False)
            ws = writer.sheets["EmbeddedSymbols"]
            ws.column_dimensions["A"].width = 30
            ws.column_dimensions["B"].width = 30
            ws.column_dimensions["C"].width = 50
            ws.column_dimensions["D"].width = 50

        buffer.seek(0)
        self.file_base64 = base64.b64encode(buffer.read()).decode("ascii")
        self.row_count = len(df)
        return self.row_count


class QueryNode(Node):
    category: str = "Data"
    name: str = "Query Dict"
    type: str = "query_dict"
    render_mode: RenderMode = RenderMode.CUSTOM
    match_mode: str = "all"  # "all" (AND) | "any" (OR)
    case_sensitive: bool = False
    filters: list[dict[str, str]] = Field(default_factory=list)
    match_count: int = 0
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="data", type=PortTypes.DICT, direction=PortDirection.INPUT, value={}),
        Port(name="result", type=PortTypes.DICT, direction=PortDirection.OUTPUT, value={}),
    ])

    def _matches_op(self, candidate: str, op: str, target: str) -> bool:
        if op == "exists":
            return bool(candidate)
        if not self.case_sensitive:
            candidate = candidate.lower()
            target = target.lower()
        if op == "equals":
            return candidate == target
        if op == "startsWith":
            return candidate.startswith(target)
        if op == "endsWith":
            return candidate.endswith(target)
        if op == "notContains":
            return target not in candidate
        return target in candidate  # default: "contains"

    def _matches_rule(self, key: str, item: Any, rule: dict[str, str]) -> bool:
        field = rule.get("field", "any")
        op = rule.get("operator", "contains")
        target = rule.get("value", "")

        if not isinstance(item, dict):
            return self._matches_op(f"{key} {item}", op, target)

        name = str(item.get("name", key))
        parent = str(item.get("parent", ""))
        custom_props = item.get("customProperties", {})
        prop_items = custom_props.items() if isinstance(custom_props, dict) else []

        def _prop_val_str(v: Any) -> str:
            if isinstance(v, dict):
                return str(v.get("value", ""))
            return str(v)

        if field == "name":
            return self._matches_op(name, op, target)
        if field == "parent":
            return self._matches_op(parent, op, target)
        if field == "customPropertyName":
            return any(self._matches_op(str(k), op, target) for k, _ in prop_items)
        if field == "customPropertyValue":
            return any(self._matches_op(_prop_val_str(v), op, target) for _, v in prop_items)

        # field == "any"
        combined = " ".join(
            [name, parent, *(f"{k} {_prop_val_str(v)}" for k, v in prop_items)]
        )
        return self._matches_op(combined, op, target)

    async def execute(self) -> Any:
        raw_data = self.ports[0].value
        data: dict[str, Any] = raw_data if isinstance(raw_data, dict) else {}

        active_rules = [
            r for r in self.filters
            if r.get("operator") == "exists" or r.get("value", "") != ""
        ]

        if not active_rules:
            result = dict(data)
        else:
            matcher = all if self.match_mode == "all" else any
            result = {
                k: v
                for k, v in data.items()
                if matcher(self._matches_rule(k, v, rule) for rule in active_rules)
            }

        self.ports[1].value = result
        self.match_count = len(result)
        return result


class BulkReplaceNode(Node):
    category: str = "Data"
    name: str = "Bulk Find & Replace"
    type: str = "bulk_replace"
    render_mode: RenderMode = RenderMode.CUSTOM
    target_field: str = "all"  # "all" | "name" | "parent" | "customPropertyName" | "customPropertyValue" | "element"
    case_sensitive: bool = True
    rules: list[dict[str, str]] = Field(default_factory=list)
    replace_count: int = 0
    ports: list[Port] = Field(default_factory=lambda: [
        Port(name="data", type=PortTypes.DICT, direction=PortDirection.INPUT, value={}),
        Port(name="result", type=PortTypes.DICT, direction=PortDirection.OUTPUT, value={}),
    ])

    def _apply_rules(self, text: str, active_rules: list[dict[str, str]]) -> tuple[str, int]:
        count = 0
        out = text
        for rule in active_rules:
            find = rule.get("find", "")
            replace = rule.get("replace", "")
            if not find:
                continue
            if self.case_sensitive:
                hits = out.count(find)
                if hits:
                    out = out.replace(find, replace)
                    count += hits
            else:
                out, hits = re.subn(
                    re.escape(find),
                    lambda _: replace,
                    out,
                    flags=re.IGNORECASE,
                )
                count += hits
        return out, count

    async def execute(self) -> Any:
        raw_data = self.ports[0].value

        # May be changed later since DeepCopy is not good for performance
        data: dict[str, Any] = copy.deepcopy(raw_data) if isinstance(raw_data, dict) else {}
        active_rules = [r for r in self.rules if r.get("find", "")]

        if not active_rules:
            self.ports[1].value = data
            self.replace_count = 0
            return data

        total = 0
        field = self.target_field
        result: dict[str, Any] = {}

        for key, item in data.items():
            if not isinstance(item, dict):
                new_val = item
                if isinstance(item, str) and field == "all":
                    new_val, n = self._apply_rules(item, active_rules)
                    total += n
                result[key] = new_val
                continue

            new_key = key
            if field in ("all", "name"):
                new_key, n = self._apply_rules(key, active_rules)
                total += n
                if "name" in item and isinstance(item["name"], str):
                    item["name"], n = self._apply_rules(item["name"], active_rules)
                    total += n

            if field in ("all", "parent") and "parent" in item and isinstance(item["parent"], str):
                item["parent"], n = self._apply_rules(item["parent"], active_rules)
                total += n

            if field in ("all", "element") and "element" in item and isinstance(item["element"], str):
                item["element"], n = self._apply_rules(item["element"], active_rules)
                total += n

            if isinstance(item.get("customProperties"), dict):
                new_props: dict[str, Any] = {}
                for pk, pv in item["customProperties"].items():
                    npk = pk
                    npv = pv
                    if field in ("all", "customPropertyName") and isinstance(pk, str):
                        npk, n = self._apply_rules(pk, active_rules)
                        total += n
                    if field in ("all", "customPropertyValue"):
                        if isinstance(pv, dict) and isinstance(pv.get("value"), str):
                            new_inner, n = self._apply_rules(pv["value"], active_rules)
                            npv = {**pv, "value": new_inner}
                            total += n
                        elif isinstance(pv, str):
                            npv, n = self._apply_rules(pv, active_rules)
                            total += n
                    new_props[npk] = npv
                item["customProperties"] = new_props

            result[new_key] = item

        self.ports[1].value = result
        self.replace_count = total
        return result
