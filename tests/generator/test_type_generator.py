"""Unit tests for type generator (Rte_Type.h)."""

# pylint: disable=missing-class-docstring, missing-function-docstring, too-many-lines
import os
import sys
import tempfile
import unittest
import cfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import autosar.xml  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.model.element as rte_element  # noqa E402
from autosar.model import ImplementationModel, ModelValidationError  # noqa E402
import autosar.generator  # noqa E402
from test_support import GeneratorTestCase  # noqa E402


def _make_platform_workspace() -> tuple[
    autosar.xml.Workspace,
    dict[str, ar_element.Package],
    dict[str, ar_element.ImplementationDataType],
]:
    """Helper creating a workspace with standard Platform uint8/uint16/uint32 types."""
    workspace = autosar.xml.Workspace()
    base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
    platform_types: dict[str, ar_element.ImplementationDataType] = {}
    for name, bits in [("uint8", 8), ("uint16", 16), ("uint32", 32)]:
        base_t = ar_element.SwBaseType(name, size=bits, encoding="NONE")
        base_pkg.append(base_t)
        impl_t = ar_element.ImplementationDataType(
            name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_t.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(impl_t)
        platform_types[name] = impl_t
    return workspace, {"BaseTypes": base_pkg, "ImplementationDataTypes": impl_pkg}, platform_types


class TestDataTypeDependencyTrees(unittest.TestCase):

    def test_custom_base_type_produces_no_typedef_entry(self):
        # [SWS_Rte_07104]: SwBaseType alone never emits a typedef.
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        package.append(base_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 0)

    def test_base_type_without_native_declaration(self):
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("uint8")
        package.append(base_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 0)

    def test_scalar_type_of_custom_base_type(self):
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        impl_type = ar_element.ImplementationDataType("MyUInt8",
                                                      category="VALUE",
                                                      sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(impl_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "MyUInt8")
        self.assertIsInstance(data_type, rte_element.ScalarType)

    def test_type_reference(self):
        workspace, packages, platform = _make_platform_workspace()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref())
        inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                              category="TYPE_REFERENCE",
                                                              sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(inactive_active_t)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(inactive_active_t)

        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "InactiveActive_T")
        self.assertIsInstance(data_type, rte_element.RefType)

    def test_array_of_platform_type(self):
        workspace, packages, platform = _make_platform_workspace()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref())
        sub_element = ar_element.ImplementationDataTypeElement('Element',
                                                               category="TYPE_REFERENCE",
                                                               array_size=8,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Array_T")
        self.assertIsInstance(data_type, rte_element.ArrayType)

    def test_array_of_custom_base_type(self):
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType('MyUInt8Base', native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement('Element',
                                                               category="VALUE",
                                                               array_size=8,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Array_T")
        self.assertIsInstance(data_type, rte_element.ArrayType)

    def test_array_of_type_reference(self):
        workspace, packages, platform = _make_platform_workspace()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref())
        value_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(value_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=value_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement('Element',
                                                               category="TYPE_REFERENCE",
                                                               array_size=3,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType('Array_T',
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)

        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 2)
        self.assertEqual(data_types[0].name, "InactiveActive_T")
        self.assertIsInstance(data_types[0], rte_element.RefType)
        self.assertEqual(data_types[1].name, "Array_T")
        self.assertIsInstance(data_types[1], rte_element.ArrayType)

    def test_record_with_type_reference_member(self):
        workspace, packages, platform = _make_platform_workspace()
        inactive_active_t = ar_element.ImplementationDataType(
            "InactiveActive_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        )
        packages["ImplementationDataTypes"].append(inactive_active_t)

        record_members = [
            ar_element.ImplementationDataTypeElement(
                "First",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active_t.ref()),
            ),
            ar_element.ImplementationDataTypeElement(
                "Second",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint32"].ref()),
            ),
        ]
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=record_members)
        packages["ImplementationDataTypes"].append(record_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 2)
        self.assertEqual(data_types[0].name, "InactiveActive_T")
        self.assertIsInstance(data_types[0], rte_element.RefType)
        self.assertEqual(data_types[1].name, "Record_T")
        self.assertIsInstance(data_types[1], rte_element.RecordType)


class TestTypeGenerator(GeneratorTestCase):

    def test_custom_base_type_alone_emits_nothing(self):
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        package.append(base_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "")

    def test_base_type_without_native_declaration(self):
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("uint8")
        package.append(base_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "")

    def test_scalar_type_of_custom_base_type(self):
        # [SWS_Rte_07104] & Example 5.19: emits typedef <nativeDeclaration> <name>; directly
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        impl_type = ar_element.ImplementationDataType("MyUInt8",
                                                      category="VALUE",
                                                      sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(impl_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "typedef unsigned char MyUInt8;")

    def test_scalar_type_without_native_declaration_rejected(self):
        # [SWS_Rte_06711]
        workspace = autosar.xml.Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType("uint8")
        base_pkg.append(base_type)
        impl_type = ar_element.ImplementationDataType(
            "BadScalar_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
        )
        impl_pkg.append(impl_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        with self.assertRaises(ModelValidationError):
            type_generator.write_type_defs_str()

    def test_platform_self_named_scalar_omits_typedef(self):
        # Figure 5.3: uint8 (VALUE) -> uint8 (SwBaseType without nativeDeclaration) emits no typedef.
        workspace = autosar.xml.Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType("uint8")
        base_pkg.append(base_type)
        impl_type = ar_element.ImplementationDataType(
            "uint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
        )
        impl_pkg.append(impl_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "")

    def test_type_reference(self):
        workspace, packages, platform = _make_platform_workspace()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref())
        inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                              category="TYPE_REFERENCE",
                                                              sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(inactive_active_t)
        platform_alias = ar_element.ImplementationDataType(
            "PlatformAlias_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=sw_data_def_props,
            type_emitter="Platform")
        packages["ImplementationDataTypes"].append(platform_alias)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(inactive_active_t)
        implementation.create_from_element(platform_alias)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), 'typedef uint8 InactiveActive_T;')

    def test_array_of_platform_type(self):
        workspace, packages, platform = _make_platform_workspace()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="TYPE_REFERENCE",
                                                               array_size=8,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), 'typedef uint8 Array_T[8];')

    def test_array_of_custom_base_type(self):
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="VALUE",
                                                               array_size=8,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), 'typedef unsigned char Array_T[8];')

    def test_array_of_type_reference(self):
        workspace, packages, platform = _make_platform_workspace()
        value_type = ar_element.ImplementationDataType(
            "InactiveActive_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        )
        packages["ImplementationDataTypes"].append(value_type)
        sub_element = ar_element.ImplementationDataTypeElement(
            "Element",
            category="TYPE_REFERENCE",
            array_size=3,
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=value_type.ref()),
        )
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''typedef uint8 InactiveActive_T;
typedef InactiveActive_T Array_T[3];'''
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_record_with_base_type_member(self):
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sub_element = ar_element.ImplementationDataTypeElement(
            "First",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
        )
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''struct Rte_struct_Record_T
{
    unsigned char First;
};
typedef struct Rte_struct_Record_T Record_T;'''
        self.assertEqual(expected, type_generator.write_type_defs_str())

    def test_record_with_type_reference_members(self):
        workspace, packages, platform = _make_platform_workspace()
        inactive_active_t = ar_element.ImplementationDataType(
            "InactiveActive_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        )
        packages["ImplementationDataTypes"].append(inactive_active_t)

        record_members = [
            ar_element.ImplementationDataTypeElement(
                "First",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active_t.ref()),
            ),
            ar_element.ImplementationDataTypeElement(
                "Second",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint32"].ref()),
            ),
        ]
        record_type = ar_element.ImplementationDataType('Record_T',
                                                        category="STRUCTURE",
                                                        sub_elements=record_members)
        packages["ImplementationDataTypes"].append(record_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''typedef uint8 InactiveActive_T;
struct Rte_struct_Record_T
{
    InactiveActive_T First;
    uint32 Second;
};
typedef struct Rte_struct_Record_T Record_T;'''
        self.assertEqual(expected, type_generator.write_type_defs_str())

    def test_write_type_header_and_custom_style_options(self):
        workspace, packages, platform = _make_platform_workspace()
        member = ar_element.ImplementationDataTypeElement(
            "First",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        )
        record_type = ar_element.ImplementationDataType("Record_T", category="STRUCTURE", sub_elements=[member])
        packages["ImplementationDataTypes"].append(record_type)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        style = cfile.StyleOptions(
            break_before_braces=cfile.BreakBeforeBraces.ATTACH,
            indent_width=2,
            indent_pp_directives=cfile.PPDirectiveIndent.AFTER_HASH,
            pp_indent_width=2,
        )
        type_generator = autosar.generator.TypeGenerator(implementation, style=style)
        expected_defs = '''struct Rte_struct_Record_T {
  uint8 First;
};
typedef struct Rte_struct_Record_T Record_T;'''
        self.assertEqual(type_generator.write_type_defs_str(), expected_defs)
        header_str = type_generator.write_type_header_str()
        self.assertIn('#include "Rte.h"', header_str)
        self.assertIn('#include "Platform_Types.h"', header_str)
        self.assertIn(expected_defs, header_str)
        with tempfile.TemporaryDirectory() as tmpdir:
            type_generator.write_type_header(tmpdir)
            with open(os.path.join(tmpdir, "Rte_Type.h"), "r", encoding="utf-8") as fp:
                self.assertEqual(fp.read(), header_str + "\n")


class TestTypeGeneratorSwsCompliance(GeneratorTestCase):

    def test_symbol_props_and_rte_schm_filtering(self):
        # [SWS_Rte_06716], [SWS_Rte_06717], [SWS_Rte_06712]
        workspace = autosar.xml.Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        u8_base = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        base_pkg.append(u8_base)
        vendor_t = ar_element.ImplementationDataType(
            "MyUint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            symbol_props=ar_element.SymbolProps("MyUint8", "MyUint8OfVendorNil"),
        )
        rte_reserved = ar_element.ImplementationDataType(
            "Rte_Internal_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        schm_reserved = ar_element.ImplementationDataType(
            "SchM_Internal_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        impl_pkg.append(vendor_t)
        impl_pkg.append(rte_reserved)
        impl_pkg.append(schm_reserved)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(vendor_t)
        implementation.create_from_element(rte_reserved)
        implementation.create_from_element(schm_reserved)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "typedef unsigned char MyUint8OfVendorNil;")

    def test_deduplication_and_conflict_rejection(self):
        # [SWS_Rte_07105], [SWS_Rte_06719], [SWS_Rte_CONSTR_09097], [SWS_Rte_03894]
        workspace = autosar.xml.Workspace()
        base_pkg, pkg_a, pkg_b = workspace.make_packages("BaseTypes", "PkgA", "PkgB")
        u8_base = ar_element.SwBaseType("u8", native_declaration="unsigned char")
        u16_base = ar_element.SwBaseType("u16", native_declaration="unsigned short")
        base_pkg.append(u8_base)
        base_pkg.append(u16_base)

        dup_a = ar_element.ImplementationDataType(
            "SameType_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        dup_b = ar_element.ImplementationDataType(
            "SameType_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        pkg_a.append(dup_a)
        pkg_b.append(dup_b)

        impl = ImplementationModel(workspace)
        impl.create_from_element(dup_a)
        impl.create_from_element(dup_b)
        self.assertEqual(autosar.generator.TypeGenerator(impl).write_type_defs_str(),
                         "typedef unsigned char SameType_T;")

        # Conflicting definitions for the same symbol -> ModelValidationError ([SWS_Rte_06719])
        bad_a = ar_element.ImplementationDataType(
            "Conflict_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        bad_b = ar_element.ImplementationDataType(
            "Conflict_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u16_base.ref()),
        )
        pkg_a.append(bad_a)
        pkg_b.append(bad_b)
        impl_conflict = ImplementationModel(workspace)
        impl_conflict.create_from_element(bad_a)
        impl_conflict.create_from_element(bad_b)
        with self.assertRaises(ModelValidationError):
            autosar.generator.TypeGenerator(impl_conflict).write_type_defs_str()

        # Header emitter takes precedence over RTE ([SWS_Rte_03894])
        hdr_a = ar_element.ImplementationDataType(
            "ExtType_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            type_emitter="VendorTypes.h",
        )
        hdr_b = ar_element.ImplementationDataType(
            "ExtType_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            type_emitter="RTE",
        )
        pkg_a.append(hdr_a)
        pkg_b.append(hdr_b)
        impl_hdr = ImplementationModel(workspace)
        impl_hdr.create_from_element(hdr_a)
        impl_hdr.create_from_element(hdr_b)
        gen_hdr = autosar.generator.TypeGenerator(impl_hdr)
        self.assertEqual(gen_hdr.write_type_defs_str(), "")
        self.assertIn('#include "VendorTypes.h"', gen_hdr.write_type_header_str())

        # Two different header emitters -> ModelValidationError ([SWS_Rte_CONSTR_09097])
        err_a = ar_element.ImplementationDataType(
            "DualHdr_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            type_emitter="VendorA.h",
        )
        err_b = ar_element.ImplementationDataType(
            "DualHdr_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            type_emitter="VendorB.h",
        )
        pkg_a.append(err_a)
        pkg_b.append(err_b)
        impl_err = ImplementationModel(workspace)
        impl_err.create_from_element(err_a)
        impl_err.create_from_element(err_b)
        with self.assertRaises(ModelValidationError):
            autosar.generator.TypeGenerator(impl_err).write_type_defs_str()

    def test_multidim_arrays_and_pointer_to_array(self):
        # Figure 5.5, [SWS_Rte_07111], [SWS_Rte_02317], [SWS_Rte_02318]
        workspace, packages, platform = _make_platform_workspace()
        u8_base = ar_element.SwBaseType("MyU8", native_declaration="unsigned char")
        packages["BaseTypes"].append(u8_base)

        dim2 = ar_element.ImplementationDataTypeElement(
            "SecondDim",
            category="TYPE_REFERENCE",
            array_size=10,
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        )
        dim1 = ar_element.ImplementationDataTypeElement(
            "FirstDim", category="ARRAY", array_size=15, sub_elements=[dim2]
        )
        arr_2d = ar_element.ImplementationDataType("ArrArrD", category="ARRAY", sub_elements=[dim1])
        packages["ImplementationDataTypes"].append(arr_2d)

        ptr_arr_val = ar_element.ImplementationDataType(
            "ByteBufPtr_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="VALUE",
                    array_size=32,
                    array_impl_policy=ar_enum.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
                )
            ],
        )
        packages["ImplementationDataTypes"].append(ptr_arr_val)

        ptr_arr_ref = ar_element.ImplementationDataType(
            "U16BufPtr_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="TYPE_REFERENCE",
                    array_size=16,
                    array_impl_policy=ar_enum.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
                )
            ],
        )
        packages["ImplementationDataTypes"].append(ptr_arr_ref)

        impl = ImplementationModel(workspace)
        impl.create_from_element(arr_2d)
        impl.create_from_element(ptr_arr_val)
        impl.create_from_element(ptr_arr_ref)
        gen = autosar.generator.TypeGenerator(impl)
        expected = "\n".join([
            "typedef uint8 ArrArrD[15][10];",
            "typedef unsigned char* ByteBufPtr_T;",
            "typedef uint16* U16BufPtr_T;",
        ])
        self.assertEqual(gen.write_type_defs_str(), expected)

    def test_arrays_of_struct_union_and_pointer(self):
        # [SWS_Rte_03609]/[06706], [SWS_Rte_03610]/[06707], [SWS_Rte_06708]
        workspace, packages, platform = _make_platform_workspace()

        struct_arr = ar_element.ImplementationDataType(
            "PointArray_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "PointElem",
                    category="STRUCTURE",
                    array_size=4,
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "x",
                            category="TYPE_REFERENCE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint16"].ref()
                            ),
                        ),
                        ar_element.ImplementationDataTypeElement(
                            "y",
                            category="TYPE_REFERENCE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint16"].ref()
                            ),
                        ),
                    ],
                )
            ],
        )
        union_arr = ar_element.ImplementationDataType(
            "VariantArray_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "VariantElem",
                    category="UNION",
                    array_size=2,
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "asByte",
                            category="TYPE_REFERENCE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint8"].ref()
                            ),
                        ),
                        ar_element.ImplementationDataTypeElement(
                            "asWord",
                            category="TYPE_REFERENCE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint16"].ref()
                            ),
                        ),
                    ],
                )
            ],
        )
        ptr_arr = ar_element.ImplementationDataType(
            "PtrArray_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="DATA_REFERENCE",
                    array_size=3,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        ptr_target_props=ar_element.SwPointerTargetProps(
                            "TYPE_REFERENCE",
                            ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint8"].ref(),
                                impl_policy=ar_enum.SwImplPolicy.CONST,
                            ),
                        )
                    ),
                )
            ],
        )
        for item in (struct_arr, union_arr, ptr_arr):
            packages["ImplementationDataTypes"].append(item)

        impl = ImplementationModel(workspace)
        for item in (struct_arr, union_arr, ptr_arr):
            impl.create_from_element(item)
        gen = autosar.generator.TypeGenerator(impl)
        expected = """typedef struct
{
    uint16 x;
    uint16 y;
} PointElem;
typedef PointElem PointArray_T[4];
typedef const uint8* PtrArray_T[3];
typedef union
{
    uint8 asByte;
    uint16 asWord;
} VariantElem;
typedef VariantElem VariantArray_T[2];"""
        self.assertEqual(gen.write_type_defs_str(), expected)

    def test_pointer_qualifiers(self):
        # [SWS_Rte_07148], [SWS_Rte_07149], [SWS_Rte_07166], [SWS_Rte_07036], [SWS_Rte_07037]
        workspace, packages, platform = _make_platform_workspace()
        ptr = ar_element.ImplementationDataType(
            "ConstVolatilePtr_T",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_policy=ar_enum.SwImplPolicy.CONST,
                additional_native_type_qualifier="volatile",
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["uint32"].ref(),
                        impl_policy=ar_enum.SwImplPolicy.CONST,
                        additional_native_type_qualifier="volatile",
                    ),
                ),
            ),
        )
        packages["ImplementationDataTypes"].append(ptr)

        impl = ImplementationModel(workspace)
        impl.create_from_element(ptr)
        gen = autosar.generator.TypeGenerator(impl)
        self.assertEqual(
            gen.write_type_defs_str(),
            "typedef const volatile uint32* const volatile ConstVolatilePtr_T;",
        )

    def test_comprehensive_rte_type_header_snapshot_and_c99_compile(self):
        """
        End-to-end snapshot and strict C99 compile verification covering:
        - Primitive VALUE, TYPE_REFERENCE, SymbolProps
        - Multi-dim ARRAY, payloadAsPointerToArray, ARRAY of STRUCTURE
        - STRUCTURE with nested struct, union, array, pointer members
        - Self-referential STRUCTURE (Appendix F.4, Listing F.3 DataSet)
        - Mutually-referential STRUCTUREs (NodeA <-> NodeB)
        - UNION with nested struct (Figure 5.8 UnionFoo)
        - Pointer DATA_REFERENCE with const qualifiers (Figure 5.10)
        - C-typed PerInstanceMemory ([SWS_Rte_07133]) & Rte_Cs_TransactionHandleType ([SWS_Rte_08732])
        """
        workspace, packages, platform = _make_platform_workspace()
        u8_base = ar_element.SwBaseType("MyUint8Base", size=8, encoding="NONE", native_declaration="unsigned char")
        u16_base = ar_element.SwBaseType("MyUint16Base", size=16, encoding="NONE", native_declaration="unsigned short")
        packages["BaseTypes"].append(u8_base)
        packages["BaseTypes"].append(u16_base)

        # Primitive with SymbolProps (Figure 5.11)
        my_u8 = ar_element.ImplementationDataType(
            "MyUint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
            symbol_props=ar_element.SymbolProps("MyUint8", "MyUint8OfVendorNil"),
        )
        packages["ImplementationDataTypes"].append(my_u8)

        # 2D Array (Figure 5.5)
        arr_2d = ar_element.ImplementationDataType(
            "ArrArrD",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "FirstDim",
                    category="ARRAY",
                    array_size=15,
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "SecondDim",
                            category="TYPE_REFERENCE",
                            array_size=10,
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=platform["uint8"].ref()
                            ),
                        )
                    ],
                )
            ],
        )
        packages["ImplementationDataTypes"].append(arr_2d)

        # Union with nested struct (Figure 5.8)
        union_foo = ar_element.ImplementationDataType(
            "UnionFoo",
            category="UNION",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "TheWord",
                    category="VALUE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u16_base.ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "TheBytes",
                    category="STRUCTURE",
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "FirstByte",
                            category="VALUE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
                        ),
                        ar_element.ImplementationDataTypeElement(
                            "SecondByte",
                            category="VALUE",
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
                        ),
                    ],
                ),
            ],
        )
        packages["ImplementationDataTypes"].append(union_foo)

        # Self-referential DataSet (Appendix F.4, Listing F.3)
        data_set = ar_element.ImplementationDataType("DataSet", category="STRUCTURE")
        packages["ImplementationDataTypes"].append(data_set)
        data_set.append(ar_element.ImplementationDataTypeElement(
            "data1",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint32"].ref()),
        ))
        data_set.append(ar_element.ImplementationDataTypeElement(
            "data2",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
        ))
        data_set.append(ar_element.ImplementationDataTypeElement(
            "dataSetPtr",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(impl_data_type_ref=data_set.ref()),
                )
            ),
        ))
        data_set.append(ar_element.ImplementationDataTypeElement(
            "substruct",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "sub1",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "sub2",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
                ),
            ],
        ))
        data_set.append(ar_element.ImplementationDataTypeElement(
            "samples",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Item",
                    category="TYPE_REFERENCE",
                    array_size=4,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["uint16"].ref()
                    ),
                )
            ],
        ))

        # Mutually-referential NodeA <-> NodeB
        node_a = ar_element.ImplementationDataType("NodeA", category="STRUCTURE")
        node_b = ar_element.ImplementationDataType("NodeB", category="STRUCTURE")
        packages["ImplementationDataTypes"].append(node_a)
        packages["ImplementationDataTypes"].append(node_b)
        node_a.append(ar_element.ImplementationDataTypeElement(
            "bPtr",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(impl_data_type_ref=node_b.ref()),
                )
            ),
        ))
        node_b.append(ar_element.ImplementationDataTypeElement(
            "aPtr",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(impl_data_type_ref=node_a.ref()),
                )
            ),
        ))

        # Pointer to const DataSet (Figure 5.10)
        const_ptr = ar_element.ImplementationDataType(
            "ConstDataSetPtr",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=data_set.ref(),
                        impl_policy=ar_enum.SwImplPolicy.CONST,
                    ),
                )
            ),
        )
        packages["ImplementationDataTypes"].append(const_ptr)

        impl = ImplementationModel(workspace)
        for item in (my_u8, arr_2d, union_foo, data_set, node_a, const_ptr):
            impl.create_from_element(item)
        impl.add_pim_type("MySwc", "CounterType", "uint32")

        config = autosar.generator.GeneratorConfig.standalone()
        with tempfile.TemporaryDirectory() as tmpdir:
            autosar.generator.TypeGenerator(
                impl,
                config=config,
                include_cs_transaction_handle=True,
            ).write_type_header(tmpdir)
            self.assert_generated_dir(tmpdir, "rte_types_comprehensive")
            # Now add standalone base headers and compile-check strict C99!
            autosar.generator.BaseHeaderGenerator(config).generate(tmpdir)
            self.assert_compiles_c(
                tmpdir,
                headers=["Rte_Type.h"],
                c_body="""
void exercise_rte_types(void)
{
    MyUint8OfVendorNil v = 1U;
    ArrArrD mat = {{0U}};
    UnionFoo u;
    DataSet ds;
    ConstDataSetPtr p = &ds;
    NodeA a;
    NodeB b;
    Rte_PimType_MySwc_CounterType pim = 0UL;
    Rte_Cs_TransactionHandleType tx = {1U, 2U};

    u.TheWord = 0x1234U;
    u.TheBytes.FirstByte = v;
    ds.data1 = 42UL;
    ds.data2 = mat[0][0];
    ds.dataSetPtr = &ds;
    ds.substruct.sub1 = 1U;
    ds.substruct.sub2 = 2U;
    ds.samples[0] = 3U;
    a.bPtr = &b;
    b.aPtr = &a;
    (void)u; (void)p; (void)a; (void)b; (void)pim; (void)tx;
}
""",
            )


if __name__ == '__main__':
    unittest.main()
