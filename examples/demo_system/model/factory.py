"""
Reusable AUTOSAR XML template factory classes for the demo_system model.
"""

from typing import Any, Callable
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.xml.template as ar_template
from autosar.xml.template import TemplateBase
import autosar.xml.workspace as ar_workspace


class SwBaseTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for SwBaseType elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        bit_size: int | None = None,
        encoding: ar_enum.BaseTypeEncoding | str | None = None,
        native_declaration: str | None = None,
        category: str = "FIXED_LENGTH",
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.BASE_TYPE)
        self.category = category
        self.bit_size = bit_size
        self.encoding = encoding
        self.native_declaration = native_declaration

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.SwBaseType:
        """Factory method for SwBaseType."""
        return ar_element.SwBaseType(
            name=self.element_name,
            category=self.category,
            size=self.bit_size,
            encoding=self.encoding,
            native_declaration=self.native_declaration,
        )


class DataConstraintInternalTemplate(ar_template.ElementTemplate):
    """
    Template class for internal DataConstraint elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        lower_limit: int | float,
        upper_limit: int | float,
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.DATA_CONSTRAINT)
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.DataConstraint:
        """Factory method for DataConstraint."""
        return ar_element.DataConstraint.make_internal(
            self.element_name, self.lower_limit, self.upper_limit
        )


class CompuMethodEnumTemplate(ar_template.ElementTemplate):
    """
    Template class for TEXTTABLE CompuMethod elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        value_table: list[str] | list[tuple],
        desc: str | None = None,
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.COMPU_METHOD)
        self.category = "TEXTTABLE"
        self.value_table = value_table
        self.desc = desc

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.CompuMethod:
        """Factory method for CompuMethod."""
        computation = ar_element.Computation.make_value_table(self.value_table)
        return ar_element.CompuMethod(
            name=self.element_name,
            desc=self.desc,
            category=self.category,
            int_to_phys=computation,
        )


class ImplementationValueTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for VALUE ImplementationDataType referencing a SwBaseType.
    Intended for platform primitive types (with type_emitter='Platform_Types.h').
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        base_type: ar_template.ElementTemplate,
        data_constraint: ar_template.ElementTemplate | None = None,
        compu_method: ar_template.ElementTemplate | None = None,
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        type_emitter: str | None = None,
    ) -> None:
        dependencies: list[TemplateBase] = [base_type]
        if data_constraint is not None:
            dependencies.append(data_constraint)
        if compu_method is not None:
            dependencies.append(compu_method)
        super().__init__(
            element_name, namespace_name, ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE, dependencies
        )
        self.category = "VALUE"
        self.desc = desc
        self.base_type = base_type
        self.data_constraint = data_constraint
        self.compu_method = compu_method
        self.calibration_access = calibration_access
        self.type_emitter = type_emitter

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for VALUE ImplementationDataType."""
        base_type_ref = self.base_type.ref(workspace)
        compu_method_ref = None if self.compu_method is None else self.compu_method.ref(workspace)
        data_constraint_ref = (
            None if self.data_constraint is None else self.data_constraint.ref(workspace)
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


class ImplementationPointerTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for DATA_REFERENCE ImplementationDataType (e.g. VoidPtr, ConstVoidPtr).
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        target_base_type: ar_template.ElementTemplate,
        is_const: bool = False,
        type_emitter: str | None = None,
        desc: str | None = None,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            [target_base_type],
        )
        self.target_base_type = target_base_type
        self.is_const = is_const
        self.type_emitter = type_emitter
        self.desc = desc

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for DATA_REFERENCE ImplementationDataType."""
        target_props = ar_element.SwDataDefPropsConditional(
            base_type_ref=self.target_base_type.ref(workspace),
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


class ImplementationTypeRefTemplate(ar_template.ElementTemplate):
    """
    Template class for TYPE_REFERENCE ImplementationDataType referencing another
    ImplementationDataType (conforming to [SWS_Rte_06711]), with optional range
    DataConstraint and invalid value.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        referenced_type: ar_template.ElementTemplate,
        lower_limit: int | float | None = None,
        upper_limit: int | float | None = None,
        invalid_value: int | float | None = None,
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        data_constraint_suffix: str = "_DataConstr",
    ) -> None:
        dependencies: list[TemplateBase] = [referenced_type]
        self.data_constraint: DataConstraintInternalTemplate | None = None
        if lower_limit is not None and upper_limit is not None:
            self.data_constraint = DataConstraintInternalTemplate(
                element_name + data_constraint_suffix,
                namespace_name,
                lower_limit,
                upper_limit,
            )
            dependencies.append(self.data_constraint)
        super().__init__(
            element_name, namespace_name, ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE, dependencies
        )
        self.referenced_type = referenced_type
        self.invalid_value = invalid_value
        self.desc = desc
        self.calibration_access = calibration_access

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for TYPE_REFERENCE ImplementationDataType."""
        impl_type_ref = self.referenced_type.ref(workspace)
        data_constraint_ref = (
            None if self.data_constraint is None else self.data_constraint.ref(workspace)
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


class ImplementationEnumDataTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for enumeration ImplementationDataType using TYPE_REFERENCE
    to a platform integer ImplementationDataType (e.g. uint8) per [SWS_Rte_06711].
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        referenced_type: ar_template.ElementTemplate,
        value_table: list[str] | list[tuple],
        desc: str | None = None,
        calibration_access: ar_enum.SwCalibrationAccess | None = None,
        data_constraint_suffix: str = "_DataConstr",
        compu_method_suffix: str = "",
    ) -> None:
        data_constraint = DataConstraintInternalTemplate(
            element_name + data_constraint_suffix, namespace_name, 0, len(value_table) - 1
        )
        compu_method = CompuMethodEnumTemplate(
            element_name + compu_method_suffix, namespace_name, value_table
        )
        dependencies: list[TemplateBase] = [referenced_type, data_constraint, compu_method]
        super().__init__(
            element_name, namespace_name, ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE, dependencies
        )
        self.referenced_type = referenced_type
        self.data_constraint = data_constraint
        self.compu_method = compu_method
        self.desc = desc
        self.calibration_access = calibration_access

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for enumeration ImplementationDataType."""
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref=self.referenced_type.ref(workspace),
            compu_method_ref=self.compu_method.ref(workspace),
            data_constraint_ref=self.data_constraint.ref(workspace),
            calibration_access=self.calibration_access,
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="TYPE_REFERENCE",
            sw_data_def_props=sw_data_def_props,
        )


class ImplementationArrayTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for 1D fixed-size ARRAY ImplementationDataType.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        element_type: ar_template.ElementTemplate,
        array_size: int,
        sub_element_name: str = "Element",
        desc: str | None = None,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE,
            [element_type],
        )
        self.element_type = element_type
        self.array_size = array_size
        self.sub_element_name = sub_element_name
        self.desc = desc

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for ARRAY ImplementationDataType."""
        sub_elem = ar_element.ImplementationDataTypeElement(
            name=self.sub_element_name,
            category="TYPE_REFERENCE",
            array_size=self.array_size,
            array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=self.element_type.ref(workspace),
            ),
        )
        return ar_element.ImplementationDataType(
            name=self.element_name,
            desc=self.desc,
            category="ARRAY",
            sub_elements=[sub_elem],
        )


class ImplementationStructTypeTemplate(ar_template.ElementTemplate):
    """
    Template class for STRUCTURE ImplementationDataType.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        members: list[tuple[str, ar_template.ElementTemplate]],
        desc: str | None = None,
    ) -> None:
        dependencies: list[TemplateBase] = list({m_type for _, m_type in members})
        super().__init__(
            element_name, namespace_name, ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE, dependencies
        )
        self.members = list(members)
        self.desc = desc

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ImplementationDataType:
        """Factory method for STRUCTURE ImplementationDataType."""
        sub_elements = [
            ar_element.ImplementationDataTypeElement(
                name=member_name,
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(
                    impl_data_type_ref=member_type.ref(workspace),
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


class ModeDeclarationGroupTemplate(ar_template.ElementTemplate):
    """
    Template class for ModeDeclarationGroup elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        mode_declarations: list[str],
        initial_mode_name: str | None = None,
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.MODE_DECLARATION)
        self.mode_declarations = list(mode_declarations)
        self.initial_mode_name = initial_mode_name

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ModeDeclarationGroup:
        """Factory method for ModeDeclarationGroup."""
        initial_mode_ref = None
        if self.initial_mode_name is not None:
            initial_mode_ref = "/".join([str(package.ref()), self.element_name, self.initial_mode_name])
        return ar_element.ModeDeclarationGroup(
            name=self.element_name,
            mode_declarations=self.mode_declarations,
            initial_mode_ref=initial_mode_ref,
        )


class ModeSwitchInterfaceTemplate(ar_template.ElementTemplate):
    """
    Template class for ModeSwitchInterface elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        mode_declaration_group: ModeDeclarationGroupTemplate,
        mode_group_name: str,
        is_service: bool = False,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.PORT_INTERFACE,
            [mode_declaration_group],
        )
        self.mode_group_name = mode_group_name
        self.mode_declaration_group = mode_declaration_group
        self.is_service = is_service

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ModeSwitchInterface:
        """Factory method for ModeSwitchInterface."""
        elem = ar_element.ModeSwitchInterface(self.element_name, is_service=self.is_service)
        elem.create_mode_group(self.mode_group_name, self.mode_declaration_group.ref(workspace))
        return elem


CreateFuncType = Callable[
    [ar_element.Package, ar_workspace.Workspace, dict[str, ar_element.ARElement] | None],
    ar_element.ARElement,
]


class GenericPortInterfaceTemplate(ar_template.ElementTemplate):
    """
    Generic PortInterface element template.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        create_func: CreateFuncType,
        depends: list[TemplateBase] | None = None,
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.PORT_INTERFACE, depends)
        self.create_func = create_func

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.PortInterface:
        """Factory method for PortInterface."""
        elem = self.create_func(package, workspace, dependencies, **kwargs)
        assert isinstance(elem, ar_element.PortInterface)
        return elem


class SenderReceiverInterfaceTemplate(ar_template.ElementTemplate):
    """
    Single-element SenderReceiverInterface template.
    If data_element_name is omitted and element_name ends with '_I', the suffix is stripped.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        data_element_template: ar_template.ElementTemplate,
        data_element_name: str | None = None,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.PORT_INTERFACE,
            [data_element_template],
        )
        self.data_element_template = data_element_template
        self.data_element_name = data_element_name

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.SenderReceiverInterface:
        """Factory method for SenderReceiverInterface."""
        assert dependencies is not None
        elem_type = dependencies[self.data_element_template.ref(workspace)]
        assert isinstance(elem_type, (ar_element.ImplementationDataType, ar_element.ApplicationDataType))
        port_interface = ar_element.SenderReceiverInterface(self.element_name)
        elem_name = self.data_element_name
        if elem_name is None:
            elem_name = self.element_name[:-2] if self.element_name.endswith("_I") else self.element_name
        port_interface.create_data_element(elem_name, type_ref=elem_type.ref())
        return port_interface


class ParameterInterfaceTemplate(ar_template.ElementTemplate):
    """
    Single-parameter ParameterInterface template.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        parameter_type: ar_template.ElementTemplate,
        parameter_name: str,
        init_value: Any = None,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.PORT_INTERFACE,
            [parameter_type],
        )
        self.parameter_type = parameter_type
        self.parameter_name = parameter_name
        self.init_value = init_value

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ParameterInterface:
        """Factory method for ParameterInterface."""
        assert dependencies is not None
        param_type = dependencies[self.parameter_type.ref(workspace)]
        assert isinstance(param_type, (ar_element.ImplementationDataType, ar_element.ApplicationDataType))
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


class GenericComponentTypeTemplate(ar_template.ElementTemplate):
    """
    Generic SwComponentType element template.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        create_func: CreateFuncType,
        depends: list[TemplateBase] | None = None,
        append_to_package: bool = False,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.COMPONENT_TYPE,
            depends,
            append_to_package,
        )
        self.create_func = create_func

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.SwComponentType:
        """Factory method for SwComponentType."""
        elem = self.create_func(package, workspace, dependencies, **kwargs)
        assert isinstance(elem, ar_element.SwComponentType)
        return elem


class SwcImplementationTemplate(ar_template.ElementTemplate):
    """
    Template class for SwcImplementation elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        component_type: ar_template.ElementTemplate,
    ) -> None:
        super().__init__(
            element_name,
            namespace_name,
            ar_enum.PackageRole.COMPONENT_TYPE,
            [component_type],
        )
        self.component_type = component_type

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.SwcImplementation:
        """Factory method for SwcImplementation."""
        assert dependencies is not None
        swc_type = dependencies[self.component_type.ref(workspace)]
        assert isinstance(swc_type, ar_element.AtomicSoftwareComponentType)
        assert swc_type.internal_behavior is not None
        return ar_element.SwcImplementation(
            self.element_name,
            behavior_ref=swc_type.internal_behavior.ref(),
        )


class ConstantTemplate(ar_template.ElementTemplate):
    """
    Template class for ConstantSpecification elements.
    """

    def __init__(
        self,
        element_name: str,
        namespace_name: str,
        value: Any,
    ) -> None:
        super().__init__(element_name, namespace_name, ar_enum.PackageRole.CONSTANT)
        self.value = value

    def create(
        self,
        package: ar_element.Package,
        workspace: ar_workspace.Workspace,
        dependencies: dict[str, ar_element.ARElement] | None,
        **kwargs,
    ) -> ar_element.ConstantSpecification:
        """Factory method for ConstantSpecification."""
        return ar_element.ConstantSpecification.make_constant(self.element_name, self.value)
