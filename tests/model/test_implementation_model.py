"""Unit tests for RTE model data types"""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
from autosar.xml import Workspace  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
from autosar.xml.exception import InvalidReferenceError  # noqa E402
import autosar.model.element as rte_element  # noqa E402
import autosar.model.enumeration as rte_enum  # noqa E402
from autosar.model import ImplementationModel, MemberSpec, ModelValidationError  # noqa E402
from autosar.model.value_evaluator import get_literal_suffix  # noqa E402
from autosar.generator.type_generator import TypeGenerator  # noqa E402


class TestBaseType(unittest.TestCase):

    def test_unattached_type_does_not_enter_the_model(self):
        workspace = Workspace()
        implementation = ImplementationModel(workspace)
        base_type = ar_element.SwBaseType("MyBaseType")

        with self.assertRaisesRegex(InvalidReferenceError, "MyBaseType.*attached to a package"):
            implementation.create_from_element(base_type)

        self.assertEqual(implementation.data_types, {})
        self.assertEqual(implementation.gen_type_dependency_trees(), [])
        workspace.make_packages("DataTypes/BaseTypes").append(base_type)
        elem: rte_element.BaseType = implementation.create_from_element(base_type)
        self.assertEqual(elem.ref, "/DataTypes/BaseTypes/MyBaseType")

    def test_create_from_uint8_platform_base_type(self):
        # Setup
        workspace = Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType('uint8')
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.BaseType = implementation.create_from_element(base_type)
        self.assertEqual(elem.name, "uint8")
        self.assertIsNone(elem.native_declaration)

    def test_create_from_custom_uint8_base_type(self):
        # Setup
        workspace = Workspace()
        package = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType('MyUint8Base', native_declaration="unsigned char")
        package.append(base_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.BaseType = implementation.create_from_element(base_type)
        self.assertEqual(elem.name, base_type.name)
        self.assertEqual(elem.native_declaration, base_type.native_declaration)


class TestScalarType(unittest.TestCase):

    def test_create_from_custom_uint8_impl_type(self):
        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")

        base_type = ar_element.SwBaseType('MyUint8Base', native_declaration="unsigned char")
        packages[0].append(base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref())
        impl_type = ar_element.ImplementationDataType("MyUint8",
                                                      category="VALUE",
                                                      sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.ScalarType = implementation.create_from_element(impl_type)
        self.assertIsInstance(elem, rte_element.ScalarType)
        self.assertEqual(elem.name, "MyUint8")
        self.assertIsInstance(elem.base_type, rte_element.BaseType)
        self.assertEqual(elem.base_type.name, "MyUint8Base")
        self.assertEqual(elem.base_type.native_declaration, "unsigned char")


class TestRefType(unittest.TestCase):

    def test_create_from_uint8_impl_type(self):
        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")
        uint8_base_type = ar_element.SwBaseType('uint8', 8)
        packages[0].append(uint8_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint8_impl_type = ar_element.ImplementationDataType("uint8",
                                                            category="VALUE",
                                                            sw_data_def_props=sw_data_def_props,
                                                            type_emitter="Platform")
        packages[1].append(uint8_impl_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
        impl_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                      category="TYPE_REFERENCE",
                                                      sw_data_def_props=sw_data_def_props,
                                                      type_emitter="Rte")
        packages[1].append(impl_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.RefType = implementation.create_from_element(impl_type)
        self.assertIsInstance(elem, rte_element.RefType)
        self.assertEqual(elem.name, "InactiveActive_T")
        self.assertEqual(elem.type_emitter, "Rte")
        assert isinstance(elem.impl_type, rte_element.ScalarType)
        self.assertEqual(elem.impl_type.name, "uint8")
        self.assertEqual(elem.impl_type.type_emitter, "Platform")
        self.assertIsInstance(elem.impl_type.base_type, rte_element.BaseType)
        self.assertEqual(elem.impl_type.base_type.name, "uint8")
        self.assertIsNone(elem.impl_type.base_type.native_declaration)

    def test_gen_type_dependency_tree(self):

        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType('uint8', 8)
        packages[0].append(base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/InactiveActive_T")
        impl_type1 = ar_element.ImplementationDataType("PowerSwitch_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type1)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="DataTypes/BaseTypes/uint8")
        impl_type2 = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type2)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type1)

        # Test
        depency_trees = implementation.gen_type_dependency_trees()
        self.assertEqual(len(depency_trees), 1)
        root = depency_trees[0]
        self.assertEqual(root.data.ref, "/DataTypes/ImplementationDataTypes/PowerSwitch_T")
        self.assertEqual(len(root.children), 1)
        child = root.children[0]
        self.assertEqual(child.data.ref, "/DataTypes/ImplementationDataTypes/InactiveActive_T")
        self.assertEqual(len(child.children), 1)
        grand_child = child.children[0]
        self.assertEqual(grand_child.data.ref, "/DataTypes/BaseTypes/uint8")

    def test_gen_type_dependency_tree_with_more_depth(self):

        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType('uint8', 8)
        packages[0].append(base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/InactiveActive_T")
        impl_type1 = ar_element.ImplementationDataType("PowerSwitch_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type1)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/uint8")
        impl_type2 = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type2)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="DataTypes/BaseTypes/uint8")
        impl_type3 = ar_element.ImplementationDataType("uint8",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props,
                                                       type_emitter="Platform")
        packages[1].append(impl_type3)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type1)

        # Test
        depency_trees = implementation.gen_type_dependency_trees()
        self.assertEqual(len(depency_trees), 1)
        root = depency_trees[0]
        self.assertEqual(root.data.ref, "/DataTypes/ImplementationDataTypes/PowerSwitch_T")
        self.assertEqual(len(root.children), 1)
        child = root.children[0]
        self.assertEqual(child.data.ref, "/DataTypes/ImplementationDataTypes/InactiveActive_T")
        self.assertEqual(len(child.children), 1)
        grand_child = child.children[0]
        self.assertEqual(grand_child.data.ref, "/DataTypes/ImplementationDataTypes/uint8")
        self.assertEqual(len(grand_child.children), 1)
        ancestor = grand_child.children[0]
        self.assertEqual(ancestor.data.ref, "/DataTypes/BaseTypes/uint8")
        self.assertEqual(len(ancestor.children), 0)

    def test_get_type_creation_order(self):
        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType('uint8', 8)
        packages[0].append(base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/InactiveActive_T")
        impl_type1 = ar_element.ImplementationDataType("PowerSwitch_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type1)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="DataTypes/BaseTypes/uint8")
        impl_type2 = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type2)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type1)
        # Test
        depency_trees = implementation.gen_type_dependency_trees()
        creation_order = list(implementation.get_type_creation_order(depency_trees[0]))
        self.assertEqual(len(creation_order), 3)
        assert isinstance(creation_order[0].data, rte_element.BaseType)
        self.assertEqual(creation_order[0].data.name, "uint8")
        assert isinstance(creation_order[1].data, rte_element.ScalarType)
        self.assertEqual(creation_order[1].data.name, "InactiveActive_T")
        assert isinstance(creation_order[2].data, rte_element.RefType)
        self.assertEqual(creation_order[2].data.name, "PowerSwitch_T")

    def test_get_type_creation_order_with_more_depth(self):
        # Setup
        workspace = Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes",
                                           "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType('uint8', 8)
        packages[0].append(base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/InactiveActive_T")
        impl_type1 = ar_element.ImplementationDataType("PowerSwitch_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type1)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationDataTypes/uint8")
        impl_type2 = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="TYPE_REFERENCE",
                                                       sw_data_def_props=sw_data_def_props)
        packages[1].append(impl_type2)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="DataTypes/BaseTypes/uint8")
        impl_type3 = ar_element.ImplementationDataType("uint8",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props,
                                                       type_emitter="Platform")
        packages[1].append(impl_type3)

        implementation = ImplementationModel(workspace)
        implementation.create_from_element(impl_type1)

        # Test
        depency_trees = implementation.gen_type_dependency_trees()
        creation_order = list(implementation.get_type_creation_order(depency_trees[0]))
        self.assertEqual(len(creation_order), 4)
        assert isinstance(creation_order[0].data, rte_element.BaseType)
        self.assertEqual(creation_order[0].data.name, "uint8")
        assert isinstance(creation_order[1].data, rte_element.ScalarType)
        self.assertEqual(creation_order[1].data.name, "uint8")
        assert isinstance(creation_order[2].data, rte_element.RefType)
        self.assertEqual(creation_order[2].data.name, "InactiveActive_T")
        assert isinstance(creation_order[3].data, rte_element.RefType)
        self.assertEqual(creation_order[3].data.name, "PowerSwitch_T")


class TestArrayDataType(unittest.TestCase):

    def test_create_array_from_scalar_type(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="VALUE",
                                                               array_size=4,
                                                               sw_data_def_props=sw_data_def_props)
        impl_type = ar_element.ImplementationDataType("U8Array4_T",
                                                      category="ARRAY",
                                                      sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(impl_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.ArrayType = implementation.create_from_element(impl_type)
        self.assertIsInstance(elem, rte_element.ArrayType)
        self.assertEqual(elem.name, "U8Array4_T")
        self.assertEqual(len(elem.sub_elements), 1)
        sub_element = elem.sub_elements[0]
        self.assertIsInstance(sub_element, rte_element.ArrayTypeElement)
        self.assertEqual(sub_element.array_size, 4)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.ScalarType)
        self.assertEqual(data_type.base_type.ref, "/DataTypes/BaseTypes/uint8")

    def test_create_array_from_ref_type(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        value_type = ar_element.ImplementationDataType("InactiveActive_T",
                                                       category="VALUE",
                                                       sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(value_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=value_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="TYPE_REFERENCE",
                                                               array_size=2,
                                                               sw_data_def_props=sw_data_def_props)
        ref_type = ar_element.ImplementationDataType("U8Array4_T",
                                                     category="ARRAY",
                                                     sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(ref_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=value_type.ref())
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="TYPE_REFERENCE",
                                                               array_size=2,
                                                               sw_data_def_props=sw_data_def_props)
        array_type = ar_element.ImplementationDataType("InactiveActiveArray2_T",
                                                       category="ARRAY",
                                                       sub_elements=[sub_element])
        packages["ImplementationDataTypes"].append(array_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.ArrayType = implementation.create_from_element(array_type)
        self.assertIsInstance(elem, rte_element.ArrayType)
        self.assertEqual(elem.name, "InactiveActiveArray2_T")
        self.assertEqual(len(elem.sub_elements), 1)
        sub_element = elem.sub_elements[0]
        self.assertIsInstance(sub_element, rte_element.ArrayTypeElement)
        self.assertEqual(sub_element.array_size, 2)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.RefType)
        impl_type = data_type.impl_type
        assert isinstance(impl_type, rte_element.ScalarType)
        self.assertEqual(impl_type.name, "InactiveActive_T")
        self.assertIsInstance(impl_type.base_type, rte_element.BaseType)
        self.assertEqual(impl_type.base_type.name, "uint8")


class TestStructDataType(unittest.TestCase):

    def test_create_struct_from_scalar_types(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)

        uint32_base_type = ar_element.SwBaseType("uint32")
        packages["BaseTypes"].append(uint32_base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        elem1 = ar_element.ImplementationDataTypeElement("Elem1",
                                                         category="VALUE",
                                                         sw_data_def_props=sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint32_base_type.ref())
        elem2 = ar_element.ImplementationDataTypeElement("Elem2",
                                                         category="VALUE",
                                                         sw_data_def_props=sw_data_def_props)
        struct_type = ar_element.ImplementationDataType("RecordType_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[elem1, elem2])
        packages["ImplementationDataTypes"].append(struct_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.RecordType = implementation.create_from_element(struct_type)
        self.assertIsInstance(elem, rte_element.RecordType)
        self.assertEqual(elem.name, "RecordType_T")
        self.assertEqual(len(elem.sub_elements), 2)
        sub_element = elem.sub_elements[0]
        self.assertEqual(sub_element.name, "Elem1")
        self.assertIsInstance(sub_element, rte_element.RecordTypeElement)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.ScalarType)
        self.assertEqual(data_type.base_type.ref, "/DataTypes/BaseTypes/uint8")
        sub_element = elem.sub_elements[1]
        self.assertEqual(sub_element.name, "Elem2")
        self.assertIsInstance(sub_element, rte_element.RecordTypeElement)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.ScalarType)
        self.assertEqual(data_type.base_type.ref, "/DataTypes/BaseTypes/uint32")

    def test_create_struct_from_ref_types(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        uint32_base_type = ar_element.SwBaseType("uint32")
        packages["BaseTypes"].append(uint32_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint8_impl_type = ar_element.ImplementationDataType("uint8",
                                                            category="VALUE",
                                                            sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(uint8_impl_type)
        uint32_impl_type = ar_element.ImplementationDataType("uint32",
                                                             category="VALUE",
                                                             sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(uint32_impl_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
        elem1 = ar_element.ImplementationDataTypeElement("Elem1",
                                                         category="TYPE_REFERENCE",
                                                         sw_data_def_props=sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint32_impl_type.ref())
        elem2 = ar_element.ImplementationDataTypeElement("Elem2",
                                                         category="TYPE_REFERENCE",
                                                         sw_data_def_props=sw_data_def_props)
        struct_type = ar_element.ImplementationDataType("RecordType_T",
                                                        category="STRUCTURE",
                                                        sub_elements=[elem1, elem2])
        packages["ImplementationDataTypes"].append(struct_type)

        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.RecordType = implementation.create_from_element(struct_type)
        self.assertIsInstance(elem, rte_element.RecordType)
        self.assertEqual(elem.name, "RecordType_T")
        self.assertEqual(len(elem.sub_elements), 2)
        sub_element = elem.sub_elements[0]
        self.assertEqual(sub_element.name, "Elem1")
        self.assertIsInstance(sub_element, rte_element.RecordTypeElement)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.RefType)
        self.assertEqual(data_type.impl_type.ref, "/DataTypes/ImplementationDataTypes/uint8")
        sub_element = elem.sub_elements[1]
        self.assertEqual(sub_element.name, "Elem2")
        self.assertIsInstance(sub_element, rte_element.RecordTypeElement)
        data_type = sub_element.data_type
        assert isinstance(data_type, rte_element.RefType)
        self.assertEqual(data_type.impl_type.ref, "/DataTypes/ImplementationDataTypes/uint32")


class TestPointerType(unittest.TestCase):

    def test_pointer_type_to_value_type(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        uint8_impl_type = ar_element.ImplementationDataType("uint8",
                                                            category="VALUE",
                                                            sw_data_def_props=sw_data_def_props)
        packages["ImplementationDataTypes"].append(uint8_impl_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
        pointer_target_props = ar_element.SwPointerTargetProps("TYPE_REFERENCE", sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(ptr_target_props=pointer_target_props)
        ptr_type = ar_element.ImplementationDataType("U8Ptr_T",
                                                     category="DATA_REFERENCE",
                                                     sw_data_def_props=sw_data_def_props
                                                     )
        packages["ImplementationDataTypes"].append(ptr_type)
        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.PointerType = implementation.create_from_element(ptr_type)
        self.assertIsInstance(elem, rte_element.PointerType)
        self.assertEqual(elem.name, "U8Ptr_T")
        assert isinstance(elem.target_type, rte_element.ScalarType)
        self.assertEqual(elem.target_type.name, "uint8")

    def test_pointer_type_to_ref_type(self):
        # Setup
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base_type = ar_element.SwBaseType("uint8")
        packages["BaseTypes"].append(uint8_base_type)

        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref())
        pointer_target_props = ar_element.SwPointerTargetProps("VALUE", sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(ptr_target_props=pointer_target_props)
        ptr_type = ar_element.ImplementationDataType("dataPtr_T",
                                                     category="DATA_REFERENCE",
                                                     sw_data_def_props=sw_data_def_props
                                                     )
        packages["ImplementationDataTypes"].append(ptr_type)
        # Test
        implementation = ImplementationModel(workspace)
        elem: rte_element.PointerType = implementation.create_from_element(ptr_type)
        self.assertIsInstance(elem, rte_element.PointerType)
        self.assertEqual(elem.name, "dataPtr_T")
        assert isinstance(elem.target_type, rte_element.BaseType)
        self.assertEqual(elem.target_type.name, "uint8")

    def test_pointer_qualifiers(self):
        workspace = Workspace()
        packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                            workspace.make_packages("DataTypes/BaseTypes",
                                                    "DataTypes/ImplementationDataTypes")))
        uint8_base = ar_element.SwBaseType("uint8", size=8, encoding="NONE")
        packages["BaseTypes"].append(uint8_base)
        uint8_impl = ar_element.ImplementationDataType(
            "uint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base.ref()),
            type_emitter="Platform_Types.h",
        )
        packages["ImplementationDataTypes"].append(uint8_impl)
        target_props = ar_element.SwPointerTargetProps(
            "TYPE_REFERENCE",
            ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=uint8_impl.ref(),
                impl_policy=ar_enum.SwImplPolicy.CONST,
                additional_native_type_qualifier="volatile",
            ),
        )
        ptr_type = ar_element.ImplementationDataType(
            "ConstVolatilePtr_T",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=target_props,
                impl_policy=ar_enum.SwImplPolicy.CONST,
            ),
        )
        packages["ImplementationDataTypes"].append(ptr_type)

        implementation = ImplementationModel(workspace)
        elem: rte_element.PointerType = implementation.create_from_element(ptr_type)
        self.assertTrue(elem.target_const)
        self.assertEqual(elem.target_additional_native_type_qualifier, "volatile")
        self.assertTrue(elem.const)
        self.assertEqual(elem.target_category, "TYPE_REFERENCE")


class TestModelPhase2Features(unittest.TestCase):

    def test_base_type_metadata_for_downstream_tools(self):
        workspace = Workspace()
        pkg = workspace.make_packages("DataTypes/BaseTypes")
        base_type = ar_element.SwBaseType(
            "sint16",
            size=16,
            encoding="2C",
            alignment=16,
            byte_order=ar_enum.ByteOrder.LITTLE_ENDIAN,
            native_declaration="short",
        )
        pkg.append(base_type)

        implementation = ImplementationModel(workspace)
        elem: rte_element.BaseType = implementation.create_from_element(base_type)
        self.assertEqual(elem.size, 16)
        self.assertEqual(elem.encoding, "2C")
        self.assertEqual(elem.alignment, 16)
        self.assertEqual(elem.byte_order, ar_enum.ByteOrder.LITTLE_ENDIAN)
        self.assertEqual(elem.native_declaration, "short")

    def test_ref_type_resolve_chain(self):
        workspace = Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType("uint8", size=8, encoding="NONE")
        base_pkg.append(base_type)
        t1 = ar_element.ImplementationDataType(
            "uint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(t1)
        t2 = ar_element.ImplementationDataType(
            "Alias1_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=t1.ref()),
        )
        impl_pkg.append(t2)
        t3 = ar_element.ImplementationDataType(
            "Alias2_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=t2.ref()),
        )
        impl_pkg.append(t3)

        implementation = ImplementationModel(workspace)
        ref_elem: rte_element.RefType = implementation.create_from_element(t3)
        resolved = ref_elem.resolve()
        self.assertIsInstance(resolved, rte_element.ScalarType)
        self.assertEqual(resolved.name, "uint8")

    def test_multidimensional_array_and_policies(self):
        workspace = Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        base_type = ar_element.SwBaseType("uint8", size=8, encoding="NONE")
        base_pkg.append(base_type)
        uint8_impl = ar_element.ImplementationDataType(
            "uint8",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(uint8_impl)
        second_dim = ar_element.ImplementationDataTypeElement(
            "SecondDim",
            category="TYPE_REFERENCE",
            array_size=10,
            array_impl_policy=ar_enum.ArrayImplPolicy.PAYLOAD_AS_ARRAY,
            array_size_semantics=ar_enum.ArraySizeSemantics.VARIABLE_SIZE,
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl.ref()),
        )
        first_dim = ar_element.ImplementationDataTypeElement(
            "FirstDim",
            category="ARRAY",
            array_size=15,
            sub_elements=[second_dim],
        )
        arr = ar_element.ImplementationDataType("Matrix_T", category="ARRAY", sub_elements=[first_dim])
        impl_pkg.append(arr)

        implementation = ImplementationModel(workspace)
        elem: rte_element.ArrayType = implementation.create_from_element(arr)
        self.assertEqual(elem.dimensions, [15, 10])
        self.assertFalse(elem.is_pointer_to_array)
        self.assertTrue(elem.is_variable_size)
        self.assertEqual(elem.leaf_element.impl_policy, rte_enum.ArrayImplPolicy.PAYLOAD_AS_ARRAY)
        self.assertEqual(elem.leaf_element.size_semantics, rte_enum.ArraySizeSemantics.VARIABLE_SIZE)

    def test_union_type_and_validation(self):
        workspace = Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        u8_base = ar_element.SwBaseType("u8", native_declaration="unsigned char")
        u16_base = ar_element.SwBaseType("u16", native_declaration="unsigned short")
        base_pkg.append(u8_base)
        base_pkg.append(u16_base)
        m1 = ar_element.ImplementationDataTypeElement(
            "TheWord",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u16_base.ref()),
        )
        m2 = ar_element.ImplementationDataTypeElement(
            "LowByte",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u8_base.ref()),
        )
        union_xml = ar_element.ImplementationDataType("UnionFoo", category="UNION", sub_elements=[m1, m2])
        impl_pkg.append(union_xml)
        bad_union = ar_element.ImplementationDataType("BadUnion", category="UNION", sub_elements=[m1])
        impl_pkg.append(bad_union)
        bad_struct = ar_element.ImplementationDataType("BadStruct", category="STRUCTURE")
        impl_pkg.append(bad_struct)

        implementation = ImplementationModel(workspace)
        union_elem: rte_element.UnionType = implementation.create_from_element(union_xml)
        self.assertIsInstance(union_elem, rte_element.UnionType)
        self.assertEqual(len(union_elem.sub_elements), 2)

        with self.assertRaises(ModelValidationError):
            implementation.create_from_element(bad_union)
        with self.assertRaises(ModelValidationError):
            implementation.create_from_element(bad_struct)

    def test_self_referential_struct_marks_forward_declaration(self):
        workspace = Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        u32_base = ar_element.SwBaseType("uint32", size=32, encoding="NONE")
        base_pkg.append(u32_base)
        u32_impl = ar_element.ImplementationDataType(
            "uint32",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=u32_base.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(u32_impl)

        data_set = ar_element.ImplementationDataType("DataSet", category="STRUCTURE")
        impl_pkg.append(data_set)
        data_set.append(ar_element.ImplementationDataTypeElement(
            "data1",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=u32_impl.ref()),
        ))
        data_set.append(ar_element.ImplementationDataTypeElement(
            "next",
            category="DATA_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                ptr_target_props=ar_element.SwPointerTargetProps(
                    "TYPE_REFERENCE",
                    ar_element.SwDataDefPropsConditional(impl_data_type_ref=data_set.ref()),
                )
            ),
        ))

        implementation = ImplementationModel(workspace)
        rec = implementation.create_from_element(data_set)
        trees = implementation.gen_type_dependency_trees()
        self.assertEqual(len(trees), 1)
        self.assertIn(rec.ref, implementation.forward_declared_refs)

    def test_pim_deduplication_and_conflict(self):
        workspace = Workspace()
        implementation = ImplementationModel(workspace)
        pim1 = implementation.add_pim_type("MySwc", "StateType", "uint32")
        pim2 = implementation.add_pim_type("MySwc", "StateType", "uint32")
        self.assertIs(pim1, pim2)
        self.assertEqual(pim1.rte_type_name, "Rte_PimType_MySwc_StateType")
        with self.assertRaises(ModelValidationError):
            implementation.add_pim_type("MySwc", "StateType", "uint16")


class TestProgrammaticC99Builders(unittest.TestCase):

    def test_c99_base_types_and_literal_suffixes(self):
        model = ImplementationModel.c99()
        self.assertIsNone(model.workspace)
        # Idempotent re-registration
        c99_map = model.register_c99_base_types()
        self.assertEqual(len(c99_map), 12)

        speed_t = model.create_scalar_type("VehicleSpeed_t", "uint16_t")
        torque_t = model.create_scalar_type("TorqueNm_t", "int32_t")
        energy_t = model.create_scalar_type("EnergyDelta_t", "int64_t")
        ts_t = model.create_scalar_type("TimestampNs_t", "uint64_t")

        self.assertEqual(get_literal_suffix(speed_t), "U")
        self.assertEqual(get_literal_suffix(torque_t), "L")
        self.assertEqual(get_literal_suffix(energy_t), "LL")
        self.assertEqual(get_literal_suffix(ts_t), "ULL")
        self.assertIs(model.find("VehicleSpeed_t"), speed_t)
        self.assertIs(model.find("/ImplementationDataTypes/VehicleSpeed_t"), speed_t)

    def test_programmatic_arrays_records_ordering_and_type_generator(self):
        model = ImplementationModel.c99()

        # Define outer struct referencing Coord2D_t and SampleHistoryElem_t; ensure dependency order works
        coord_t = model.create_record_type("Coord2D_t", [
            ("X", "int16_t"),
            ("Y", "int16_t"),
        ])
        pos_t = model.create_record_type("VehiclePosition_t", [
            ("Coord", coord_t),
            ("Heading", "uint16_t"),
        ])
        vin_t = model.create_array_type(
            "VinPrefix_t",
            "char",
            8,
            size_symbols="VIN_PREFIX_LEN + 1u",
        )
        model.create_scalar_type("SampleHistoryElem_t", "int16_t")
        hist_t = model.create_record_type("SampleHistory_t", [
            ("length", "uint8_t"),
            MemberSpec(
                "elements",
                "SampleHistoryElem_t",
                dimensions=6,
                size_symbols="SAMPLE_HISTORY_MAX_LEN",
            ),
        ])
        blob_t = model.create_array_type(
            "PayloadBytes_t",
            "uint8_t",
            8,
            is_variable_size=True,
        )
        alias_t = model.create_ref_type("PositionAlias_t", "VehiclePosition_t")

        self.assertTrue(blob_t.is_variable_size)
        self.assertEqual(vin_t.dimensions, [8])
        self.assertEqual(vin_t.c_dimensions, ["VIN_PREFIX_LEN + 1u"])
        self.assertIs(alias_t.resolve(), pos_t)

        ordered = model.get_ordered_implementation_types()
        names = [dt.name for dt in ordered]
        self.assertLess(names.index("Coord2D_t"), names.index("VehiclePosition_t"))
        self.assertLess(names.index("VehiclePosition_t"), names.index("PositionAlias_t"))
        self.assertLess(names.index("SampleHistoryElem_t"), names.index("SampleHistory_t"))
        self.assertIn(vin_t, ordered)
        self.assertIn(hist_t, ordered)

        # Verify TypeGenerator renders XML-free C99 types including symbolic array bounds
        rendered = TypeGenerator(model).write_type_defs_str()
        self.assertIn("typedef char VinPrefix_t[VIN_PREFIX_LEN + 1u];", rendered)
        self.assertIn("SampleHistoryElem_t elements[SAMPLE_HISTORY_MAX_LEN];", rendered)
        self.assertIn("Coord2D_t Coord;", rendered)

    def test_self_referential_struct_and_union_programmatic(self):
        model = ImplementationModel.c99()
        node_t = model.create_record_type("ListNode_t", members=None)
        ptr_t = model.create_pointer_type("ListNodePtr_t", node_t, target_const=True)
        model.add_record_member(node_t, ("value", "uint32_t"))
        model.add_record_member(node_t, ("next", ptr_t))
        model.add_record_member(node_t, MemberSpec("prev", node_t, is_pointer=True, target_const=True))

        word_u = model.create_union_type("WordView_t", [
            ("u16", "uint16_t"),
            ("bytes", "uint8_t", 2),
        ])

        ordered = model.get_ordered_implementation_types()
        self.assertIn(node_t, ordered)
        self.assertIn(ptr_t, ordered)
        self.assertIn(word_u, ordered)
        self.assertIn(node_t.ref, model.forward_declared_refs)

        rendered = TypeGenerator(model).write_type_defs_str()
        self.assertIn("typedef struct Rte_struct_ListNode_t ListNode_t;", rendered)
        self.assertIn("const ListNode_t* prev;", rendered)

    def test_programmatic_validation_errors(self):
        model = ImplementationModel.c99()
        model.create_scalar_type("Dup_t", "uint8_t")
        with self.assertRaises(ModelValidationError):
            model.create_scalar_type("Dup_t", "uint16_t")
        with self.assertRaises(ModelValidationError):
            model.create_from_ref("/Missing/XmlRef")
        with self.assertRaises(ModelValidationError):
            model.create_array_type("BadArr_t", "uint8_t", 0)
        with self.assertRaises(ModelValidationError):
            model.create_record_type("EmptyStruct_t", [])
        with self.assertRaises(ModelValidationError):
            model.create_union_type("SingleMemberUnion_t", [("only", "uint8_t")])
        shell = model.create_record_type("UnpopulatedStruct_t", members=None)
        self.assertEqual(shell.sub_elements, [])
        with self.assertRaises(ModelValidationError):
            model.get_ordered_implementation_types()

    def test_standalone_factory_presets_and_autosar_base_types(self):
        # Default standalone() creates an empty model
        empty_model = ImplementationModel.standalone()
        self.assertIsNone(empty_model.workspace)
        self.assertEqual(empty_model.data_types, {})

        # Case-insensitive "c99" / "C99"
        for preset in ("c99", "C99"):
            c99_model = ImplementationModel.standalone(base_types=preset)
            self.assertIsNone(c99_model.workspace)
            self.assertEqual(len(c99_model.data_types), 12)
            self.assertIsNotNone(c99_model.find("uint16_t"))
            self.assertIsNotNone(c99_model.find("bool"))

        # Case-insensitive "autosar" / "AUTOSAR"
        for preset in ("autosar", "AUTOSAR"):
            ar_model = ImplementationModel.standalone(base_types=preset)
            self.assertIsNone(ar_model.workspace)
            self.assertEqual(len(ar_model.data_types), 17)
            self.assertIsNotNone(ar_model.find("boolean"))
            self.assertIsNotNone(ar_model.find("uint16"))
            self.assertIsNotNone(ar_model.find("sint32"))
            self.assertIsNotNone(ar_model.find("uint32_least"))
            self.assertIsNotNone(ar_model.find("float32"))

        # Idempotent re-registration + builders + literal suffixes + TypeGenerator
        ar_model = ImplementationModel.standalone(base_types="autosar")
        ar_map = ar_model.register_autosar_base_types()
        self.assertEqual(len(ar_map), 17)
        speed_t = ar_model.create_scalar_type("EngineSpeed_T", "uint16")
        offset_t = ar_model.create_scalar_type("TrimOffset_T", "sint32")
        status_t = ar_model.create_record_type("VehicleStatus_T", [
            ("speed", speed_t),
            ("active", "boolean"),
        ])
        self.assertEqual(get_literal_suffix(speed_t), "U")
        self.assertEqual(get_literal_suffix(offset_t), "L")
        rendered = TypeGenerator(ar_model).write_type_defs_str()
        self.assertIn("typedef uint16 EngineSpeed_T;", rendered)
        self.assertIn("typedef sint32 TrimOffset_T;", rendered)
        self.assertIn("boolean active;", rendered)
        self.assertIn(status_t, ar_model.get_ordered_implementation_types())

        # Validation errors for invalid preset argument
        with self.assertRaises(ValueError):
            ImplementationModel.standalone(base_types="unknown")
        with self.assertRaises(TypeError):
            ImplementationModel.standalone(base_types=123)  # type: ignore[arg-type]


if __name__ == '__main__':
    unittest.main()
