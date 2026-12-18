"""Unit tests for workspace"""

# pylint: disable=missing-class-docstring, missing-function-docstring
import glob
import os
import sys
import tempfile
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
from autosar.model import ComponentModel, ImplementationModel  # noqa E402
import autosar.xml as ar_xml  # noqa E402
import autosar.xml.workspace as ar_workspace  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.exception as ar_except  # noqa E402


class NamespaceTests(unittest.TestCase):

    def test_create_without_base_ref(self):
        namespace = ar_workspace.Namespace("AUTOSAR_Platform", package_map={
            "BaseType": "BaseTypes",
            "ImplementationDataType": "ImplementationDataTypes",
            "CompuMethod": "CompuMethods",
            "DataConstraint": "DataConstrs"})
        self.assertEqual(namespace.package_map[ar_enum.PackageRole.BASE_TYPE],
                         "/AUTOSAR_Platform/BaseTypes")
        self.assertEqual(namespace.package_map[ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE],
                         "/AUTOSAR_Platform/ImplementationDataTypes")
        self.assertEqual(namespace.package_map[ar_enum.PackageRole.COMPU_METHOD],
                         "/AUTOSAR_Platform/CompuMethods")
        self.assertEqual(namespace.package_map[ar_enum.PackageRole.DATA_CONSTRAINT],
                         "/AUTOSAR_Platform/DataConstrs")

    def test_create_with_custom_role(self):
        namespace = ar_workspace.Namespace("Custom", package_map={
            "!DataType": "DataTypes",
            "CompuMethod": "/DataTypes/CompuMethods",
            "DataConstraint": "/DataTypes/DataConstrs"}, base_ref="/")
        self.assertEqual(namespace.package_map["DataType"],
                         "/DataTypes")


class WorkspaceTests(unittest.TestCase):

    def create_autosar_namespace(self, workspace: ar_workspace.Workspace):
        workspace.create_namespace("AUTOSAR_Platform", package_map={
            "BaseType": "BaseTypes",
            "ImplementationDataType": "ImplementationDataTypes",
            "CompuMethod": "CompuMethods",
            "DataConstraint": "DataConstrs"})

    def create_autosar_namespace_with_rel_path(self, workspace: ar_workspace.Workspace):
        workspace.create_namespace("AUTOSAR_Platform", package_map={
            "BaseType": "./BaseTypes",
            "ImplementationDataType": "./ImplementationDataTypes",
            "CompuMethod": "./CompuMethods",
            "DataConstraint": "./DataConstrs"})

    def create_namespace_with_custom_role(self, workspace: ar_workspace.Workspace):
        workspace.create_namespace("Custom", package_map={
            "!DataType": "DataTypes",
            "CompuMethod": "/DataTypes/CompuMethods",
            "DataConstraint": "/DataTypes/DataConstrs"}, base_ref="/")

    def test_make_packages_depth1(self):
        workspace = ar_workspace.Workspace()
        package = workspace.make_packages("/AUTOSAR_Platform")
        self.assertIsInstance(package, ar_element.Package)
        self.assertIs(workspace.packages[0], package)
        self.assertEqual(package.name, "AUTOSAR_Platform")

    def test_make_packages_depth2(self):
        workspace = ar_workspace.Workspace()
        package = workspace.make_packages("/AUTOSAR_Platform/BaseTypes")
        self.assertIsInstance(package, ar_element.Package)
        self.assertEqual(package.name, "BaseTypes")

    def test_make_packages_multiple(self):
        workspace = ar_workspace.Workspace()
        packages = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        self.assertEqual(len(packages), 2)
        self.assertIsInstance(packages[0], ar_element.Package)
        self.assertEqual(packages[0].name, "BaseTypes")
        assert isinstance(packages[0].parent, ar_element.Package)
        self.assertEqual(packages[0].parent.name, "DataTypes")
        self.assertIsInstance(packages[1], ar_element.Package)
        self.assertEqual(packages[1].name, "ImplementationDataTypes")
        assert isinstance(packages[1].parent, ar_element.Package)
        self.assertEqual(packages[1].parent.name, "DataTypes")

    def test_find_package_depth1(self):
        workspace = ar_workspace.Workspace()
        workspace.make_packages("/AUTOSAR_Platform/BaseTypes")
        package = workspace.find("/AUTOSAR_Platform")
        assert isinstance(package, ar_element.Package)
        self.assertEqual(package.name, "AUTOSAR_Platform")

    def test_find_package_depth2(self):
        workspace = ar_workspace.Workspace()
        workspace.make_packages("/AUTOSAR_Platform/BaseTypes")
        package = workspace.find("/AUTOSAR_Platform/BaseTypes")
        assert isinstance(package, ar_element.Package)
        self.assertEqual(package.name, "BaseTypes")

    def test_create_namespace(self):
        workspace = ar_workspace.Workspace()
        self.create_autosar_namespace(workspace)
        self.assertIsInstance(workspace.namespaces["AUTOSAR_Platform"], ar_workspace.Namespace)

    def test_create_namespace_with_custom_roles(self):
        workspace = ar_workspace.Workspace()
        self.create_namespace_with_custom_role(workspace)
        self.assertIsInstance(workspace.namespaces["Custom"], ar_workspace.Namespace)

    def test_get_package_ref_by_role(self):
        workspace = ar_workspace.Workspace()
        self.create_autosar_namespace(workspace)
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.BASE_TYPE),
            "/AUTOSAR_Platform/BaseTypes")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE),
            "/AUTOSAR_Platform/ImplementationDataTypes")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.COMPU_METHOD),
            "/AUTOSAR_Platform/CompuMethods")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.DATA_CONSTRAINT),
            "/AUTOSAR_Platform/DataConstrs")

    def test_get_package_ref_by_role_from_rel_paths(self):
        workspace = ar_workspace.Workspace()
        self.create_autosar_namespace_with_rel_path(workspace)
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.BASE_TYPE),
            "/AUTOSAR_Platform/BaseTypes")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.IMPLEMENTATION_DATA_TYPE),
            "/AUTOSAR_Platform/ImplementationDataTypes")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.COMPU_METHOD),
            "/AUTOSAR_Platform/CompuMethods")
        self.assertEqual(
            workspace.get_package_ref_by_role("AUTOSAR_Platform", ar_enum.PackageRole.DATA_CONSTRAINT),
            "/AUTOSAR_Platform/DataConstrs")

    def test_get_package_ref_by_role_with_custom_role(self):
        workspace = ar_workspace.Workspace()
        self.create_namespace_with_custom_role(workspace)
        self.assertEqual(
            workspace.get_package_ref_by_role("Custom", "DataType"),
            "/DataTypes")


class BehaviorSettingsTests(unittest.TestCase):

    def test_background_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("background_event_prefix", "BT")
        self.assertEqual(workspace.behavior_settings.background_event_prefix, "BT")

    def test_data_receive_error_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("data_receive_error_event_prefix", "DRET")
        self.assertEqual(workspace.behavior_settings.data_receive_error_event_prefix, "DRET")

    def test_data_receive_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("data_receive_event_prefix", "DRT")
        self.assertEqual(workspace.behavior_settings.data_receive_event_prefix, "DRT")

    def test_init_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("init_event_prefix", "IT")
        self.assertEqual(workspace.behavior_settings.init_event_prefix, "IT")

    def test_operation_invoked_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("operation_invoked_event_prefix", "OIT")
        self.assertEqual(workspace.behavior_settings.operation_invoked_event_prefix, "OIT")

    def test_os_task_execution_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("os_task_execution_event_prefix", "OTET")
        self.assertEqual(workspace.behavior_settings.os_task_execution_event_prefix, "OTET")

    def test_swc_mode_manager_error_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("swc_mode_manager_error_event_prefix", "MMET")
        self.assertEqual(workspace.behavior_settings.swc_mode_manager_error_event_prefix, "MMET")

    def test_swc_mode_switch_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("swc_mode_switch_event_prefix", "MST")
        self.assertEqual(workspace.behavior_settings.swc_mode_switch_event_prefix, "MST")

    def test_timing_event_prefix(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.set_value("timing_event_prefix", "TMT")
        self.assertEqual(workspace.behavior_settings.timing_event_prefix, "TMT")

    def test_set_multiple(self):
        workspace = ar_workspace.Workspace()
        workspace.behavior_settings.update({"init_event_prefix": "IT",
                                            "operation_invoked_event_prefix": "OIT",
                                            "swc_mode_switch_event_prefix": "MST",
                                            "timing_event_prefix": "TMT"})
        self.assertEqual(workspace.behavior_settings.init_event_prefix, "IT")
        self.assertEqual(workspace.behavior_settings.operation_invoked_event_prefix, "OIT")
        self.assertEqual(workspace.behavior_settings.swc_mode_switch_event_prefix, "MST")
        self.assertEqual(workspace.behavior_settings.timing_event_prefix, "TMT")


class PackageTraversalAndMergeTests(unittest.TestCase):

    def test_package_and_workspace_iterators(self):
        workspace = ar_workspace.Workspace()
        base_pkg, impl_pkg = workspace.make_packages("DataTypes/BaseTypes", "DataTypes/ImplementationDataTypes")
        u8_bt = ar_element.SwBaseType("uint8", size=8)
        base_pkg.append(u8_bt)
        u8_idt = ar_element.ImplementationDataType("MyU8", category="VALUE")
        impl_pkg.append(u8_idt)
        unit_pkg = workspace.make_packages("Units")
        unit_pkg.append(ar_element.Unit("Meter"))

        root_dt = workspace.find("/DataTypes")
        assert isinstance(root_dt, ar_element.Package)
        self.assertEqual(
            [p.name for p in root_dt.iter_packages()],
            ["BaseTypes", "ImplementationDataTypes"],
        )
        self.assertEqual(
            [p.name for p in root_dt.iter_packages(include_self=True)],
            ["DataTypes", "BaseTypes", "ImplementationDataTypes"],
        )
        self.assertEqual(
            [str(p.ref()) for p in workspace.iter_packages()],
            ["/DataTypes", "/DataTypes/BaseTypes", "/DataTypes/ImplementationDataTypes", "/Units"],
        )
        self.assertEqual([e.name for e in workspace.iter_elements()], ["uint8", "MyU8", "Meter"])
        self.assertEqual([e.name for e in workspace.iter_elements(ar_element.SwBaseType)], ["uint8"])
        self.assertEqual(
            [e.name for e in workspace.iter_elements((ar_element.SwBaseType, ar_element.Unit))],
            ["uint8", "Meter"],
        )

    def test_package_merge_policies(self):
        ws_a = ar_workspace.Workspace()
        bt_a = ws_a.make_packages("DataTypes/BaseTypes")
        u8_orig = ar_element.SwBaseType("uint8", size=8)
        bt_a.append(u8_orig)
        root_a = ws_a.find("/DataTypes")
        assert isinstance(root_a, ar_element.Package)

        # Merge disjoint sub-package and element
        ws_b = ar_workspace.Workspace()
        bt_b, unit_b = ws_b.make_packages("DataTypes/BaseTypes", "DataTypes/Units")
        u16_b = ar_element.SwBaseType("uint16", size=16)
        bt_b.append(u16_b)
        unit_b.append(ar_element.Unit("Second"))
        root_b = ws_b.find("/DataTypes")
        assert isinstance(root_b, ar_element.Package)

        root_a.merge(root_b)
        self.assertEqual(str(u16_b.ref()), "/DataTypes/BaseTypes/uint16")
        second = ws_a.find("/DataTypes/Units/Second")
        assert isinstance(second, ar_element.Unit)
        self.assertEqual(str(second.ref()), "/DataTypes/Units/Second")
        self.assertEqual(len(bt_b.elements), 0)
        self.assertEqual(len(root_b.packages), 1)  # empty BaseTypes remains; Units subtree moved

        # Conflict with on_duplicate="raise" is atomic (does not add u32_c before failing on uint8)
        ws_c = ar_workspace.Workspace()
        bt_c = ws_c.make_packages("DataTypes/BaseTypes")
        bt_c.append(ar_element.SwBaseType("uint32", size=32))
        bt_c.append(ar_element.SwBaseType("uint8", size=16))
        root_c = ws_c.find("/DataTypes")
        assert isinstance(root_c, ar_element.Package)
        with self.assertRaises(ar_except.DuplicateElement):
            root_a.merge(root_c, on_duplicate="raise")
        self.assertIsNone(ws_a.find("/DataTypes/BaseTypes/uint32"))
        self.assertIs(ws_a.find("/DataTypes/BaseTypes/uint8"), u8_orig)

        # Conflict with on_duplicate="skip" adds uint32 and keeps original uint8
        root_a.merge(root_c, on_duplicate="skip")
        self.assertIsNotNone(ws_a.find("/DataTypes/BaseTypes/uint32"))
        self.assertIs(ws_a.find("/DataTypes/BaseTypes/uint8"), u8_orig)

        # Conflict with on_duplicate="replace" replaces uint8
        ws_d = ar_workspace.Workspace()
        bt_d = ws_d.make_packages("DataTypes/BaseTypes")
        u8_new = ar_element.SwBaseType("uint8", size=32)
        bt_d.append(u8_new)
        root_d = ws_d.find("/DataTypes")
        assert isinstance(root_d, ar_element.Package)
        root_a.merge(root_d, on_duplicate="replace")
        self.assertIs(ws_a.find("/DataTypes/BaseTypes/uint8"), u8_new)
        self.assertIsNone(u8_orig.parent)

        with self.assertRaises(ValueError):
            root_a.merge(root_d, on_duplicate="invalid")  # type: ignore[arg-type]

    def test_merge_rejects_source_ancestor_without_mutating_tree(self):
        workspace = ar_workspace.Workspace()
        root = workspace.make_packages("Root")
        child = root.create_package("Child")
        nested = child.create_package("Nested")
        unit = ar_element.Unit("Meter")
        root.append(unit)

        with self.assertRaisesRegex(ValueError, "ancestor"):
            nested.merge(root)

        self.assertEqual(list(workspace.iter_packages()), [root, child, nested])
        self.assertEqual(list(workspace.iter_elements()), [unit])
        self.assertIs(unit.parent, root)
        self.assertIs(nested.parent, child)


class WorkspaceDocumentLoadingTests(unittest.TestCase):

    def test_merge_document_provenance_excludes_skipped_items(self):
        workspace = ar_workspace.Workspace()
        root = workspace.make_packages("Root")
        original = ar_element.Unit("Duplicate")
        root.append(original)
        root.append(ar_element.Unit("Blocked"))

        source = ar_xml.Document()
        incoming, blocked, kept = source.make_packages("Root", "Root/Blocked/Nested", "Root/Kept")
        replacement = ar_element.Unit("Duplicate")
        incoming.append(replacement)
        incoming.append(ar_element.Unit("New"))
        blocked.append(ar_element.Unit("Hidden"))
        kept.append(ar_element.Unit("Visible"))

        loaded = workspace.merge_document(source, on_duplicate="skip")

        self.assertEqual(loaded.package_refs, ["/Root", "/Root/Kept"])
        self.assertEqual(loaded.element_refs, ["/Root/New", "/Root/Kept/Visible"])
        self.assertIs(workspace.find("/Root/Duplicate"), original)

        replaced = workspace.merge_document(source, on_duplicate="replace")

        self.assertEqual(replaced.package_refs, ["/Root", "/Root/Blocked", "/Root/Blocked/Nested"])
        self.assertEqual(replaced.element_refs, ["/Root/Duplicate", "/Root/Blocked/Nested/Hidden"])
        self.assertIs(workspace.find("/Root/Duplicate"), replacement)

    def test_load_documents_uses_reader_default_for_undeclared_schema(self):
        reader = ar_xml.Reader(schema_version=49)
        writer = ar_xml.Writer()
        with tempfile.TemporaryDirectory() as tmpdir:
            declared = os.path.join(tmpdir, "declared.arxml")
            undeclared = os.path.join(tmpdir, "undeclared.arxml")
            writer.write_file(ar_xml.Document(schema_version=50), declared)
            with open(undeclared, "w", encoding="utf-8") as fh:
                fh.write('<AUTOSAR xmlns="http://autosar.org/schema/r4.0"/>')

            loaded = ar_workspace.Workspace().load_documents([declared, undeclared], reader=reader)

        self.assertEqual([document.schema_version for document in loaded], [50, 49])
        self.assertEqual(reader.schema_file, "")

    def test_load_documents_merges_and_preserves_metadata(self):
        writer = ar_xml.Writer()
        with tempfile.TemporaryDirectory() as tmpdir:
            # Document 1: /DataTypes/BaseTypes/uint8 with FILE-INFO-COMMENT and ADMIN-DATA
            doc1 = ar_xml.Document(
                schema_version=51,
                file_info_comment=ar_element.FileInfoComment(
                    ar_element.SpecialDataGroup(gid="File1", content=[("Origin", "doc1")])
                ),
                admin_data=ar_element.AdminData(language=ar_enum.Language.EN),
            )
            doc1.make_packages("DataTypes/BaseTypes").append(ar_element.SwBaseType("uint8", size=8))
            path1 = os.path.join(tmpdir, "doc1.arxml")
            writer.write_file(doc1, path1)

            # Document 2: overlapping /DataTypes/BaseTypes/uint16 + INTRODUCTION + unsupported tag
            xml2 = """<?xml version="1.0" encoding="utf-8"?>
<AUTOSAR xmlns="http://autosar.org/schema/r4.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://autosar.org/schema/r4.0 AUTOSAR_00050.xsd">
  <INTRODUCTION>
    <P><L-1 L="FOR-ALL">Doc2 intro</L-1></P>
  </INTRODUCTION>
  <AR-PACKAGES>
    <AR-PACKAGE>
      <SHORT-NAME>DataTypes</SHORT-NAME>
      <AR-PACKAGES>
        <AR-PACKAGE>
          <SHORT-NAME>BaseTypes</SHORT-NAME>
          <ELEMENTS>
            <SW-BASE-TYPE><SHORT-NAME>uint16</SHORT-NAME><BASE-TYPE-SIZE>16</BASE-TYPE-SIZE></SW-BASE-TYPE>
            <UNSUPPORTED-VENDOR-TAG><SHORT-NAME>Ignored</SHORT-NAME></UNSUPPORTED-VENDOR-TAG>
          </ELEMENTS>
        </AR-PACKAGE>
      </AR-PACKAGES>
    </AR-PACKAGE>
  </AR-PACKAGES>
</AUTOSAR>"""
            path2 = os.path.join(tmpdir, "doc2.arxml")
            with open(path2, "w", encoding="utf-8") as fh:
                fh.write(xml2)

            ws = ar_workspace.Workspace()
            loaded = ws.load_documents([path1, path2], warn_on_unprocessed_element=False)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(len(ws.loaded_documents), 2)

            # Merged package contents & refs
            self.assertEqual([e.name for e in ws.iter_elements(ar_element.SwBaseType)], ["uint8", "uint16"])
            u16 = ws.find("/DataTypes/BaseTypes/uint16")
            assert isinstance(u16, ar_element.SwBaseType)
            self.assertEqual(u16.size, 16)

            # Preserved metadata & provenance
            self.assertEqual(loaded[0].file_path, path1)
            self.assertEqual(loaded[0].schema_version, 51)
            assert loaded[0].file_info_comment is not None
            self.assertEqual(loaded[0].file_info_comment.sdgs[0].gid, "File1")
            assert loaded[0].admin_data is not None
            self.assertEqual(loaded[0].admin_data.language, ar_enum.Language.EN)
            self.assertEqual(loaded[0].element_refs, ["/DataTypes/BaseTypes/uint8"])

            self.assertEqual(loaded[1].file_path, path2)
            self.assertEqual(loaded[1].schema_version, 50)
            self.assertIsNotNone(loaded[1].introduction)
            self.assertEqual(loaded[1].element_refs, ["/DataTypes/BaseTypes/uint16"])
            self.assertEqual(loaded[1].unsupported_elements, {"UNSUPPORTED-VENDOR-TAG"})
            self.assertEqual(ws.observed_unsupported_elements, {"UNSUPPORTED-VENDOR-TAG"})

    def test_load_demo_system_arxml_and_resolve_component_model(self):
        demo_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "../../examples/demo_system/arxml_export/output")
        )
        arxml_files = sorted(glob.glob(os.path.join(demo_dir, "*.arxml")))
        self.assertGreater(len(arxml_files), 0)

        ws = ar_workspace.Workspace()
        loaded = ws.load_documents(arxml_files, stop_on_error=True)
        self.assertEqual(len(loaded), len(arxml_files))
        self.assertEqual(ws.observed_unsupported_elements, set())

        swcs = list(ws.iter_elements(ar_element.ApplicationSoftwareComponentType))
        self.assertEqual(sorted(swc.name for swc in swcs), ["TimerComponent", "VehicleMonitor"])

        vehicle_monitor = ws.find("/ComponentTypes/VehicleMonitor")
        assert isinstance(vehicle_monitor, ar_element.ApplicationSoftwareComponentType)
        impl_model = ImplementationModel(ws)
        comp = ComponentModel.from_xml(ws, vehicle_monitor, impl_model=impl_model)
        self.assertEqual(comp.symbol_name, "VehicleMonitor")
        self.assertEqual(len(comp.ports), 7)
        self.assertEqual(len(comp.runnables), 2)


if __name__ == '__main__':
    unittest.main()
