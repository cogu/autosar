"""Unit tests for Document"""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import tempfile
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
import autosar.xml.document as ar_document  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.xml  # noqa E402


class DocumentTests(unittest.TestCase):

    def test_find_package(self):
        package = ar_element.Package("CompuMethods")
        document = ar_document.Document()
        document.append(package)
        package = document.find("/CompuMethods")
        assert isinstance(package, ar_element.Package)
        self.assertEqual(package.name, "CompuMethods")

    def test_read_write_document_with_multi_level_package_structure(self):
        workspace = autosar.xml.Workspace()
        workspace.make_packages("DataTypes/BaseTypes",
                                "DataTypes/ImplementationDataTypes")
        data_types_package = workspace.find("/DataTypes")
        assert isinstance(data_types_package, ar_element.Package)
        document1 = ar_document.Document([data_types_package])
        writer = autosar.xml.Writer()
        xml = writer.write_str(document1, False)
        reader = autosar.xml.Reader()
        document2 = reader.read_str(xml, stop_on_error=True)
        assert document2 is not None
        self.assertEqual(len(document2.packages), 1)
        datatype_package = document2.find("/DataTypes")
        assert isinstance(datatype_package, ar_element.Package)
        self.assertEqual(len(datatype_package.packages), 2)
        base_types_package = document2.find("/DataTypes/BaseTypes")
        impl_types_package = document2.find("/DataTypes/ImplementationDataTypes")
        assert isinstance(base_types_package, ar_element.Package)
        assert isinstance(impl_types_package, ar_element.Package)
        self.assertEqual(base_types_package.name, "BaseTypes")
        self.assertEqual(impl_types_package.name, "ImplementationDataTypes")

    def test_file_info_comment_round_trip(self):
        writer = autosar.xml.Writer()
        reader = autosar.xml.Reader()

        empty_comment = ar_element.FileInfoComment()
        self.assertTrue(empty_comment.is_empty)
        xml_empty = writer.write_str_elem(empty_comment)
        self.assertEqual(xml_empty, "<FILE-INFO-COMMENT/>")
        parsed_empty = reader.read_str_elem(xml_empty)
        assert isinstance(parsed_empty, ar_element.FileInfoComment)
        self.assertTrue(parsed_empty.is_empty)

        sdg = ar_element.SpecialDataGroup(gid="FileMeta", content=[("Author", "UnitTest")])
        comment = ar_element.FileInfoComment(sdg)
        self.assertFalse(comment.is_empty)
        xml = writer.write_str_elem(comment)
        parsed = reader.read_str_elem(xml)
        assert isinstance(parsed, ar_element.FileInfoComment)
        self.assertEqual(len(parsed.sdgs), 1)
        self.assertEqual(parsed.sdgs[0].gid, "FileMeta")
        self.assertEqual(parsed.sdgs[0].content, [ar_element.SpecialDataElement("UnitTest", "Author")])

    def test_read_write_document_metadata(self):
        file_info = ar_element.FileInfoComment(
            ar_element.SpecialDataGroup(gid="Info", content=[("Tool", "autosar")])
        )
        admin_data = ar_element.AdminData(
            language=ar_enum.Language.EN,
            sdgs=ar_element.SpecialDataGroup(gid="Admin", content=[("Version", "1.0")]),
        )
        intro = ar_element.DocumentationBlock(
            ar_element.MultiLanguageParagraph((ar_enum.Language.FOR_ALL, "Disclaimer text"))
        )
        pkg = ar_element.Package("Units")
        pkg.append(ar_element.Unit("Meter"))
        document1 = ar_document.Document(
            [pkg],
            schema_version=51,
            file_info_comment=file_info,
            admin_data=admin_data,
            introduction=intro,
        )

        writer = autosar.xml.Writer()
        xml = writer.write_str(document1, skip_root_attr=False)
        self.assertIn("<FILE-INFO-COMMENT>", xml)
        self.assertIn("<ADMIN-DATA>", xml)
        self.assertIn("<INTRODUCTION>", xml)

        reader = autosar.xml.Reader()
        document2 = reader.read_str(xml, stop_on_error=True)
        assert document2 is not None
        self.assertEqual(document2.schema_version, 51)
        self.assertIsNone(document2.file_path)
        self.assertEqual(reader.observed_unsupported_elements, set())
        assert document2.file_info_comment is not None
        self.assertEqual(len(document2.file_info_comment.sdgs), 1)
        self.assertEqual(document2.file_info_comment.sdgs[0].gid, "Info")
        assert document2.admin_data is not None
        self.assertEqual(document2.admin_data.language, ar_enum.Language.EN)
        assert document2.introduction is not None
        self.assertEqual(len(document2.introduction.elements), 1)
        self.assertIsInstance(document2.find("/Units/Meter"), ar_element.Unit)

    def test_document_introduction_round_trips_mixed_emphasis(self):
        emphasis = '<E TYPE="ITALIC">H<SUB>2</SUB>O &amp; m<SUP>2</SUP> <TT>units</TT>.</E>'
        xml = f"""<AUTOSAR xmlns="http://autosar.org/schema/r4.0">
  <INTRODUCTION><P><L-1 L="FOR-ALL">{emphasis}</L-1></P></INTRODUCTION>
  <AR-PACKAGES><AR-PACKAGE><SHORT-NAME>Units</SHORT-NAME></AR-PACKAGE></AR-PACKAGES>
</AUTOSAR>"""

        reader = autosar.xml.Reader()
        document = reader.read_str(xml, stop_on_error=True)
        assert document is not None
        self.assertIsInstance(document.find("/Units"), ar_element.Package)
        self.assertEqual(reader.observed_unsupported_elements, set())
        self.assertIn(emphasis, autosar.xml.Writer().write_str(document))

    def test_document_traversal_and_reader_batch_diagnostics(self):
        xml_a = """<?xml version="1.0" encoding="utf-8"?>
<AUTOSAR xmlns="http://autosar.org/schema/r4.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://autosar.org/schema/r4.0 AUTOSAR_00051.xsd">
  <AR-PACKAGES>
    <AR-PACKAGE>
      <SHORT-NAME>Root</SHORT-NAME>
      <ELEMENTS>
        <UNIT><SHORT-NAME>Meter</SHORT-NAME></UNIT>
        <CUSTOM-UNSUPPORTED-A><SHORT-NAME>SkipA</SHORT-NAME></CUSTOM-UNSUPPORTED-A>
      </ELEMENTS>
      <AR-PACKAGES>
        <AR-PACKAGE>
          <SHORT-NAME>Nested</SHORT-NAME>
          <ELEMENTS>
            <SW-BASE-TYPE><SHORT-NAME>uint8</SHORT-NAME></SW-BASE-TYPE>
          </ELEMENTS>
        </AR-PACKAGE>
      </AR-PACKAGES>
    </AR-PACKAGE>
  </AR-PACKAGES>
</AUTOSAR>"""
        xml_b = """<?xml version="1.0" encoding="utf-8"?>
<AUTOSAR xmlns="http://autosar.org/schema/r4.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://autosar.org/schema/r4.0 AUTOSAR_00050.xsd">
  <AR-PACKAGES>
    <AR-PACKAGE>
      <SHORT-NAME>Other</SHORT-NAME>
      <ELEMENTS>
        <CUSTOM-UNSUPPORTED-B><SHORT-NAME>SkipB</SHORT-NAME></CUSTOM-UNSUPPORTED-B>
      </ELEMENTS>
    </AR-PACKAGE>
  </AR-PACKAGES>
</AUTOSAR>"""

        with tempfile.TemporaryDirectory() as tmpdir:
            path_a = os.path.join(tmpdir, "a.arxml")
            path_b = os.path.join(tmpdir, "b.arxml")
            with open(path_a, "w", encoding="utf-8") as fh:
                fh.write(xml_a)
            with open(path_b, "w", encoding="utf-8") as fh:
                fh.write(xml_b)

            reader = autosar.xml.Reader(warn_on_unprocessed_element=False)
            docs = reader.read_files([path_a, path_b])
            self.assertEqual(len(docs), 2)
            self.assertEqual(docs[0].file_path, path_a)
            self.assertEqual(docs[1].file_path, path_b)
            self.assertEqual(docs[1].schema_version, 50)
            self.assertEqual(reader.observed_unsupported_elements, {"CUSTOM-UNSUPPORTED-B"})
            self.assertEqual(
                reader.cumulative_unsupported_elements,
                {"CUSTOM-UNSUPPORTED-A", "CUSTOM-UNSUPPORTED-B"},
            )

            self.assertEqual([str(p.ref()) for p in docs[0].iter_packages()], ["/Root", "/Root/Nested"])
            self.assertEqual([e.name for e in docs[0].iter_elements()], ["Meter", "uint8"])
            self.assertEqual([u.name for u in docs[0].iter_elements(ar_element.Unit)], ["Meter"])
            self.assertEqual(
                [e.name for e in docs[0].iter_elements((ar_element.Unit, ar_element.SwBaseType))],
                ["Meter", "uint8"],
            )

            reader.reset_diagnostics()
            self.assertEqual(reader.observed_unsupported_elements, set())
            self.assertEqual(reader.cumulative_unsupported_elements, set())


if __name__ == '__main__':
    unittest.main()
