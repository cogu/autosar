"""ISO C99 constant initializer formatting helpers for scalar and composite AUTOSAR types.

Shared by ``TestDoubleGenerator`` (v0.5.16) and future RTE source generators (v0.7.0).
"""
from __future__ import annotations

from typing import Any
import autosar.model.element as rte_element
from autosar.model.value_evaluator import (
    format_c_literal,
    get_literal_suffix,
    is_boolean_type,
    is_character_type,
    is_string_array_type,
)


def _escape_c_string(text: str) -> str:
    """Escape a Python string into a double-quoted ISO C99 string literal."""
    out: list[str] = ['"']
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\0":
            out.append("\\0")
        elif 0x20 <= ord(ch) <= 0x7E:
            out.append(ch)
        else:
            out.append(f"\\x{ord(ch):02X}")
    out.append('"')
    return "".join(out)


def _format_scalar_initializer(value: Any, impl_type: rte_element.ImplementationType) -> str:
    if is_boolean_type(impl_type):
        return "TRUE" if bool(value) else "FALSE"
    suffix = get_literal_suffix(impl_type)
    if value is None:
        return format_c_literal(0, suffix)
    if isinstance(value, str) and is_character_type(impl_type):
        if len(value) == 0:
            return format_c_literal(0, suffix)
        return format_c_literal(ord(value[0]), suffix)
    if isinstance(value, (int, float)):
        return format_c_literal(value, suffix)
    return format_c_literal(0, suffix)


def _format_array_initializer(
    value: Any,
    arr_type: rte_element.ArrayType,
    dim_index: int = 0,
) -> str:
    if value is None:
        return "{ 0 }"
    if dim_index == 0 and is_string_array_type(arr_type) and isinstance(value, str):
        return _escape_c_string(value)
    if not isinstance(value, list) or len(value) == 0:
        return "{ 0 }"

    is_leaf_dim = (dim_index + 1) >= len(arr_type.sub_elements)
    elem_type = arr_type.element_type
    formatted: list[str] = []
    for item in value:
        if not is_leaf_dim:
            formatted.append(_format_array_initializer(item, arr_type, dim_index + 1))
        elif elem_type is not None:
            formatted.append(format_c_initializer(item, elem_type))
        else:
            formatted.append("0")
    return "{ " + ", ".join(formatted) + " }"


def _format_record_initializer(value: Any, rec_type: rte_element.RecordType) -> str:
    members = [m for m in rec_type.sub_elements if m.data_type is not None]
    if not members or value is None:
        return "{ 0 }"

    formatted: list[str] = []
    if isinstance(value, dict):
        for member in members:
            assert member.data_type is not None
            member_val = value.get(member.name) if member.name is not None else None
            formatted.append(format_c_initializer(member_val, member.data_type))
    elif isinstance(value, list):
        for idx, member in enumerate(members):
            assert member.data_type is not None
            member_val = value[idx] if idx < len(value) else None
            formatted.append(format_c_initializer(member_val, member.data_type))
    else:
        return "{ 0 }"
    return "{ " + ", ".join(formatted) + " }"


def format_c_initializer(value: Any, impl_type: rte_element.ImplementationType) -> str:
    """Format an evaluated Python value as an ISO C99 constant initializer expression.

    Guarantees strict ISO C99 ``-pedantic`` compatibility (never emits empty ``{}``
    initializers; uses ``{ 0 }`` for zero-initialized or empty aggregates).
    """
    resolved = impl_type.resolve()
    result = "0"
    if isinstance(resolved, rte_element.ScalarType):
        result = _format_scalar_initializer(value, impl_type)
    elif isinstance(resolved, rte_element.PointerType):
        result = "NULL"
    elif isinstance(resolved, rte_element.ArrayType):
        result = "NULL" if resolved.is_pointer_to_array else _format_array_initializer(value, resolved, dim_index=0)
    elif isinstance(resolved, rte_element.RecordType):
        result = _format_record_initializer(value, resolved)
    elif isinstance(resolved, rte_element.UnionType):
        result = "{ 0 }"
    return result
