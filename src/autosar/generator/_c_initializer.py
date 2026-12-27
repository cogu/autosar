"""ISO C99 constant initializer builders for scalar and composite AUTOSAR types.

Translates evaluated Python values (from :func:`autosar.model.evaluate_value`) and
AUTOSAR :class:`~autosar.model.element.ImplementationType` trees into ``cfile`` AST
initializer elements (:class:`cfile.core.Initializer`, :class:`cfile.core.StringLiteral`)
or formatted scalar literal strings.

Shared by ``TestDoubleGenerator`` (v0.5.16) and future RTE source generators (v0.7.0).
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any
import cfile
import cfile.core
import autosar.model.element as rte_element
from autosar.model.value_evaluator import (
    format_c_literal,
    get_literal_suffix,
    is_boolean_type,
    is_character_type,
    is_string_array_type,
)

if TYPE_CHECKING:
    CInitValue = str | cfile.core.Element

C = cfile.CFactory()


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


def _build_array_initializer(
    value: Any,
    arr_type: rte_element.ArrayType,
    dim_index: int = 0,
    *,
    multiline: bool = False,
) -> cfile.core.Element:
    if value is None:
        return C.array_initializer([0], multiline=False)
    if dim_index == 0 and is_string_array_type(arr_type) and isinstance(value, str):
        return C.str_literal(value, escape=True)
    if not isinstance(value, list) or len(value) == 0:
        return C.array_initializer([0], multiline=False)

    is_leaf_dim = (dim_index + 1) >= len(arr_type.sub_elements)
    elem_type = arr_type.element_type
    items: list[CInitValue] = []
    for item in value:
        if not is_leaf_dim:
            items.append(_build_array_initializer(item, arr_type, dim_index + 1, multiline=False))
        elif elem_type is not None:
            items.append(build_c_initializer(item, elem_type, multiline=False))
        else:
            items.append("0")
    return C.array_initializer(items, multiline=multiline)


def _build_record_initializer(
    value: Any,
    rec_type: rte_element.RecordType,
    *,
    multiline: bool = False,
) -> cfile.core.Initializer:
    members = [m for m in rec_type.sub_elements if m.data_type is not None]
    if not members or value is None:
        return C.struct_initializer([0], multiline=False)

    items: list[CInitValue] = []
    if isinstance(value, dict):
        for member in members:
            assert member.data_type is not None
            member_val = value.get(member.name) if member.name is not None else None
            items.append(build_c_initializer(member_val, member.data_type, multiline=False))
    elif isinstance(value, list):
        for idx, member in enumerate(members):
            assert member.data_type is not None
            member_val = value[idx] if idx < len(value) else None
            items.append(build_c_initializer(member_val, member.data_type, multiline=False))
    else:
        return C.struct_initializer([0], multiline=False)
    return C.struct_initializer(items, multiline=multiline)


def build_c_initializer(
    value: Any,
    impl_type: rte_element.ImplementationType,
    *,
    multiline: bool = False,
) -> CInitValue:
    """Build a ``cfile`` initializer AST element (or scalar literal ``str``) for an AUTOSAR type.

    Guarantees strict ISO C99 ``-pedantic`` compatibility (never emits empty ``{}``
    initializers; uses ``{0}`` for zero-initialized or empty aggregates).
    """
    resolved = impl_type.resolve()
    result: CInitValue = "0"
    if isinstance(resolved, rte_element.ScalarType):
        result = _format_scalar_initializer(value, impl_type)
    elif isinstance(resolved, rte_element.PointerType):
        result = "NULL"
    elif isinstance(resolved, rte_element.ArrayType):
        result = (
            "NULL"
            if resolved.is_pointer_to_array
            else _build_array_initializer(value, resolved, dim_index=0, multiline=multiline)
        )
    elif isinstance(resolved, rte_element.RecordType):
        result = _build_record_initializer(value, resolved, multiline=multiline)
    elif isinstance(resolved, rte_element.UnionType):
        result = C.struct_initializer([0], multiline=False)
    return result
