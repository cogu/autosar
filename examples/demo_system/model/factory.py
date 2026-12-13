"""
Reusable AUTOSAR XML template factory classes for the demo_system model.
"""

from typing import Any
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.xml.template as ar_template
import autosar.xml.workspace as ar_workspace


class SwBaseTypeTemplate(ar_template.ElementTemplate[ar_element.SwBaseType]):
    """
    Template class for SwBaseType elements.
    """

    def __init__(
        self,
        element_name: str,
        bit_size: int | None = None,
        encoding: ar_enum.BaseTypeEncoding | str | None = None,
        native_declaration: str | None = None,
        *,
        category: str = "FIXED_LENGTH",
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.BASE_TYPE, namespace_name=namespace_name
        )
        self.category = category
        self.bit_size = bit_size
        self.encoding = encoding
        self.native_declaration = native_declaration

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.SwBaseType:
        """Factory method for SwBaseType."""
        return ar_element.SwBaseType(
            name=self.element_name,
            category=self.category,
            size=self.bit_size,
            encoding=self.encoding,
            native_declaration=self.native_declaration,
        )


class DataConstraintInternalTemplate(ar_template.ElementTemplate[ar_element.DataConstraint]):
    """
    Template class for internal DataConstraint elements.
    """

    def __init__(
        self,
        element_name: str,
        lower_limit: int | float,
        upper_limit: int | float,
        *,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.DATA_CONSTRAINT, namespace_name=namespace_name
        )
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.DataConstraint:
        """Factory method for DataConstraint."""
        return ar_element.DataConstraint.make_internal(
            self.element_name, self.lower_limit, self.upper_limit
        )


class CompuMethodEnumTemplate(ar_template.ElementTemplate[ar_element.CompuMethod]):
    """
    Template class for TEXTTABLE CompuMethod elements.
    """

    def __init__(
        self,
        element_name: str,
        value_table: list[str] | list[tuple],
        *,
        desc: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.COMPU_METHOD, namespace_name=namespace_name
        )
        self.category = "TEXTTABLE"
        self.value_table = value_table
        self.desc = desc

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.CompuMethod:
        """Factory method for CompuMethod."""
        computation = ar_element.Computation.make_value_table(self.value_table)
        return ar_element.CompuMethod(
            name=self.element_name,
            desc=self.desc,
            category=self.category,
            int_to_phys=computation,
        )


class ImplementationValueTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for VALUE ImplementationDataType referencing a SwBaseType.
    Intended for platform primitive types (with type_emitter='Platform_Types.h').
    """

    def __init__(
        self,
        element_name: str,
        base_type: ar_template.ElementTemplate[ar_element.SwBaseType],
        data_constraint: ar_template.ElementTemplate[ar_element.DataConstraint] | None = None,
        compu_method: ar_template.ElementTemplate[ar_element.CompuMethod] | None = None,
        *,
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        type_emitter: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.category = "VALUE"
        self.desc = desc
        self.base_type = base_type
        self.data_constraint = data_constraint
        self.compu_method = compu_method
        self.calibration_access = calibration_access
        self.type_emitter = type_emitter

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for VALUE ImplementationDataType."""
        base_type_ref = workspace.apply(self.base_type).ref()
        data_constraint_ref = (
            None if self.data_constraint is None else workspace.apply(self.data_constraint).ref()
        )
        compu_method_ref = (
            None if self.compu_method is None else workspace.apply(self.compu_method).ref()
        )
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            base_type_ref=base_type_ref,
            compu_method_ref=compu_method_ref,
            data_constraint_ref=data_constraint_ref,
            calibration_access=self.calibration_access,
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category=self.category,
            sw_data_def_props=sw_data_def_props,
            type_emitter=self.type_emitter,
        )


class ImplementationPointerTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for DATA_REFERENCE ImplementationDataType (e.g. VoidPtr, ConstVoidPtr).
    """

    def __init__(
        self,
        element_name: str,
        target_base_type: ar_template.ElementTemplate[ar_element.SwBaseType],
        *,
        is_const: bool = False,
        type_emitter: str | None = None,
        desc: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.target_base_type = target_base_type
        self.is_const = is_const
        self.type_emitter = type_emitter
        self.desc = desc

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for DATA_REFERENCE ImplementationDataType."""
        target_props = ar_element.SwDataDefPropsConditional(
            base_type_ref=workspace.apply(self.target_base_type).ref(),
            impl_policy=ar_enum.SwImplPolicy.CONST if self.is_const else None,
        )
        ptr_props = ar_element.SwPointerTargetProps(
            target_category="VALUE",
            sw_data_def_props=target_props,
        )
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            ptr_target_props=ptr_props,
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="DATA_REFERENCE",
            sw_data_def_props=sw_data_def_props,
            type_emitter=self.type_emitter,
        )


class ImplementationTypeRefTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for TYPE_REFERENCE ImplementationDataType referencing another
    ImplementationDataType (conforming to [SWS_Rte_06711]), with optional range
    DataConstraint and invalid value.
    """

    def __init__(
        self,
        element_name: str,
        referenced_type: ar_template.ElementTemplate[ar_element.ImplementationDataType],
        *,
        lower_limit: int | float | None = None,
        upper_limit: int | float | None = None,
        invalid_value: int | float | None = None,
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        data_constraint_suffix: str = "_DataConstr",
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.referenced_type = referenced_type
        self.data_constraint: DataConstraintInternalTemplate | None = None
        if lower_limit is not None and upper_limit is not None:
            self.data_constraint = DataConstraintInternalTemplate(
                element_name + data_constraint_suffix,
                lower_limit,
                upper_limit,
                namespace_name=namespace_name,
            )
        self.invalid_value = invalid_value
        self.desc = desc
        self.calibration_access = calibration_access

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for TYPE_REFERENCE ImplementationDataType."""
        impl_type_ref = workspace.apply(self.referenced_type).ref()
        data_constraint_ref = (
            None if self.data_constraint is None else workspace.apply(self.data_constraint).ref()
        )
        invalid_spec = (
            None
            if self.invalid_value is None
            else ar_element.ValueSpecification.make_value(self.invalid_value)
        )
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref=impl_type_ref,
            data_constraint_ref=data_constraint_ref,
            invalid_value=invalid_spec,
            calibration_access=self.calibration_access,
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="TYPE_REFERENCE",
            sw_data_def_props=sw_data_def_props,
        )


class ImplementationEnumDataTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for enumeration ImplementationDataType using TYPE_REFERENCE
    to a platform integer ImplementationDataType (e.g. uint8) per [SWS_Rte_06711].
    """

    def __init__(
        self,
        element_name: str,
        referenced_type: ar_template.ElementTemplate[ar_element.ImplementationDataType],
        value_table: list[str] | list[tuple],
        *,
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        data_constraint_suffix: str = "_DataConstr",
        compu_method_suffix: str = "",
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.referenced_type = referenced_type
        self.data_constraint = DataConstraintInternalTemplate(
            element_name + data_constraint_suffix,
            0,
            len(value_table) - 1,
            namespace_name=namespace_name,
        )
        self.compu_method = CompuMethodEnumTemplate(
            element_name + compu_method_suffix,
            value_table,
            namespace_name=namespace_name,
        )
        self.desc = desc
        self.calibration_access = calibration_access

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for enumeration ImplementationDataType."""
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref=workspace.apply(self.referenced_type).ref(),
            compu_method_ref=workspace.apply(self.compu_method).ref(),
            data_constraint_ref=workspace.apply(self.data_constraint).ref(),
            calibration_access=self.calibration_access,
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="TYPE_REFERENCE",
            sw_data_def_props=sw_data_def_props,
        )


class ImplementationArrayTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for 1D fixed-size ARRAY ImplementationDataType.
    """

    def __init__(
        self,
        element_name: str,
        element_type: ar_template.ElementTemplate[ar_element.ImplementationDataType],
        array_size: int,
        *,
        sub_element_name: str = "Element",
        desc: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.element_type = element_type
        self.array_size = array_size
        self.sub_element_name = sub_element_name
        self.desc = desc

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for ARRAY ImplementationDataType."""
        sub_elem = ar_element.ImplementationDataTypeElement(
            name=self.sub_element_name,
            category="TYPE_REFERENCE",
            array_size=self.array_size,
            array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=workspace.apply(self.element_type).ref(),
            ),
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="ARRAY",
            sub_elements=[sub_elem],
        )


class ImplementationStructTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for STRUCTURE ImplementationDataType.
    """

    def __init__(
        self,
        element_name: str,
        members: list[tuple[str, ar_template.ElementTemplate[ar_element.ImplementationDataType]]],
        *,
        desc: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            namespace_name=namespace_name,
        )
        self.members = list(members)
        self.desc = desc

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """Factory method for STRUCTURE ImplementationDataType."""
        sub_elements = [
            ar_element.ImplementationDataTypeElement(
                name=member_name,
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(
                    impl_data_type_ref=workspace.apply(member_type).ref(),
                ),
            )
            for member_name, member_type in self.members
        ]
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="STRUCTURE",
            sub_elements=sub_elements,
        )


class ModeDeclarationGroupTemplate(ar_template.ElementTemplate[ar_element.ModeDeclarationGroup]):
    """
    Template class for ModeDeclarationGroup elements.
    """

    def __init__(
        self,
        element_name: str,
        mode_declarations: list[str],
        initial_mode_name: str | None = None,
        *,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.MODE_DECLARATION, namespace_name=namespace_name
        )
        self.mode_declarations = list(mode_declarations)
        self.initial_mode_name = initial_mode_name

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ModeDeclarationGroup:
        """Factory method for ModeDeclarationGroup."""
        initial_mode_ref = (
            None
            if self.initial_mode_name is None
            else f"{self.ref(workspace)}/{self.initial_mode_name}"
        )
        return ar_element.ModeDeclarationGroup(
            name=self.element_name,
            mode_declarations=self.mode_declarations,
            initial_mode_ref=initial_mode_ref,
        )


class ModeSwitchInterfaceTemplate(ar_template.ElementTemplate[ar_element.ModeSwitchInterface]):
    """
    Template class for ModeSwitchInterface elements.
    """

    def __init__(
        self,
        element_name: str,
        mode_declaration_group: ModeDeclarationGroupTemplate,
        mode_group_name: str,
        *,
        is_service: bool = False,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.PORT_INTERFACE, namespace_name=namespace_name
        )
        self.mode_group_name = mode_group_name
        self.mode_declaration_group = mode_declaration_group
        self.is_service = is_service

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ModeSwitchInterface:
        """Factory method for ModeSwitchInterface."""
        mode_group = workspace.apply(self.mode_declaration_group)
        elem = ar_element.ModeSwitchInterface(self.element_name, is_service=self.is_service)
        elem.create_mode_group(self.mode_group_name, mode_group.ref())
        return elem


class SenderReceiverInterfaceTemplate(ar_template.ElementTemplate[ar_element.SenderReceiverInterface]):
    """
    Single-element SenderReceiverInterface template.
    If data_element_name is omitted and element_name ends with '_I', the suffix is stripped.
    """

    def __init__(
        self,
        element_name: str,
        data_element_template: ar_template.ElementTemplate[
            ar_element.ImplementationDataType | ar_element.ApplicationDataType
        ],
        *,
        data_element_name: str | None = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.PORT_INTERFACE, namespace_name=namespace_name
        )
        self.data_element_template = data_element_template
        self.data_element_name = data_element_name

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.SenderReceiverInterface:
        """Factory method for SenderReceiverInterface."""
        elem_type = workspace.apply(self.data_element_template)
        port_interface = ar_element.SenderReceiverInterface(self.element_name)
        elem_name = self.data_element_name
        if elem_name is None:
            elem_name = self.element_name[:-2] if self.element_name.endswith("_I") else self.element_name
        port_interface.create_data_element(elem_name, type_ref=elem_type.ref())
        return port_interface


class ParameterInterfaceTemplate(ar_template.ElementTemplate[ar_element.ParameterInterface]):
    """
    Single-parameter ParameterInterface template.
    """

    def __init__(
        self,
        element_name: str,
        parameter_type: ar_template.ElementTemplate[
            ar_element.ImplementationDataType | ar_element.ApplicationDataType
        ],
        *,
        parameter_name: str,
        init_value: Any = None,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.PORT_INTERFACE, namespace_name=namespace_name
        )
        self.parameter_type = parameter_type
        self.parameter_name = parameter_name
        self.init_value = init_value

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ParameterInterface:
        """Factory method for ParameterInterface."""
        param_type = workspace.apply(self.parameter_type)
        init_spec = (
            None
            if self.init_value is None
            else ar_element.ValueSpecification.make_value(self.init_value)
        )
        param = ar_element.ParameterDataPrototype(
            self.parameter_name,
            type_ref=param_type.ref(),
            init_value=init_spec,
        )
        return ar_element.ParameterInterface(self.element_name, parameters=[param])


class SwcImplementationTemplate(ar_template.ElementTemplate[ar_element.SwcImplementation]):
    """
    Template class for SwcImplementation elements.
    """

    def __init__(
        self,
        element_name: str,
        component_type: ar_template.ElementTemplate[ar_element.AtomicSoftwareComponentType],
        *,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.COMPONENT_TYPE, namespace_name=namespace_name
        )
        self.component_type = component_type

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.SwcImplementation:
        """Factory method for SwcImplementation."""
        swc_type = workspace.apply(self.component_type)
        assert swc_type.internal_behavior is not None
        return ar_element.SwcImplementation(
            self.element_name,
            behavior_ref=swc_type.internal_behavior.ref(),
        )


class ConstantTemplate(ar_template.ElementTemplate[ar_element.ConstantSpecification]):
    """
    Template class for ConstantSpecification elements.
    """

    def __init__(
        self,
        element_name: str,
        value: Any,
        *,
        namespace_name: str = ar_template.DEFAULT_NAMESPACE,
    ) -> None:
        super().__init__(
            element_name, ar_enum.PackageRole.CONSTANT, namespace_name=namespace_name
        )
        self.value = value

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ConstantSpecification:
        """Factory method for ConstantSpecification."""
        return ar_element.ConstantSpecification.make_constant(self.element_name, self.value)
