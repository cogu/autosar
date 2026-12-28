"""Unit tests for computation elements."""

# noqa D101
# pylint: disable=missing-class-docstring, missing-function-docstring
import os
import sys
import unittest
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path[:0] = [os.path.join(REPO_ROOT, 'src'), REPO_ROOT]
import autosar.xml.enumeration as ar_enum  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
from autosar.xml.exception import ElementTypeError, ParseError, VersionError  # noqa E402
import autosar.xml  # noqa E402
from tests.xml.utils import read_as  # noqa E402

class TestCompuRational(unittest.TestCase): # noqa D101

    def test_write_read_int_numerator(self):  # noqa D102
        element = ar_element.CompuRational((0, 1))
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-RATIONAL-COEFFS>
  <COMPU-NUMERATOR>
    <V>0</V>
    <V>1</V>
  </COMPU-NUMERATOR>
</COMPU-RATIONAL-COEFFS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuRational)
        self.assertEqual(elem.numerator, (0, 1))

    def test_write_read_int_tuple_numerator(self): # noqa D102
        element = ar_element.CompuRational((-1, 2))
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-RATIONAL-COEFFS>
  <COMPU-NUMERATOR>
    <V>-1</V>
    <V>2</V>
  </COMPU-NUMERATOR>
</COMPU-RATIONAL-COEFFS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuRational)
        self.assertEqual(elem.numerator, (-1, 2))

    def test_write_read_float_numerator(self): # noqa D102
        element = ar_element.CompuRational((0, float(1 / 64)))
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-RATIONAL-COEFFS>
  <COMPU-NUMERATOR>
    <V>0</V>
    <V>0.015625</V>
  </COMPU-NUMERATOR>
</COMPU-RATIONAL-COEFFS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuRational)
        self.assertEqual(elem.numerator, (0, 0.015625))

    def test_write_read_float_tuple_numerator(self): # noqa D102
        element = ar_element.CompuRational((-140.0, 0.5))
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-RATIONAL-COEFFS>
  <COMPU-NUMERATOR>
    <V>-140</V>
    <V>0.5</V>
  </COMPU-NUMERATOR>
</COMPU-RATIONAL-COEFFS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuRational)
        self.assertEqual(elem.numerator, (-140, 0.5))


class TestCompuScale(unittest.TestCase): # noqa D101

    def test_compu_const_empty_text_from_writer_round_trip(self):
        writer = autosar.xml.Writer()
        element = ar_element.CompuScale(content=ar_element.CompuConst(""))
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, "<COMPU-SCALE>\n  <COMPU-CONST>\n    <VT/>\n  </COMPU-CONST>\n</COMPU-SCALE>")
        restored = read_as(autosar.xml.Reader(), xml, ar_element.CompuScale)
        assert isinstance(restored.content, ar_element.CompuConst)
        self.assertEqual(restored.content.value, "")
        self.assertEqual(writer.write_str_elem(restored), xml)

    def test_compu_const_round_trip_values(self):
        cases = (
            ("<VT/>", "<VT/>", ""),
            ("<VT></VT>", "<VT/>", ""),
            ("<VT> </VT>", "<VT> </VT>", " "),
            ("<VT>0</VT>", "<VT>0</VT>", "0"),
            ("<VT>ON</VT>", "<VT>ON</VT>", "ON"),
            ("<V>0</V>", "<V>0</V>", 0),
            ("<V>-17</V>", "<V>-17</V>", -17),
            ("<V>65535</V>", "<V>65535</V>", 65535),
        )
        for input_value, output_value, expected in cases:
            with self.subTest(input_value=input_value):
                xml = f"<COMPU-SCALE>\n  <COMPU-CONST>\n    {input_value}\n  </COMPU-CONST>\n</COMPU-SCALE>"
                expected_xml = xml.replace(input_value, output_value)
                element = read_as(autosar.xml.Reader(), xml, ar_element.CompuScale)
                assert isinstance(element.content, ar_element.CompuConst)
                self.assertIs(type(element.content.value), type(expected))
                self.assertEqual(element.content.value, expected)
                output = autosar.xml.Writer().write_str_elem(element)
                self.assertEqual(output, expected_xml)
                restored = read_as(autosar.xml.Reader(), output, ar_element.CompuScale)
                assert isinstance(restored.content, ar_element.CompuConst)
                self.assertIs(type(restored.content.value), type(expected))
                self.assertEqual(restored.content.value, expected)

    def test_compu_const_rejects_missing_or_conflicting_values(self):
        for content in ("", "<V>0</V><VT/>"):
            with self.subTest(content=content), self.assertRaises(ParseError):
                xml = f"<COMPU-SCALE><COMPU-CONST>{content}</COMPU-CONST></COMPU-SCALE>"
                read_as(autosar.xml.Reader(), xml, ar_element.CompuScale)

    def test_write_read_label(self): # noqa D102
        element = ar_element.CompuScale(label="label")
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <SHORT-LABEL>label</SHORT-LABEL>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.label, "label")

    def test_write_read_symbol(self): # noqa D102
        element = ar_element.CompuScale(symbol="symbol")
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <SYMBOL>symbol</SYMBOL>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.symbol, "symbol")

    def test_write_read_desc(self): # noqa D102
        desc = ar_element.MultiLanguageOverviewParagraph((ar_enum.Language.FOR_ALL, 'Description'))
        element = ar_element.CompuScale(desc=desc)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <DESC>
    <L-2 L="FOR-ALL">Description</L-2>
  </DESC>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        desc = elem.desc
        assert desc is not None
        self.assertEqual(desc.elements[0].language, ar_enum.Language.FOR_ALL)
        self.assertEqual(desc.elements[0].parts[0], "Description")

    def test_write_read_mask(self): # noqa D102
        element = ar_element.CompuScale(mask=255)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <MASK>255</MASK>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.mask, 255)

    def test_write_read_limit_with_default_interval_type(self): # noqa D102
        element = ar_element.CompuScale(lower_limit=1, upper_limit=2)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <LOWER-LIMIT INTERVAL-TYPE="CLOSED">1</LOWER-LIMIT>
  <UPPER-LIMIT INTERVAL-TYPE="CLOSED">2</UPPER-LIMIT>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.lower_limit, 1)
        self.assertEqual(elem.upper_limit, 2)
        self.assertEqual(elem.lower_limit_type, ar_enum.IntervalType.CLOSED)
        self.assertEqual(elem.upper_limit_type, ar_enum.IntervalType.CLOSED)

    def test_read_limits_missing_interval_type(self): # noqa D102
        xml = '''<COMPU-SCALE>
  <LOWER-LIMIT>1</LOWER-LIMIT>
  <UPPER-LIMIT>2</UPPER-LIMIT>
</COMPU-SCALE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.lower_limit, 1)
        self.assertEqual(elem.upper_limit, 2)
        self.assertEqual(elem.lower_limit_type, ar_enum.IntervalType.CLOSED)
        self.assertEqual(elem.upper_limit_type, ar_enum.IntervalType.CLOSED)

    def test_write_read_limit_with_open_interval_type(self): # noqa D102
        element = ar_element.CompuScale(lower_limit=float("-Inf"),
                                        upper_limit=float("Inf"),
                                        lower_limit_type=ar_enum.IntervalType.OPEN,
                                        upper_limit_type=ar_enum.IntervalType.OPEN,)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <LOWER-LIMIT INTERVAL-TYPE="OPEN">-INF</LOWER-LIMIT>
  <UPPER-LIMIT INTERVAL-TYPE="OPEN">INF</UPPER-LIMIT>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.lower_limit, float("-Inf"))
        self.assertEqual(elem.upper_limit, float("Inf"))
        self.assertEqual(elem.lower_limit_type, ar_enum.IntervalType.OPEN)
        self.assertEqual(elem.upper_limit_type, ar_enum.IntervalType.OPEN)

    def test_write_read_inverse_value(self): # noqa D102
        element = ar_element.CompuScale(inverse_value=-1)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <COMPU-INVERSE-VALUE>
    <V>-1</V>
  </COMPU-INVERSE-VALUE>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuScale)
        assert elem.inverse_value is not None
        self.assertEqual(elem.inverse_value.value, -1)

    def test_write_read_a2l_display_text_r23_11(self):
        element = ar_element.CompuScale(
            content=ar_element.CompuConst("OFF"),
            lower_limit=0,
            upper_limit=0,
            label="OFF",
            a2l_display_text="SystemOff",
        )
        writer = autosar.xml.Writer(schema_version=52)
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-SCALE>
  <A-2-L-DISPLAY-TEXT>SystemOff</A-2-L-DISPLAY-TEXT>
  <SHORT-LABEL>OFF</SHORT-LABEL>
  <LOWER-LIMIT INTERVAL-TYPE="CLOSED">0</LOWER-LIMIT>
  <UPPER-LIMIT INTERVAL-TYPE="CLOSED">0</UPPER-LIMIT>
  <COMPU-CONST>
    <VT>OFF</VT>
  </COMPU-CONST>
</COMPU-SCALE>''')
        reader = autosar.xml.Reader(schema_version=52)
        elem = read_as(reader, xml, ar_element.CompuScale)
        self.assertEqual(elem.a2l_display_text, "SystemOff")
        self.assertEqual(elem.label, "OFF")

        # Schema < 52 rejects A-2-L-DISPLAY-TEXT
        with self.assertRaises(VersionError):
            autosar.xml.Writer(schema_version=51).write_str_elem(element)
        with self.assertRaises(VersionError):
            autosar.xml.Reader(schema_version=51).read_str_elem(xml)


class TestComputation(unittest.TestCase): # noqa D101

    def test_rejects_invalid_default_value(self):
        with self.assertRaisesRegex(ElementTypeError, "'default_value'"):
            ar_element.Computation(default_value=object())  # type: ignore

    def test_make_simple_value_table(self): # noqa D102
        element = ar_element.Computation.make_value_table(["FALSE", "TRUE"], auto_label=False)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element, 'COMPU-INTERNAL-TO-PHYS')
        self.assertEqual(xml, '''<COMPU-INTERNAL-TO-PHYS>
  <COMPU-SCALES>
    <COMPU-SCALE>
      <LOWER-LIMIT INTERVAL-TYPE="CLOSED">0</LOWER-LIMIT>
      <UPPER-LIMIT INTERVAL-TYPE="CLOSED">0</UPPER-LIMIT>
      <COMPU-CONST>
        <VT>FALSE</VT>
      </COMPU-CONST>
    </COMPU-SCALE>
    <COMPU-SCALE>
      <LOWER-LIMIT INTERVAL-TYPE="CLOSED">1</LOWER-LIMIT>
      <UPPER-LIMIT INTERVAL-TYPE="CLOSED">1</UPPER-LIMIT>
      <COMPU-CONST>
        <VT>TRUE</VT>
      </COMPU-CONST>
    </COMPU-SCALE>
  </COMPU-SCALES>
</COMPU-INTERNAL-TO-PHYS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Computation)
        assert elem.compu_scales is not None
        assert isinstance(elem.compu_scales[0].content, ar_element.CompuConst)
        assert isinstance(elem.compu_scales[1].content, ar_element.CompuConst)
        self.assertEqual(elem.compu_scales[0].content.value, "FALSE")
        self.assertEqual(elem.compu_scales[1].content.value, "TRUE")

    def test_make_int_to_phys_rational(self): # noqa D102
        element = ar_element.Computation.make_rational(scaling_factor=1 / 64,
                                                       offset=0,
                                                       lower_limit=0,
                                                       upper_limit=65535,
                                                       default_value=65535)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element, 'COMPU-INTERNAL-TO-PHYS')
        self.assertEqual(xml, '''<COMPU-INTERNAL-TO-PHYS>
  <COMPU-SCALES>
    <COMPU-SCALE>
      <LOWER-LIMIT INTERVAL-TYPE="CLOSED">0</LOWER-LIMIT>
      <UPPER-LIMIT INTERVAL-TYPE="CLOSED">65535</UPPER-LIMIT>
      <COMPU-RATIONAL-COEFFS>
        <COMPU-NUMERATOR>
          <V>0</V>
          <V>0.015625</V>
        </COMPU-NUMERATOR>
        <COMPU-DENOMINATOR>
          <V>1</V>
        </COMPU-DENOMINATOR>
      </COMPU-RATIONAL-COEFFS>
    </COMPU-SCALE>
  </COMPU-SCALES>
  <COMPU-DEFAULT-VALUE>
    <V>65535</V>
  </COMPU-DEFAULT-VALUE>
</COMPU-INTERNAL-TO-PHYS>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.Computation)
        assert elem.compu_scales is not None
        assert isinstance(elem.compu_scales[0].content, ar_element.CompuRational)
        assert elem.default_value is not None
        self.assertEqual(elem.compu_scales[0].content.numerator, (0, 0.015625))
        self.assertEqual(elem.compu_scales[0].content.denominator, (1,))
        self.assertEqual(elem.default_value.value, 65535)


class TestCompuMethod(unittest.TestCase): # noqa D101

    def test_write_read_compumethod_boolean(self): # noqa D102
        computation = ar_element.Computation.make_value_table(["FALSE", "TRUE"], default_value="FALSE")
        element = ar_element.CompuMethod("boolean",
                                         int_to_phys=computation,
                                         category="TEXTTABLE")
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<COMPU-METHOD>
  <SHORT-NAME>boolean</SHORT-NAME>
  <CATEGORY>TEXTTABLE</CATEGORY>
  <COMPU-INTERNAL-TO-PHYS>
    <COMPU-SCALES>
      <COMPU-SCALE>
        <SHORT-LABEL>FALSE</SHORT-LABEL>
        <LOWER-LIMIT INTERVAL-TYPE="CLOSED">0</LOWER-LIMIT>
        <UPPER-LIMIT INTERVAL-TYPE="CLOSED">0</UPPER-LIMIT>
        <COMPU-CONST>
          <VT>FALSE</VT>
        </COMPU-CONST>
      </COMPU-SCALE>
      <COMPU-SCALE>
        <SHORT-LABEL>TRUE</SHORT-LABEL>
        <LOWER-LIMIT INTERVAL-TYPE="CLOSED">1</LOWER-LIMIT>
        <UPPER-LIMIT INTERVAL-TYPE="CLOSED">1</UPPER-LIMIT>
        <COMPU-CONST>
          <VT>TRUE</VT>
        </COMPU-CONST>
      </COMPU-SCALE>
    </COMPU-SCALES>
    <COMPU-DEFAULT-VALUE>
      <VT>FALSE</VT>
    </COMPU-DEFAULT-VALUE>
  </COMPU-INTERNAL-TO-PHYS>
</COMPU-METHOD>''')
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.CompuMethod)
        assert elem.int_to_phys is not None
        assert elem.int_to_phys.compu_scales is not None
        assert isinstance(elem.int_to_phys.compu_scales[0].content, ar_element.CompuConst)
        assert isinstance(elem.int_to_phys.compu_scales[1].content, ar_element.CompuConst)
        assert elem.int_to_phys.default_value is not None
        self.assertEqual(elem.int_to_phys.compu_scales[0].content.value, "FALSE")
        self.assertEqual(elem.int_to_phys.compu_scales[1].content.value, "TRUE")
        self.assertEqual(elem.int_to_phys.default_value.value, "FALSE")


if __name__ == '__main__':
    unittest.main()
