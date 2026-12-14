"""
AUTOSAR XML Reference classes
"""

from autosar.xml.base import BaseRef
import autosar.xml.enumeration as ar_enum


class SwBaseTypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwBaseType` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SW_BASE_TYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SW_BASE_TYPE}


class PackageRef(BaseRef):
    """Typed reference targeting an AUTOSAR :class:`~autosar.xml.element.Package` element.

    .. XML Mapping:
       References to AR-PACKAGE--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.AR_PACKAGE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.AR_PACKAGE}


class CompuMethodRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.CompuMethod` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.COMPU_METHOD
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.COMPU_METHOD}


class FunctionPtrSignatureRef(BaseRef):
    """Typed reference targeting a BSW module entry describing a function pointer signature."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.BSW_MODULE_ENTRY
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.BSW_MODULE_ENTRY}


class ImplementationDataTypeRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ImplementationDataType` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE}


class SwAddrMethodRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwAddrMethod` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SW_ADDR_METHOD
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SW_ADDR_METHOD}


class DataConstraintRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.DataConstraint` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.DATA_CONSTR
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.DATA_CONSTR}


class PhysicalDimensionRef(BaseRef):
    """Typed reference targeting a physical dimension definition element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.PHYSICAL_DIMENSION
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.PHYSICAL_DIMENSION}


class UnitRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.Unit` element."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.UNIT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.UNIT}


class IndexDataTypeRef(BaseRef):
    """Typed reference targeting an application primitive data type used as an array index."""

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE}


class ApplicationDataTypeRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ApplicationDataType` subclass."""

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_DEFERRED_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_DATA_TYPE}


class ApplicationCompositeElementDataPrototypeRef(BaseRef):
    """Typed reference targeting an element inside an application composite data type (array or record).

    .. XML Mapping:
       References to AR:APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_ELEMENT,
                ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_ELEMENT_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT,
                }


class AutosarDataTypeRef(BaseRef):
    """Typed reference targeting any :class:`~autosar.xml.element.AutosarDataType`
    (application or implementation data type).

    .. XML Mapping:
       References to AR:AUTOSAR-DATA-TYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ABSTRACT_IMPLEMENTATION_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_DEFERRED_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.AUTOSAR_DATA_TYPE,
                ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE}


class ConstantRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ConstantSpecification` element.

    .. XML Mapping:
       Reference to ConstantSpecification
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.CONSTANT_SPECIFICATION
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.CONSTANT_SPECIFICATION}


class VariableDataPrototypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.VariableDataPrototype` element.

    .. XML Mapping:
       Reference to VariableDataPrototype
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE}


class ParameterDataPrototypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ParameterDataPrototype` element.

    .. XML Mapping:
       Reference to ParameterDataPrototype
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE}


class ApplicationErrorRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ApplicationError` element.

    .. XML Mapping:
       Reference to ApplicationError
       tag variants: 'POSSIBLE-ERROR-REF'
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.APPLICATION_ERROR) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_ERROR}


class ModeDeclarationRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ModeDeclaration` element.

    .. XML Mapping:
       Reference to ModeDeclaration
       tag variants: 'TARGET-MODE-DECLARATION-REF' | 'INITIAL-MODE-REF' |
       'FIRST-MODE-REF' | 'SECOND-MODE-REF' | 'MODE-DECLARATION-REF' |
       'DEFAULT-MODE-REF' | 'TARGET-MODE-REF' | 'ENTERED-MODE-REF' |
       'EXITED-MODE-REF' | 'ENTRY-MODE-DECLARATION-REF' | 'EXIT-MODE-DECLARATION-REF'
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.MODE_DECLARATION) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.MODE_DECLARATION}


class ModeDeclarationGroupRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ModeDeclarationGroup` element.

    .. XML Mapping:
       Reference to ModeDeclarationGroup
       Tag variants: 'MODE-DECLARATION-GROUP-REF' | 'TYPE-TREF' | 'MODE-GROUP-REF'
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.MODE_DECLARATION_GROUP) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.MODE_DECLARATION_GROUP}


class ModeDeclarationGroupPrototypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ModeDeclarationGroupPrototype` element.

    .. XML Mapping:
       Reference to ModeDeclarationGroupPrototype
       Tag variants: 'MODE-GROUP-REF' | 'REQUIRED-MODE-GROUP-REF' | 'FIRST-MODE-GROUP-REF' |
       'SECOND-MODE-GROUP-REF' | 'MODE-DECLARATION-GROUP-PROTOTYPE-REF'
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.MODE_DECLARATION_GROUP_PROTOTYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.MODE_DECLARATION_GROUP_PROTOTYPE}


class AutosarDataPrototypeRef(BaseRef):
    """Typed reference targeting a data prototype derived from ``AutosarDataPrototype``.

    .. XML Mapping:
       Reference to elements that derives from AutosarDataPrototype
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ARGUMENT_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE}


class E2EProfileCompatibilityPropsRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.E2EProfileCompatibilityProps` element.

    .. XML Mapping:
       Reference to E2EProfileCompatibilityProps
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.E2E_PROFILE_COMPATIBILITY_PROPS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.E2E_PROFILE_COMPATIBILITY_PROPS}


class ClientServerOperationRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ClientServerOperation` element.

    .. XML Mapping:
       Reference to ClientServerOperation
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.CLIENT_SERVER_OPERATION
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.CLIENT_SERVER_OPERATION}


class PortGroupRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.PortGroup` element.

    .. XML Mapping:
       Reference to PortGroup
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.PORT_GROUP
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.PORT_GROUP}


class PortPrototypeRef(BaseRef):
    """Typed reference targeting a port prototype
    (:class:`~autosar.xml.element.ProvidePortPrototype`,
    :class:`~autosar.xml.element.RequirePortPrototype`, or
    :class:`~autosar.xml.element.ProvideRequirePortPrototype`).

    .. XML Mapping:
       Reference to port prototype elements
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ABSTRACT_PROVIDED_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.ABSTRACT_REQUIRED_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE,
                }

    @property
    def is_provide_port_ref(self) -> bool:
        """
        True if destination of port reference is a P-PORT
        """
        p_port_values = {ar_enum.IdentifiableSubTypes.ABSTRACT_PROVIDED_PORT_PROTOTYPE,
                         ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE,
                         ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE}
        return self.dest in p_port_values

    @property
    def is_require_port_ref(self) -> bool:
        """
        True if destination of port reference is an R-PORT
        """
        r_port_values = {ar_enum.IdentifiableSubTypes.ABSTRACT_REQUIRED_PORT_PROTOTYPE,
                         ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE,
                         ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE}
        return self.dest in r_port_values


class AbstractImplementationDataTypeElementRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ImplementationDataTypeElement`.

    .. XML Mapping:
       Reference to abstract or specific data-type elements
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ABSTRACT_IMPLEMENTATION_DATA_TYPE_ELEMENT,
                ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE_ELEMENT}


class DataPrototypeRef(BaseRef):
    """Typed reference targeting any AUTOSAR data prototype element.

    .. XML Mapping:
       References to DATA-PROTOTYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_ELEMENT,
                ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_ELEMENT_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT,
                ar_enum.IdentifiableSubTypes.ARGUMENT_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.AUTOSAR_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE,
                }


class PortInterfaceRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.PortInterface` subclass.

    .. XML Mapping:
       References to PORT-INTERFACE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.CLIENT_SERVER_INTERFACE,
                ar_enum.IdentifiableSubTypes.MODE_SWITCH_INTERFACE,
                ar_enum.IdentifiableSubTypes.NV_DATA_INTERFACE,
                ar_enum.IdentifiableSubTypes.PARAMETER_INTERFACE,
                ar_enum.IdentifiableSubTypes.SENDER_RECEIVER_INTERFACE,
                ar_enum.IdentifiableSubTypes.TRIGGER_INTERFACE,
                }


class SwComponentTypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwComponentType` subclass.

    .. XML Mapping:
       References to SW-COMPONENT-TYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_SW_COMPONENT_TYPE,
                ar_enum.IdentifiableSubTypes.COMPOSITION_SW_COMPONENT_TYPE,
                }


class SwComponentPrototypeRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwComponentPrototype` inside a composition.

    .. XML Mapping:
       Reference to SW-COMPONENT-PROTOTYPE--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SW_COMPONENT_PROTOTYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SW_COMPONENT_PROTOTYPE}


class SwcInternalBehaviorRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwcInternalBehavior` element.

    .. XML Mapping:
       Reference to AR:SWC-INTERNAL-BEHAVIOR--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SWC_INTERNAL_BEHAVIOR
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SWC_INTERNAL_BEHAVIOR}


class SwcImplementationRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SwcImplementation` element.

    .. XML Mapping:
       AR:SWC-IMPLEMENTATION--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SWC_IMPLEMENTATION
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SWC_IMPLEMENTATION}


class ExclusiveAreaRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ExclusiveArea` element.

    .. XML Mapping:
       AR:EXCLUSIVE-AREA--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.EXCLUSIVE_AREA
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.EXCLUSIVE_AREA}


class ExclusiveAreaNestingOrderRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ExclusiveAreaNestingOrder` element.

    .. XML Mapping:
       AR:EXCLUSIVE-AREA-NESTING-ORDER--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.EXCLUSIVE_AREA_NESTING_ORDER
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.EXCLUSIVE_AREA_NESTING_ORDER}


class AbstractRequiredPortPrototypeRef(BaseRef):
    """Typed reference targeting a required or provided-required port prototype.

    .. XML Mapping:
       AR:ABSTRACT-REQUIRED-PORT-PROTOTYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ABSTRACT_REQUIRED_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE}


class AbstractProvidedPortPrototypeRef(BaseRef):
    """Typed reference targeting a provided or provided-required port prototype.

    .. XML Mapping:
       AR:ABSTRACT-PROVIDED-PORT-PROTOTYPE--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ABSTRACT_PROVIDED_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE,
                ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE}


class RunnableEntityRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.RunnableEntity` element.

    .. XML Mapping:
       AR:RUNNABLE-ENTITY--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.RUNNABLE_ENTITY
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.RUNNABLE_ENTITY}


class VariableAccessRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.VariableAccess` element.

    .. XML Mapping:
       VARIABLE-ACCESS--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.VARIABLE_ACCESS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.VARIABLE_ACCESS}


class ModeSwitchPointRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ModeSwitchPoint` element.

    .. XML Mapping:
       AR:MODE-SWITCH-POINT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.MODE_SWITCH_POINT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.MODE_SWITCH_POINT}


class AsynchronousServerCallPointRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.AsynchronousServerCallPoint` element.

    .. XML Mapping:
       AR:ASYNCHRONOUS-SERVER-CALL-POINT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_POINT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_POINT}


class AsynchronousServerCallResultPointRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.AsynchronousServerCallResultPoint` element.

    .. XML Mapping:
       AR:ASYNCHRONOUS-SERVER-CALL-RESULT-POINT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_RESULT_POINT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_RESULT_POINT}


class TriggerRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.Trigger` element.

    .. XML Mapping:
       AR:TRIGGER--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.TRIGGER
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.TRIGGER}


class InternalTriggeringPointRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.InternalTriggeringPoint` element.

    .. XML Mapping:
       AR:INTERNAL-TRIGGERING-POINT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.INTERNAL_TRIGGERING_POINT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.INTERNAL_TRIGGERING_POINT}


class RteEventRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.RTEEvent` subclass.

    .. XML Mapping:
       AR:RTE-EVENT--SUBTYPES-ENUM
    """

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ASYNCHRONOUS_SERVER_CALL_RETURNS_EVENT,
                ar_enum.IdentifiableSubTypes.BACKGROUND_EVENT,
                ar_enum.IdentifiableSubTypes.DATA_RECEIVE_ERROR_EVENT,
                ar_enum.IdentifiableSubTypes.DATA_RECEIVED_EVENT,
                ar_enum.IdentifiableSubTypes.DATA_SEND_COMPLETED_EVENT,
                ar_enum.IdentifiableSubTypes.DATA_WRITE_COMPLETED_EVENT,
                ar_enum.IdentifiableSubTypes.EXTERNAL_TRIGGER_OCCURRED_EVENT,
                ar_enum.IdentifiableSubTypes.INIT_EVENT,
                ar_enum.IdentifiableSubTypes.INTERNAL_TRIGGER_OCCURRED_EVENT,
                ar_enum.IdentifiableSubTypes.MODE_SWITCHED_ACK_EVENT,
                ar_enum.IdentifiableSubTypes.OPERATION_INVOKED_EVENT,
                ar_enum.IdentifiableSubTypes.SWC_MODE_MANAGER_ERROR_EVENT,
                ar_enum.IdentifiableSubTypes.SWC_MODE_SWITCH_EVENT,
                ar_enum.IdentifiableSubTypes.TIMING_EVENT,
                ar_enum.IdentifiableSubTypes.TRANSFORMER_HARD_ERROR_EVENT,
                }


class DataTypeMappingSetRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.DataTypeMappingSet` element.

    .. XML Mapping:
       AR:DATA-TYPE-MAPPING-SET--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.DATA_TYPE_MAPPING_SET
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.DATA_TYPE_MAPPING_SET}


class ConstantSpecificationMappingSetRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.ConstantSpecificationMappingSet` element.

    .. XML Mapping:
       AR:CONSTANT-SPECIFICATION-MAPPING-SET--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.CONSTANT_SPECIFICATION_MAPPING_SET
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.CONSTANT_SPECIFICATION_MAPPING_SET}


class ArgumentDataPrototypeRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ArgumentDataPrototype` element.

    .. XML Mapping:
       AR:ARGUMENT-DATA-PROTOTYPE--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.ARGUMENT_DATA_PROTOTYPE
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.ARGUMENT_DATA_PROTOTYPE}


class ApplicationArrayElementRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ApplicationArrayElement` element.

    .. XML Mapping:
       AR:APPLICATION-ARRAY-ELEMENT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_ELEMENT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_ELEMENT}


class ApplicationRecordElementRef(BaseRef):
    """Typed reference targeting an :class:`~autosar.xml.element.ApplicationRecordElement` element.

    .. XML Mapping:
       AR:APPLICATION-RECORD-ELEMENT--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT}


class PerInstanceMemoryRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.PerInstanceMemory` element.

    .. XML Mapping:
       AR:PER-INSTANCE-MEMORY--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.PER_INSTANCE_MEMORY
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.PER_INSTANCE_MEMORY}


class DiagnosticEventNeedsRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.DiagnosticEventNeeds` element.

    .. XML Mapping:
       AR:DIAGNOSTIC-EVENT-NEEDS--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.DIAGNOSTIC_EVENT_NEEDS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.DIAGNOSTIC_EVENT_NEEDS}


class DiagnosticValueNeedsRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.DiagnosticValueNeeds` element.

    .. XML Mapping:
       AR:DIAGNOSTIC-VALUE-NEEDS--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.DIAGNOSTIC_VALUE_NEEDS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.DIAGNOSTIC_VALUE_NEEDS}


class FunctionInhibitionNeedsRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.FunctionInhibitionNeeds` element.

    .. XML Mapping:
       AR:FUNCTION-INHIBITION-NEEDS--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.FUNCTION_INHIBITION_NEEDS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.FUNCTION_INHIBITION_NEEDS}


class SupervisedEntityCheckpointNeedsRef(BaseRef):
    """Typed reference targeting a :class:`~autosar.xml.element.SupervisedEntityCheckpointNeeds` element.

    .. XML Mapping:
       AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS--SUBTYPES-ENUM
    """

    def __init__(self, value: str,
                 dest: ar_enum.IdentifiableSubTypes = ar_enum.IdentifiableSubTypes.SUPERVISED_ENTITY_CHECKPOINT_NEEDS
                 ) -> None:
        super().__init__(value, dest)

    @classmethod
    def accepted_sub_types(cls) -> set[ar_enum.IdentifiableSubTypes]:
        """Acceptable values for dest"""
        return {ar_enum.IdentifiableSubTypes.SUPERVISED_ENTITY_CHECKPOINT_NEEDS}
