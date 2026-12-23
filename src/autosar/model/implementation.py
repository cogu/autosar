"""
AUTOSAR Implementation Model

Resolves AUTOSAR XML data types into a validated semantic model for RTE code generation
and downstream tools such as py-apx.
"""
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Iterator
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
from autosar.xml.exception import InvalidReferenceError
import autosar.model.element as rte_element
import autosar.model.enumeration as rte_enumeration
from autosar.model.exception import ModelValidationError

_C99_BASE_TYPES: tuple[tuple[str, int, ar_enum.BaseTypeEncoding], ...] = (
    ("int8_t", 8, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint8_t", 8, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("int16_t", 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint16_t", 16, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("int32_t", 32, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint32_t", 32, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("int64_t", 64, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint64_t", 64, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("bool", 8, ar_enum.BaseTypeEncoding.BOOLEAN),
    ("char", 8, ar_enum.BaseTypeEncoding.ISO_8859_1),
    ("float", 32, ar_enum.BaseTypeEncoding.IEEE754),
    ("double", 64, ar_enum.BaseTypeEncoding.IEEE754),
)

_AUTOSAR_BASE_TYPES: tuple[tuple[str, int, ar_enum.BaseTypeEncoding], ...] = (
    ("boolean", 8, ar_enum.BaseTypeEncoding.BOOLEAN),
    ("sint8", 8, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint8", 8, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint16", 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint16", 16, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint32", 32, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint32", 32, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint64", 64, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint64", 64, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint8_least", 8, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint8_least", 8, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint16_least", 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint16_least", 16, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("sint32_least", 32, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT),
    ("uint32_least", 32, ar_enum.BaseTypeEncoding.UNSIGNED),
    ("float32", 32, ar_enum.BaseTypeEncoding.IEEE754),
    ("float64", 64, ar_enum.BaseTypeEncoding.IEEE754),
)


@dataclass(frozen=True)
class MemberSpec:  # pylint: disable=too-many-instance-attributes
    """Programmatic member specification for ``RecordType`` and ``UnionType``.

    Attributes:
        name: Member field identifier.
        data_type: Member data type (:class:`~autosar.model.element.DataType` or
            registered type name/reference).
        dimensions: Optional inline array dimension or sequence of dimensions (each ``>= 1``).
        size_symbols: Optional C macro/expression string (or per-dimension sequence)
            used when rendering array bounds.
        is_optional: Marks an optional structure member. Defaults to ``False``.
        is_pointer: Declares an inline pointer member (``DATA_REFERENCE``). Defaults to ``False``.
        pointer_const: Qualifies the inline pointer itself as ``const``. Defaults to ``False``.
        target_const: Qualifies the pointed-to target type as ``const``. Defaults to ``False``.
    """

    name: str
    data_type: rte_element.DataType | str
    dimensions: int | Sequence[int] | None = None
    size_symbols: str | Sequence[str | None] | None = None
    is_optional: bool = False
    is_pointer: bool = False
    pointer_const: bool = False
    target_const: bool = False


MemberInput = (
    MemberSpec
    | rte_element.RecordTypeElement
    | tuple[str, rte_element.DataType | str]
    | tuple[str, rte_element.DataType | str, int | Sequence[int]]
)


def _normalize_dimensions_and_symbols(
    context_name: str,
    dimensions: int | Sequence[int],
    size_symbols: str | Sequence[str | None] | None = None,
) -> list[tuple[int, str | None]]:
    if isinstance(dimensions, bool):
        raise TypeError('dimensions: Invalid type "bool"')
    dims = [dimensions] if isinstance(dimensions, int) else list(dimensions)
    if not dims:
        raise ModelValidationError(f"Array '{context_name}' must have at least one dimension")
    for dim in dims:
        if isinstance(dim, bool) or not isinstance(dim, int):
            raise TypeError(f'dimensions: Expected "int", got {type(dim).__name__}')
        if dim < 1:
            raise ModelValidationError(
                f"Array '{context_name}' must have arraySize >= 1 ([SWS_Rte_CONSTR_09042])"
            )

    syms: list[str | None]
    if size_symbols is None:
        syms = [None] * len(dims)
    elif isinstance(size_symbols, str):
        if len(dims) != 1:
            raise ModelValidationError(
                f"Array '{context_name}' has {len(dims)} dimensions, but a single string size_symbols was given"
            )
        syms = [size_symbols]
    else:
        syms = list(size_symbols)
        if len(syms) != len(dims):
            raise ModelValidationError(
                f"Array '{context_name}' size_symbols length ({len(syms)}) must match dimensions ({len(dims)})"
            )
    return list(zip(dims, syms))


class Node:
    """
    Node used for type dependency trees.
    """

    def __init__(self, data: rte_element.Element) -> None:
        self.data = data
        self.children: list[Node] = []

    def add_child(self, child: "Node") -> None:
        """
        Adds node to our list of children.
        """
        self.children.append(child)


def _get_sw_data_def_props_cond(
    element: ar_element.ImplementationDataType | ar_element.ImplementationDataTypeElement,
) -> ar_element.SwDataDefPropsConditional | None:
    if element.sw_data_def_props is not None and len(element.sw_data_def_props) > 0:
        return element.sw_data_def_props[0]
    return None


def _extract_common_props(
    cond: ar_element.SwDataDefPropsConditional | None,
) -> tuple[bool, str | None, str | None, str | None, Any]:
    if cond is None:
        return False, None, None, None, None
    is_const = cond.impl_policy == ar_enum.SwImplPolicy.CONST
    compu_ref = str(cond.compu_method_ref) if cond.compu_method_ref is not None else None
    constr_ref = str(cond.data_constraint_ref) if cond.data_constraint_ref is not None else None
    return is_const, cond.additional_native_type_qualifier, compu_ref, constr_ref, cond.invalid_value


class ImplementationModel:
    """
    Resolved implementation model built either from an AUTOSAR XML workspace or programmatically.
    """

    def __init__(self, workspace: Workspace | None = None) -> None:
        self.workspace: Workspace | None = workspace
        self.data_types: dict[str, rte_element.DataType] = {}
        self.source_type_refs: set[str] = set()
        self.forward_declared_refs: set[str] = set()
        self.pim_types: list[rte_element.PimType] = []

    @classmethod
    def standalone(cls, base_types: str | None = None) -> "ImplementationModel":
        """Create an XML-free ``ImplementationModel``, optionally pre-populated with standard base types.

        Args:
            base_types: Optional base-type preset (case-insensitive):

                * ``None`` *(default)* — empty model with no pre-registered base types.
                * ``"c99"`` (e.g. ``"c99"`` or ``"C99"``) — pre-registers standard C99
                  ``<stdint.h>``, ``<stdbool.h>``, ``char``, and IEEE-754 base types via
                  :meth:`register_c99_base_types`.
                * ``"autosar"`` (e.g. ``"autosar"`` or ``"AUTOSAR"``) — pre-registers standard
                  AUTOSAR ``Platform_Types.h`` base types via :meth:`register_autosar_base_types`.

        Returns:
            A new workspace-free :class:`ImplementationModel`.

        Raises:
            TypeError: If ``base_types`` is neither ``None`` nor a ``str``.
            ValueError: If ``base_types`` is not a recognized preset name.
        """
        model = cls(workspace=None)
        if base_types is None:
            return model
        if not isinstance(base_types, str):
            raise TypeError(f"base_types: Expected str or None, got {type(base_types).__name__}")
        preset = base_types.lower()
        if preset == "c99":
            model.register_c99_base_types()
        elif preset == "autosar":
            model.register_autosar_base_types()
        else:
            raise ValueError(f"Unknown base_types preset '{base_types}'. Expected 'c99', 'autosar', or None.")
        return model

    @classmethod
    def c99(cls) -> "ImplementationModel":
        """Alias for ``ImplementationModel.standalone(base_types="c99")``."""
        return cls.standalone(base_types="c99")

    def _register_base_type_table(
        self,
        table: tuple[tuple[str, int, ar_enum.BaseTypeEncoding], ...],
    ) -> dict[str, rte_element.BaseType]:
        registered: dict[str, rte_element.BaseType] = {}
        for name, bit_size, encoding in table:
            ref = f"/BaseTypes/{name}"
            existing = self.data_types.get(ref)
            if isinstance(existing, rte_element.BaseType):
                registered[name] = existing
            else:
                registered[name] = self.create_base_type(
                    name,
                    size=bit_size,
                    encoding=encoding,
                    native_declaration=name,
                    alignment=bit_size,
                    byte_order=ar_enum.ByteOrder.LITTLE_ENDIAN,
                    ref=ref,
                )
        return registered

    def register_c99_base_types(self) -> dict[str, rte_element.BaseType]:
        """Register standard C99 ``<stdint.h>``, ``<stdbool.h>``, ``char``, and IEEE-754 base types.

        Idempotent if called multiple times on the same model.

        Returns:
            Mapping of C99 base-type name (e.g. ``"uint16_t"``, ``"bool"``) to its
            :class:`~autosar.model.element.BaseType`.
        """
        return self._register_base_type_table(_C99_BASE_TYPES)

    def register_autosar_base_types(self) -> dict[str, rte_element.BaseType]:
        """Register standard AUTOSAR ``Platform_Types.h`` base types.

        Registers ``boolean``, ``sint8``–``sint64``, ``uint8``–``uint64``,
        ``sint8_least``–``sint32_least``, ``uint8_least``–``uint32_least``,
        ``float32``, and ``float64``. Idempotent if called multiple times on
        the same model.

        Returns:
            Mapping of AUTOSAR base-type name (e.g. ``"uint16"``, ``"boolean"``) to its
            :class:`~autosar.model.element.BaseType`.
        """
        return self._register_base_type_table(_AUTOSAR_BASE_TYPES)

    def find(self, name_or_ref: str) -> rte_element.DataType | None:
        """Find a registered :class:`~autosar.model.element.DataType` by reference, name, or symbol name."""
        direct = self.data_types.get(name_or_ref)
        if direct is not None:
            return direct
        for candidate_ref in (f"/ImplementationDataTypes/{name_or_ref}", f"/BaseTypes/{name_or_ref}"):
            found = self.data_types.get(candidate_ref)
            if found is not None:
                return found
        for dt in self.data_types.values():
            if isinstance(dt, rte_element.BaseType) and dt.name == name_or_ref:
                return dt
            if isinstance(dt, rte_element.ImplementationType) and name_or_ref in {
                dt.name,
                dt.symbol_name,
            }:
                return dt
        return None

    def get_base_type(self, base_type: rte_element.BaseType | str) -> rte_element.BaseType:
        """Resolve a :class:`~autosar.model.element.BaseType` instance or registered name/reference."""
        if isinstance(base_type, rte_element.BaseType):
            if base_type.ref not in self.data_types:
                self.data_types[base_type.ref] = base_type
            return base_type
        found = self.find(base_type)
        if isinstance(found, rte_element.BaseType):
            return found
        raise ModelValidationError(f"Unknown BaseType '{base_type}'")

    def get_impl_type(self, impl_type: rte_element.ImplementationType | str) -> rte_element.ImplementationType:
        """Resolve an :class:`~autosar.model.element.ImplementationType` instance or registered name/reference."""
        if isinstance(impl_type, rte_element.ImplementationType):
            return impl_type
        found = self.find(impl_type)
        if isinstance(found, rte_element.ImplementationType):
            return found
        raise ModelValidationError(f"Unknown ImplementationType '{impl_type}'")

    def _register_type(
        self,
        elem_ref: str,
        data_type: rte_element.DataType,
        *,
        is_source: bool,
    ) -> None:
        existing = self.data_types.get(elem_ref)
        if existing is not None and existing is not data_type:
            raise ModelValidationError(f"DataType reference '{elem_ref}' is already registered")
        self.data_types[elem_ref] = data_type
        if is_source:
            self.source_type_refs.add(elem_ref)

    def create_base_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        *,
        size: int | None = None,
        encoding: ar_enum.BaseTypeEncoding | str | None = None,
        native_declaration: str | None = None,
        alignment: int | None = None,
        byte_order: ar_enum.ByteOrder | None = None,
        ref: str | None = None,
    ) -> rte_element.BaseType:
        """Programmatically create and register a :class:`~autosar.model.element.BaseType` without XML.

        ``native_declaration`` defaults to ``name`` when omitted so C99 type names (e.g. ``"uint16_t"``)
        work directly with :class:`~autosar.generator.type_generator.TypeGenerator`.
        """
        elem_ref = ref if ref is not None else f"/BaseTypes/{name}"
        effective_native = name if native_declaration is None else native_declaration
        base_type = rte_element.BaseType(
            elem_ref,
            name,
            native_declaration=effective_native,
            size=size,
            encoding=encoding,
            alignment=alignment,
            byte_order=byte_order,
        )
        self._register_type(elem_ref, base_type, is_source=False)
        return base_type

    def create_scalar_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        base_type: rte_element.BaseType | str,
        *,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        invalid_value: Any = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.ScalarType:
        """Programmatically create and register a :class:`~autosar.model.element.ScalarType`."""
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        resolved_base = self.get_base_type(base_type)
        scalar_type = rte_element.ScalarType(
            elem_ref,
            name,
            resolved_base,
            symbol_name=symbol_name,
            const=const,
            type_emitter=type_emitter,
            additional_native_type_qualifier=additional_native_type_qualifier,
            invalid_value=invalid_value,
        )
        self._register_type(elem_ref, scalar_type, is_source=is_source)
        return scalar_type

    def create_ref_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        target_type: rte_element.ImplementationType | str,
        *,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        invalid_value: Any = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.RefType:
        """Programmatically create and register a :class:`~autosar.model.element.RefType` typedef alias."""
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        resolved_target = self.get_impl_type(target_type)
        if resolved_target.ref == elem_ref:
            raise ModelValidationError(f"Cyclic TYPE_REFERENCE detected for '{elem_ref}'")
        ref_type = rte_element.RefType(
            elem_ref,
            name,
            resolved_target,
            symbol_name=symbol_name,
            const=const,
            type_emitter=type_emitter,
            additional_native_type_qualifier=additional_native_type_qualifier,
            invalid_value=invalid_value,
        )
        self._register_type(elem_ref, ref_type, is_source=is_source)
        return ref_type

    def _resolve_data_type_arg(
        self,
        target: rte_element.DataType | str,
        context_name: str,
    ) -> rte_element.DataType:
        if isinstance(target, rte_element.BaseType):
            if target.ref not in self.data_types:
                self.data_types[target.ref] = target
            return target
        if isinstance(target, rte_element.DataType):
            return target
        found = self.find(target)
        if found is not None:
            return found
        raise ModelValidationError(f"Unknown data type '{target}' referenced by '{context_name}'")

    def _build_inline_impl_type(
        self,
        element_ref: str,
        element_name: str,
        target: rte_element.DataType | str,
        dimensions: int | Sequence[int] | None = None,
        size_symbols: str | Sequence[str | None] | None = None,
    ) -> rte_element.ImplementationType:
        if dimensions is not None:
            arr = rte_element.ArrayType(element_ref, element_name)
            self._populate_programmatic_array_dims(
                arr,
                element_ref,
                target,
                dimensions,
                size_symbols=size_symbols,
                is_variable_size=False,
                is_pointer_to_array=False,
            )
            return arr
        resolved = self._resolve_data_type_arg(target, element_name)
        if isinstance(resolved, rte_element.BaseType):
            return rte_element.ScalarType(element_ref, element_name, resolved)
        if isinstance(resolved, rte_element.ImplementationType):
            if resolved.ref in self.data_types:
                return rte_element.RefType(element_ref, element_name, resolved)
            return resolved
        raise NotImplementedError(str(type(resolved)))

    def _populate_programmatic_array_dims(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        array_type: rte_element.ArrayType,
        parent_ref: str,
        element_type: rte_element.DataType | str,
        dimensions: int | Sequence[int],
        *,
        size_symbols: str | Sequence[str | None] | None,
        is_variable_size: bool,
        is_pointer_to_array: bool,
    ) -> None:
        dim_specs = _normalize_dimensions_and_symbols(array_type.name, dimensions, size_symbols)
        current_ref = parent_ref
        for idx, (dim_size, dim_symbol) in enumerate(dim_specs):
            dim_name = "Element" if len(dim_specs) == 1 else f"Dim{idx}"
            current_ref = f"{current_ref}/{dim_name}"
            is_leaf = idx == len(dim_specs) - 1
            leaf_type = (
                self._build_inline_impl_type(current_ref, dim_name, element_type)
                if is_leaf
                else None
            )
            sub = rte_element.ArrayTypeElement(
                current_ref,
                dim_name,
                dim_size,
                leaf_type,
                size_symbol=dim_symbol,
            )
            sub.size_semantics = (
                rte_enumeration.ArraySizeSemantics.VARIABLE_SIZE
                if (is_leaf and is_variable_size)
                else rte_enumeration.ArraySizeSemantics.FIXED_SIZE
            )
            if is_leaf:
                sub.impl_policy = (
                    rte_enumeration.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY
                    if is_pointer_to_array
                    else rte_enumeration.ArrayImplPolicy.PAYLOAD_AS_ARRAY
                )
            array_type.sub_elements.append(sub)

    def create_array_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        element_type: rte_element.DataType | str,
        dimensions: int | Sequence[int],
        *,
        size_symbols: str | Sequence[str | None] | None = None,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
        is_variable_size: bool = False,
        is_pointer_to_array: bool = False,
        invalid_value: Any = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.ArrayType:
        """Programmatically create and register an :class:`~autosar.model.element.ArrayType`."""
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        array_type = rte_element.ArrayType(
            elem_ref,
            name,
            symbol_name=symbol_name,
            type_emitter=type_emitter,
            invalid_value=invalid_value,
        )
        self._populate_programmatic_array_dims(
            array_type,
            elem_ref,
            element_type,
            dimensions,
            size_symbols=size_symbols,
            is_variable_size=is_variable_size,
            is_pointer_to_array=is_pointer_to_array,
        )
        self._register_type(elem_ref, array_type, is_source=is_source)
        return array_type

    def _coerce_record_member(
        self,
        parent_ref: str,
        member: MemberInput,
    ) -> rte_element.RecordTypeElement:
        if isinstance(member, rte_element.RecordTypeElement):
            return member
        if isinstance(member, MemberSpec):
            sub_ref = f"{parent_ref}/{member.name}"
            if member.is_pointer:
                resolved_target = self._resolve_data_type_arg(member.data_type, member.name)
                target_cat = "VALUE" if isinstance(resolved_target, rte_element.BaseType) else "TYPE_REFERENCE"
                sub_type: rte_element.ImplementationType = rte_element.PointerType(
                    sub_ref,
                    member.name,
                    resolved_target,
                    const=member.pointer_const,
                    target_const=member.target_const,
                    target_category=target_cat,
                )
            else:
                sub_type = self._build_inline_impl_type(
                    sub_ref,
                    member.name,
                    member.data_type,
                    dimensions=member.dimensions,
                    size_symbols=member.size_symbols,
                )
            return rte_element.RecordTypeElement(sub_ref, member.name, sub_type, is_optional=member.is_optional)
        if isinstance(member, tuple):
            if len(member) == 2:
                m_name, m_type = member
                sub_ref = f"{parent_ref}/{m_name}"
                sub_type = self._build_inline_impl_type(sub_ref, m_name, m_type)
                return rte_element.RecordTypeElement(sub_ref, m_name, sub_type)
            if len(member) == 3:
                m_name, m_type, m_dims = member
                sub_ref = f"{parent_ref}/{m_name}"
                sub_type = self._build_inline_impl_type(sub_ref, m_name, m_type, dimensions=m_dims)
                return rte_element.RecordTypeElement(sub_ref, m_name, sub_type)
        raise TypeError(f"Unsupported composite member specification: {type(member).__name__}")

    def add_record_member(
        self,
        composite_type: rte_element.RecordType | rte_element.UnionType,
        member: MemberInput,
    ) -> rte_element.RecordTypeElement:
        """Append a member to a ``RecordType`` or ``UnionType``."""
        rec_elem = self._coerce_record_member(composite_type.ref, member)
        composite_type.sub_elements.append(rec_elem)
        return rec_elem

    def create_record_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        members: Sequence[MemberInput] | None = None,
        *,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
        is_struct_with_optional_element: bool = False,
        dynamic_array_size_profile: str | None = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.RecordType:
        """Programmatically create and register a :class:`~autosar.model.element.RecordType` (C ``struct``).

        Pass ``members=None`` when constructing a self-referential struct whose pointer member will be
        attached afterward via :meth:`add_record_member`.
        """
        if members is not None and len(members) == 0:
            raise ModelValidationError(
                f"STRUCTURE ImplementationDataType '{name}' must have at least one element ([SWS_Rte_CONSTR_09043])"
            )
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        if elem_ref in self.data_types:
            raise ModelValidationError(f"DataType reference '{elem_ref}' is already registered")
        record_type = rte_element.RecordType(
            elem_ref,
            name,
            symbol_name=symbol_name,
            type_emitter=type_emitter,
            is_struct_with_optional_element=is_struct_with_optional_element,
            dynamic_array_size_profile=dynamic_array_size_profile,
        )
        self.data_types[elem_ref] = record_type
        try:
            for item in members or ():
                self.add_record_member(record_type, item)
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        if any(elem.is_optional for elem in record_type.sub_elements):
            record_type.is_struct_with_optional_element = True
        if is_source:
            self.source_type_refs.add(elem_ref)
        return record_type

    def create_union_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        members: Sequence[MemberInput],
        *,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.UnionType:
        """Programmatically create and register a :class:`~autosar.model.element.UnionType` (C ``union``)."""
        if len(members) < 2:
            raise ModelValidationError(
                f"UNION ImplementationDataType '{name}' must have at least two elements"
            )
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        if elem_ref in self.data_types:
            raise ModelValidationError(f"DataType reference '{elem_ref}' is already registered")
        union_type = rte_element.UnionType(
            elem_ref,
            name,
            symbol_name=symbol_name,
            type_emitter=type_emitter,
        )
        self.data_types[elem_ref] = union_type
        try:
            for item in members:
                self.add_record_member(union_type, item)
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        if is_source:
            self.source_type_refs.add(elem_ref)
        return union_type

    def create_pointer_type(  # pylint: disable=too-many-arguments
        self,
        name: str,
        target_type: rte_element.DataType | str,
        *,
        symbol_name: str | None = None,
        const: bool = False,
        target_const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        target_additional_native_type_qualifier: str | None = None,
        is_source: bool = True,
        ref: str | None = None,
    ) -> rte_element.PointerType:
        """Programmatically create and register a :class:`~autosar.model.element.PointerType`."""
        elem_ref = ref if ref is not None else f"/ImplementationDataTypes/{name}"
        resolved_target = self._resolve_data_type_arg(target_type, name)
        target_category = "VALUE" if isinstance(resolved_target, rte_element.BaseType) else "TYPE_REFERENCE"
        ptr_type = rte_element.PointerType(
            elem_ref,
            name,
            resolved_target,
            symbol_name=symbol_name,
            const=const,
            type_emitter=type_emitter,
            target_const=target_const,
            target_additional_native_type_qualifier=target_additional_native_type_qualifier,
            additional_native_type_qualifier=additional_native_type_qualifier,
            target_category=target_category,
        )
        self._register_type(elem_ref, ptr_type, is_source=is_source)
        return ptr_type

    def get_ordered_implementation_types(self) -> list[rte_element.ImplementationType]:
        """Return all reachable :class:`~autosar.model.element.ImplementationType` objects in C declaration order.

        Populates :attr:`forward_declared_refs` for any self- or mutually-referential pointer cycles
        and omits underlying :class:`~autosar.model.element.BaseType` nodes.
        """
        seen_refs: set[str] = set()
        ordered: list[rte_element.ImplementationType] = []
        for root in self.gen_type_dependency_trees():
            for node in self.get_type_creation_order(root):
                dt = node.data
                if dt.ref in seen_refs:
                    continue
                seen_refs.add(dt.ref)
                if isinstance(dt, rte_element.ImplementationType):
                    ordered.append(dt)
        return ordered

    def add_pim_type(
        self,
        component_symbol: str,
        type_name: str,
        type_definition: str,
        xml_ref: str = "",
    ) -> rte_element.PimType:
        """
        Register a C-typed PerInstanceMemory entry for Rte_Type.h ([SWS_Rte_07133]).
        Deduplicates identical entries ([SWS_Rte_07134]) and rejects conflicting definitions ([SWS_Rte_07135]).
        """
        for existing in self.pim_types:
            if existing.component_symbol == component_symbol and existing.type_name == type_name:
                if existing.type_definition == type_definition:
                    return existing
                raise ModelValidationError(
                    f"Conflicting PerInstanceMemory typeDefinition for '{component_symbol}.{type_name}'"
                )
        pim = rte_element.PimType(xml_ref, component_symbol, type_name, type_definition)
        self.pim_types.append(pim)
        return pim

    def create_from_ref(self, ref: ar_element.BaseRef | str | None, is_source: bool = True) -> Any:
        """
        Creates or returns a resolved model element from an XML reference.
        """
        if ref is None:
            raise ModelValidationError("Missing required type reference")
        ref_str = str(ref)
        if ref_str in self.data_types:
            if is_source:
                self.source_type_refs.add(ref_str)
            return self.data_types[ref_str]
        if self.workspace is None:
            raise ModelValidationError(
                f"Cannot resolve XML reference '{ref_str}' without an attached Workspace"
            )
        element = self.workspace.find(ref_str)
        if element is None:
            raise KeyError(f"Invalid reference: {ref_str}")
        if not isinstance(element, ar_element.ARElement):
            raise NotImplementedError(str(type(element)))
        return self.create_from_element(element, is_source)

    def create_from_element(self, element: ar_element.ARElement, is_source: bool = True) -> Any:
        """
        Create or retrieve a resolved model type from an XML element attached to a package.
        """
        if not isinstance(element, (ar_element.SwBaseType, ar_element.ImplementationDataType)):
            raise NotImplementedError(str(type(element)))
        elem_ref = element.ref()
        if elem_ref is None:
            raise InvalidReferenceError(f"'{element.name}' must be attached to a package in a workspace or document")
        ref = str(elem_ref)

        if ref in self.data_types:
            if is_source:
                self.source_type_refs.add(ref)
            return self.data_types[ref]

        if is_source:
            self.source_type_refs.add(ref)
        if isinstance(element, ar_element.SwBaseType):
            return self._create_base_type(element)
        if not isinstance(element.category, str):
            raise ModelValidationError(f"ImplementationDataType '{element.name}' is missing category")
        category_creators = {
            "VALUE": self._create_scalar_type_from_element,
            "TYPE_REFERENCE": self._create_ref_type_from_element,
            "ARRAY": self._create_array_type_from_element,
            "STRUCTURE": self._create_struct_type_from_element,
            "UNION": self._create_union_type_from_element,
            "DATA_REFERENCE": self._create_ptr_type_from_element,
        }
        creator = category_creators.get(element.category)
        if creator is None:
            raise NotImplementedError("ImplementationDataType::" + str(element.category))
        return creator(element)

    def gen_type_dependency_trees(self) -> list[Node]:
        """
        Returns a list of root nodes (tree structures) showing how data types depend on each other.
        """
        self.forward_declared_refs.clear()
        dependency_trees: list[Node] = []
        for type_ref in sorted(self.source_type_refs):
            data_type = self.data_types[type_ref]
            dependency_trees.append(self._create_tree_node(data_type, set()))
        return dependency_trees

    def get_type_creation_order(self, root: Node) -> Iterator[Node]:
        """
        Given a type dependency tree, returns the creation order as an iterator.

        Applies reverse level-order traversal.
        """
        que: deque[Node] = deque()
        que.append(root)
        result: list[Node] = []
        while que:
            node = que.popleft()
            result.append(node)
            for child in reversed(node.children):
                que.append(child)
        return reversed(result)

    def _create_base_type(self, element: ar_element.SwBaseType) -> rte_element.BaseType:
        elem_ref = str(element.ref())
        base_type = rte_element.BaseType(
            elem_ref,
            element.name,
            native_declaration=element.native_declaration,
            size=element.size,
            encoding=element.encoding,
            alignment=element.alignment,
            byte_order=element.byte_order,
        )
        self.data_types[elem_ref] = base_type
        return base_type

    def _create_scalar_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.ScalarType:
        elem_ref = str(element.ref())
        cond = _get_sw_data_def_props_cond(element)
        if cond is None or cond.base_type_ref is None:
            raise ModelValidationError(f"VALUE ImplementationDataType '{element.name}' is missing baseTypeRef")
        base_type = self.create_from_ref(cond.base_type_ref, False)
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        scalar_type = rte_element.ScalarType(
            elem_ref,
            element.name,
            base_type,
            symbol_name=symbol,
            const=is_const,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self.data_types[elem_ref] = scalar_type
        return scalar_type

    def _create_ref_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.RefType:
        elem_ref = str(element.ref())
        cond = _get_sw_data_def_props_cond(element)
        if cond is None or cond.impl_data_type_ref is None:
            raise ModelValidationError(
                f"TYPE_REFERENCE ImplementationDataType '{element.name}' is missing implementationDataTypeRef"
            )
        if str(cond.impl_data_type_ref) == elem_ref:
            raise ModelValidationError(f"Cyclic TYPE_REFERENCE detected for '{elem_ref}'")
        impl_type = self.create_from_ref(cond.impl_data_type_ref, False)
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        ref_type = rte_element.RefType(
            elem_ref,
            element.name,
            impl_type,
            symbol_name=symbol,
            const=is_const,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self.data_types[elem_ref] = ref_type
        return ref_type

    def _create_array_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.ArrayType:
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        cond = _get_sw_data_def_props_cond(element)
        _, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        data_type = rte_element.ArrayType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self._populate_array_sub_elements(data_type, elem_ref, element.sub_elements)
        self.data_types[elem_ref] = data_type
        return data_type

    def _populate_array_sub_elements(
        self,
        array_type: rte_element.ArrayType,
        parent_ref: str,
        xml_sub_elements: list[ar_element.ImplementationDataTypeElement],
    ) -> None:
        if not xml_sub_elements:
            raise ModelValidationError(f"ARRAY ImplementationDataType '{array_type.name}' has no sub-elements")

        # Collect dimension chain from root to leaf.
        # AUTOSAR represents multi-dimensional arrays as nested sub_elements (Figure 5.5),
        # while legacy callers may pass a flat list of sub_elements.
        dim_elements: list[ar_element.ImplementationDataTypeElement] = []
        if len(xml_sub_elements) == 1:
            curr = xml_sub_elements[0]
            dim_elements.append(curr)
            while curr.category == "ARRAY" and curr.sub_elements:
                curr = curr.sub_elements[0]
                dim_elements.append(curr)
        else:
            dim_elements = list(xml_sub_elements)

        current_ref = parent_ref
        for idx, dim_elem in enumerate(dim_elements):
            current_ref = f"{current_ref}/{dim_elem.name}"
            if dim_elem.array_size is None or dim_elem.array_size < 1:
                raise ModelValidationError(
                    f"Array dimension '{dim_elem.name}' in '{array_type.name}' must have arraySize >= 1 "
                    f"([SWS_Rte_CONSTR_09042])"
                )
            is_leaf = idx == len(dim_elements) - 1
            leaf_type: rte_element.ImplementationType | None = None
            if is_leaf:
                leaf_type = self._create_inline_member_type(current_ref, dim_elem)
            rte_sub = rte_element.ArrayTypeElement(current_ref, dim_elem.name, dim_elem.array_size, leaf_type)
            if dim_elem.array_impl_policy is not None:
                rte_sub.impl_policy = rte_enumeration.ArrayImplPolicy(dim_elem.array_impl_policy.value)
            if dim_elem.array_size_handling is not None:
                rte_sub.size_handling = rte_enumeration.ArraySizeHandling(dim_elem.array_size_handling.value)
            if dim_elem.array_size_semantics is not None:
                rte_sub.size_semantics = rte_enumeration.ArraySizeSemantics(dim_elem.array_size_semantics.value)
            array_type.sub_elements.append(rte_sub)

    def _create_inline_member_type(
        self,
        element_ref: str,
        element: ar_element.ImplementationDataTypeElement,
    ) -> rte_element.ImplementationType:
        """Create an inline ImplementationType for a struct/union member or array leaf element."""
        category = element.category
        if category == "VALUE":
            cond = _get_sw_data_def_props_cond(element)
            if cond is None or cond.base_type_ref is None:
                raise ModelValidationError(f"VALUE element '{element.name}' is missing baseTypeRef")
            base_type = self.create_from_ref(cond.base_type_ref, False)
            is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
            return rte_element.ScalarType(
                element_ref,
                element.name,
                base_type,
                const=is_const,
                additional_native_type_qualifier=add_tql,
                compu_method_ref=compu_ref,
                data_constraint_ref=constr_ref,
                invalid_value=invalid_val,
            )
        if category == "TYPE_REFERENCE":
            cond = _get_sw_data_def_props_cond(element)
            if cond is None or cond.impl_data_type_ref is None:
                raise ModelValidationError(
                    f"TYPE_REFERENCE element '{element.name}' is missing implementationDataTypeRef"
                )
            impl_type = self.create_from_ref(cond.impl_data_type_ref, False)
            is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
            return rte_element.RefType(
                element_ref,
                element.name,
                impl_type,
                const=is_const,
                additional_native_type_qualifier=add_tql,
                compu_method_ref=compu_ref,
                data_constraint_ref=constr_ref,
                invalid_value=invalid_val,
            )
        if category == "ARRAY":
            arr_type = rte_element.ArrayType(element_ref, element.name)
            self._populate_array_sub_elements(arr_type, element_ref, element.sub_elements)
            return arr_type
        if category == "STRUCTURE":
            if not element.sub_elements:
                raise ModelValidationError(
                    f"STRUCTURE element '{element.name}' must have at least one sub-element ([SWS_Rte_CONSTR_09043])"
                )
            rec_type = rte_element.RecordType(element_ref, element.name)
            for sub in element.sub_elements:
                sub_ref = f"{element_ref}/{sub.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, sub)
                rec_type.sub_elements.append(
                    rte_element.RecordTypeElement(sub_ref, sub.name, sub_data_type, is_optional=bool(sub.is_optional))
                )
            return rec_type
        if category == "UNION":
            if len(element.sub_elements) < 2:
                raise ModelValidationError(
                    f"UNION element '{element.name}' must have at least two sub-elements"
                )
            union_type = rte_element.UnionType(element_ref, element.name)
            for sub in element.sub_elements:
                sub_ref = f"{element_ref}/{sub.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, sub)
                union_type.sub_elements.append(
                    rte_element.RecordTypeElement(sub_ref, sub.name, sub_data_type, is_optional=bool(sub.is_optional))
                )
            return union_type
        if category == "DATA_REFERENCE":
            return self._build_pointer_type(element_ref, element.name, _get_sw_data_def_props_cond(element))
        raise NotImplementedError(f"Unsupported ImplementationDataTypeElement category: {category}")

    def _create_struct_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.RecordType:
        if not element.sub_elements:
            raise ModelValidationError(
                f"STRUCTURE ImplementationDataType '{element.name}' must have at least one element "
                f"([SWS_Rte_CONSTR_09043])"
            )
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = rte_element.RecordType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
            is_struct_with_optional_element=bool(element.is_struct_with_optional_element),
            dynamic_array_size_profile=element.dynamic_array_size_profile,
        )
        # Register before resolving members to support self-referential pointer members (Appendix F.4).
        self.data_types[elem_ref] = data_type
        try:
            for ar_sub_elem in element.sub_elements:
                sub_ref = f"{elem_ref}/{ar_sub_elem.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, ar_sub_elem)
                data_type.sub_elements.append(
                    rte_element.RecordTypeElement(
                        sub_ref,
                        ar_sub_elem.name,
                        sub_data_type,
                        is_optional=bool(ar_sub_elem.is_optional),
                    )
                )
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        return data_type

    def _create_union_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.UnionType:
        if len(element.sub_elements) < 2:
            raise ModelValidationError(
                f"UNION ImplementationDataType '{element.name}' must have at least two elements"
            )
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = rte_element.UnionType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
        )
        # Register before resolving members to support self-referential pointer members.
        self.data_types[elem_ref] = data_type
        try:
            for ar_sub_elem in element.sub_elements:
                sub_ref = f"{elem_ref}/{ar_sub_elem.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, ar_sub_elem)
                data_type.sub_elements.append(
                    rte_element.RecordTypeElement(
                        sub_ref,
                        ar_sub_elem.name,
                        sub_data_type,
                        is_optional=bool(ar_sub_elem.is_optional),
                    )
                )
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        return data_type

    def _create_ptr_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.PointerType:
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = self._build_pointer_type(
            elem_ref,
            element.name,
            _get_sw_data_def_props_cond(element),
            symbol_name=symbol,
            type_emitter=element.type_emitter,
        )
        self.data_types[elem_ref] = data_type
        return data_type

    def _build_pointer_type(
        self,
        elem_ref: str,
        name: str,
        cond: ar_element.SwDataDefPropsConditional | None,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
    ) -> rte_element.PointerType:
        if cond is None or cond.ptr_target_props is None:
            raise ModelValidationError(f"DATA_REFERENCE '{name}' is missing swPointerTargetProps")
        ptr_target_props = cond.ptr_target_props
        target_cond = (
            ptr_target_props.sw_data_def_props[0]
            if ptr_target_props.sw_data_def_props is not None and len(ptr_target_props.sw_data_def_props) > 0
            else None
        )
        if target_cond is None:
            raise ModelValidationError(f"DATA_REFERENCE '{name}' swPointerTargetProps is missing swDataDefProps")

        target_category = ptr_target_props.target_category
        if target_category == "VALUE":
            target_type = self.create_from_ref(target_cond.base_type_ref, False)
        elif target_category == "TYPE_REFERENCE":
            target_type = self.create_from_ref(target_cond.impl_data_type_ref, False)
        else:
            raise NotImplementedError(f"Unsupported SwPointerTargetProps target_category: {target_category}")

        ptr_const, ptr_add_tql, _, _, _ = _extract_common_props(cond)
        target_const, target_add_tql, _, _, _ = _extract_common_props(target_cond)
        return rte_element.PointerType(
            elem_ref,
            name,
            target_type,
            symbol_name=symbol_name,
            const=ptr_const,
            type_emitter=type_emitter,
            target_const=target_const,
            target_additional_native_type_qualifier=target_add_tql,
            additional_native_type_qualifier=ptr_add_tql,
            target_category=target_category,
        )

    def _create_tree_node(self, data_type: rte_element.Element, visiting: set[str]) -> Node:
        node = Node(data_type)
        if isinstance(data_type, rte_element.BaseType):
            return node
        if data_type.ref in visiting:
            if isinstance(data_type, rte_element.PointerType) and isinstance(
                data_type.target_type, (rte_element.RecordType, rte_element.UnionType)
            ):
                self.forward_declared_refs.add(data_type.target_type.ref)
                return node
            raise ModelValidationError(f"Cyclic value dependency detected involving '{data_type.ref}'")
        next_visiting = visiting | {data_type.ref}

        if isinstance(data_type, rte_element.ScalarType):
            node.add_child(self._create_tree_node(data_type.base_type, next_visiting))
        elif isinstance(data_type, rte_element.RefType):
            node.add_child(self._create_tree_node(data_type.impl_type, next_visiting))
        elif isinstance(data_type, rte_element.ArrayType):
            leaf_type = data_type.element_type
            if leaf_type is not None:
                self._collect_inline_dependencies(node, leaf_type, next_visiting)
        elif isinstance(data_type, (rte_element.RecordType, rte_element.UnionType)):
            if not data_type.sub_elements:
                raise ModelValidationError(
                    f"Composite ImplementationDataType '{data_type.name}' has no members ([SWS_Rte_CONSTR_09043])"
                )
            for element in data_type.sub_elements:
                if element.data_type is not None:
                    self._collect_inline_dependencies(node, element.data_type, next_visiting)
        elif isinstance(data_type, rte_element.PointerType):
            self._add_pointer_dependency(node, data_type, next_visiting)
        else:
            raise NotImplementedError(str(type(data_type)))
        return node

    def _add_pointer_dependency(
        self,
        node: Node,
        ptr_type: rte_element.PointerType,
        visiting: set[str],
    ) -> None:
        target = ptr_type.target_type
        if isinstance(target, rte_element.BaseType):
            return
        if target.ref in visiting:
            if isinstance(target, (rte_element.RecordType, rte_element.UnionType)):
                self.forward_declared_refs.add(target.ref)
                return
            raise ModelValidationError(f"Cyclic pointer dependency detected involving '{target.ref}'")
        node.add_child(self._create_tree_node(target, visiting))

    def _collect_inline_dependencies(
        self,
        node: Node,
        element: rte_element.ImplementationType,
        visiting: set[str],
    ) -> None:
        if isinstance(element, rte_element.ScalarType):
            return  # Arrays/records/unions use the native declaration directly
        if isinstance(element, rte_element.RefType):
            node.add_child(self._create_tree_node(element.impl_type, visiting))
        elif isinstance(element, rte_element.ArrayType):
            if element.element_type is not None:
                self._collect_inline_dependencies(node, element.element_type, visiting)
        elif isinstance(element, (rte_element.RecordType, rte_element.UnionType)):
            for member in element.sub_elements:
                if member.data_type is not None:
                    self._collect_inline_dependencies(node, member.data_type, visiting)
        elif isinstance(element, rte_element.PointerType):
            self._add_pointer_dependency(node, element, visiting)
        else:
            raise NotImplementedError(str(type(element)))
