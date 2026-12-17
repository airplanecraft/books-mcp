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


# region: result-text
def result_text(result: CallToolResult) -> str:
    """What the model reads back from one tool call."""
    if result.structured_content is not None:  # ③ the data, once
        text = json.dumps(result.structured_content, ensure_ascii=False)
    else:
        text = "\n".join(block.text for block in result.content
                         if block.type == "text")
    if result.is_error:  # ④ the model API has no error flag: say it
        return "The tool failed: " + text
    return text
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
