"""
AUTOSAR Model elements

This is the resolved semantic model used by RTE/BSW code generators and downstream tools
such as py-apx. For the XML model see the autosar.xml modules.
"""

from typing import Any
import autosar.model.enumeration as rte_enumeration
from autosar.model.exception import ModelValidationError
import autosar.xml.enumeration as ar_enum


class Element:
    """
    Base class for all resolved model elements referencing an XML counterpart.
    """

    def __init__(self, ref: str) -> None:
        self.ref = ref


class DataType(Element):
    """
    Base class for BaseType and ImplementationType.
    """


class BaseType(DataType):
    """
    A resolved data type created from an SwBaseType.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        native_declaration: str | None = None,
        size: int | None = None,
        encoding: ar_enum.BaseTypeEncoding | str | None = None,
        alignment: int | None = None,
        byte_order: ar_enum.ByteOrder | None = None,
    ) -> None:
        super().__init__(xml_ref)
        self.name = name
        self.native_declaration = native_declaration
        self.size = size
        self.encoding = encoding
        self.alignment = alignment
        self.byte_order = byte_order


class ImplementationType(DataType):  # pylint: disable=too-many-instance-attributes
    """
    Base class for resolved implementation data types.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        compu_method_ref: str | None = None,
        data_constraint_ref: str | None = None,
        invalid_value: Any = None,
    ) -> None:
        super().__init__(xml_ref)
        self.name = name
        self.const = const
        self.type_emitter = type_emitter
        self.symbol_name = name if symbol_name is None else symbol_name
        self.additional_native_type_qualifier = additional_native_type_qualifier
        self.compu_method_ref = compu_method_ref
        self.data_constraint_ref = data_constraint_ref
        self.invalid_value = invalid_value

    def resolve(self) -> "ImplementationType":
        """Follow TYPE_REFERENCE chains to the underlying concrete ImplementationType."""
        return self


class ScalarType(ImplementationType):
    """
    A primitive data type (category VALUE) referencing an SwBaseType.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        base_type: BaseType,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        compu_method_ref: str | None = None,
        data_constraint_ref: str | None = None,
        invalid_value: Any = None,
    ) -> None:
        super().__init__(
            xml_ref,
            name,
            symbol_name,
            const,
            type_emitter,
            additional_native_type_qualifier,
            compu_method_ref,
            data_constraint_ref,
            invalid_value,
        )
        self.base_type = base_type


class ArrayTypeElement(Element):  # pylint: disable=too-many-instance-attributes
    """
    One dimension element of an ArrayType.
    """

    def __init__(
        self,
        xml_ref: str,
        name: str | None,
        array_size: int,
        data_type: ImplementationType | None = None,
        *,
        size_symbol: str | None = None,
    ) -> None:
        super().__init__(xml_ref)
        self.name = name
        self.data_type = data_type
        self.array_size = array_size
        self.size_symbol: str | None = size_symbol
        self.impl_policy: rte_enumeration.ArrayImplPolicy | None = None
        self.size_handling: rte_enumeration.ArraySizeHandling | None = None
        self.size_semantics: rte_enumeration.ArraySizeSemantics | None = None

    @property
    def c_size(self) -> int | str:
        """Return ``size_symbol`` when set, otherwise the numeric ``array_size``."""
        return self.size_symbol if self.size_symbol is not None else self.array_size


class ArrayType(ImplementationType):
    """
    An array data type (category ARRAY).
    Sub-elements are ordered from root dimension to leaf dimension.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        compu_method_ref: str | None = None,
        data_constraint_ref: str | None = None,
        invalid_value: Any = None,
    ) -> None:
        super().__init__(
            xml_ref,
            name,
            symbol_name,
            False,
            type_emitter,
            additional_native_type_qualifier,
            compu_method_ref,
            data_constraint_ref,
            invalid_value,
        )
        self.sub_elements: list[ArrayTypeElement] = []

    @property
    def dimensions(self) -> list[int]:
        """Return array dimension sizes ordered from root to leaf."""
        return [elem.array_size for elem in self.sub_elements]

    @property
    def c_dimensions(self) -> list[int | str]:
        """Return C array dimension expressions (symbolic when ``size_symbol`` is set, else integer)."""
        return [elem.c_size for elem in self.sub_elements]

    @property
    def leaf_element(self) -> ArrayTypeElement:
        """Return the leaf ArrayTypeElement holding the element type."""
        return self.sub_elements[-1]

    @property
    def element_type(self) -> ImplementationType | None:
        """Return the resolved element data type of the array."""
        return self.sub_elements[-1].data_type if self.sub_elements else None

    @property
    def is_pointer_to_array(self) -> bool:
        """Return True if the leaf arrayImplPolicy is payloadAsPointerToArray."""
        if not self.sub_elements:
            return False
        return self.sub_elements[-1].impl_policy == rte_enumeration.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY

    @property
    def is_variable_size(self) -> bool:
        """Return True if any array dimension uses VARIABLE_SIZE semantics."""
        return any(
            elem.size_semantics == rte_enumeration.ArraySizeSemantics.VARIABLE_SIZE
            for elem in self.sub_elements
        )


class RefType(ImplementationType):
    """
    A type redefinition (category TYPE_REFERENCE) referencing another ImplementationType.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        impl_type: ImplementationType,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        additional_native_type_qualifier: str | None = None,
        compu_method_ref: str | None = None,
        data_constraint_ref: str | None = None,
        invalid_value: Any = None,
    ) -> None:
        super().__init__(
            xml_ref,
            name,
            symbol_name,
            const,
            type_emitter,
            additional_native_type_qualifier,
            compu_method_ref,
            data_constraint_ref,
            invalid_value,
        )
        self.impl_type = impl_type

    def resolve(self) -> ImplementationType:
        """Follow TYPE_REFERENCE chains to the underlying concrete ImplementationType."""
        visited: set[str] = {self.ref}
        current: ImplementationType = self.impl_type
        while isinstance(current, RefType):
            if current.ref in visited:
                raise ModelValidationError(f"Cyclic TYPE_REFERENCE detected involving '{current.ref}'")
            visited.add(current.ref)
            current = current.impl_type
        return current


class PointerType(ImplementationType):
    """
    A pointer type (category DATA_REFERENCE) pointing to a BaseType or ImplementationType.
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        target_type: DataType,
        symbol_name: str | None = None,
        const: bool = False,
        type_emitter: str | None = None,
        target_const: bool = False,
        target_additional_native_type_qualifier: str | None = None,
        additional_native_type_qualifier: str | None = None,
        target_category: str = "VALUE",
    ) -> None:
        super().__init__(
            xml_ref,
            name,
            symbol_name,
            const,
            type_emitter,
            additional_native_type_qualifier,
        )
        self.target_type = target_type
        self.target_const = target_const
        self.target_additional_native_type_qualifier = target_additional_native_type_qualifier
        self.target_category = target_category


class RecordTypeElement(Element):
    """
    Member element of a RecordType (struct) or UnionType (union).
    """

    def __init__(
        self,
        xml_ref: str,
        name: str | None,
        data_type: ImplementationType | None = None,
        is_optional: bool = False,
    ) -> None:
        super().__init__(xml_ref)
        self.name = name
        self.data_type = data_type
        self.is_optional = is_optional


class RecordType(ImplementationType):
    """
    A structure data type (category STRUCTURE).
    """

    def __init__(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        xml_ref: str,
        name: str,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
        is_struct_with_optional_element: bool = False,
        dynamic_array_size_profile: str | None = None,
    ) -> None:
        super().__init__(xml_ref, name, symbol_name, False, type_emitter)
        self.sub_elements: list[RecordTypeElement] = []
        self.is_struct_with_optional_element = is_struct_with_optional_element
        self.dynamic_array_size_profile = dynamic_array_size_profile


class UnionType(ImplementationType):
    """
    A union data type (category UNION).
    """

    def __init__(
        self,
        xml_ref: str,
        name: str,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
    ) -> None:
        super().__init__(xml_ref, name, symbol_name, False, type_emitter)
        self.sub_elements: list[RecordTypeElement] = []


class PimType(Element):
    """
    A C-typed PerInstanceMemory typedef entry for Rte_Type.h ([SWS_Rte_07133]).
    """

    def __init__(
        self,
        xml_ref: str,
        component_symbol: str,
        type_name: str,
        type_definition: str,
    ) -> None:
        super().__init__(xml_ref)
        self.component_symbol = component_symbol
        self.type_name = type_name
        self.type_definition = type_definition

    @property
    def rte_type_name(self) -> str:
        """Return the generated RTE typedef symbol Rte_PimType_<cts>_<type>."""
        return f"Rte_PimType_{self.component_symbol}_{self.type_name}"
