"""The @tool decorator for registering user-defined tools."""

from __future__ import annotations

import inspect
from typing import Any, Union, get_args, get_origin, get_type_hints

from synapse.types import ToolDefinition

_TYPE_MAP: dict[type, dict[str, str]] = {
    str: {"type": "string"},
    int: {"type": "integer"},
    float: {"type": "number"},
    bool: {"type": "boolean"},
}


def tool(
    *,
    name: str | None = None,
    description: str | None = None,
    input_schema: dict[str, Any] | None = None,
    requires_approval: bool = False,
) -> Any:
    """Decorator that marks an async function as an agent tool.

    Usage::

        @tool(description="Search the web for a query")
        async def web_search(query: str) -> str:
            ...
    """

    def decorator(fn: Any) -> Any:
        tool_name = name or fn.__name__
        tool_desc = description or _extract_docstring(fn) or f"Tool: {tool_name}"
        params = input_schema or _infer_schema(fn)

        fn.__tool_definition__ = ToolDefinition(
            name=tool_name,
            description=tool_desc,
            parameters=params,
            requires_approval=requires_approval,
            handler=fn,
        )
        return fn

    return decorator


def _extract_docstring(fn: Any) -> str:
    """Get the first line of a function's docstring."""
    doc = fn.__doc__
    if not doc:
        return ""
    return doc.strip().split("\n")[0].strip()


def _infer_schema(fn: Any) -> dict[str, Any]:
    """Build a JSON schema from function signature and type hints."""
    sig = inspect.signature(fn)
    try:
        hints = get_type_hints(fn)
    except Exception:
        hints = {}

    properties: dict[str, Any] = {}
    required: list[str] = []

    for param_name, param in sig.parameters.items():
        if param_name.startswith("_") or param_name == "self":
            continue
        param_type = hints.get(param_name, str)
        properties[param_name] = _type_to_json_schema(param_type)
        if param.default is inspect.Parameter.empty:
            required.append(param_name)

    return {"type": "object", "properties": properties, "required": required}


def _type_to_json_schema(python_type: Any) -> dict[str, Any]:
    """Convert a Python type hint to a JSON schema fragment."""
    if python_type in _TYPE_MAP:
        return dict(_TYPE_MAP[python_type])

    origin = get_origin(python_type)
    args = get_args(python_type)

    if origin is Union:
        non_none = [a for a in args if a is not type(None)]
        if len(non_none) == 1:
            return _type_to_json_schema(non_none[0])

    if origin is list:
        schema: dict[str, Any] = {"type": "array"}
        if args:
            schema["items"] = _type_to_json_schema(args[0])
        return schema

    if origin is dict:
        return {"type": "object"}

    return {"type": "string"}
