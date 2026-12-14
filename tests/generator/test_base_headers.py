"""Unit tests for GeneratorConfig and optional AUTOSAR R22-11 base header generators."""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import autosar.generator as ar_gen  # noqa: E402
import autosar.xml  # noqa: E402
import autosar.xml.element as ar_element  # noqa: E402
from autosar.model import ImplementationModel  # noqa: E402
from test_support import GeneratorTestCase  # noqa: E402


class TestBaseHeaders(GeneratorTestCase):

    def test_standalone_base_headers_snapshot_and_compile(self):
        config = ar_gen.GeneratorConfig.standalone()
        generator = ar_gen.BaseHeaderGenerator(config)
        with tempfile.TemporaryDirectory() as tmpdir:
            written = generator.generate(tmpdir)
            self.assertEqual(len(written), 4)
            self.assert_generated_dir(tmpdir, "base_headers_default")
            self.assert_compiles_c(
                tmpdir,
                headers=["Rte.h"],
                c_body="""
Std_ReturnType check_base_types(void)
{
    boolean flag = TRUE;
    uint8 u8 = 0U;
    uint16 u16 = 0U;
    uint32 u32 = 0UL;
    uint64 u64 = 0ULL;
    sint8 s8 = 0;
    sint16 s16 = 0;
    sint32 s32 = 0L;
    sint64 s64 = 0LL;
    uint8_least u8l = 0U;
    uint16_least u16l = 0U;
    uint32_least u32l = 0UL;
    sint8_least s8l = 0;
    sint16_least s16l = 0;
    sint32_least s32l = 0L;
    float32 f32 = 0.0F;
    float64 f64 = 0.0;
    VoidPtr vp = NULL_PTR;
    ConstVoidPtr cvp = NULL_PTR;
    Std_VersionInfoType ver = {0U, 0U, 1U, 0U, 0U};
    Std_TransformerError xfrm_err = {0U, STD_TRANSFORMER_UNSPECIFIED};
    Std_TransformerForwardCode fwd = E_SAFETY_INVALID_CRC;
    Std_MessageTypeType msg_type = STD_MESSAGETYPE_REQUEST;
    Std_MessageResultType msg_res = STD_MESSAGERESULT_OK;
    StatusType osek_status = E_OK;

    (void)flag; (void)u8; (void)u16; (void)u32; (void)u64;
    (void)s8; (void)s16; (void)s32; (void)s64;
    (void)u8l; (void)u16l; (void)u32l; (void)s8l; (void)s16l; (void)s32l;
    (void)f32; (void)f64; (void)vp; (void)cvp;
    (void)ver; (void)xfrm_err; (void)fwd; (void)msg_type; (void)msg_res;
    (void)osek_status;
    return (STD_HIGH == STD_ON && STD_LOW == STD_OFF && STD_ACTIVE != STD_IDLE &&
            FALSE == (boolean)0 && E_NOT_OK != E_OK && RTE_E_OK == 0U &&
            RTE_E_UNCONNECTED == 134U &&
            Rte_HasOverlayedError(RTE_E_LOST_DATA) &&
            !Rte_HasOverlayedError(RTE_E_OK) &&
            Rte_IsInfrastructureError(RTE_E_UNCONNECTED) &&
            !Rte_IsInfrastructureError(RTE_E_INVALID) &&
            Rte_ApplicationError(RTE_E_INVALID) == 1U) ? RTE_E_OK : E_NOT_OK;
}
""",
            )

    def test_custom_platform_profile_snapshot_and_compile(self):
        profile = ar_gen.PlatformProfile(
            cpu_type=ar_gen.CpuType.CPU_TYPE_64,
            cpu_bit_order=ar_gen.CpuBitOrder.MSB_FIRST,
            cpu_byte_order=ar_gen.CpuByteOrder.HIGH_BYTE_FIRST,
        )
        config = ar_gen.GeneratorConfig(
            platform=profile,
            generate_platform_types=True,
            generate_std_types=False,
            generate_comstack_types=False,
            generate_rte_header=False,
        )
        generator = ar_gen.BaseHeaderGenerator(config)
        with tempfile.TemporaryDirectory() as tmpdir:
            written = generator.generate(tmpdir)
            self.assertEqual([os.path.basename(p) for p in written], ["Platform_Types.h"])
            self.assert_generated_dir(tmpdir, "base_headers_64bit_be")
            self.assert_compiles_c(
                tmpdir,
                headers=["Platform_Types.h"],
                c_body="""
int check_profile(void)
{
    return (CPU_TYPE == CPU_TYPE_64) &&
           (CPU_BIT_ORDER == MSB_FIRST) &&
           (CPU_BYTE_ORDER == HIGH_BYTE_FIRST);
}
""",
            )

    def test_vendor_bsw_config_skips_all_base_headers(self):
        config = ar_gen.GeneratorConfig.vendor_bsw()
        generator = ar_gen.BaseHeaderGenerator(config)
        with tempfile.TemporaryDirectory() as tmpdir:
            written = generator.generate(tmpdir)
            self.assertEqual(written, [])
            self.assertEqual(os.listdir(tmpdir), [])

    def test_selective_header_generation(self):
        config = ar_gen.GeneratorConfig(
            generate_platform_types=False,
            generate_std_types=True,
            generate_comstack_types=False,
            generate_rte_header=True,
        )
        generator = ar_gen.BaseHeaderGenerator(config)
        with tempfile.TemporaryDirectory() as tmpdir:
            written = generator.generate(tmpdir)
            self.assertEqual(
                sorted(os.path.basename(p) for p in written),
                ["Rte.h", "Std_Types.h"],
            )

    def test_rte_type_header_compiles_with_standalone_base_headers(self):
        workspace = autosar.xml.Workspace()
        packages = dict(zip(
            ["BaseTypes", "ImplementationDataTypes"],
            workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes"),
        ))
        uint8_base = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base)
        uint8_impl = ar_element.ImplementationDataType(
            "uint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base.ref()),
            type_emitter="Platform_Types.h",
        )
        packages["ImplementationDataTypes"].append(uint8_impl)
        sw_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl.ref())
        inactive_active = ar_element.ImplementationDataType(
            "InactiveActive_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=sw_props,
        )
        packages["ImplementationDataTypes"].append(inactive_active)
        rec_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active.ref())
        member = ar_element.ImplementationDataTypeElement(
            "Status",
            category="TYPE_REFERENCE",
            sw_data_def_props=rec_props,
        )
        record_type = ar_element.ImplementationDataType(
            "MyRecord_T",
            category="STRUCTURE",
            sub_elements=[member],
        )
        packages["ImplementationDataTypes"].append(record_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        config = ar_gen.GeneratorConfig.standalone()
        with tempfile.TemporaryDirectory() as tmpdir:
            ar_gen.BaseHeaderGenerator(config).generate(tmpdir)
            ar_gen.TypeGenerator(implementation, config=config).write_type_header(tmpdir)
            self.assert_compiles_c(
                tmpdir,
                headers=["Rte_Type.h"],
                c_body="""
MyRecord_T make_record(void)
{
    MyRecord_T r;
    r.Status = 1U;
    return r;
}
""",
            )


if __name__ == "__main__":
    unittest.main()
