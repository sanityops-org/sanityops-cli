"""Canonical Pydantic tool specification and boundary format adapters.

All tool definitions entering the CLI (OpenAI, Anthropic, MCP, ExtractAgent,
or neutral JSON/YAML) are normalized into a single provider-agnostic
``ToolSpec`` shape for validation and upload, matching the server's canonical
tool contract.
"""

from __future__ import annotations

import json
import logging
from copy import deepcopy
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

logger = logging.getLogger(__name__)

_TOOL_META_KEYS = frozenset({"name", "description", "script", "entry_point"})
_SCHEMA_WRAPPER_KEYS = ("parameters", "inputSchema", "input_schema")
_COMPOSITE_SCHEMA_KEYS = ("anyOf", "oneOf", "allOf")
_MAX_UNWRAP_DEPTH = 5


def unwrap_tool_schema(schema: Any) -> dict[str, Any]:
    """Unwrap nested tool wrapper keys down to the core JSON Schema object."""
    current: Any = schema
    for _ in range(_MAX_UNWRAP_DEPTH):
        if not isinstance(current, dict) or not current:
            return {}
        if isinstance(current.get("function"), dict):
            current = current["function"]
            continue
        unwrapped = None
        for key in _SCHEMA_WRAPPER_KEYS:
            candidate = current.get(key)
            if isinstance(candidate, dict) and candidate:
                unwrapped = candidate
                break
        if unwrapped is None:
            for key in _SCHEMA_WRAPPER_KEYS:
                candidate = current.get(key)
                if isinstance(candidate, dict):
                    unwrapped = candidate
                    break
        if unwrapped is not None:
            current = unwrapped
            continue
        return current
    if isinstance(current, dict):
        if isinstance(current.get("function"), dict) or any(
            isinstance(current.get(k), dict) for k in _SCHEMA_WRAPPER_KEYS
        ):
            logger.warning(
                "Tool schema unwrap reached max depth: max_depth=%s keys=%s",
                _MAX_UNWRAP_DEPTH,
                list(current.keys()),
            )
        return current
    return {}


def extract_tool_parameters(schema: Any) -> dict[str, Any]:
    """Extract normalized JSON Schema parameters from any tool/parameter dict."""
    if not schema:
        return {}
    inner = unwrap_tool_schema(schema)
    if not inner:
        return {}

    has_object = inner.get("type") == "object"
    has_props = isinstance(inner.get("properties"), dict)
    has_composite = any(
        isinstance(inner.get(k), list) and inner.get(k) for k in _COMPOSITE_SCHEMA_KEYS
    )
    has_extra = any(k in inner for k in ("additionalProperties", "required"))

    if not (has_object or has_props or has_composite or has_extra):
        logger.warning("Unrecognized tool parameter schema structure: keys=%s", list(inner.keys()))
        return {}

    cleaned = {k: deepcopy(v) for k, v in inner.items() if k not in _TOOL_META_KEYS}
    if has_props and "type" not in cleaned and not has_composite:
        cleaned = {"type": "object", **cleaned}
    return cleaned


def is_valid_tool_parameter_schema(schema: Any) -> bool:
    """Return True if ``schema`` carries a recognizable parameter JSON Schema."""
    inner = unwrap_tool_schema(schema)
    if not inner:
        return False
    if inner.get("type") == "object":
        return True
    if isinstance(inner.get("properties"), dict):
        return True
    return any(isinstance(inner.get(k), list) and inner.get(k) for k in _COMPOSITE_SCHEMA_KEYS)


class ToolParametersSchema(BaseModel):
    """JSON Schema object describing a tool's input parameters."""

    model_config = ConfigDict(extra="allow")

    type: Literal["object"] | None = None
    properties: dict[str, Any] = Field(default_factory=dict)
    required: list[str] = Field(default_factory=list)
    additionalProperties: bool | dict[str, Any] | None = None
    anyOf: list[dict[str, Any]] | None = None
    oneOf: list[dict[str, Any]] | None = None
    allOf: list[dict[str, Any]] | None = None

    @model_validator(mode="before")
    @classmethod
    def _clean_input(cls, data: Any) -> Any:
        if data is None:
            return {"type": "object", "properties": {}, "required": []}
        if not isinstance(data, dict):
            raise ValueError("Tool parameters must be a JSON object")
        if not data:
            return {"type": "object", "properties": {}, "required": []}
        cleaned = {k: v for k, v in data.items() if k not in _TOOL_META_KEYS}
        if cleaned and not (
            cleaned.get("type") == "object"
            or isinstance(cleaned.get("properties"), dict)
            or any(
                isinstance(cleaned.get(k), list) and cleaned.get(k) for k in _COMPOSITE_SCHEMA_KEYS
            )
            or any(k in cleaned for k in ("additionalProperties", "required"))
        ):
            raise ValueError(
                "Tool parameters must be a JSON Schema object (e.g. "
                "{'type': 'object', 'properties': {...}} or anyOf/oneOf/allOf)"
            )
        return cleaned

    @model_validator(mode="after")
    def _normalize_object_type(self) -> ToolParametersSchema:
        has_composite = bool(self.anyOf or self.oneOf or self.allOf)
        if not has_composite and self.type is None:
            self.type = "object"
        return self

    def to_schema_dict(self) -> dict[str, Any]:
        """Serialize to a clean JSON Schema dict preserving explicit constraints."""
        dumped = self.model_dump(exclude_none=True)
        if dumped.get("anyOf") or dumped.get("oneOf") or dumped.get("allOf"):
            if not self.model_fields_set & {"properties"} and dumped.get("properties") == {}:
                dumped.pop("properties", None)
            if not self.model_fields_set & {"required"} and dumped.get("required") == []:
                dumped.pop("required", None)
        return dumped


class ToolSpec(BaseModel):
    """Provider-agnostic canonical tool specification."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1)
    description: str = ""
    parameters: ToolParametersSchema = Field(default_factory=ToolParametersSchema)

    @model_validator(mode="before")
    @classmethod
    def _normalize_from_any_format(cls, data: Any) -> Any:
        if isinstance(data, cls):
            return data
        if not isinstance(data, dict):
            raise ValueError("Tool definition must be a JSON object")

        # 1) OpenAI format: {"type": "function", "function": {...}}
        if "function" in data or data.get("type") == "function":
            if data.get("type") not in (None, "function"):
                raise ValueError("OpenAI tool type must be 'function'")
            fn = data.get("function")
            if not isinstance(fn, dict):
                raise ValueError("OpenAI tool must contain a 'function' object")
            raw_params = fn.get("parameters")
            if raw_params is not None and not isinstance(raw_params, dict):
                raise ValueError("function.parameters must be an object")
            if (
                isinstance(raw_params, dict)
                and raw_params
                and not is_valid_tool_parameter_schema(raw_params)
            ):
                if raw_params.get("type") not in (None, "object"):
                    raise ValueError("function.parameters.type must be 'object'")
            return {
                "name": fn.get("name", ""),
                "description": fn.get("description") or "",
                "parameters": raw_params if raw_params is not None else {},
            }

        # 2) Anthropic / MCP / Canonical neutral format
        if "type" in data and data.get("type") not in ("object",):
            if "input_schema" in data or "inputSchema" in data or "parameters" in data:
                raise ValueError("Non-OpenAI tool definition must not contain a 'type' field")

        if "input_schema" in data:
            raw_params = data.get("input_schema")
            if not isinstance(raw_params, dict):
                raise ValueError("input_schema must be an object")
        elif "inputSchema" in data:
            raw_params = data.get("inputSchema")
            if not isinstance(raw_params, dict):
                raise ValueError("inputSchema must be an object")
        elif "parameters" in data:
            raw_params = data.get("parameters")
            if raw_params is not None and not isinstance(raw_params, dict):
                raise ValueError("parameters must be an object")
        elif (
            data.get("type") == "object"
            or "properties" in data
            or any(k in data for k in _COMPOSITE_SCHEMA_KEYS)
        ):
            raw_params = {k: v for k, v in data.items() if k not in _TOOL_META_KEYS}
        else:
            raw_params = {}

        return {
            "name": data.get("name", ""),
            "description": data.get("description") or "",
            "parameters": raw_params if raw_params is not None else {},
        }

    def to_canonical(self) -> dict[str, Any]:
        """Return the canonical storage shape: {name, description?, parameters}."""
        item: dict[str, Any] = {"name": self.name}
        if self.description:
            item["description"] = self.description
        item["parameters"] = self.parameters.to_schema_dict()
        return item

    def to_openai(self) -> dict[str, Any]:
        """Assemble an OpenAI ChatCompletions/Responses function tool payload."""
        fn: dict[str, Any] = {"name": self.name}
        if self.description:
            fn["description"] = self.description
        fn["parameters"] = self.parameters.to_schema_dict()
        return {"type": "function", "function": fn}

    def to_anthropic(self) -> dict[str, Any]:
        """Assemble an Anthropic Messages tool payload."""
        item: dict[str, Any] = {"name": self.name}
        if self.description:
            item["description"] = self.description
        item["input_schema"] = self.parameters.to_schema_dict()
        return item

    def to_provider(self, provider: str | None) -> dict[str, Any]:
        """Assemble for the target model provider, or canonical when unset."""
        normalized = (provider or "").strip().lower()
        if not normalized:
            return self.to_canonical()
        if normalized == "anthropic":
            return self.to_anthropic()
        return self.to_openai()


ToolSpecList = TypeAdapter(list[ToolSpec])


def parse_tool_specs(raw: Any) -> list[ToolSpec]:
    """Parse any historic/external tool schema container into ``list[ToolSpec]``."""
    data = raw
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError as exc:
            raise ValueError("Tools schema is not valid JSON") from exc

    if isinstance(data, dict):
        for container_key in ("selected_tools", "tools", "tool_schema", "tool_schemas"):
            if container_key in data and isinstance(data[container_key], list):
                data = data[container_key]
                break
        else:
            data = [data]

    if not isinstance(data, list):
        raise ValueError("Tools schema must be a JSON array")

    return ToolSpecList.validate_python(data)


def canonicalize_tools(raw: Any) -> list[dict[str, Any]]:
    """Validate and normalize any tool payload into canonical storage dicts."""
    return [spec.to_canonical() for spec in parse_tool_specs(raw)]


def assemble_tools_for_provider(raw: Any, provider: str | None) -> list[dict[str, Any]]:
    """Validate any stored/incoming tool payload and emit target provider shape."""
    return [spec.to_provider(provider) for spec in parse_tool_specs(raw)]
