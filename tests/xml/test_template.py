"""Unit tests for template classes"""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
import autosar.xml.workspace as ar_workspace  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.template as ar_template  # noqa E402


class MyBaseTypeTemplate(ar_template.ElementTemplate[ar_element.SwBaseType]):
    """
    Template class for SwBaseType (for unit tests)
    """

    def __init__(self,
                 element_name: str,
                 namespace_name: str = ar_template.DEFAULT_NAMESPACE,
                 bit_size: int | None = None,
                 encoding: str | None = None,
                 native_declaration: str | None = None) -> None:
        super().__init__(element_name, ar_enum.PackageRole.BASE_TYPE, namespace_name=namespace_name)
        self.category = "FIXED_LENGTH"
        self.bit_size = bit_size
        self.encoding = encoding
        self.native_declaration = native_declaration

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.SwBaseType:
        """
        Template method
        """
        return ar_element.SwBaseType(name=self.element_name,
                                     category=self.category,
                                     size=self.bit_size,
                                     encoding=self.encoding,
                                     native_declaration=self.native_declaration)


class MyInternalDataConstraintTemplate(ar_template.ElementTemplate[ar_element.DataConstraint]):
    """
    Template class for DataConstraint (for unit tests)
    """

    def __init__(self,
                 element_name: str,
                 lower_limit: int | float,
                 upper_limit: int | float,
                 namespace_name: str = ar_template.DEFAULT_NAMESPACE) -> None:
        super().__init__(element_name, ar_enum.PackageRole.DATA_CONSTRAINT, namespace_name=namespace_name)
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.DataConstraint:
        """
        Create new internal data constraint
        """
        return ar_element.DataConstraint.make_internal(self.element_name, self.lower_limit, self.upper_limit)


class MyImplementationValueDataTypeTemplate(ar_template.ElementTemplate[ar_element.ImplementationDataType]):
    """
    Template class for value-based implementation data types (for unit tests)
    """

    def __init__(self,
                 element_name: str,
                 base_type: ar_template.ElementTemplate[ar_element.SwBaseType],
                 data_constraint: ar_template.ElementTemplate[ar_element.DataConstraint] | None = None,
                 *,
                 namespace_name: str = ar_template.DEFAULT_NAMESPACE,
                 desc: str | None = None,
                 calibration_access: ar_enum.SwCalibrationAccess = ar_enum.SwCalibrationAccess.NOT_ACCESSIBLE,
                 ) -> None:
        super().__init__(element_name, ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE, namespace_name=namespace_name)
        self.category = "VALUE"
        self.desc = desc
        self.base_type = base_type
        self.data_constraint = data_constraint
        self.calibration_access = calibration_access

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ImplementationDataType:
        """
        Template method
        """
        base_type_ref = workspace.apply(self.base_type).ref()
        data_constraint_ref = (
            workspace.apply(self.data_constraint).ref() if self.data_constraint is not None else None
        )
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type_ref,
                                                                 calibration_access=self.calibration_access,
                                                                 data_constraint_ref=data_constraint_ref)

        return ar_element.ImplementationDataType(name=self.element_name,
                                                 desc=self.desc,
                                                 category=self.category,
                                                 sw_data_def_props=sw_data_def_props)


class MyConstantTemplate(ar_template.ElementTemplate[ar_element.ConstantSpecification]):

    def __init__(self, element_name: str, value: int | float) -> None:
        super().__init__(element_name, ar_enum.PackageRole.CONSTANT)
        self.value = value

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.ConstantSpecification:
        return ar_element.ConstantSpecification.make_constant(self.element_name, self.value)


class MySenderReceiverInterfaceTemplate(ar_template.ElementTemplate[ar_element.SenderReceiverInterface]):

    def __init__(self,
                 element_name: str,
                 data_type: ar_template.ElementTemplate[ar_element.ImplementationDataType],
                 data_element_name: str = "Value") -> None:
        super().__init__(element_name, ar_enum.PackageRole.PORT_INTERFACE)
        self.data_type = data_type
        self.data_element_name = data_element_name

    def create(self, workspace: ar_workspace.Workspace) -> ar_element.SenderReceiverInterface:
        impl_type = workspace.apply(self.data_type)
        port_if = ar_element.SenderReceiverInterface(self.element_name)
        port_if.create_data_element(self.data_element_name, type_ref=impl_type.ref())
        return port_if


def make_test_workspace() -> ar_workspace.Workspace:
    workspace = ar_workspace.Workspace()
    workspace.create_namespace("AUTOSAR_Platform", package_map={
        "BaseType": "BaseTypes",
        "ImplementationDataType": "ImplementationDataTypes",
        "CompuMethod": "CompuMethods",
        "DataConstraint": "DataConstrs",
    })
    workspace.create_namespace("Default", package_map={
        "BaseType": "/DataTypes/BaseTypes",
        "ImplementationDataType": "/DataTypes/ImplementationDataTypes",
        "CompuMethod": "/DataTypes/CompuMethods",
        "DataConstraint": "/DataTypes/DataConstrs",
        "Constant": "/Constants",
        "PortInterface": "/PortInterfaces",
        "ComponentType": "/ComponentTypes",
    }, base_ref="/")
    return workspace


class BaseTypeTemplateTests(unittest.TestCase):

    def test_create_uint8_base_type(self):
        uint8_template = MyBaseTypeTemplate("uint8", "AUTOSAR_Platform", 8, native_declaration="uint8")
        workspace = make_test_workspace()
        self.assertIsNone(workspace.find("/AUTOSAR_Platform/BaseTypes"))
        base_type = workspace.apply(uint8_template)
        self.assertIsNotNone(workspace.find("/AUTOSAR_Platform/BaseTypes"))
        self.assertIsInstance(base_type, ar_element.SwBaseType)
        self.assertEqual(base_type.name, "uint8")
        self.assertEqual(base_type.category, "FIXED_LENGTH")
        self.assertEqual(base_type.size, 8)
        self.assertEqual(base_type.native_declaration, "uint8")
        # Idempotent apply returns the exact same object
        self.assertIs(workspace.apply(uint8_template), base_type)

    def test_create_sint8_base_type(self):
        sint8_template = MyBaseTypeTemplate("sint8", "AUTOSAR_Platform", 8, "2C", "sint8")
        workspace = make_test_workspace()
        base_type = workspace.apply(sint8_template)
        self.assertEqual(base_type.name, "sint8")
        self.assertEqual(base_type.category, "FIXED_LENGTH")
        self.assertEqual(base_type.size, 8)
        self.assertEqual(base_type.encoding, "2C")
        self.assertEqual(base_type.native_declaration, "sint8")

    def test_default_namespace_and_package_helper(self):
        u16_template = MyBaseTypeTemplate("uint16", bit_size=16)
        workspace = make_test_workspace()
        self.assertEqual(u16_template.namespace_name, "Default")
        self.assertEqual(u16_template.ref(workspace), "/DataTypes/BaseTypes/uint16")
        pkg = u16_template.package(workspace)
        self.assertEqual(str(pkg.ref()), "/DataTypes/BaseTypes")
        elem = workspace.apply(u16_template)
        self.assertIs(pkg.find("uint16"), elem)


class ImplementationDataTypeTemplateTests(unittest.TestCase):

    def test_on_demand_dependencies(self):
        uint8_base_type = MyBaseTypeTemplate("uint8", "AUTOSAR_Platform", 8, native_declaration="uint8")
        uint8_constraint = MyInternalDataConstraintTemplate("uint8_DataConstr", 0, 255, "AUTOSAR_Platform")
        uint8_impl_template = MyImplementationValueDataTypeTemplate("uint8",
                                                                    uint8_base_type,
                                                                    uint8_constraint,
                                                                    namespace_name="AUTOSAR_Platform")
        workspace = make_test_workspace()
        impl_type = workspace.apply(uint8_impl_template)
        self.assertEqual(impl_type.name, "uint8")
        self.assertEqual(impl_type.category, "VALUE")
        self.assertIsNotNone(workspace.find("/AUTOSAR_Platform/BaseTypes/uint8"))
        data_constraint = workspace.find("/AUTOSAR_Platform/DataConstrs/uint8_DataConstr")
        assert isinstance(data_constraint, ar_element.DataConstraint)
        rule = data_constraint.rules[0]
        assert rule.internal is not None
        self.assertEqual(rule.internal.lower_limit, 0)
        self.assertEqual(rule.internal.upper_limit, 255)

    def test_element_template_decorator(self):
        uint8_base = MyBaseTypeTemplate("uint8", "AUTOSAR_Platform", 8)
        uint8_impl = MyImplementationValueDataTypeTemplate("uint8", uint8_base, namespace_name="AUTOSAR_Platform")

        @ar_template.element_template(ar_enum.PackageRole.PORT_INTERFACE)
        def Speed_I(workspace: ar_workspace.Workspace) -> ar_element.SenderReceiverInterface:
            t = workspace.apply(uint8_impl)
            port_if = ar_element.SenderReceiverInterface("Speed_I")
            port_if.create_data_element("Speed", type_ref=t.ref())
            return port_if

        @ar_template.element_template(ar_enum.PackageRole.CONSTANT, name="CustomConst")
        def make_const(_workspace: ar_workspace.Workspace) -> ar_element.ConstantSpecification:
            return ar_element.ConstantSpecification.make_constant("CustomConst", 42)

        workspace = make_test_workspace()
        speed_if = workspace.apply(Speed_I)
        self.assertIsInstance(speed_if, ar_element.SenderReceiverInterface)
        self.assertEqual(str(speed_if.ref()), "/PortInterfaces/Speed_I")
        const_elem = workspace.apply(make_const)
        self.assertIsInstance(const_elem, ar_element.ConstantSpecification)
        self.assertEqual(str(const_elem.ref()), "/Constants/CustomConst")

    def test_generic_template_with_kwargs_and_error_cases(self):
        class MultiplierTemplate(ar_template.GenericTemplate[int]):
            def apply(self, workspace: ar_workspace.Workspace, **kwargs) -> int:
                return int(kwargs["value"]) * 2

        workspace = make_test_workspace()
        self.assertEqual(workspace.apply(MultiplierTemplate(), value=21), 42)

        uint8_base = MyBaseTypeTemplate("uint8", "AUTOSAR_Platform", 8)
        with self.assertRaises(TypeError):
            workspace.apply(uint8_base, unexpected=True)  # type: ignore[call-overload]

        class BadNoneTemplate(ar_template.ElementTemplate[ar_element.SwBaseType]):
            def __init__(self) -> None:
                super().__init__("Bad", ar_enum.PackageRole.BASE_TYPE)

            def create(self, workspace: ar_workspace.Workspace) -> ar_element.SwBaseType:
                return None  # type: ignore[return-value]

        with self.assertRaises(TypeError):
            workspace.apply(BadNoneTemplate())


class SwComponentAndPortTemplateTests(unittest.TestCase):

    def setUp(self) -> None:
        self.uint16_base = MyBaseTypeTemplate("uint16", "AUTOSAR_Platform", 16)
        self.uint16_impl = MyImplementationValueDataTypeTemplate(
            "uint16", self.uint16_base, namespace_name="AUTOSAR_Platform"
        )
        self.speed_if = MySenderReceiverInterfaceTemplate("Speed_I", self.uint16_impl, "Speed")
        self.speed_iv = MyConstantTemplate("Speed_IV", 0)
        self.alt_iv = MyConstantTemplate("Speed_Alt_IV", 99)
        self.speed_signal = ar_template.SignalTemplate(
            "Speed",
            self.speed_if,
            self.speed_iv,
            alive_timeout=10,
            enable_update=False,
            uses_end_to_end_protection=False,
            handle_never_received=False,
        )

    def test_swc_template_decorator_and_ports(self):
        @ar_template.swc_template(ports=[self.speed_signal.Send])
        def SensorSwc(
            swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            behavior = swc.create_internal_behavior()
            behavior.create_runnable("SensorSwc_Run")

        @ar_template.swc_template(
            ports=[
                self.speed_signal.Receive.with_options(
                    com_spec={"alive_timeout": 30},
                    allow_unconnected=True,
                ),
            ]
        )
        def ConsumerSwc(
            swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            behavior = swc.create_internal_behavior()
            behavior.create_runnable("ConsumerSwc_Run")

        @ar_template.composition_swc_template(
            ports=[
                self.speed_signal.Receive.with_options(
                    com_spec={"uses_end_to_end_protection": False},
                    replace_com_spec=True,
                ),
                self.speed_signal.Send.with_options(name="SpeedOut"),
            ]
        )
        def TopComposition(
            swc: ar_element.CompositionSwComponentType,
            workspace: ar_workspace.Workspace,
        ) -> None:
            swc.create_component_prototype(workspace.apply(SensorSwc))
            swc.create_component_prototype(workspace.apply(ConsumerSwc))
            swc.create_connector("SensorSwc/Speed", "ConsumerSwc/Speed", workspace)

        workspace = make_test_workspace()
        comp = workspace.apply(TopComposition)
        self.assertIsInstance(comp, ar_element.CompositionSwComponentType)
        self.assertEqual(str(comp.ref()), "/ComponentTypes/TopComposition")

        sensor = workspace.apply(SensorSwc)
        self.assertIsInstance(sensor, ar_element.ApplicationSoftwareComponentType)
        self.assertIsNotNone(sensor.internal_behavior)
        p_port = sensor.find("Speed")
        assert isinstance(p_port, ar_element.ProvidePortPrototype)
        self.assertEqual(len(p_port.com_spec), 1)
        p_spec = p_port.com_spec[0]
        assert isinstance(p_spec, ar_element.NonqueuedSenderComSpec)
        assert isinstance(p_spec.init_value, ar_element.ConstantReference)
        self.assertEqual(str(p_spec.init_value.constant_ref), "/Constants/Speed_IV")

        consumer = workspace.apply(ConsumerSwc)
        r_port = consumer.find("Speed")
        assert isinstance(r_port, ar_element.RequirePortPrototype)
        self.assertTrue(r_port.allow_unconnected)
        r_spec = r_port.com_spec[0]
        assert isinstance(r_spec, ar_element.NonqueuedReceiverComSpec)
        self.assertEqual(r_spec.alive_timeout, 30)
        self.assertFalse(r_spec.enable_update)

        # Verify default com_spec on SignalTemplate was not mutated
        assert self.speed_signal.require_com_spec is not None
        self.assertEqual(self.speed_signal.require_com_spec["alive_timeout"], 10)

        # Verify replace_com_spec omitted alive_timeout/enable_update while keeping init_value
        comp_r_port = comp.find("Speed")
        assert isinstance(comp_r_port, ar_element.RequirePortPrototype)
        comp_r_spec = comp_r_port.com_spec[0]
        assert isinstance(comp_r_spec, ar_element.NonqueuedReceiverComSpec)
        self.assertIsNone(comp_r_spec.alive_timeout)
        self.assertIsNone(comp_r_spec.enable_update)
        self.assertFalse(comp_r_spec.uses_end_to_end_protection)
        assert isinstance(comp_r_spec.init_value, ar_element.ConstantReference)
        self.assertEqual(str(comp_r_spec.init_value.constant_ref), "/Constants/Speed_IV")

        # Verify renamed provide port
        self.assertIsInstance(comp.find("SpeedOut"), ar_element.ProvidePortPrototype)

    def test_swc_subclass_and_custom_component_class(self):
        class MyAppSwc(ar_template.ApplicationSwcTemplate):
            def populate(
                self,
                swc: ar_element.ApplicationSoftwareComponentType,
                workspace: ar_workspace.Workspace,
            ) -> None:
                self.port.receive(swc, com_spec={"init_value": self.alt_iv, "alive_timeout": None})

            def __init__(
                self,
                port: ar_template.SignalTemplate,
                alt_iv: ar_template.ElementTemplate[ar_element.ConstantSpecification],
            ) -> None:
                super().__init__("MyAppSwc")
                self.port = port
                self.alt_iv = alt_iv

        @ar_template.swc_template(component_class=ar_element.ServiceSwComponentType)
        def EcuMService(
            swc: ar_element.ServiceSwComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            swc.create_internal_behavior()

        workspace = make_test_workspace()
        app_swc = workspace.apply(MyAppSwc(self.speed_signal, self.alt_iv))
        self.assertIsInstance(app_swc, ar_element.ApplicationSoftwareComponentType)
        r_port = app_swc.find("Speed")
        assert isinstance(r_port, ar_element.RequirePortPrototype)
        r_spec = r_port.com_spec[0]
        assert isinstance(r_spec, ar_element.NonqueuedReceiverComSpec)
        self.assertIsNone(r_spec.alive_timeout)
        assert isinstance(r_spec.init_value, ar_element.ConstantReference)
        self.assertEqual(str(r_spec.init_value.constant_ref), "/Constants/Speed_Alt_IV")

        service_swc = workspace.apply(EcuMService)
        self.assertIsInstance(service_swc, ar_element.ServiceSwComponentType)
        self.assertIsNotNone(service_swc.internal_behavior)

    def test_swc_populate_failure_rolls_back_package(self):
        @ar_template.swc_template
        def BrokenSwc(
            swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            raise ValueError("Simulated population error")

        workspace = make_test_workspace()
        with self.assertRaises(ValueError):
            workspace.apply(BrokenSwc)
        self.assertIsNone(workspace.find("/ComponentTypes/BrokenSwc"))

    def test_apply_ports_and_detached_swc_error(self):
        workspace = make_test_workspace()
        detached = ar_element.ApplicationSoftwareComponentType("Detached")
        with self.assertRaises(RuntimeError):
            self.speed_signal.send(detached)

        # Explicit workspace works even when swc is detached
        applied = ar_template.apply_ports(
            detached,
            [self.speed_signal.Send.with_options(com_spec={"init_value": None})],
            workspace=workspace,
        )
        self.assertEqual(len(applied), 1)
        p_port = applied[0]
        assert isinstance(p_port, ar_element.ProvidePortPrototype)
        self.assertEqual(len(p_port.com_spec), 0)

    def test_depends_side_effect_templates(self):
        side_effect_const = MyConstantTemplate("SideEffect_IV", 7)

        @ar_template.swc_template(depends=[side_effect_const])
        def MainSwc(
            swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            swc.create_internal_behavior()

        workspace = make_test_workspace()
        workspace.apply(MainSwc)
        self.assertIsNotNone(workspace.find("/Constants/SideEffect_IV"))

    def test_port_api_options_on_swc_template(self):
        @ar_template.swc_template(
            ports=[
                self.speed_signal.Receive.with_options(
                    com_spec={"alive_timeout": 20}
                ).with_options(enable_take_address=True, indirect_api=False),
                self.speed_signal.Send.with_options(
                    name="SpeedOut",
                    api_options=ar_template.PortApiOptions(indirect_api=True),
                ),
            ]
        )
        def ApiOptionSwc(
            swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            behavior = swc.create_internal_behavior()
            behavior.create_runnable("ApiOptionSwc_Run")

        @ar_template.swc_template(
            ports=[self.speed_signal.Receive.with_options(enable_take_address=True)]
        )
        def StubSwc(
            _swc: ar_element.ApplicationSoftwareComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            pass

        @ar_template.composition_swc_template(
            ports=[self.speed_signal.Receive.with_options(enable_take_address=True)]
        )
        def InvalidCompSwc(
            _swc: ar_element.CompositionSwComponentType,
            _workspace: ar_workspace.Workspace,
        ) -> None:
            pass

        workspace = make_test_workspace()
        swc = workspace.apply(ApiOptionSwc)
        assert swc.internal_behavior is not None
        opts_by_port = swc.internal_behavior.port_api_option
        self.assertEqual(len(opts_by_port), 2)
        speed_opt = opts_by_port["Speed"]
        self.assertTrue(speed_opt.enable_take_address)
        self.assertFalse(speed_opt.indirect_api)
        out_opt = opts_by_port["SpeedOut"]
        self.assertIsNone(out_opt.enable_take_address)
        self.assertTrue(out_opt.indirect_api)

        # StubSwc auto-creates internal_behavior for PortApiOptions
        stub = workspace.apply(StubSwc)
        assert stub.internal_behavior is not None
        self.assertEqual(len(stub.internal_behavior.port_api_option), 1)
        self.assertTrue(stub.internal_behavior.port_api_option["Speed"].enable_take_address)

        # CompositionSwComponentType rejects PortApiOptions and rolls back
        with self.assertRaises(TypeError):
            workspace.apply(InvalidCompSwc)
        self.assertIsNone(workspace.find("/ComponentTypes/InvalidCompSwc"))


if __name__ == '__main__':
    unittest.main()
