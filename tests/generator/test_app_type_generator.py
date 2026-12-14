"""Unit and snapshot tests for AppTypeGenerator (Rte_<SWC>_Type.h)."""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from autosar.xml import Workspace  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
from autosar.model import ComponentModel, ImplementationModel  # noqa E402
import autosar.generator  # noqa E402
from test_support import GeneratorTestCase  # noqa E402


def _build_comprehensive_swc() -> tuple[Workspace, ar_element.ApplicationSoftwareComponentType]:
    """Build a realistic SWC exercising all Rte_<SWC>_Type.h sections."""
    ws = Workspace()
    (
        base_pkg,
        impl_pkg,
        app_pkg,
        compu_pkg,
        constr_pkg,
        dtms_pkg,
        mode_pkg,
        if_pkg,
        swc_pkg,
    ) = ws.make_packages(
        "DataTypes/BaseTypes",
        "DataTypes/ImplementationDataTypes",
        "DataTypes/ApplicationDataTypes",
        "DataTypes/CompuMethods",
        "DataTypes/DataConstrs",
        "DataTypes/DataTypeMappingSets",
        "ModeDeclarationGroups",
        "PortInterfaces",
        "ComponentTypes",
    )

    platform: dict[str, ar_element.ImplementationDataType] = {}
    for name, bits, encoding in [
        ("boolean", 8, "BOOLEAN"),
        ("uint8", 8, "NONE"),
        ("uint16", 16, "NONE"),
        ("uint32", 32, "NONE"),
        ("sint16", 16, "2C"),
        ("sint32", 32, "2C"),
        ("float32", 32, "IEEE754"),
    ]:
        bt = ar_element.SwBaseType(name, size=bits, encoding=encoding)
        base_pkg.append(bt)
        it = ar_element.ImplementationDataType(
            name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(it)
        platform[name] = it

    # 1. SymbolProps remapped type ([SWS_Rte_06718])
    remapped_t = ar_element.ImplementationDataType(
        "VendorByte_T",
        category="TYPE_REFERENCE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        symbol_props=ar_element.SymbolProps("VendorByte_T", "Acme_VendorByte_T"),
    )
    impl_pkg.append(remapped_t)

    # 2. TEXTTABLE enum type ([SWS_Rte_03810])
    cm_gear = ar_element.CompuMethod(
        "CM_Gear",
        category="TEXTTABLE",
        int_to_phys=ar_element.Computation(
            compu_scales=[
                ar_element.CompuScale(ar_element.CompuConst("GEAR_PARK"), lower_limit=0, upper_limit=0),
                ar_element.CompuScale(ar_element.CompuConst("GEAR_REVERSE"), lower_limit=1, upper_limit=1),
                ar_element.CompuScale(ar_element.CompuConst("GEAR_NEUTRAL"), lower_limit=2, upper_limit=2),
                ar_element.CompuScale(ar_element.CompuConst("GEAR_DRIVE"), lower_limit=3, upper_limit=3),
            ]
        ),
    )
    compu_pkg.append(cm_gear)
    gear_t = ar_element.ImplementationDataType(
        "GearState_T",
        category="TYPE_REFERENCE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(
            impl_data_type_ref=platform["uint8"].ref(),
            compu_method_ref=cm_gear.ref(),
            invalid_value=ar_element.NumericalValueSpecification(value=255),
        ),
    )
    impl_pkg.append(gear_t)

    # 3. BITFIELD_TEXTTABLE with contiguous and non-contiguous masks ([SWS_Rte_07410..07414])
    cm_status = ar_element.CompuMethod(
        "CM_StatusFlags",
        category="BITFIELD_TEXTTABLE",
        int_to_phys=ar_element.Computation(
            compu_scales=[
                ar_element.CompuScale(
                    ar_element.CompuConst("DIAG_OK"),
                    lower_limit=0,
                    upper_limit=0,
                    label="DiagState",
                    mask=0x0C,
                ),
                ar_element.CompuScale(
                    ar_element.CompuConst("DIAG_WARN"),
                    lower_limit=4,
                    upper_limit=4,
                    label="DiagState",
                    mask=0x0C,
                ),
                ar_element.CompuScale(
                    ar_element.CompuConst("SPARSE_ACTIVE"),
                    lower_limit=5,
                    upper_limit=5,
                    label="SparseMask",
                    mask=0x05,
                ),
            ]
        ),
    )
    compu_pkg.append(cm_status)
    status_t = ar_element.ImplementationDataType(
        "StatusFlags_T",
        category="TYPE_REFERENCE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(
            impl_data_type_ref=platform["uint8"].ref(), compu_method_ref=cm_status.ref()
        ),
    )
    impl_pkg.append(status_t)

    # 4. ApplicationPrimitiveDataType with linear CompuMethod + physical DataConstr ([SWS_Rte_05052])
    cm_temp = ar_element.CompuMethod(
        "CM_Temp",
        category="LINEAR",
        int_to_phys=ar_element.Computation(
            compu_scales=[ar_element.CompuScale(ar_element.CompuRational((-40, 0.5), (1,)))]
        ),
    )
    compu_pkg.append(cm_temp)
    dc_temp = ar_element.DataConstraint(
        "DC_Temp",
        rules=[
            ar_element.DataConstraintRule(
                physical=ar_element.PhysicalConstraint(lower_limit=-40, upper_limit=85)
            )
        ],
    )
    constr_pkg.append(dc_temp)
    app_temp = ar_element.ApplicationPrimitiveDataType(
        "CoolantTemp_T",
        category="VALUE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(
            compu_method_ref=cm_temp.ref(),
            data_constraint_ref=dc_temp.ref(),
            invalid_value=ar_element.NumericalValueSpecification(value=255),
        ),
    )
    app_pkg.append(app_temp)

    # Signed 32-bit range with negative lower limit and open interval
    dc_offset = ar_element.DataConstraint(
        "DC_Offset",
        rules=[
            ar_element.DataConstraintRule(
                internal=ar_element.InternalConstraint(
                    lower_limit=-1000,
                    upper_limit=1000,
                    lower_limit_type=ar_enum.IntervalType.OPEN,
                )
            )
        ],
    )
    constr_pkg.append(dc_offset)
    app_offset = ar_element.ApplicationPrimitiveDataType(
        "TrimOffset_T",
        category="VALUE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(data_constraint_ref=dc_offset.ref()),
    )
    app_pkg.append(app_offset)

    # 5. Optional-member STRUCTURE ([SWS_Rte_03617], [SWS_Rte_03618])
    opt_struct = ar_element.ImplementationDataType(
        "SensorFrame_T",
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
                "seqNum",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
            ),
            ar_element.ImplementationDataTypeElement(
                "temperature",
                category="TYPE_REFERENCE",
                is_optional=True,
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["sint16"].ref()),
            ),
            ar_element.ImplementationDataTypeElement(
                "pressure",
                category="TYPE_REFERENCE",
                is_optional=True,
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
            ),
        ],
    )
    impl_pkg.append(opt_struct)

    # 6. ModeDeclarationGroups: ALPHABETIC_ORDER + EXPLICIT_ORDER with prefix
    mg_alpha = ar_element.ModeDeclarationGroup(
        "EcuMode",
        mode_declarations=[
            ar_element.ModeDeclaration("RUN"),
            ar_element.ModeDeclaration("POST_RUN"),
            ar_element.ModeDeclaration("STARTUP"),
        ],
    )
    mg_explicit = ar_element.ModeDeclarationGroup(
        "DiagSession",
        category="EXPLICIT_ORDER",
        mode_declarations=[
            ar_element.ModeDeclaration("DEFAULT", value=1),
            ar_element.ModeDeclaration("EXTENDED", value=3),
        ],
        on_transition_value=255,
    )
    mode_pkg.append(mg_alpha)
    mode_pkg.append(mg_explicit)

    dtms = ar_element.DataTypeMappingSet(
        "MyAppSwc_DTMS",
        data_type_maps=[
            ar_element.DataTypeMap(app_temp.ref(), platform["uint8"].ref()),
            ar_element.DataTypeMap(app_offset.ref(), platform["sint32"].ref()),
        ],
        mode_request_type_maps=[
            ar_element.ModeRequestTypeMap(platform["uint8"].ref(), mg_alpha.ref()),
            ar_element.ModeRequestTypeMap(platform["uint8"].ref(), mg_explicit.ref()),
        ],
    )
    dtms_pkg.append(dtms)

    # Port interfaces
    sr_if = ar_element.SenderReceiverInterface(
        "SR_SensorData",
        data_elements=[
            ar_element.VariableDataPrototype("VendorByte", type_ref=remapped_t.ref()),
            ar_element.VariableDataPrototype("Gear", type_ref=gear_t.ref()),
            ar_element.VariableDataPrototype("CoolantTemp", type_ref=app_temp.ref()),
            ar_element.VariableDataPrototype("TrimOffset", type_ref=app_offset.ref()),
            ar_element.VariableDataPrototype("Frame", type_ref=opt_struct.ref()),
        ],
    )
    ms_if = ar_element.ModeSwitchInterface(
        "MS_EcuMode",
        mode_group=ar_element.ModeDeclarationGroupPrototype("currentMode", type_ref=mg_alpha.ref()),
    )
    if_pkg.append(sr_if)
    if_pkg.append(ms_if)

    dtms_ref = dtms.ref()
    assert dtms_ref is not None
    ib = ar_element.SwcInternalBehavior(
        "MyAppSwc_IB",
        data_type_mapping=[dtms_ref],
        included_data_type_set=[
            ar_element.IncludedDataTypeSet([str(status_t.ref())], literal_prefix="ST_"),
        ],
        included_mode_declaration_group_set=[
            ar_element.IncludedModeDeclarationGroupSet([str(mg_explicit.ref())], prefix="DS_"),
        ],
    )
    swc = ar_element.ApplicationSoftwareComponentType(
        "MyAppSwc",
        ports=[
            ar_element.RequirePortPrototype("R_Sensors", port_interface_ref=sr_if.ref()),
            ar_element.RequirePortPrototype("R_EcuMode", port_interface_ref=ms_if.ref()),
        ],
        internal_behavior=ib,
    )
    swc_pkg.append(swc)
    return ws, swc


class TestAppTypeGenerator(GeneratorTestCase):

    def test_filename_and_include_guard_preserve_symbol_casing(self):
        # [SWS_Rte_07122], [SWS_Rte_07678]
        ws = Workspace()
        swc_pkg = ws.make_packages("ComponentTypes")
        swc = ar_element.ApplicationSoftwareComponentType(
            "MyComponent",
            symbol_props=ar_element.SymbolProps("MyComponent", "CustomSym_SwC"),
        )
        swc_pkg.append(swc)

        comp = ComponentModel.from_xml(ws, swc)
        gen = autosar.generator.AppTypeGenerator(comp)
        self.assertEqual(gen.filename, "Rte_CustomSym_SwC_Type.h")
        content = gen.write_str()
        self.assertIn("#ifndef RTE_CustomSym_SwC_TYPE_H", content)
        self.assertIn("#define RTE_CustomSym_SwC_TYPE_H", content)
        self.assertIn("#endif // RTE_CustomSym_SwC_TYPE_H", content)
        self.assertIn('#include "Rte_Type.h"', content)

    def test_comprehensive_app_type_header_snapshot_and_c99_compile(self):
        ws, swc = _build_comprehensive_swc()
        impl_model = ImplementationModel(ws)
        comp = ComponentModel.from_xml(ws, swc, impl_model=impl_model)
        app_type_gen = autosar.generator.AppTypeGenerator(comp)

        # 1. Verify exact snapshot of Rte_MyAppSwc_Type.h
        with tempfile.TemporaryDirectory() as snap_dir:
            written = app_type_gen.write_file(snap_dir)
            self.assertEqual(os.path.basename(written), "Rte_MyAppSwc_Type.h")
            self.assert_generated_dir(snap_dir, "app_type_header")

        # 2. Compile generated base headers + Rte_Type.h + Rte_MyAppSwc_Type.h under strict C99 & C++17
        with tempfile.TemporaryDirectory() as compile_dir:
            config = autosar.generator.GeneratorConfig.standalone()
            autosar.generator.BaseHeaderGenerator(config).generate(compile_dir)
            autosar.generator.TypeGenerator(impl_model, config=config).write_type_header(compile_dir)
            app_type_gen.write_file(compile_dir)

            c_body = """
void verify_app_types(void)
{
    VendorByte_T vb = 1U;
    GearState_T gear = GEAR_DRIVE;
    StatusFlags_T status = (StatusFlags_T)(ST_DIAG_WARN & ST_DiagState_BflMask);
    uint8 pn = ST_DiagState_BflPn;
    uint8 ln = ST_DiagState_BflLn;
    uint8 sparse = (uint8)(ST_SPARSE_ACTIVE & ST_SparseMask_BflMask);
    uint8 t_lo = CoolantTemp_T_LowerLimit;
    uint8 t_hi = CoolantTemp_T_UpperLimit;
    uint8 t_inv = InvalidValue_CoolantTemp_T;
    GearState_T gear_inv = InvalidValue_GearState_T;
    sint32 off_lo = TrimOffset_T_LowerLimit;
    sint32 off_hi = TrimOffset_T_UpperLimit;
    Rte_ModeType_EcuMode m_tr = RTE_TRANSITION_EcuMode;
    Rte_ModeType_EcuMode m_run = RTE_MODE_EcuMode_RUN;
    Rte_ModeType_DS_DiagSession ds_tr = RTE_TRANSITION_DS_DiagSession;
    Rte_ModeType_DS_DiagSession ds_ext = RTE_MODE_DS_DiagSession_EXTENDED;
    SensorFrame_T frame;
    frame.availabilityBitfield[0] = 0U;
    frame.seqNum = 1U;
    frame.temperature = -20;
    frame.pressure = 1013U;
    Rte_SetAvailable_SensorFrame_T_temperature(&frame, TRUE);
    Rte_SetAvailable_SensorFrame_T_pressure(&frame, FALSE);
    boolean has_temp = Rte_IsAvailable_SensorFrame_T_temperature(&frame) ? TRUE : FALSE;
    boolean has_pres = Rte_IsAvailable_SensorFrame_T_pressure(&frame) ? TRUE : FALSE;
    (void)vb; (void)gear; (void)status; (void)pn; (void)ln; (void)sparse;
    (void)t_lo; (void)t_hi; (void)t_inv; (void)gear_inv; (void)off_lo; (void)off_hi;
    (void)m_tr; (void)m_run; (void)ds_tr; (void)ds_ext;
    (void)has_temp; (void)has_pres;
}
"""
            self.assert_compiles_c(
                compile_dir,
                headers=["Rte_MyAppSwc_Type.h"],
                c_body=c_body,
            )

    def test_emit_impl_type_limits_option(self):
        ws = Workspace()
        base_pkg, impl_pkg, constr_pkg, if_pkg, swc_pkg = ws.make_packages(
            "DataTypes/BaseTypes",
            "DataTypes/ImplementationDataTypes",
            "DataTypes/DataConstrs",
            "PortInterfaces",
            "ComponentTypes",
        )
        bt_u16 = ar_element.SwBaseType("uint16", size=16, encoding="NONE")
        base_pkg.append(bt_u16)
        dc_u16 = ar_element.DataConstraint.make_internal("uint16_DC", 0, 65535)
        dc_rpm = ar_element.DataConstraint.make_internal("Rpm_DC", 0, 10000)
        constr_pkg.append(dc_u16)
        constr_pkg.append(dc_rpm)

        plat_u16 = ar_element.ImplementationDataType(
            "uint16",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                base_type_ref=bt_u16.ref(),
                data_constraint_ref=dc_u16.ref(),
            ),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(plat_u16)
        rpm_t = ar_element.ImplementationDataType(
            "Rpm_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=plat_u16.ref(),
                data_constraint_ref=dc_rpm.ref(),
            ),
        )
        impl_pkg.append(rpm_t)

        sr_if = ar_element.SenderReceiverInterface(
            "SR_Rpm",
            data_elements=[ar_element.VariableDataPrototype("Rpm", type_ref=rpm_t.ref())],
        )
        if_pkg.append(sr_if)
        swc = ar_element.ApplicationSoftwareComponentType(
            "RpmSwc",
            ports=[ar_element.RequirePortPrototype("R_Rpm", port_interface_ref=sr_if.ref())],
            internal_behavior=ar_element.SwcInternalBehavior("RpmSwc_IB"),
        )
        swc_pkg.append(swc)

        comp = ComponentModel.from_xml(ws, swc)

        # Default (strict AUTOSAR): no ImplementationDataType range macros
        default_hdr = autosar.generator.AppTypeGenerator(comp).write_str()
        self.assertNotIn("Rpm_T_LowerLimit", default_hdr)
        self.assertNotIn("Rpm_T_UpperLimit", default_hdr)

        # Opt-in: emits Rpm_T limits, but still skips Platform_Types.h uint16 limits
        opt_in_cfg = autosar.generator.GeneratorConfig.standalone(emit_impl_type_limits=True)
        opt_in_hdr = autosar.generator.AppTypeGenerator(comp, config=opt_in_cfg).write_str()
        self.assertIn("#define Rpm_T_LowerLimit (0U)", opt_in_hdr)
        self.assertIn("#define Rpm_T_UpperLimit (10000U)", opt_in_hdr)
        self.assertNotIn("uint16_LowerLimit", opt_in_hdr)
        self.assertNotIn("uint16_UpperLimit", opt_in_hdr)

    def test_platform_boolean_compu_method_literals_are_skipped(self):
        ws = Workspace()
        base_pkg, compu_pkg, impl_pkg, if_pkg, swc_pkg = ws.make_packages(
            "DataTypes/BaseTypes",
            "DataTypes/CompuMethods",
            "DataTypes/ImplementationDataTypes",
            "PortInterfaces",
            "ComponentTypes",
        )
        bt_bool = ar_element.SwBaseType("boolean", size=8, encoding="BOOLEAN")
        base_pkg.append(bt_bool)
        cm_bool = ar_element.CompuMethod(
            "boolean_CompuMethod",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["FALSE", "TRUE"]),
        )
        compu_pkg.append(cm_bool)
        plat_bool = ar_element.ImplementationDataType(
            "boolean",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                base_type_ref=bt_bool.ref(),
                compu_method_ref=cm_bool.ref(),
            ),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(plat_bool)
        sr_if = ar_element.SenderReceiverInterface(
            "SR_Flag",
            data_elements=[ar_element.VariableDataPrototype("Flag", type_ref=plat_bool.ref())],
        )
        if_pkg.append(sr_if)
        swc = ar_element.ApplicationSoftwareComponentType(
            "FlagSwc",
            ports=[ar_element.RequirePortPrototype("R_Flag", port_interface_ref=sr_if.ref())],
            internal_behavior=ar_element.SwcInternalBehavior("FlagSwc_IB"),
        )
        swc_pkg.append(swc)

        comp = ComponentModel.from_xml(ws, swc)
        hdr = autosar.generator.AppTypeGenerator(comp).write_str()
        self.assertNotIn("#define FALSE", hdr)
        self.assertNotIn("#define TRUE", hdr)


if __name__ == '__main__':
    unittest.main()
