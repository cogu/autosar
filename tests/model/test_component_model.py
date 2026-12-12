"""Unit tests for value_evaluator and ComponentModel (Phase 3)."""

# pylint: disable=missing-class-docstring, missing-function-docstring, too-many-lines
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))

from autosar.xml import Workspace  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.model.element as rte_element  # noqa E402
from autosar.model import (  # noqa E402
    ComponentModel,
    ImplementationModel,
    ModelValidationError,
)
from autosar.model.value_evaluator import (  # noqa E402
    extract_bitfield_metrics,
    extract_closed_limits,
    extract_scalar_value,
    format_c_literal,
    get_literal_suffix,
    is_valid_c_identifier,
    phys_to_internal,
)


def _make_base_workspace() -> tuple[
    Workspace,
    dict[str, ar_element.Package],
    dict[str, ar_element.ImplementationDataType],
]:
    """Create a workspace with standard AUTOSAR Platform scalar types."""
    ws = Workspace()
    pkgs = dict(zip(
        [
            "BaseTypes",
            "ImplementationDataTypes",
            "ApplicationDataTypes",
            "CompuMethods",
            "DataConstrs",
            "DataTypeMappingSets",
            "ModeDeclarationGroups",
            "PortInterfaces",
            "ComponentTypes",
        ],
        ws.make_packages(
            "DataTypes/BaseTypes",
            "DataTypes/ImplementationDataTypes",
            "DataTypes/ApplicationDataTypes",
            "DataTypes/CompuMethods",
            "DataTypes/DataConstrs",
            "DataTypes/DataTypeMappingSets",
            "ModeDeclarationGroups",
            "PortInterfaces",
            "ComponentTypes",
        ),
    ))
    specs = [
        ("boolean", 8, "BOOLEAN"),
        ("uint8", 8, "NONE"),
        ("uint16", 16, "NONE"),
        ("uint32", 32, "NONE"),
        ("uint64", 64, "NONE"),
        ("sint8", 8, "2C"),
        ("sint16", 16, "2C"),
        ("sint32", 32, "2C"),
        ("sint64", 64, "2C"),
        ("float32", 32, "IEEE754"),
        ("float64", 64, "IEEE754"),
    ]
    platform: dict[str, ar_element.ImplementationDataType] = {}
    for name, bits, encoding in specs:
        base_t = ar_element.SwBaseType(name, size=bits, encoding=encoding)
        pkgs["BaseTypes"].append(base_t)
        impl_t = ar_element.ImplementationDataType(
            name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_t.ref()),
            type_emitter="Platform_Types.h",
        )
        pkgs["ImplementationDataTypes"].append(impl_t)
        platform[name] = impl_t
    return ws, pkgs, platform


class TestValueEvaluator(unittest.TestCase):

    def test_is_valid_c_identifier(self):
        self.assertTrue(is_valid_c_identifier("FOO"))
        self.assertTrue(is_valid_c_identifier("_bar_123"))
        self.assertFalse(is_valid_c_identifier(""))
        self.assertFalse(is_valid_c_identifier("123abc"))
        self.assertFalse(is_valid_c_identifier("bad-name"))
        self.assertFalse(is_valid_c_identifier("has space"))

    def test_literal_suffixes_sws_rte_03619(self):
        ws, _, platform = _make_base_workspace()
        impl_model = ImplementationModel(ws)
        expected = {
            "boolean": "",
            "uint8": "U",
            "uint16": "U",
            "uint32": "UL",
            "uint64": "ULL",
            "sint8": "",
            "sint16": "",
            "sint32": "L",
            "sint64": "LL",
            "float32": "F",
            "float64": "",
        }
        for name, exp_suffix in expected.items():
            resolved = impl_model.create_from_element(platform[name])
            self.assertEqual(get_literal_suffix(resolved), exp_suffix, msg=name)
        self.assertEqual(get_literal_suffix(None), "")

    def test_format_c_literal(self):
        self.assertEqual(format_c_literal(5, "U"), "5U")
        self.assertEqual(format_c_literal(100, "UL"), "100UL")
        self.assertEqual(format_c_literal(3, "F"), "3.0F")
        self.assertEqual(format_c_literal(12.0, "U"), "12U")
        self.assertEqual(format_c_literal(-40, "L"), "-40L")
        self.assertEqual(format_c_literal(-40, "L", parenthesize_negative=True), "(-40L)")
        self.assertEqual(format_c_literal(True, "U"), "1U")

    def test_phys_to_internal_conversions(self):
        # IDENTICAL / None
        self.assertEqual(phys_to_internal(42, None), 42)
        cm_ident = ar_element.CompuMethod("CM_Ident", category="IDENTICAL")
        self.assertEqual(phys_to_internal(42, cm_ident), 42)

        # Explicit phys_to_int: internal = (2 * phys + 80) / 1
        cm_p2i = ar_element.CompuMethod(
            "CM_P2I",
            category="LINEAR",
            phys_to_int=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuRational((80, 2), (1,)))]
            ),
        )
        self.assertEqual(phys_to_internal(-40, cm_p2i), 0)
        self.assertEqual(phys_to_internal(85, cm_p2i), 250)

        # Inverted linear int_to_phys: phys = (-40 + 0.5 * x) / 1 => x = (phys + 40) / 0.5
        cm_i2p = ar_element.CompuMethod(
            "CM_I2P",
            category="LINEAR",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuRational((-40, 0.5), (1,)))]
            ),
        )
        self.assertEqual(phys_to_internal(-40, cm_i2p), 0)
        self.assertEqual(phys_to_internal(87.5, cm_i2p), 255)

        # TEXTTABLE label lookup
        cm_tt = ar_element.CompuMethod(
            "CM_TT",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(ar_element.CompuConst("OFF"), lower_limit=0, upper_limit=0),
                    ar_element.CompuScale(ar_element.CompuConst("ON"), lower_limit=1, upper_limit=1),
                ]
            ),
        )
        self.assertEqual(phys_to_internal("ON", cm_tt), 1)
        with self.assertRaises(ModelValidationError):
            phys_to_internal("UNKNOWN", cm_tt)

        # Non-linear int_to_phys cannot be inverted
        cm_nonlin = ar_element.CompuMethod(
            "CM_Quad",
            category="RAT_FUNC",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuRational((0, 1, 2), (1,)))]
            ),
        )
        with self.assertRaises(ModelValidationError):
            phys_to_internal(10, cm_nonlin)

    def test_extract_closed_limits_open_and_closed(self):
        ws, _, platform = _make_base_workspace()
        impl_model = ImplementationModel(ws)
        u8_type = impl_model.create_from_element(platform["uint8"])
        f32_type = impl_model.create_from_element(platform["float32"])

        # Open physical interval (-40, 85) with phys = -40 + 0.5 * x -> internal (0, 250) -> closed [1, 249]
        cm = ar_element.CompuMethod(
            "CM_Temp",
            category="LINEAR",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuRational((-40, 0.5), (1,)))]
            ),
        )
        dc_open = ar_element.DataConstraint(
            "DC_Open",
            rules=[
                ar_element.DataConstraintRule(
                    physical=ar_element.PhysicalConstraint(
                        lower_limit=-40,
                        upper_limit=85,
                        lower_limit_type=ar_enum.IntervalType.OPEN,
                        upper_limit_type=ar_enum.IntervalType.OPEN,
                    )
                )
            ],
        )
        self.assertEqual(extract_closed_limits(dc_open, cm, u8_type), (1, 249))

        # Internal closed float constraint
        dc_float = ar_element.DataConstraint(
            "DC_Float",
            rules=[
                ar_element.DataConstraintRule(
                    internal=ar_element.InternalConstraint(lower_limit=-10.5, upper_limit=10.5)
                )
            ],
        )
        self.assertEqual(extract_closed_limits(dc_float, None, f32_type), (-10.5, 10.5))

    def test_extract_bitfield_metrics(self):
        self.assertEqual(extract_bitfield_metrics(0x01), (0, 1))
        self.assertEqual(extract_bitfield_metrics(0x06), (1, 2))
        self.assertEqual(extract_bitfield_metrics(0xF0), (4, 4))
        self.assertIsNone(extract_bitfield_metrics(0x00))
        self.assertIsNone(extract_bitfield_metrics(0x05))  # non-contiguous 0b0101
        self.assertIsNone(extract_bitfield_metrics(0xA0))  # non-contiguous 0b10100000

    def test_extract_scalar_value(self):
        ws, _, platform = _make_base_workspace()
        const_pkg = ws.make_packages("Constants")
        impl_model = ImplementationModel(ws)
        u8_type = impl_model.create_from_element(platform["uint8"])

        # NumericalValueSpecification
        self.assertEqual(
            extract_scalar_value(ar_element.NumericalValueSpecification(value=255), ws, impl_type=u8_type),
            255,
        )

        # TextValueSpecification via TEXTTABLE CompuMethod
        cm_tt = ar_element.CompuMethod(
            "CM_TT",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuConst("INVALID"), lower_limit=255, upper_limit=255)]
            ),
        )
        self.assertEqual(
            extract_scalar_value(ar_element.TextValueSpecification(value="INVALID"), ws, cm_tt, u8_type),
            255,
        )

        # ApplicationValueSpecification with physical-to-internal linear CompuMethod
        cm_lin = ar_element.CompuMethod(
            "CM_Lin",
            category="LINEAR",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuRational((-40, 0.5), (1,)))]
            ),
        )
        app_val = ar_element.ApplicationValueSpecification(
            sw_value_cont=ar_element.SwValueCont(sw_values_phys=ar_element.SwValues(values=[87.5]))
        )
        self.assertEqual(extract_scalar_value(app_val, ws, cm_lin, u8_type), 255)

        # ConstantReference
        cs = ar_element.ConstantSpecification("C_Inv", value=ar_element.NumericalValueSpecification(value=0xFE))
        const_pkg.append(cs)
        self.assertEqual(
            extract_scalar_value(ar_element.ConstantReference(cs.ref()), ws, impl_type=u8_type),
            0xFE,
        )


class TestComponentModelPortsAndTypes(unittest.TestCase):

    def test_all_six_interface_kinds_and_com_specs(self):
        ws, pkgs, platform = _make_base_workspace()

        # SenderReceiverInterface with queued + nonqueued elements
        sr_if = ar_element.SenderReceiverInterface(
            "SR_If",
            data_elements=[
                ar_element.VariableDataPrototype(
                    "Speed",
                    type_ref=platform["uint16"].ref(),
                    init_value=ar_element.NumericalValueSpecification(value=0),
                ),
                ar_element.VariableDataPrototype(
                    "EventCode",
                    type_ref=platform["uint8"].ref(),
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_policy=ar_enum.SwImplPolicy.QUEUED
                    ),
                ),
            ],
        )
        pkgs["PortInterfaces"].append(sr_if)

        # NvDataInterface
        nv_if = ar_element.NvDataInterface(
            "NV_If",
            data_elements=[ar_element.VariableDataPrototype("Odometer", type_ref=platform["uint32"].ref())],
        )
        pkgs["PortInterfaces"].append(nv_if)

        # ParameterInterface
        prm_if = ar_element.ParameterInterface(
            "PRM_If",
            parameters=[
                ar_element.ParameterDataPrototype(
                    "Gain",
                    type_ref=platform["float32"].ref(),
                    init_value=ar_element.NumericalValueSpecification(value=1.5),
                )
            ],
        )
        pkgs["PortInterfaces"].append(prm_if)

        # ClientServerInterface with arguments and ApplicationError
        err_range = ar_element.ApplicationError("E_OUT_OF_RANGE", error_code=10)
        cs_op = ar_element.ClientServerOperation(
            "Compute",
            arguments=[
                ar_element.ArgumentDataPrototype(
                    "input", direction=ar_enum.ArgumentDirection.IN, type_ref=platform["uint16"].ref()
                ),
                ar_element.ArgumentDataPrototype(
                    "result", direction=ar_enum.ArgumentDirection.OUT, type_ref=platform["uint32"].ref()
                ),
            ],
        )
        cs_if = ar_element.ClientServerInterface("CS_If", operations=[cs_op], possible_errors=[err_range])
        pkgs["PortInterfaces"].append(cs_if)
        err_ref = err_range.ref()
        assert err_ref is not None
        cs_op.possible_error_refs.append(err_ref)

        # ModeSwitchInterface
        mdg = ar_element.ModeDeclarationGroup(
            "AppMode",
            mode_declarations=[
                ar_element.ModeDeclaration("RUN"),
                ar_element.ModeDeclaration("INIT"),
                ar_element.ModeDeclaration("SHUTDOWN"),
            ],
        )
        pkgs["ModeDeclarationGroups"].append(mdg)
        mdg.initial_mode_ref = mdg.mode_declarations[1].ref()
        ms_if = ar_element.ModeSwitchInterface(
            "MS_If",
            mode_group=ar_element.ModeDeclarationGroupPrototype("currentMode", type_ref=mdg.ref()),
        )
        pkgs["PortInterfaces"].append(ms_if)

        # TriggerInterface
        trig_if = ar_element.TriggerInterface("TR_If", triggers=[ar_element.Trigger("OnTick")])
        pkgs["PortInterfaces"].append(trig_if)

        # SWC with all 6 port kinds + Provide/Require/PRPort
        init_override = ar_element.NumericalValueSpecification(value=50)
        speed_ref = sr_if.data_elements[0].ref()
        ev_ref = sr_if.data_elements[1].ref()
        swc = ar_element.ApplicationSoftwareComponentType(
            "FullSwc",
            symbol_props=ar_element.SymbolProps("FullSwc", "FullSwcSym"),
            ports=[
                ar_element.RequirePortPrototype(
                    "R_SR",
                    port_interface_ref=sr_if.ref(),
                    com_spec=[
                        ar_element.NonqueuedReceiverComSpec(
                            data_element_ref=speed_ref, init_value=init_override
                        ),
                        ar_element.QueuedReceiverComSpec(data_element_ref=ev_ref, queue_length=8),
                    ],
                ),
                ar_element.PRPortPrototype("PR_NV", port_interface_ref=nv_if.ref()),
                ar_element.RequirePortPrototype("R_PRM", port_interface_ref=prm_if.ref()),
                ar_element.ProvidePortPrototype("P_CS", port_interface_ref=cs_if.ref()),
                ar_element.RequirePortPrototype("R_MS", port_interface_ref=ms_if.ref()),
                ar_element.ProvidePortPrototype("P_TR", port_interface_ref=trig_if.ref()),
            ],
        )
        pkgs["ComponentTypes"].append(swc)

        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual(model.name, "FullSwc")
        self.assertEqual(model.symbol_name, "FullSwcSym")
        self.assertEqual(len(model.ports), 6)

        port_by_name = {p.name: p for p in model.ports}
        self.assertEqual(port_by_name["R_SR"].interface_kind, "SENDER_RECEIVER")
        self.assertEqual(port_by_name["R_SR"].direction, "REQUIRE")
        self.assertEqual(port_by_name["R_SR"].data_elements[0].init_value, init_override)
        self.assertFalse(port_by_name["R_SR"].data_elements[0].is_queued)
        self.assertTrue(port_by_name["R_SR"].data_elements[1].is_queued)
        self.assertEqual(port_by_name["R_SR"].data_elements[1].queue_length, 8)

        self.assertEqual(port_by_name["PR_NV"].direction, "PROVIDE_REQUIRE")
        self.assertEqual(port_by_name["PR_NV"].interface_kind, "NV_DATA")
        self.assertEqual(port_by_name["R_PRM"].interface_kind, "PARAMETER")
        self.assertEqual(port_by_name["P_CS"].interface_kind, "CLIENT_SERVER")
        self.assertEqual(port_by_name["P_CS"].operations[0].possible_errors, [("E_OUT_OF_RANGE", 10)])
        self.assertEqual(port_by_name["R_MS"].interface_kind, "MODE_SWITCH")
        self.assertEqual(port_by_name["R_MS"].mode_group_prototype_name, "currentMode")
        assert port_by_name["R_MS"].mode_group is not None
        self.assertEqual(port_by_name["R_MS"].mode_group.initial_mode, "INIT")
        self.assertEqual(
            [(m.mode_name, m.value) for m in port_by_name["R_MS"].mode_group.modes],
            [("INIT", 0), ("RUN", 1), ("SHUTDOWN", 2)],
        )
        self.assertEqual(port_by_name["R_MS"].mode_group.transition_value, 3)
        self.assertEqual(port_by_name["P_TR"].triggers, ["OnTick"])

    def test_unmapped_application_data_type_rejected_sws_rte_07028(self):
        ws, pkgs, _ = _make_base_workspace()
        app_t = ar_element.ApplicationPrimitiveDataType("UnmappedSpeed_T", category="VALUE")
        pkgs["ApplicationDataTypes"].append(app_t)
        sr_if = ar_element.SenderReceiverInterface(
            "SR_If", data_elements=[ar_element.VariableDataPrototype("v", type_ref=app_t.ref())]
        )
        pkgs["PortInterfaces"].append(sr_if)
        swc = ar_element.ApplicationSoftwareComponentType(
            "SwcNoMap", ports=[ar_element.ProvidePortPrototype("P", port_interface_ref=sr_if.ref())]
        )
        pkgs["ComponentTypes"].append(swc)

        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_07028"):
            ComponentModel.from_xml(ws, swc)

    def test_nested_application_record_and_array_closure_sws_rte_08802(self):
        ws, pkgs, platform = _make_base_workspace()
        cm = ar_element.CompuMethod(
            "CM_Flag",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(ar_element.CompuConst("FLAG_OFF"), lower_limit=0, upper_limit=0),
                    ar_element.CompuScale(ar_element.CompuConst("FLAG_ON"), lower_limit=1, upper_limit=1),
                ]
            ),
        )
        pkgs["CompuMethods"].append(cm)

        app_flag = ar_element.ApplicationPrimitiveDataType(
            "AppFlag_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(compu_method_ref=cm.ref()),
        )
        pkgs["ApplicationDataTypes"].append(app_flag)

        app_arr = ar_element.ApplicationArrayDataType(
            "AppFlagArr_T",
            category="ARRAY",
            element=ar_element.ApplicationArrayElement(
                "Elem", max_number_of_elements=4, type_ref=app_flag.ref()
            ),
        )
        pkgs["ApplicationDataTypes"].append(app_arr)

        app_rec = ar_element.ApplicationRecordDataType(
            "AppRec_T",
            category="STRUCTURE",
            elements=[ar_element.ApplicationRecordElement("flags", type_ref=app_arr.ref())],
        )
        pkgs["ApplicationDataTypes"].append(app_rec)

        impl_arr = ar_element.ImplementationDataType(
            "ImplFlagArr_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="TYPE_REFERENCE",
                    array_size=4,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["uint8"].ref()
                    ),
                )
            ],
        )
        pkgs["ImplementationDataTypes"].append(impl_arr)
        impl_rec = ar_element.ImplementationDataType(
            "ImplRec_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "flags",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=impl_arr.ref()),
                )
            ],
        )
        pkgs["ImplementationDataTypes"].append(impl_rec)

        dtms = ar_element.DataTypeMappingSet(
            "DTMS",
            data_type_maps=[
                ar_element.DataTypeMap(app_flag.ref(), platform["uint8"].ref()),
                ar_element.DataTypeMap(app_arr.ref(), impl_arr.ref()),
                ar_element.DataTypeMap(app_rec.ref(), impl_rec.ref()),
            ],
        )
        pkgs["DataTypeMappingSets"].append(dtms)

        sr_if = ar_element.SenderReceiverInterface(
            "SR_Rec", data_elements=[ar_element.VariableDataPrototype("rec", type_ref=app_rec.ref())]
        )
        pkgs["PortInterfaces"].append(sr_if)

        dtms_ref = dtms.ref()
        assert dtms_ref is not None
        swc = ar_element.ApplicationSoftwareComponentType(
            "ClosureSwc",
            ports=[ar_element.ProvidePortPrototype("P_Rec", port_interface_ref=sr_if.ref())],
            internal_behavior=ar_element.SwcInternalBehavior("IB", data_type_mapping=[dtms_ref]),
        )
        pkgs["ComponentTypes"].append(swc)

        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual([lit.macro_name for lit in model.enum_literals], ["FLAG_OFF", "FLAG_ON"])
        self.assertEqual([lit.suffix for lit in model.enum_literals], ["U", "U"])

    def test_enum_qualifier_rejected_sws_rte_03862(self):
        ws, pkgs, platform = _make_base_workspace()
        sr_if = ar_element.SenderReceiverInterface(
            "SR_BadEnum",
            data_elements=[
                ar_element.VariableDataPrototype(
                    "x",
                    type_ref=platform["uint8"].ref(),
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        additional_native_type_qualifier="enum"
                    ),
                )
            ],
        )
        pkgs["PortInterfaces"].append(sr_if)
        swc = ar_element.ApplicationSoftwareComponentType(
            "BadSwc", ports=[ar_element.ProvidePortPrototype("P", port_interface_ref=sr_if.ref())]
        )
        pkgs["ComponentTypes"].append(swc)

        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_03862"):
            ComponentModel.from_xml(ws, swc)

    def test_pim_type_registration_sws_rte_07133(self):
        ws, pkgs, _ = _make_base_workspace()
        ib = ar_element.SwcInternalBehavior(
            "IB",
            per_instance_memory=[
                ar_element.PerInstanceMemory(
                    "MyPim", type="MyPimType", type_definition="unsigned int"
                )
            ],
        )
        swc = ar_element.ApplicationSoftwareComponentType("PimSwc", internal_behavior=ib)
        pkgs["ComponentTypes"].append(swc)

        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual(len(model.impl_model.pim_types), 1)
        pim = model.impl_model.pim_types[0]
        self.assertEqual(pim.rte_type_name, "Rte_PimType_PimSwc_MyPimType")
        self.assertEqual(pim.type_definition, "unsigned int")


class TestComponentModelConstantsAndValidation(unittest.TestCase):

    def test_enum_priority_bitfields_and_prefixes(self):
        ws, pkgs, platform = _make_base_workspace()

        # Priority: symbol > VT > shortLabel ([SWS_Rte_03810])
        cm_prio = ar_element.CompuMethod(
            "CM_Prio",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        ar_element.CompuConst("FROM_VT"),
                        lower_limit=0,
                        upper_limit=0,
                        label="FROM_LABEL",
                        symbol="FROM_SYMBOL",
                    ),
                    ar_element.CompuScale(
                        ar_element.CompuConst("ONLY_VT"),
                        lower_limit=1,
                        upper_limit=1,
                        label="FALLBACK_LABEL",
                    ),
                    ar_element.CompuScale(
                        ar_element.CompuConst("invalid vt with spaces"),
                        lower_limit=2,
                        upper_limit=2,
                        label="USE_LABEL",
                    ),
                ]
            ),
        )
        pkgs["CompuMethods"].append(cm_prio)

        # Bitfield texttable with contiguous and non-contiguous masks ([SWS_Rte_07410..07414])
        cm_bfl = ar_element.CompuMethod(
            "CM_Bfl",
            category="BITFIELD_TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        ar_element.CompuConst("MODE_A"),
                        lower_limit=0,
                        upper_limit=0,
                        label="ModeBits",
                        mask=0x06,
                    ),
                    ar_element.CompuScale(
                        ar_element.CompuConst("MODE_B"),
                        lower_limit=2,
                        upper_limit=2,
                        label="ModeBits",
                        mask=0x06,
                    ),
                    ar_element.CompuScale(
                        ar_element.CompuConst("SPARSE_SET"),
                        lower_limit=5,
                        upper_limit=5,
                        label="SparseBits",
                        mask=0x05,
                    ),
                ]
            ),
        )
        pkgs["CompuMethods"].append(cm_bfl)

        t_prio = ar_element.ImplementationDataType(
            "PrioEnum_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_prio.ref()
            ),
        )
        t_bfl = ar_element.ImplementationDataType(
            "StatusBits_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_bfl.ref()
            ),
        )
        pkgs["ImplementationDataTypes"].append(t_prio)
        pkgs["ImplementationDataTypes"].append(t_bfl)

        ib = ar_element.SwcInternalBehavior(
            "IB",
            included_data_type_set=[
                ar_element.IncludedDataTypeSet([str(t_prio.ref())], literal_prefix="P1_"),
                ar_element.IncludedDataTypeSet([str(t_bfl.ref())], literal_prefix="BF_"),
            ],
        )
        swc = ar_element.ApplicationSoftwareComponentType("ConstSwc", internal_behavior=ib)
        pkgs["ComponentTypes"].append(swc)

        model = ComponentModel.from_xml(ws, swc)
        enum_map = {lit.macro_name: (lit.value, lit.suffix) for lit in model.enum_literals}
        self.assertEqual(enum_map["P1_FROM_SYMBOL"], (0, "U"))
        self.assertEqual(enum_map["P1_ONLY_VT"], (1, "U"))
        self.assertEqual(enum_map["P1_USE_LABEL"], (2, "U"))
        self.assertEqual(enum_map["BF_MODE_A"], (0, "U"))
        self.assertEqual(enum_map["BF_MODE_B"], (2, "U"))
        self.assertEqual(enum_map["BF_SPARSE_SET"], (5, "U"))

        self.assertEqual(len(model.bitfield_constants), 2)
        bfl_by_name = {b.mask_macro_name: b for b in model.bitfield_constants}
        self.assertEqual(bfl_by_name["BF_ModeBits_BflMask"].mask, 0x06)
        self.assertEqual(bfl_by_name["BF_ModeBits_BflMask"].start_bit, 1)
        self.assertEqual(bfl_by_name["BF_ModeBits_BflMask"].bit_length, 2)
        self.assertEqual(bfl_by_name["BF_SparseBits_BflMask"].mask, 0x05)
        self.assertIsNone(bfl_by_name["BF_SparseBits_BflMask"].start_bit)
        self.assertIsNone(bfl_by_name["BF_SparseBits_BflMask"].bit_length)

    def test_enum_validation_errors(self):
        ws, pkgs, platform = _make_base_workspace()

        # [SWS_Rte_03851]: invalid C identifier
        cm_bad = ar_element.CompuMethod(
            "CM_BadIdent",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuConst("123 invalid"), lower_limit=0, upper_limit=0)]
            ),
        )
        pkgs["CompuMethods"].append(cm_bad)
        t_bad = ar_element.ImplementationDataType(
            "BadIdent_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_bad.ref()
            ),
        )
        pkgs["ImplementationDataTypes"].append(t_bad)
        swc_bad = ar_element.ApplicationSoftwareComponentType(
            "SwcBadIdent",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB", included_data_type_set=[ar_element.IncludedDataTypeSet([str(t_bad.ref())])]
            ),
        )
        pkgs["ComponentTypes"].append(swc_bad)
        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_03851"):
            ComponentModel.from_xml(ws, swc_bad)

        # [SWS_Rte_07175]: duplicate symbol within same CompuMethod
        cm_dup = ar_element.CompuMethod(
            "CM_Dup",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(ar_element.CompuConst("SAME"), lower_limit=0, upper_limit=0),
                    ar_element.CompuScale(ar_element.CompuConst("SAME"), lower_limit=1, upper_limit=1),
                ]
            ),
        )
        pkgs["CompuMethods"].append(cm_dup)
        t_dup = ar_element.ImplementationDataType(
            "Dup_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_dup.ref()
            ),
        )
        pkgs["ImplementationDataTypes"].append(t_dup)
        swc_dup = ar_element.ApplicationSoftwareComponentType(
            "SwcDup",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB", included_data_type_set=[ar_element.IncludedDataTypeSet([str(t_dup.ref())])]
            ),
        )
        pkgs["ComponentTypes"].append(swc_dup)
        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_07175"):
            ComponentModel.from_xml(ws, swc_dup)

        # [SWS_Rte_03813]: conflicting values for same literal across two CompuMethods
        cm_a = ar_element.CompuMethod(
            "CM_A",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuConst("STATE_X"), lower_limit=1, upper_limit=1)]
            ),
        )
        cm_b = ar_element.CompuMethod(
            "CM_B",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(ar_element.CompuConst("STATE_X"), lower_limit=2, upper_limit=2)]
            ),
        )
        pkgs["CompuMethods"].append(cm_a)
        pkgs["CompuMethods"].append(cm_b)
        t_a = ar_element.ImplementationDataType(
            "TypeA_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_a.ref()
            ),
        )
        t_b = ar_element.ImplementationDataType(
            "TypeB_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_b.ref()
            ),
        )
        pkgs["ImplementationDataTypes"].append(t_a)
        pkgs["ImplementationDataTypes"].append(t_b)
        swc_conflict = ar_element.ApplicationSoftwareComponentType(
            "SwcConflict",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                included_data_type_set=[ar_element.IncludedDataTypeSet([str(t_a.ref()), str(t_b.ref())])],
            ),
        )
        pkgs["ComponentTypes"].append(swc_conflict)
        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_03813"):
            ComponentModel.from_xml(ws, swc_conflict)

        # Distinct literal_prefix resolves the conflict ([SWS_Rte_08401])
        swc_ok = ar_element.ApplicationSoftwareComponentType(
            "SwcPrefixed",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                included_data_type_set=[
                    ar_element.IncludedDataTypeSet([str(t_a.ref())], literal_prefix="A_"),
                    ar_element.IncludedDataTypeSet([str(t_b.ref())], literal_prefix="B_"),
                ],
            ),
        )
        pkgs["ComponentTypes"].append(swc_ok)
        model_ok = ComponentModel.from_xml(ws, swc_ok)
        self.assertEqual(
            [(lit.macro_name, lit.value) for lit in model_ok.enum_literals],
            [("A_STATE_X", 1), ("B_STATE_X", 2)],
        )

    def test_symbol_remaps_and_conflict_sws_rte_06718_06724(self):
        ws, pkgs, platform = _make_base_workspace()
        pkg_a, pkg_b = ws.make_packages("VendorA", "VendorB")
        t_a = ar_element.ImplementationDataType(
            "SharedName_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
            symbol_props=ar_element.SymbolProps("SharedName_T", "VendorA_SharedName_T"),
        )
        t_b = ar_element.ImplementationDataType(
            "SharedName_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
            symbol_props=ar_element.SymbolProps("SharedName_T", "VendorB_SharedName_T"),
        )
        pkg_a.append(t_a)
        pkg_b.append(t_b)

        swc_ok = ar_element.ApplicationSoftwareComponentType(
            "SwcRemap",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB", included_data_type_set=[ar_element.IncludedDataTypeSet([str(t_a.ref())])]
            ),
        )
        pkgs["ComponentTypes"].append(swc_ok)
        model_ok = ComponentModel.from_xml(ws, swc_ok)
        self.assertEqual(len(model_ok.symbol_remaps), 1)
        self.assertEqual(model_ok.symbol_remaps[0].short_name, "SharedName_T")
        self.assertEqual(model_ok.symbol_remaps[0].symbol_name, "VendorA_SharedName_T")

        swc_bad = ar_element.ApplicationSoftwareComponentType(
            "SwcRemapConflict",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                included_data_type_set=[ar_element.IncludedDataTypeSet([str(t_a.ref()), str(t_b.ref())])],
            ),
        )
        pkgs["ComponentTypes"].append(swc_bad)
        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_06724"):
            ComponentModel.from_xml(ws, swc_bad)

    def test_explicit_mode_group_and_conflict_sws_rte_03858_07640(self):
        ws, pkgs, platform = _make_base_workspace()
        pkg_a, pkg_b = ws.make_packages("ModesA", "ModesB")

        mg_exp = ar_element.ModeDeclarationGroup(
            "PowerMode",
            category="EXPLICIT_ORDER",
            mode_declarations=[
                ar_element.ModeDeclaration("OFF", value=0),
                ar_element.ModeDeclaration("STANDBY", value=10),
                ar_element.ModeDeclaration("ACTIVE", value=20),
            ],
            on_transition_value=255,
        )
        pkg_a.append(mg_exp)

        dtms = ar_element.DataTypeMappingSet(
            "DTMS_Mode",
            mode_request_type_maps=[
                ar_element.ModeRequestTypeMap(
                    implementation_data_type_ref=platform["uint8"].ref(), mode_group_ref=mg_exp.ref()
                )
            ],
        )
        pkgs["DataTypeMappingSets"].append(dtms)

        dtms_ref = dtms.ref()
        assert dtms_ref is not None
        swc = ar_element.ApplicationSoftwareComponentType(
            "ModeSwc",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                data_type_mapping=[dtms_ref],
                included_mode_declaration_group_set=[
                    ar_element.IncludedModeDeclarationGroupSet([str(mg_exp.ref())], prefix="PM_")
                ],
            ),
        )
        pkgs["ComponentTypes"].append(swc)
        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual(len(model.mode_groups), 1)
        mg = model.mode_groups[0]
        self.assertEqual(mg.transition_macro_name, "RTE_TRANSITION_PM_PowerMode")
        self.assertEqual(mg.transition_value, 255)
        self.assertEqual(
            [(m.macro_name, m.value) for m in mg.modes],
            [
                ("RTE_MODE_PM_PowerMode_OFF", 0),
                ("RTE_MODE_PM_PowerMode_STANDBY", 10),
                ("RTE_MODE_PM_PowerMode_ACTIVE", 20),
            ],
        )
        self.assertIsInstance(mg.impl_type, rte_element.ScalarType)

        # Conflicting ModeDeclarationGroup with same name -> [SWS_Rte_07640]
        mg_conflict = ar_element.ModeDeclarationGroup(
            "PowerMode",
            category="EXPLICIT_ORDER",
            mode_declarations=[ar_element.ModeDeclaration("OFF", value=99)],
            on_transition_value=255,
        )
        pkg_b.append(mg_conflict)
        swc_bad = ar_element.ApplicationSoftwareComponentType(
            "ModeConflictSwc",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                included_mode_declaration_group_set=[
                    ar_element.IncludedModeDeclarationGroupSet([str(mg_exp.ref()), str(mg_conflict.ref())])
                ],
            ),
        )
        pkgs["ComponentTypes"].append(swc_bad)
        with self.assertRaisesRegex(ModelValidationError, "SWS_Rte_07640"):
            ComponentModel.from_xml(ws, swc_bad)

    def test_optional_struct_members_sws_rte_03617_03618(self):
        ws, pkgs, platform = _make_base_workspace()
        opt_struct = ar_element.ImplementationDataType(
            "OptionalPacket_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "availabilityBitfield",
                    category="ARRAY",
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "Elem",
                            category="TYPE_REFERENCE",
                            array_size=1,
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint8"].ref()
                            ),
                        )
                    ],
                ),
                ar_element.ImplementationDataTypeElement(
                    "mandatoryId",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["uint16"].ref()
                    ),
                ),
                ar_element.ImplementationDataTypeElement(
                    "optTemp",
                    category="TYPE_REFERENCE",
                    is_optional=True,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["sint16"].ref()
                    ),
                ),
                ar_element.ImplementationDataTypeElement(
                    "optPressure",
                    category="TYPE_REFERENCE",
                    is_optional=True,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["uint16"].ref()
                    ),
                ),
            ],
        )
        pkgs["ImplementationDataTypes"].append(opt_struct)

        swc = ar_element.ApplicationSoftwareComponentType(
            "OptSwc",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB", included_data_type_set=[ar_element.IncludedDataTypeSet([str(opt_struct.ref())])]
            ),
        )
        pkgs["ComponentTypes"].append(swc)
        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual(
            [(m.struct_name, m.member_name, m.position) for m in model.optional_member_macros],
            [
                ("OptionalPacket_T", "optTemp", 0),
                ("OptionalPacket_T", "optPressure", 1),
            ],
        )

    def test_invalid_value_constants_sws_rte_08403_08416(self):
        ws, pkgs, platform = _make_base_workspace()
        impl_inv = ar_element.ImplementationDataType(
            "RawSensor_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=platform["uint16"].ref(),
                invalid_value=ar_element.NumericalValueSpecification(value=0xFFFF),
            ),
        )
        pkgs["ImplementationDataTypes"].append(impl_inv)

        app_inv = ar_element.ApplicationPrimitiveDataType(
            "VehicleSpeed_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                invalid_value=ar_element.NumericalValueSpecification(value=65535),
            ),
        )
        pkgs["ApplicationDataTypes"].append(app_inv)

        dtms = ar_element.DataTypeMappingSet(
            "DTMS_Inv",
            data_type_maps=[ar_element.DataTypeMap(app_inv.ref(), platform["uint16"].ref())],
        )
        pkgs["DataTypeMappingSets"].append(dtms)
        dtms_ref = dtms.ref()
        assert dtms_ref is not None

        swc = ar_element.ApplicationSoftwareComponentType(
            "InvSwc",
            internal_behavior=ar_element.SwcInternalBehavior(
                "IB",
                data_type_mapping=[dtms_ref],
                included_data_type_set=[
                    ar_element.IncludedDataTypeSet([str(impl_inv.ref())]),
                    ar_element.IncludedDataTypeSet([str(app_inv.ref())], literal_prefix="APP_"),
                ],
            ),
        )
        pkgs["ComponentTypes"].append(swc)
        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual(
            [(c.macro_name, c.value, c.suffix) for c in model.invalid_value_constants],
            [
                ("InvalidValue_RawSensor_T", 65535, "U"),
                ("InvalidValue_APP_VehicleSpeed_T", 65535, "U"),
            ],
        )

    def test_runnables_access_points_init_values_and_implicit_handles(self):
        ws, pkgs, platform = _make_base_workspace()
        de_in = ar_element.VariableDataPrototype(
            "InputVal",
            type_ref=platform["uint16"].ref(),
            init_value=ar_element.NumericalValueSpecification(value=42),
        )
        de_out = ar_element.VariableDataPrototype("OutputVal", type_ref=platform["uint8"].ref())
        sr_if = ar_element.SenderReceiverInterface("SR_IO", data_elements=[de_in, de_out])
        pkgs["PortInterfaces"].append(sr_if)
        de_out_ref = de_out.ref()
        assert de_out_ref is not None
        sr_if.create_invalidation_policy(de_out_ref, ar_enum.HandleInvalid.KEEP)

        p_in = ar_element.RequirePortPrototype(
            "R_IO",
            port_interface_ref=sr_if.ref(),
            com_spec=[
                ar_element.NonqueuedReceiverComSpec(
                    data_element_ref=de_in.ref(),
                    enable_update=True,
                    handle_data_status=True,
                )
            ],
        )
        p_out = ar_element.ProvidePortPrototype("P_IO", port_interface_ref=sr_if.ref())
        irv_imp = ar_element.VariableDataPrototype("SharedVal", type_ref=platform["uint16"].ref())
        cdata = ar_element.ParameterDataPrototype("CalGain", type_ref=platform["uint8"].ref())
        swc = ar_element.ApplicationSoftwareComponentType("RunSwc", ports=[p_in, p_out])
        pkgs["ComponentTypes"].append(swc)
        ib = swc.create_internal_behavior("IB")
        ib.implicit_inter_runnable_variable.append(irv_imp)
        irv_imp.parent = ib
        ib.shared_parameter.append(cdata)
        cdata.parent = ib
        ea = ib.create_exclusive_area("CritSec")

        ea_ref = ea.ref()
        assert ea_ref is not None
        run = ar_element.RunnableEntity(
            "MainRun",
            symbol="MainRun_Sym",
            can_enter_leave=[ar_element.ExclusiveAreaRefConditional(ea_ref)],
            data_read_access=[
                ar_element.VariableAccess(
                    "IR_In",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                            port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_in.ref()
                        )
                    ),
                )
            ],
            data_write_access=[
                ar_element.VariableAccess(
                    "IW_Out",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                            port_prototype_ref=p_out.ref(), target_data_prototype_ref=de_out.ref()
                        )
                    ),
                )
            ],
            write_local_variable=[
                ar_element.VariableAccess(
                    "W_Irv", ar_element.AutosarVariableRef(local_variable_ref=irv_imp.ref())
                )
            ],
        )
        ib.runnable.append(run)
        run.parent = ib

        model = ComponentModel.from_xml(ws, swc)
        self.assertEqual([(iv.macro_name, iv.value, iv.suffix) for iv in model.init_values], [
            ("Rte_InitValue_R_IO_InputVal", 42, "U"),
            ("Rte_InitValue_P_IO_InputVal", 42, "U"),
        ])
        self.assertEqual(len(model.runnables), 1)
        r = model.runnables[0]
        self.assertEqual(r.name, "MainRun")
        self.assertEqual(r.symbol, "MainRun_Sym")
        self.assertEqual(r.exclusive_areas, ["CritSec"])
        self.assertEqual([(a.access_kind, a.port_name, a.data_element_name, a.has_status, a.has_invalidation)
                          for a in r.data_accesses], [
            ("IREAD", "R_IO", "InputVal", True, False),
            ("IWRITE", "P_IO", "OutputVal", False, True),
        ])
        self.assertEqual([(h[0].symbol_name, h[1]) for h in model.implicit_data_handles], [
            ("uint16", True),
            ("uint8", False),
        ])
        self.assertEqual([c.name for c in model.cdata_params], ["CalGain"])
        self.assertEqual([(i.irv_name, i.is_implicit, i.direction) for i in r.irv_accesses], [
            ("SharedVal", True, "WRITE"),
        ])


if __name__ == '__main__':
    unittest.main()
