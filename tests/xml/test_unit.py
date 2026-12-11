"""Unit tests for unit elements."""

# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import unittest
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path[:0] = [os.path.join(REPO_ROOT, 'src'), REPO_ROOT]
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml  # noqa E402
from tests.xml.utils import read_as  # noqa E402


class TestPhysicalDimensionRef(unittest.TestCase):
    def test_write_read_default(self):
        element = ar_element.PhysicalDimensionRef("/PhysDimensions/Dimension")
        writer = autosar.xml.Writer()
        xml = '<PHYSICAL-DIMENSION-REF DEST="PHYSICAL-DIMENSION">/PhysDimensions/Dimension</PHYSICAL-DIMENSION-REF>'
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.PhysicalDimensionRef)
        self.assertEqual(str(elem), "/PhysDimensions/Dimension")

class TestUnit(unittest.TestCase): # noqa D101

    def test_write_read_short_name_only(self): # noqa D102
        element = ar_element.Unit("MyUnit")
        writer = autosar.xml.Writer()
        xml = '''<UNIT>
  <SHORT-NAME>MyUnit</SHORT-NAME>
</UNIT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Unit)
        self.assertEqual(elem.name, "MyUnit")

    def test_write_read_display_name(self): # noqa D102
        element = ar_element.Unit("MyUnit", "MyUnit")
        writer = autosar.xml.Writer()
        xml = '''<UNIT>
  <SHORT-NAME>MyUnit</SHORT-NAME>
  <DISPLAY-NAME>MyUnit</DISPLAY-NAME>
</UNIT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Unit)
        self.assertIsInstance(elem.display_name, ar_element.SingleLanguageUnitNames)
        self.assertEqual(str(elem.display_name), "MyUnit")

    def test_write_read_factor(self): # noqa D102
        element = ar_element.Unit("MyUnit", factor=0.1)
        writer = autosar.xml.Writer()
        xml = '''<UNIT>
  <SHORT-NAME>MyUnit</SHORT-NAME>
  <FACTOR-SI-TO-UNIT>0.1</FACTOR-SI-TO-UNIT>
</UNIT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Unit)
        self.assertEqual(elem.factor, 0.1)

    def test_write_read_offset(self): # noqa D102
        element = ar_element.Unit("MyUnit", offset=-140.0)
        writer = autosar.xml.Writer()
        xml = '''<UNIT>
  <SHORT-NAME>MyUnit</SHORT-NAME>
  <OFFSET-SI-TO-UNIT>-140</OFFSET-SI-TO-UNIT>
</UNIT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Unit)
        self.assertEqual(elem.offset, -140.0)

    def test_write_read_physical_dimension_ref(self): # noqa D102
        element = ar_element.Unit("MyUnit",
                                  physical_dimension_ref=ar_element.PhysicalDimensionRef("/Dimensions/Dim1"))
        writer = autosar.xml.Writer()
        xml = '''<UNIT>
  <SHORT-NAME>MyUnit</SHORT-NAME>
  <PHYSICAL-DIMENSION-REF DEST="PHYSICAL-DIMENSION">/Dimensions/Dim1</PHYSICAL-DIMENSION-REF>
</UNIT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Unit)
        self.assertEqual(str(elem.physical_dimension_ref), "/Dimensions/Dim1")


if __name__ == '__main__':
    unittest.main()
