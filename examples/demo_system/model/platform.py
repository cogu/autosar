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
        "void", NAMESPACE, None, ar_enum.BaseTypeEncoding.VOID, "void", category="VOID"
    )
    boolean = factory.SwBaseTypeTemplate("boolean", NAMESPACE, 8, ar_enum.BaseTypeEncoding.BOOLEAN)
    uint8 = factory.SwBaseTypeTemplate("uint8", NAMESPACE, 8, ar_enum.BaseTypeEncoding.UNSIGNED)
    uint16 = factory.SwBaseTypeTemplate("uint16", NAMESPACE, 16, ar_enum.BaseTypeEncoding.UNSIGNED)
    uint32 = factory.SwBaseTypeTemplate("uint32", NAMESPACE, 32, ar_enum.BaseTypeEncoding.UNSIGNED)
    uint64 = factory.SwBaseTypeTemplate("uint64", NAMESPACE, 64, ar_enum.BaseTypeEncoding.UNSIGNED)
    sint8 = factory.SwBaseTypeTemplate("sint8", NAMESPACE, 8, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT)
    sint16 = factory.SwBaseTypeTemplate("sint16", NAMESPACE, 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT)
    sint32 = factory.SwBaseTypeTemplate("sint32", NAMESPACE, 32, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT)
    sint64 = factory.SwBaseTypeTemplate("sint64", NAMESPACE, 64, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT)
    float32 = factory.SwBaseTypeTemplate("float32", NAMESPACE, 32, ar_enum.BaseTypeEncoding.IEEE754)
    float64 = factory.SwBaseTypeTemplate("float64", NAMESPACE, 64, ar_enum.BaseTypeEncoding.IEEE754)


class ImplementationTypes:
    """AUTOSAR Platform_Types.h ImplementationDataType templates."""

    _boolean_constraint = factory.DataConstraintInternalTemplate("boolean_DataConstr", NAMESPACE, 0, 1)
    _uint8_constraint = factory.DataConstraintInternalTemplate("uint8_DataConstr", NAMESPACE, 0, 255)
    _sint8_constraint = factory.DataConstraintInternalTemplate("sint8_DataConstr", NAMESPACE, -128, 127)
    _uint16_constraint = factory.DataConstraintInternalTemplate("uint16_DataConstr", NAMESPACE, 0, 65535)
    _sint16_constraint = factory.DataConstraintInternalTemplate("sint16_DataConstr", NAMESPACE, -32768, 32767)
    _uint32_constraint = factory.DataConstraintInternalTemplate("uint32_DataConstr", NAMESPACE, 0, 4294967295)
    _sint32_constraint = factory.DataConstraintInternalTemplate(
        "sint32_DataConstr", NAMESPACE, -2147483648, 2147483647
    )
    _uint64_constraint = factory.DataConstraintInternalTemplate(
        "uint64_DataConstr", NAMESPACE, 0, 18446744073709551615
    )
    _sint64_constraint = factory.DataConstraintInternalTemplate(
        "sint64_DataConstr", NAMESPACE, -9223372036854775808, 9223372036854775807
    )
    _boolean_compumethod = factory.CompuMethodEnumTemplate("boolean_CompuMethod", NAMESPACE, ["FALSE", "TRUE"])

    boolean = factory.ImplementationValueTypeTemplate(
        "boolean",
        NAMESPACE,
        BaseTypes.boolean,
        _boolean_constraint,
        _boolean_compumethod,
        type_emitter="Platform_Types.h",
    )
    uint8 = factory.ImplementationValueTypeTemplate(
        "uint8", NAMESPACE, BaseTypes.uint8, _uint8_constraint, type_emitter="Platform_Types.h"
    )
    sint8 = factory.ImplementationValueTypeTemplate(
        "sint8", NAMESPACE, BaseTypes.sint8, _sint8_constraint, type_emitter="Platform_Types.h"
    )
    uint16 = factory.ImplementationValueTypeTemplate(
        "uint16", NAMESPACE, BaseTypes.uint16, _uint16_constraint, type_emitter="Platform_Types.h"
    )
    sint16 = factory.ImplementationValueTypeTemplate(
        "sint16", NAMESPACE, BaseTypes.sint16, _sint16_constraint, type_emitter="Platform_Types.h"
    )
    uint32 = factory.ImplementationValueTypeTemplate(
        "uint32", NAMESPACE, BaseTypes.uint32, _uint32_constraint, type_emitter="Platform_Types.h"
    )
    sint32 = factory.ImplementationValueTypeTemplate(
        "sint32", NAMESPACE, BaseTypes.sint32, _sint32_constraint, type_emitter="Platform_Types.h"
    )
    uint64 = factory.ImplementationValueTypeTemplate(
        "uint64", NAMESPACE, BaseTypes.uint64, _uint64_constraint, type_emitter="Platform_Types.h"
    )
    sint64 = factory.ImplementationValueTypeTemplate(
        "sint64", NAMESPACE, BaseTypes.sint64, _sint64_constraint, type_emitter="Platform_Types.h"
    )
    uint8_least = factory.ImplementationValueTypeTemplate(
        "uint8_least", NAMESPACE, BaseTypes.uint8, _uint8_constraint, type_emitter="Platform_Types.h"
    )
    uint16_least = factory.ImplementationValueTypeTemplate(
        "uint16_least", NAMESPACE, BaseTypes.uint16, _uint16_constraint, type_emitter="Platform_Types.h"
    )
    uint32_least = factory.ImplementationValueTypeTemplate(
        "uint32_least", NAMESPACE, BaseTypes.uint32, _uint32_constraint, type_emitter="Platform_Types.h"
    )
    sint8_least = factory.ImplementationValueTypeTemplate(
        "sint8_least", NAMESPACE, BaseTypes.sint8, _sint8_constraint, type_emitter="Platform_Types.h"
    )
    sint16_least = factory.ImplementationValueTypeTemplate(
        "sint16_least", NAMESPACE, BaseTypes.sint16, _sint16_constraint, type_emitter="Platform_Types.h"
    )
    sint32_least = factory.ImplementationValueTypeTemplate(
        "sint32_least", NAMESPACE, BaseTypes.sint32, _sint32_constraint, type_emitter="Platform_Types.h"
    )
    float32 = factory.ImplementationValueTypeTemplate(
        "float32", NAMESPACE, BaseTypes.float32, type_emitter="Platform_Types.h"
    )
    float64 = factory.ImplementationValueTypeTemplate(
        "float64", NAMESPACE, BaseTypes.float64, type_emitter="Platform_Types.h"
    )
    VoidPtr = factory.ImplementationPointerTypeTemplate(
        "VoidPtr", NAMESPACE, BaseTypes.void, is_const=False, type_emitter="Platform_Types.h"
    )
    ConstVoidPtr = factory.ImplementationPointerTypeTemplate(
        "ConstVoidPtr", NAMESPACE, BaseTypes.void, is_const=True, type_emitter="Platform_Types.h"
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
