"""
AUTOSAR Platform_Types template definitions.

Aligned with AUTOSAR_MOD_CommonDataTypes_Blueprint.arxml and SWS_PlatformTypes:
- Platform SwBaseTypes use standard encodings (BOOLEAN, NONE, 2C, IEEE754, VOID)
  and omit nativeDeclaration on platform primitives so Platform_Types.h remains
  the sole emitter of the C typedefs.
- All ImplementationDataTypes carry type_emitter="Platform_Types.h".
"""

import autosar.xml.enumeration as ar_enum
import autosar.xml.workspace as ar_workspace
from . import factory

NAMESPACE = "AUTOSAR_Platform"


class BaseTypes:
    """AUTOSAR platform SwBaseType templates."""

    void = factory.SwBaseTypeTemplate(
        "void", None, ar_enum.BaseTypeEncoding.VOID, "void", category="VOID", namespace_name=NAMESPACE
    )
    boolean = factory.SwBaseTypeTemplate(
        "boolean", 8, ar_enum.BaseTypeEncoding.BOOLEAN, namespace_name=NAMESPACE
    )
    uint8 = factory.SwBaseTypeTemplate(
        "uint8", 8, ar_enum.BaseTypeEncoding.UNSIGNED, namespace_name=NAMESPACE
    )
    uint16 = factory.SwBaseTypeTemplate(
        "uint16", 16, ar_enum.BaseTypeEncoding.UNSIGNED, namespace_name=NAMESPACE
    )
    uint32 = factory.SwBaseTypeTemplate(
        "uint32", 32, ar_enum.BaseTypeEncoding.UNSIGNED, namespace_name=NAMESPACE
    )
    uint64 = factory.SwBaseTypeTemplate(
        "uint64", 64, ar_enum.BaseTypeEncoding.UNSIGNED, namespace_name=NAMESPACE
    )
    sint8 = factory.SwBaseTypeTemplate(
        "sint8", 8, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, namespace_name=NAMESPACE
    )
    sint16 = factory.SwBaseTypeTemplate(
        "sint16", 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, namespace_name=NAMESPACE
    )
    sint32 = factory.SwBaseTypeTemplate(
        "sint32", 32, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, namespace_name=NAMESPACE
    )
    sint64 = factory.SwBaseTypeTemplate(
        "sint64", 64, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, namespace_name=NAMESPACE
    )
    float32 = factory.SwBaseTypeTemplate(
        "float32", 32, ar_enum.BaseTypeEncoding.IEEE754, namespace_name=NAMESPACE
    )
    float64 = factory.SwBaseTypeTemplate(
        "float64", 64, ar_enum.BaseTypeEncoding.IEEE754, namespace_name=NAMESPACE
    )


class ImplementationTypes:
    """AUTOSAR Platform_Types.h ImplementationDataType templates."""

    _boolean_constraint = factory.DataConstraintInternalTemplate(
        "boolean_DataConstr", 0, 1, namespace_name=NAMESPACE
    )
    _uint8_constraint = factory.DataConstraintInternalTemplate(
        "uint8_DataConstr", 0, 255, namespace_name=NAMESPACE
    )
    _sint8_constraint = factory.DataConstraintInternalTemplate(
        "sint8_DataConstr", -128, 127, namespace_name=NAMESPACE
    )
    _uint16_constraint = factory.DataConstraintInternalTemplate(
        "uint16_DataConstr", 0, 65535, namespace_name=NAMESPACE
    )
    _sint16_constraint = factory.DataConstraintInternalTemplate(
        "sint16_DataConstr", -32768, 32767, namespace_name=NAMESPACE
    )
    _uint32_constraint = factory.DataConstraintInternalTemplate(
        "uint32_DataConstr", 0, 4294967295, namespace_name=NAMESPACE
    )
    _sint32_constraint = factory.DataConstraintInternalTemplate(
        "sint32_DataConstr", -2147483648, 2147483647, namespace_name=NAMESPACE
    )
    _uint64_constraint = factory.DataConstraintInternalTemplate(
        "uint64_DataConstr", 0, 18446744073709551615, namespace_name=NAMESPACE
    )
    _sint64_constraint = factory.DataConstraintInternalTemplate(
        "sint64_DataConstr", -9223372036854775808, 9223372036854775807, namespace_name=NAMESPACE
    )
    _boolean_compumethod = factory.CompuMethodEnumTemplate(
        "boolean_CompuMethod", ["FALSE", "TRUE"], namespace_name=NAMESPACE
    )

    boolean = factory.ImplementationValueTypeTemplate(
        "boolean",
        BaseTypes.boolean,
        _boolean_constraint,
        _boolean_compumethod,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint8 = factory.ImplementationValueTypeTemplate(
        "uint8",
        BaseTypes.uint8,
        _uint8_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint8 = factory.ImplementationValueTypeTemplate(
        "sint8",
        BaseTypes.sint8,
        _sint8_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint16 = factory.ImplementationValueTypeTemplate(
        "uint16",
        BaseTypes.uint16,
        _uint16_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint16 = factory.ImplementationValueTypeTemplate(
        "sint16",
        BaseTypes.sint16,
        _sint16_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint32 = factory.ImplementationValueTypeTemplate(
        "uint32",
        BaseTypes.uint32,
        _uint32_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint32 = factory.ImplementationValueTypeTemplate(
        "sint32",
        BaseTypes.sint32,
        _sint32_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint64 = factory.ImplementationValueTypeTemplate(
        "uint64",
        BaseTypes.uint64,
        _uint64_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint64 = factory.ImplementationValueTypeTemplate(
        "sint64",
        BaseTypes.sint64,
        _sint64_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint8_least = factory.ImplementationValueTypeTemplate(
        "uint8_least",
        BaseTypes.uint8,
        _uint8_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint16_least = factory.ImplementationValueTypeTemplate(
        "uint16_least",
        BaseTypes.uint16,
        _uint16_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    uint32_least = factory.ImplementationValueTypeTemplate(
        "uint32_least",
        BaseTypes.uint32,
        _uint32_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint8_least = factory.ImplementationValueTypeTemplate(
        "sint8_least",
        BaseTypes.sint8,
        _sint8_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint16_least = factory.ImplementationValueTypeTemplate(
        "sint16_least",
        BaseTypes.sint16,
        _sint16_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    sint32_least = factory.ImplementationValueTypeTemplate(
        "sint32_least",
        BaseTypes.sint32,
        _sint32_constraint,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    float32 = factory.ImplementationValueTypeTemplate(
        "float32",
        BaseTypes.float32,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    float64 = factory.ImplementationValueTypeTemplate(
        "float64",
        BaseTypes.float64,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    VoidPtr = factory.ImplementationPointerTypeTemplate(
        "VoidPtr",
        BaseTypes.void,
        is_const=False,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )
    ConstVoidPtr = factory.ImplementationPointerTypeTemplate(
        "ConstVoidPtr",
        BaseTypes.void,
        is_const=True,
        type_emitter="Platform_Types.h",
        namespace_name=NAMESPACE,
    )


ALL_PLATFORM_TYPES = (
    ImplementationTypes.boolean,
    ImplementationTypes.uint8,
    ImplementationTypes.uint16,
    ImplementationTypes.uint32,
    ImplementationTypes.uint64,
    ImplementationTypes.sint8,
    ImplementationTypes.sint16,
    ImplementationTypes.sint32,
    ImplementationTypes.sint64,
    ImplementationTypes.uint8_least,
    ImplementationTypes.uint16_least,
    ImplementationTypes.uint32_least,
    ImplementationTypes.sint8_least,
    ImplementationTypes.sint16_least,
    ImplementationTypes.sint32_least,
    ImplementationTypes.float32,
    ImplementationTypes.float64,
    ImplementationTypes.VoidPtr,
    ImplementationTypes.ConstVoidPtr,
)


def apply_all(workspace: ar_workspace.Workspace) -> None:
    """Apply all AUTOSAR Platform_Types templates to workspace."""
    for impl_type in ALL_PLATFORM_TYPES:
        workspace.apply(impl_type)
