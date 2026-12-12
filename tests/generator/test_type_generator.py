"""Unit tests for type generator"""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import tempfile
import unittest
import cfile
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
import autosar.xml  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.model.element as rte_element  # noqa E402
from autosar.model import ImplementationModel # noqa E402
import autosar.generator # noqa E402


class TestDataTypeDependencyTrees(unittest.TestCase):

    def test_custom_base_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "MyUInt8Base")
        self.assertIsInstance(data_type, rte_element.BaseType)

    def test_base_type_without_native_declaration(self):
        # Setup
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("uint8")
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 0)

    def test_scalar_type_of_custom_base_type(self):
        # Setup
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 2)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "MyUInt8Base")
        self.assertIsInstance(data_type, rte_element.BaseType)
        data_type = data_types[1]
        self.assertEqual(data_type.name, "MyUInt8")
        self.assertIsInstance(data_type, rte_element.ScalarType)

    def test_type_reference(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))

        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        package = workspace.find("DataTypes/ImplementationDataTypes")
        assert isinstance(package, ar_element.Package)
        workspace.append(package)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint8_impl_type = ar_element.ImplementationDataType("uint8",
                                                            category="VALUE",
                                                            sw_data_def_props=sw_data_def_props,
                                                            type_emitter="Platform")
        packages["ImplementationDataTypes"].append(uint8_impl_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
        inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                              category="TYPE_REFERENCE",
                                                              sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(inactive_active_t)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(inactive_active_t)

        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "InactiveActive_T")
        self.assertIsInstance(data_type, rte_element.RefType)

    def test_array_of_platform_base_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Array_T")
        self.assertIsInstance(data_type, rte_element.ArrayType)

    def test_array_of_custom_base_type(self):
        # Setup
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Array_T")
        self.assertIsInstance(data_type, rte_element.ArrayType)

    def test_array_of_type_reference(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))

        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        package = workspace.find("DataTypes/ImplementationDataTypes")
        assert isinstance(package, ar_element.Package)
        workspace.append(package)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        value_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="VALUE",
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)

        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 2)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "InactiveActive_T")
        self.assertIsInstance(data_type, rte_element.ScalarType)
        data_type = data_types[1]
        self.assertEqual(data_type.name, "Array_T")
        self.assertIsInstance(data_type, rte_element.ArrayType)

    def test_record_of_platform_base_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement('First',
                                                               category="VALUE",
                                                               sw_data_def_props=sw_data_def_props)
        record_type = ar_element.ImplementationDataType('Record_T',
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Record_T")
        self.assertIsInstance(data_type, rte_element.RecordType)

    def test_record_with_base_type_member(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("First",
                                                               category="VALUE",
                                                               sw_data_def_props=sw_data_def_props)
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 1)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "Record_T")
        self.assertIsInstance(data_type, rte_element.RecordType)

    def test_record_with_type_reference_member(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        uint32_base_type = ar_element.SwBaseType("uint32")
        packages["BaseTypes"].append(uint32_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint32_impl_type = ar_element.ImplementationDataType("uint32",
                                                             category="VALUE",
                                                             sw_data_def_props=sw_data_def_props,
                                                             type_emitter="Platform_Types")
        packages["ImplementationDataTypes"].append(uint32_impl_type)
        inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                              category="VALUE",
                                                              sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(inactive_active_t)

        record_members = []
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active_t.ref())
        record_members.append(ar_element.ImplementationDataTypeElement("First",
                                                                       category="TYPE_REFERENCE",
                                                                       sw_data_def_props=sw_data_def_props))
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint32_impl_type.ref())
        record_members.append(ar_element.ImplementationDataTypeElement("Second",
                                                                       category="TYPE_REFERENCE",
                                                                       sw_data_def_props=sw_data_def_props))
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=record_members)
        packages["ImplementationDataTypes"].append(record_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        data_types = type_generator.gen_data_type_creation_order()
        self.assertEqual(len(data_types), 2)
        data_type = data_types[0]
        self.assertEqual(data_type.name, "InactiveActive_T")
        self.assertIsInstance(data_type, rte_element.ScalarType)
        data_type = data_types[1]
        self.assertEqual(data_type.name, "Record_T")
        self.assertIsInstance(data_type, rte_element.RecordType)


class TestTypeGenerator(unittest.TestCase):

    def test_custom_base_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = 'typedef unsigned char MyUInt8Base;'
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_base_type_without_native_declaration(self):
        # Setup
        workspace = autosar.xml.Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType("uint8")
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(base_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        self.assertEqual(type_generator.write_type_defs_str(), "")

    def test_scalar_type_of_custom_base_type(self):
        # Setup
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''typedef unsigned char MyUInt8Base;
typedef MyUInt8Base MyUInt8;'''
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_scalar_type_of_platform_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        impl_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                      category="VALUE",
                                                      sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(impl_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = 'typedef uint8 InactiveActive_T;'
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_type_reference(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))

        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        package = workspace.find("DataTypes/ImplementationDataTypes")
        assert isinstance(package, ar_element.Package)
        workspace.append(package)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint8_impl_type = ar_element.ImplementationDataType("uint8",
                                                            category="VALUE",
                                                            sw_data_def_props=sw_data_def_props,
                                                            type_emitter="Platform")
        packages["ImplementationDataTypes"].append(uint8_impl_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(inactive_active_t)
        implementation.create_from_element(platform_alias)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = 'typedef uint8 InactiveActive_T;'
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_array_of_platform_base_type(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = 'typedef uint8 Array_T[8];'
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_array_of_custom_base_type(self):
        # Setup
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

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = 'typedef unsigned char Array_T[8];'
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_array_of_type_reference(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))

        uint8_base_type = ar_element.SwBaseType('uint8')
        packages["BaseTypes"].append(uint8_base_type)
        package = workspace.find("DataTypes/ImplementationDataTypes")
        assert isinstance(package, ar_element.Package)
        workspace.append(package)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        value_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(value_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=value_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="TYPE_REFERENCE",
                                                               array_size=3,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("Array_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(array_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''typedef uint8 InactiveActive_T;
typedef InactiveActive_T Array_T[3];'''
        self.assertEqual(type_generator.write_type_defs_str(), expected)

    def test_record_with_platform_base_type_member(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("First",
                                                               category="VALUE",
                                                               sw_data_def_props=sw_data_def_props)
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(record_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = '''struct Rte_struct_Record_T
{
    uint8 First;
};
typedef struct Rte_struct_Record_T Record_T;'''
        self.assertEqual(expected, type_generator.write_type_defs_str())

    def test_record_with_base_type_member(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("MyUInt8Base", native_declaration="unsigned char")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("First",
                                                               category="VALUE",
                                                               sw_data_def_props=sw_data_def_props)
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        # Test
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
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        uint32_base_type = ar_element.SwBaseType("uint32")
        packages["BaseTypes"].append(uint32_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint32_impl_type = ar_element.ImplementationDataType("uint32",
                                                             category="VALUE",
                                                             sw_data_def_props=sw_data_def_props,
                                                             type_emitter="Platform_Types")
        packages["ImplementationDataTypes"].append(uint32_impl_type)
        inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                              category="VALUE",
                                                              sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(inactive_active_t)

        record_members = []
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active_t.ref())
        record_members.append(ar_element.ImplementationDataTypeElement("First",
                                                                       category="TYPE_REFERENCE",
                                                                       sw_data_def_props=sw_data_def_props))
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint32_impl_type.ref())
        record_members.append(ar_element.ImplementationDataTypeElement("Second",
                                                                       category="TYPE_REFERENCE",
                                                                       sw_data_def_props=sw_data_def_props))
        record_type = ar_element.ImplementationDataType('Record_T',
                                                        category="STRUCTURE",
                                                        sub_elements=record_members)
        packages["ImplementationDataTypes"].append(record_type)

        # Test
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

    def test_write_type_header(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        impl_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                      category="VALUE",
                                                      sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(impl_type)

        # Test
        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type)
        type_generator = autosar.generator.TypeGenerator(implementation)
        expected = """#ifndef RTE_TYPE_H_
#define RTE_TYPE_H_

#ifdef __cplusplus
extern "C"
{
#endif

/***********************************
*             INCLUDES             *
************************************/
#include "Rte.h"

/***********************************
*     CONSTANTS AND DATA TYPES     *
************************************/

typedef uint8 InactiveActive_T;

#ifdef __cplusplus
}
#endif // __cplusplus
#endif // RTE_TYPE_H_"""
        self.assertEqual(type_generator.write_type_header_str(), expected)
        with tempfile.TemporaryDirectory() as tmpdir:
            type_generator.write_type_header(tmpdir)
            with open(os.path.join(tmpdir, "Rte_Type.h"), "r", encoding="utf-8") as fp:
                self.assertEqual(fp.read(), expected + "\n")

    def test_custom_style_options(self):
        # Setup
        workspace = autosar.xml.Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("First",
                                                               category="VALUE",
                                                               sw_data_def_props=sw_data_def_props)
        record_type = ar_element.ImplementationDataType("Record_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(record_type)

        # Test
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
        expected_header = """#ifndef RTE_TYPE_H_
#define RTE_TYPE_H_

#ifdef __cplusplus
extern "C"
{
#endif

/***********************************
*             INCLUDES             *
************************************/
#include "Rte.h"

/***********************************
*     CONSTANTS AND DATA TYPES     *
************************************/

struct Rte_struct_Record_T {
  uint8 First;
};
typedef struct Rte_struct_Record_T Record_T;

#ifdef __cplusplus
}
#endif // __cplusplus
#endif // RTE_TYPE_H_"""
        self.assertEqual(type_generator.write_type_header_str(), expected_header)


if __name__ == '__main__':
    unittest.main()
