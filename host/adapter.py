"""The tool adapter: an MCP tool becomes a model API tool, and a tool result becomes text for the model.
Book: Chapter 6, section 6.2
Run: python -m ch06.ask
"""
import json

from mcp.types import CallToolResult, Tool


# region: to-model-tool
def to_model_tool(tool: Tool, name: str) -> dict:
    """One MCP tool in the shape the model API takes."""
    return {"type": "function", "function": {
        "name": name,  # ① the name the model will use (section 6.4)
        "description": tool.description or "",
        "parameters": tool.input_schema}}  # ② the JSON Schema, unchanged
# endregion


RESULT_CHARS = 4096
SHORTENED = "\n[Text shortened by the host.]"


def structured_preview(data: object, limit: int) -> str:
    full = json.dumps(data, ensure_ascii=False)
    if len(full) <= limit:
        return full
    # Only a single list field can be projected without losing sibling fields.
    omitted = '{"omitted_by_host": "Structured result too large. Narrow the request."}'
    if isinstance(data, list):
        rows, field = data, None
    elif isinstance(data, dict) and len(data) == 1:
        field, rows = next(iter(data.items()))
        if not isinstance(rows, list):
            return omitted
    else:
        return omitted
    preview = {"partial": True, "total": len(rows), "rows": []}
    if field is not None:
        preview["field"] = field
    remaining = limit - len(json.dumps(preview, ensure_ascii=False))
    if remaining < 0:
        return omitted
    for row in rows:
        size = len(json.dumps(row, ensure_ascii=False))
        if preview["rows"]:
            size += 2  # JSON's comma and space
        if size > remaining:
            break
        preview["rows"].append(row)
        remaining -= size
    return json.dumps(preview, ensure_ascii=False)


# region: result-text
def result_text(result: CallToolResult) -> str:
    """Limit the model-facing result, including the error label."""
    prefix = "The tool failed: " if result.is_error else ""  # ④
    limit = RESULT_CHARS - len(prefix)
    if result.structured_content is not None:  # ③ one copy of the data
        return prefix + structured_preview(result.structured_content, limit)
    text = "\n".join(block.text for block in result.content
                     if block.type == "text")
    if len(text) > limit:
        text = text[:limit - len(SHORTENED)] + SHORTENED
    return prefix + text
# endregion


# region: strict-mode
def strict_mode(model_tool: dict, fixed: bool = False) -> dict:
    """Ask for strict mode; fixed=True also makes the schema follow the docs."""
    function = model_tool["function"]
    function["strict"] = True
    schema = dict(function["parameters"])  # a copy: the MCP tool keeps its own
    if fixed:  # ⑤ every property required, nothing extra allowed
        schema["required"] = list(schema.get("properties", {}))
        schema["additionalProperties"] = False
    function["parameters"] = schema
    return model_tool
# endregion
