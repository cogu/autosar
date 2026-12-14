"""Port interface elements"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Unpack

from autosar.xml.base import ARObject, convenience_function
from autosar.xml.element._base import ARElement, Identifiable, _IdentifiableKwargs
from autosar.xml.element.common import Trigger
from autosar.xml.element.constant import ValueSpecificationElement
from autosar.xml.element.data_type import (
    ArgumentDataPrototype,
    ParameterDataPrototype,
    VariableDataPrototype,
    _AutosarDataPrototypeKwargs,
)
from autosar.xml.element.mode_declaration import ModeDeclarationGroupPrototype
import autosar.xml.enumeration as ar_enum
from autosar.xml.reference import (
    ApplicationErrorRef,
    ClientServerOperationRef,
    ModeDeclarationGroupRef,
    PortInterfaceRef,
    VariableDataPrototypeRef,
)


class _PortInterfaceKwargs(_IdentifiableKwargs, total=False):
    """Inherited keywords accepted by concrete port interface constructors."""

    is_service: bool | None
    service_kind: ar_enum.ServiceKind | None


class PortInterface(ARElement, ABC):
    """Abstract base class for all AUTOSAR port interfaces.

    .. XML Mapping:
       Group AR:PORT-INTERFACE
    """

    def __init__(self,
                 name: str,
                 is_service: bool | None = None,
                 service_kind: ar_enum.ServiceKind | None = None,
                 **kwargs: Unpack[_IdentifiableKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.is_service: bool | None = None  # .IS-SERVICE
        # .NAMESPACES not supported
        self.service_kind: ar_enum.ServiceKind | None = None  # .SERVICE-KIND
        self._assign_optional_strict("is_service", is_service, bool)
        self._assign_optional_strict("service_kind", service_kind, ar_enum.ServiceKind)

    @abstractmethod
    def ref(self) -> PortInterfaceRef | None:
        """Return a reference using the concrete interface's destination type."""
        raise NotImplementedError("Concrete port interfaces must implement ref")

    def find(self, ref: str) -> Identifiable | None:
        """Find an element by relative short-name path; the base interface has no named children."""
        del ref


class DataInterface(PortInterface):
    """Base class for data-oriented port interfaces (as opposed to operation- or trigger-based interfaces).

    .. XML Mapping:
       Group AR:DATA-INTERFACE
    """


class InvalidationPolicy(ARObject):
    """Invalidation handling policy for a data element inside a :class:`SenderReceiverInterface`.

    .. XML Mapping:
       Complex type AR:INVALIDATION-POLICY
       Tag variants: 'INVALIDATION-POLICY'
    """

    def __init__(self,
                 data_element_ref: VariableDataPrototypeRef | str | None = None,
                 handle_invalid: ar_enum.HandleInvalid | None = None) -> None:
        self.data_element_ref: VariableDataPrototypeRef | None = None  # .DATA-ELEMENT-REF
        self.handle_invalid: ar_enum.HandleInvalid | None = None  # .HANDLE-INVALID
        self._assign_optional("data_element_ref", data_element_ref, VariableDataPrototypeRef)
        self._assign_optional("handle_invalid", handle_invalid, ar_enum.HandleInvalid)


class SenderReceiverInterface(DataInterface):
    """Port interface declaring variable data elements and optional invalidation policies.

    .. XML Mapping:
       Complex type AR:SENDER-RECEIVER-INTERFACE
       Tag variants: 'SENDER-RECEIVER-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 data_elements: VariableDataPrototype | list[VariableDataPrototype] | None = None,
                 invalidation_policies: InvalidationPolicy | list[InvalidationPolicy] | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.data_elements: list[VariableDataPrototype] = []  # .DATA-ELEMENTS
        self.invalidation_policies: list[InvalidationPolicy] = []  # .INVALIDATION-POLICYS
        # .META-DATA-ITEM-SETS not supported
        if data_elements is not None:
            if isinstance(data_elements, VariableDataPrototype):
                self.append_data_element(data_elements)
            elif isinstance(data_elements, list):
                for data_element in data_elements:
                    self.append_data_element(data_element)
            else:
                msg = f"data_elements: Invalid type '{str(type(data_elements))}'"
                raise TypeError(msg + ". Expected 'VariableDataPrototype' or list[VariableDataPrototype]")
        if invalidation_policies is not None:
            if isinstance(invalidation_policies, InvalidationPolicy):
                self.append_invalidation_policy(invalidation_policies)
            elif isinstance(invalidation_policies, list):
                for invalidation_policy in invalidation_policies:
                    self.append_invalidation_policy(invalidation_policy)
            else:
                msg = f"data_elements: Invalid type '{str(type(invalidation_policies))}'"
                raise TypeError(msg + ". Expected 'InvalidationPolicy' or list[InvalidationPolicy]")

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.SENDER_RECEIVER_INTERFACE)

    def find(self, ref: str) -> VariableDataPrototype | None:
        """Find a data element by short name."""
        return self._find_by_name(self.data_elements, ref)

    def append_data_element(self, data_element: VariableDataPrototype) -> None:
        """
        Appends data element to internal list of elements
        """
        if isinstance(data_element, VariableDataPrototype):
            self.data_elements.append(data_element)
            data_element.parent = self
        else:
            msg = f"data_element: Invalid type '{str(type(data_element))}'"
            raise TypeError(msg + ". Expected 'VariableDataPrototype'")

    def append_invalidation_policy(self, invalidation_policy: InvalidationPolicy) -> None:
        """
        Appends invalidation policy to internal list of policies
        """
        if isinstance(invalidation_policy, InvalidationPolicy):
            self.invalidation_policies.append(invalidation_policy)
        else:
            msg = f"invalidation_policy: Invalid type '{str(type(invalidation_policy))}'"
            raise TypeError(msg + ". Expected 'InvalidationPolicy'")

    @convenience_function
    def create_data_element(self,
                            name: str,
                            init_value: ValueSpecificationElement | None = None,
                            **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> VariableDataPrototype:
        """

        Adds a new data element to this port interface
        """
        data_element = VariableDataPrototype(name, init_value, **kwargs)
        self.append_data_element(data_element)
        return data_element

    @convenience_function
    def create_invalidation_policy(self,
                                   data_element_ref: VariableDataPrototypeRef | str,
                                   handle_invalid: ar_enum.HandleInvalid) -> InvalidationPolicy:
        """

        Adds a new invalidation policy to this port interface
        """
        if isinstance(data_element_ref, str):
            data_element_ref = VariableDataPrototypeRef(data_element_ref)
        elif not isinstance(data_element_ref, VariableDataPrototypeRef):
            msg = f"data_element_ref: Invalid type '{str(type(data_element_ref))}'"
            raise TypeError(msg + ". Expected 'VariableDataPrototypeRef' or 'str'")
        if not isinstance(handle_invalid, ar_enum.HandleInvalid):
            msg = f"handle_invalid: Invalid type '{str(type(data_element_ref))}'"
            raise TypeError(msg + ". Expected 'HandleInvalid'")
        invalidation_policy = InvalidationPolicy(data_element_ref, handle_invalid)
        self.append_invalidation_policy(invalidation_policy)
        return invalidation_policy


class NvDataInterface(DataInterface):
    """Port interface declaring non-volatile data elements stored in NvM blocks.

    .. XML Mapping:
       Complex type AR:NV-DATA-INTERFACE
       Tag variants: 'NV-DATA-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 data_elements: VariableDataPrototype | list[VariableDataPrototype] | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.data_elements: list[VariableDataPrototype] = []  # .NV-DATAS
        if data_elements is not None:
            if isinstance(data_elements, VariableDataPrototype):
                self.append_data_element(data_elements)
            elif isinstance(data_elements, list):
                for data_element in data_elements:
                    self.append_data_element(data_element)
            else:
                msg = f"nv_datas: Invalid type '{str(type(data_elements))}'"
                raise TypeError(msg + ". Expected 'VariableDataPrototype' or list[VariableDataPrototype]")

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.NV_DATA_INTERFACE)

    def find(self, ref: str) -> VariableDataPrototype | None:
        """Find an NV data element by short name."""
        return self._find_by_name(self.data_elements, ref)

    def append_data_element(self, nv_data: VariableDataPrototype) -> None:
        """
        Appends data element to internal list of data elements
        """
        if isinstance(nv_data, VariableDataPrototype):
            self.data_elements.append(nv_data)
            nv_data.parent = self
        else:
            msg = f"nv_data: Invalid type '{str(type(nv_data))}'"
            raise TypeError(msg + ". Expected 'VariableDataPrototype'")

    @convenience_function
    def create_data_element(self,
                            name: str,
                            init_value: ValueSpecificationElement | None = None,
                            **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> VariableDataPrototype:
        """

        Adds a new data element to this port interface
        """
        data_element = VariableDataPrototype(name, init_value, **kwargs)
        self.append_data_element(data_element)
        return data_element


class ParameterInterface(DataInterface):
    """Port interface declaring calibration :class:`~autosar.xml.element.ParameterDataPrototype` elements.

    .. XML Mapping:
       Complex type AR:PARAMETER-INTERFACE
       Tag variants: 'PARAMETER-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 parameters: ParameterDataPrototype | list[ParameterDataPrototype] | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.parameters: list[ParameterDataPrototype] = []  # .PARAMETERS
        if parameters is not None:
            if isinstance(parameters, ParameterDataPrototype):
                self.append_parameter(parameters)
            elif isinstance(parameters, list):
                for parameter in parameters:
                    self.append_parameter(parameter)
            else:
                msg = f"parameters: Invalid type '{str(type(parameters))}'"
                raise TypeError(msg + ". Expected 'ParameterDataPrototype' or list[ParameterDataPrototype]")

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.PARAMETER_INTERFACE)

    def find(self, ref: str) -> ParameterDataPrototype | None:
        """Find a parameter by short name."""
        return self._find_by_name(self.parameters, ref)

    def append_parameter(self, parameter: ParameterDataPrototype) -> None:
        """
        Appends parameter to internal list of parameters
        """
        if isinstance(parameter, ParameterDataPrototype):
            self.parameters.append(parameter)
            parameter.parent = self
        else:
            msg = f"parameter: Invalid type '{str(type(parameter))}'"
            raise TypeError(msg + ". Expected 'ParameterDataPrototype'")

    @convenience_function
    def create_parameter(self,
                         name: str,
                         init_value: ValueSpecificationElement | None = None,
                         **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> ParameterDataPrototype:
        """

        Adds a new parameter to this port interface
        """
        data_element = ParameterDataPrototype(name, init_value, **kwargs)
        self.append_parameter(data_element)
        return data_element


class ApplicationError(Identifiable):
    """Named application-level error code (1..63) declared by a :class:`ClientServerInterface`.

    .. XML Mapping:
       Complex type AR:APPLICATION-ERROR
       Tag variants: 'APPLICATION-ERROR'
    """

    def __init__(self,
                 name: str,
                 error_code: int | None = None,
                 **kwargs: Unpack[_IdentifiableKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.error_code: int | None = None
        self._assign_optional_strict("error_code", error_code, int)

    def ref(self) -> ApplicationErrorRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return ApplicationErrorRef(ref_str)


PossibleErrorRefsTypes = ApplicationErrorRef | list[ApplicationErrorRef] | str | list[str]


class ClientServerOperation(Identifiable):
    """Operation signature with typed arguments and possible :class:`ApplicationError` references.

    .. XML Mapping:
       Complex type AR:CLIENT-SERVER-OPERATION
       Tag variants: 'CLIENT-SERVER-OPERATION'
    """

    def __init__(self,
                 name: str,
                 arguments: ArgumentDataPrototype | list[ArgumentDataPrototype] | None = None,
                 diag_arg_integrity: bool | None = None,
                 possible_error_refs: PossibleErrorRefsTypes | None = None,
                 **kwargs: Unpack[_IdentifiableKwargs]) -> None:
        super().__init__(name, **kwargs)
        # .ARGUMENTS
        self.arguments: list[ArgumentDataPrototype] = []
        # .DIAG-ARG-INTEGRITY
        self.diag_arg_integrity: bool | None = None
        # .FIRE-AND-FORGET --- NOT SUPPORTED (AP)
        # .POSSIBLE-AP-ERROR-REFS --- NOT SUPPORTED (AP)
        # .POSSIBLE-AP-ERROR-SET-REFS --- NOT SUPPORTED (AP)
        # .POSSIBLE-ERROR-REFS
        self.possible_error_refs: list[ApplicationErrorRef] = []
        # .VARIATION-POINT --- NOT SUPPORTED (VARIANT)

        self._assign_optional_strict("diag_arg_integrity", diag_arg_integrity, bool)
        if arguments is not None:
            if isinstance(arguments, ArgumentDataPrototype):
                self.append_argument(arguments)
            elif isinstance(arguments, list):
                for argument in arguments:
                    self.append_argument(argument)
            else:
                msg = f"parameters: Invalid type '{str(type(arguments))}'"
                raise TypeError(msg + ". Expected 'ArgumentDataPrototype' or list[ArgumentDataPrototype]")

        if possible_error_refs is not None:
            if isinstance(possible_error_refs, ApplicationErrorRef):
                self.append_possible_error_ref(possible_error_refs)
            elif isinstance(possible_error_refs, str):
                self.append_possible_error_ref(ApplicationErrorRef(possible_error_refs))
            elif isinstance(possible_error_refs, list):
                for possible_error_ref in possible_error_refs:
                    if isinstance(possible_error_ref, str):
                        elem = ApplicationErrorRef(possible_error_ref)
                    else:
                        elem = possible_error_ref
                    self.append_possible_error_ref(elem)
            else:
                msg = f"possible_error_refs: Invalid type '{str(type(possible_error_refs))}'"
                raise TypeError(msg + ". Expected 'ApplicationErrorRef' or list[ApplicationErrorRef]")

    def ref(self) -> ClientServerOperationRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return ClientServerOperationRef(ref_str)

    def find(self, ref: str) -> ArgumentDataPrototype | None:
        """Find an argument by short name."""
        return self._find_by_name(self.arguments, ref)

    def append_argument(self, argument: ArgumentDataPrototype) -> None:
        """
        Appends argument to internal list of arguments
        """
        if isinstance(argument, ArgumentDataPrototype):
            self.arguments.append(argument)
            argument.parent = self
        else:
            msg = f"argument: Invalid type '{str(type(argument))}'"
            raise TypeError(msg + ". Expected 'ArgumentDataPrototype'")

    @convenience_function
    def create_argument(self,
                        name: str,
                        direction: ar_enum.ArgumentDirection | None = None,
                        server_arg_impl_policy: ar_enum.ServerArgImplPolicy | None = None,
                        **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> ArgumentDataPrototype:
        """

        Adds a new argument to this operation
        """
        argument = ArgumentDataPrototype(name, direction, server_arg_impl_policy, **kwargs)
        self.append_argument(argument)
        return argument

    @convenience_function
    def create_in_argument(self,
                           name: str,
                           server_arg_impl_policy: ar_enum.ServerArgImplPolicy | None = None,
                           **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> ArgumentDataPrototype:
        """

        Adds a new in-argument to this operation
        """
        argument = ArgumentDataPrototype(name, ar_enum.ArgumentDirection.IN, server_arg_impl_policy, **kwargs)
        self.append_argument(argument)
        return argument

    @convenience_function
    def create_inout_argument(self,
                              name: str,
                              server_arg_impl_policy: ar_enum.ServerArgImplPolicy | None = None,
                              **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> ArgumentDataPrototype:
        """

        Adds a new inout-argument to this operation
        """
        argument = ArgumentDataPrototype(name, ar_enum.ArgumentDirection.INOUT, server_arg_impl_policy, **kwargs)
        self.append_argument(argument)
        return argument

    @convenience_function
    def create_out_argument(self,
                            name: str,
                            server_arg_impl_policy: ar_enum.ServerArgImplPolicy | None = None,
                            **kwargs: Unpack[_AutosarDataPrototypeKwargs]) -> ArgumentDataPrototype:
        """

        Adds a new out-argument to this operation
        """
        argument = ArgumentDataPrototype(name, ar_enum.ArgumentDirection.OUT, server_arg_impl_policy, **kwargs)
        self.append_argument(argument)
        return argument

    def append_possible_error_ref(self, possible_error_ref: ApplicationErrorRef) -> None:
        """
        Appends error reference to internal list of possible errors for this operation
        """
        if isinstance(possible_error_ref, ApplicationErrorRef):
            self.possible_error_refs.append(possible_error_ref)
        else:
            msg = f"argument: Invalid type '{str(type(possible_error_ref))}'"
            raise TypeError(msg + ". Expected 'ApplicationErrorRef'")

    @convenience_function
    def create_possible_error_ref(self, value: str) -> ApplicationErrorRef:
        """

        Adds a new possible error reference to this operation
        """
        possible_error_ref = ApplicationErrorRef(value)
        self.append_possible_error_ref(possible_error_ref)
        return possible_error_ref


class ClientServerInterface(PortInterface):
    """Port interface declaring callable :class:`ClientServerOperation` methods and possible application
    errors.

    .. XML Mapping:
       Complex type AR:CLIENT-SERVER-INTERFACE
       Tag variants: 'CLIENT-SERVER-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 operations: ClientServerOperation | list[ClientServerOperation] | None = None,
                 possible_errors: ApplicationError | list[ApplicationError] | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.operations: list[ClientServerOperation] = []
        self.possible_errors: list[ApplicationError] = []

        if operations is not None:
            if isinstance(operations, ClientServerOperation):
                self.append_operation(operations)
            elif isinstance(operations, list):
                for operation in operations:
                    self.append_operation(operation)
            else:
                msg = f"operations: Invalid type '{str(type(operations))}'"
                raise TypeError(msg + ". Expected 'ClientServerOperation' or list[ClientServerOperation]")

        if possible_errors is not None:
            if isinstance(possible_errors, ApplicationError):
                self.append_possible_error(possible_errors)
            elif isinstance(possible_errors, list):
                for possible_error in possible_errors:
                    self.append_possible_error(possible_error)
            else:
                msg = f"possible_errors: Invalid type '{str(type(possible_errors))}'"
                raise TypeError(msg + ". Expected 'ApplicationError' or list[ApplicationError]")

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.CLIENT_SERVER_INTERFACE)

    def find(self, ref: str) -> ClientServerOperation | ArgumentDataPrototype | ApplicationError | None:
        """Find an operation, an application error, or an argument at ``operation/argument``."""
        name, separator, remainder = ref.partition('/')
        operation = self._find_by_name(self.operations, name)
        if separator:
            return operation.find(remainder) if operation is not None else None
        if operation is not None:
            return operation
        return self._find_by_name(self.possible_errors, name)

    def append_operation(self, operation: ClientServerOperation) -> None:
        """
        Appends operation to internal list of operations
        """
        if isinstance(operation, ClientServerOperation):
            self.operations.append(operation)
            operation.parent = self
        else:
            msg = f"operation: Invalid type '{str(type(operation))}'"
            raise TypeError(msg + ". Expected 'ClientServerOperation'")

    def append_possible_error(self, possible_error: ApplicationError) -> None:
        """
        Appends possible error to internal list of possible errors
        """
        if isinstance(possible_error, ApplicationError):
            possible_error.parent = self
            self.possible_errors.append(possible_error)
        else:
            msg = f"operation: Invalid type '{str(type(possible_error))}'"
            raise TypeError(msg + ". Expected 'ApplicationError'")

    @convenience_function
    def create_operation(self,
                         name: str,
                         arguments: ArgumentDataPrototype | list[ArgumentDataPrototype] | None = None,
                         diag_arg_integrity: bool | None = None,
                         possible_error_refs: PossibleErrorRefsTypes | None = None,
                         **kwargs: Unpack[_IdentifiableKwargs]) -> ClientServerOperation:
        """

        Adds a new operation to this port interface
        """
        operation = ClientServerOperation(name, arguments, diag_arg_integrity, possible_error_refs,
                                          **kwargs)
        self.append_operation(operation)
        return operation

    @convenience_function
    def create_possible_error(self,
                              name: str,
                              error_code: int | None = None,
                              **kwargs: Unpack[_IdentifiableKwargs]) -> ApplicationError:
        """

        Adds a new possible error in this port interface
        """
        possible_error = ApplicationError(name, error_code, **kwargs)
        self.append_possible_error(possible_error)
        return possible_error


class ModeSwitchInterface(PortInterface):
    """Port interface exposing a :class:`~autosar.xml.element.ModeDeclarationGroupPrototype`.

    .. XML Mapping:
       Complex type AR:MODE-SWITCH-INTERFACE
       Tag variants: 'MODE-SWITCH-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 mode_group: ModeDeclarationGroupPrototype | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        # .MODE-GROUP
        self.mode_group: ModeDeclarationGroupPrototype | None = None

        if mode_group is not None:
            self._set_mode_group(mode_group)

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.MODE_SWITCH_INTERFACE)

    def find(self, ref: str) -> ModeDeclarationGroupPrototype | None:
        """Find the mode group by short name."""
        if self.mode_group is not None and self.mode_group.name == ref:
            return self.mode_group
        return None

    def _set_mode_group(self, mode_group: ModeDeclarationGroupPrototype) -> None:
        previous = self.mode_group
        self._set_attr_with_strict_type("mode_group", mode_group, ModeDeclarationGroupPrototype)
        if previous is not None and previous.parent is self:
            previous.parent = None
        mode_group.parent = self

    @convenience_function
    def create_mode_group(self,
                          name: str,
                          type_ref: ModeDeclarationGroupRef | str | None = None,
                          calibration_access: ar_enum.SwCalibrationAccess | None = None,
                          **kwargs: Unpack[_IdentifiableKwargs]) -> ModeDeclarationGroupPrototype:
        """

        Adds a new mode declaration group to this port interface

        Note that this class only supports up to one mode group. Calling this method a second time
        will overwrite the previous value.
        """
        mode_group = ModeDeclarationGroupPrototype(name, type_ref, calibration_access, **kwargs)
        self._set_mode_group(mode_group)
        return mode_group


class TriggerInterface(PortInterface):
    """Port interface declaring :class:`~autosar.xml.element.Trigger` prototypes.

    .. XML Mapping:
       Complex type AR:TRIGGER-INTERFACE
       Tag variants: 'TRIGGER-INTERFACE'
    """

    def __init__(self,
                 name: str,
                 triggers: Trigger | list[Trigger] | None = None,
                 **kwargs: Unpack[_PortInterfaceKwargs]) -> None:
        super().__init__(name, **kwargs)
        # .TRIGGERS
        self.triggers: list[Trigger] = []
        if triggers is not None:
            if isinstance(triggers, list):
                for trigger in triggers:
                    self.append_trigger(trigger)
            else:
                self.append_trigger(triggers)

    def append_trigger(self, trigger: Trigger) -> None:
        """Appends trigger to internal list of triggers"""
        if isinstance(trigger, Trigger):
            self.triggers.append(trigger)
            trigger.parent = self
        else:
            msg = f"trigger: Invalid type '{str(type(trigger))}'"
            raise TypeError(msg)

    def ref(self) -> PortInterfaceRef | None:
        """
        Returns a reference to this element or None if the element
        is not yet part of a package
        """
        ref_str = self._calc_ref_string()
        if ref_str is None:
            return None
        return PortInterfaceRef(ref_str, ar_enum.IdentifiableSubTypes.TRIGGER_INTERFACE)

    def find(self, ref: str) -> Trigger | None:
        """Find a trigger by short name."""
        return self._find_by_name(self.triggers, ref)


__all__ = [
    "PossibleErrorRefsTypes",
    "PortInterface",
    "DataInterface",
    "InvalidationPolicy",
    "SenderReceiverInterface",
    "NvDataInterface",
    "ParameterInterface",
    "ApplicationError",
    "ClientServerOperation",
    "ClientServerInterface",
    "ModeSwitchInterface",
    "TriggerInterface",
]
