"""
Unit tests for elements related to data definitions
"""
# pylint: disable=missing-class-docstring, missing-function-docstring
import unittest
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path[:0] = [os.path.join(REPO_ROOT, 'src'), REPO_ROOT]
import autosar.xml.enumeration as ar_enum # noqa E402
import autosar.xml.element as ar_element # noqa E402
from autosar.xml.exception import AssignmentTypeError, ElementTypeError # noqa E402
import autosar.xml # noqa E402
from tests.xml.utils import read_as # noqa E402


class TestSwBaseType(unittest.TestCase):
    def test_read_as_rejects_unexpected_type(self):
        xml = autosar.xml.Writer().write_str_elem(ar_element.SwBaseType('Typename'))
        with self.assertRaisesRegex(AssertionError, 'Expected ImplementationDataType, got SwBaseType'):
            read_as(autosar.xml.Reader(), xml, ar_element.ImplementationDataType)

    def test_write_default(self):
        element = ar_element.SwBaseType('Typename')
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
</SW-BASE-TYPE>''')

    def test_read_default(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')

    def test_read_write_introduction_and_annotations(self):
        introduction = ar_element.DocumentationBlock(
            ar_element.MultiLanguageParagraph((ar_enum.Language.EN, "Overview")))
        annotations = [ar_element.Annotation(origin="First"), ar_element.Annotation(origin="Second")]
        datatype = ar_element.SwBaseType("Typename", introduction=introduction, annotations=annotations)
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <INTRODUCTION>
    <P>
      <L-1 L="EN">Overview</L-1>
    </P>
  </INTRODUCTION>
  <ANNOTATIONS>
    <ANNOTATION>
      <ANNOTATION-ORIGIN>First</ANNOTATION-ORIGIN>
    </ANNOTATION>
    <ANNOTATION>
      <ANNOTATION-ORIGIN>Second</ANNOTATION-ORIGIN>
    </ANNOTATION>
  </ANNOTATIONS>
</SW-BASE-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(datatype), xml)
        restored = read_as(autosar.xml.Reader(), xml, ar_element.SwBaseType)
        assert restored.annotations is not None
        self.assertEqual([annotation.origin for annotation in restored.annotations], ["First", "Second"])
        self.assertEqual(writer.write_str_elem(restored), xml)

    def test_write_size(self):
        element = ar_element.SwBaseType('Typename', size=16)
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BASE-TYPE-SIZE>16</BASE-TYPE-SIZE>
</SW-BASE-TYPE>''')

    def test_read_size(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BASE-TYPE-SIZE>16</BASE-TYPE-SIZE>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')
        self.assertEqual(elem.size, 16)

    def test_read_max_size(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <MAX-BASE-TYPE-SIZE>32</MAX-BASE-TYPE-SIZE>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')

    def test_write_encoding(self):
        element = ar_element.SwBaseType('Typename', encoding='IEEE754')
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BASE-TYPE-ENCODING>IEEE754</BASE-TYPE-ENCODING>
</SW-BASE-TYPE>''')

    def test_read_encoding(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BASE-TYPE-ENCODING>IEEE754</BASE-TYPE-ENCODING>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')
        self.assertEqual(elem.encoding, 'IEEE754')
        self.assertIs(elem.encoding, ar_enum.BaseTypeEncoding.IEEE754)

    def test_write_and_read_encoding_enum(self):
        self.assertIs(ar_enum.BaseTypeEncoding.UNSIGNED, ar_enum.BaseTypeEncoding.NONE)
        element = ar_element.SwBaseType('uint8', size=8, encoding=ar_enum.BaseTypeEncoding.UNSIGNED)
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '''<SW-BASE-TYPE>
  <SHORT-NAME>uint8</SHORT-NAME>
  <BASE-TYPE-SIZE>8</BASE-TYPE-SIZE>
  <BASE-TYPE-ENCODING>NONE</BASE-TYPE-ENCODING>
</SW-BASE-TYPE>''')
        restored = read_as(autosar.xml.Reader(), xml, ar_element.SwBaseType)
        self.assertIs(restored.encoding, ar_enum.BaseTypeEncoding.NONE)
        self.assertEqual(restored.encoding, 'NONE')

    def test_read_custom_encoding_string(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>CustomType</SHORT-NAME>
  <BASE-TYPE-ENCODING>CUSTOM_ENCODING</BASE-TYPE-ENCODING>
</SW-BASE-TYPE>'''
        elem = read_as(autosar.xml.Reader(), xml, ar_element.SwBaseType)
        self.assertEqual(elem.encoding, 'CUSTOM_ENCODING')
        self.assertNotIsInstance(elem.encoding, ar_enum.BaseTypeEncoding)

    def test_write_alignment(self):
        element = ar_element.SwBaseType('Typename', alignment=512)
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <MEM-ALIGNMENT>512</MEM-ALIGNMENT>
</SW-BASE-TYPE>''')

    def test_read_alignment(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <MEM-ALIGNMENT>512</MEM-ALIGNMENT>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')
        self.assertEqual(elem.alignment, 512)

    def test_write_byte_order(self):
        element = ar_element.SwBaseType(
            'Typename', byte_order=ar_enum.ByteOrder.BIG_ENDIAN)
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BYTE-ORDER>MOST-SIGNIFICANT-BYTE-FIRST</BYTE-ORDER>
</SW-BASE-TYPE>''')

    def test_read_byte_order(self):
        xml = '''<SW-BASE-TYPE>
  <SHORT-NAME>Typename</SHORT-NAME>
  <BYTE-ORDER>MOST-SIGNIFICANT-BYTE-FIRST</BYTE-ORDER>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'Typename')
        self.assertEqual(elem.byte_order, ar_enum.ByteOrder.BIG_ENDIAN)

    def test_write_sint8(self):
        element = ar_element.SwBaseType('sint8',
                                        category='FIXED_LENGTH',
                                        size=8,
                                        encoding='2C',
                                        native_declaration='sint8')
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BASE-TYPE>
  <SHORT-NAME>sint8</SHORT-NAME>
  <CATEGORY>FIXED_LENGTH</CATEGORY>
  <BASE-TYPE-SIZE>8</BASE-TYPE-SIZE>
  <BASE-TYPE-ENCODING>2C</BASE-TYPE-ENCODING>
  <NATIVE-DECLARATION>sint8</NATIVE-DECLARATION>
</SW-BASE-TYPE>''')

    def test_read_byte_sint8(self):
        xml = '''
<SW-BASE-TYPE>
  <SHORT-NAME>sint8</SHORT-NAME>
  <CATEGORY>FIXED_LENGTH</CATEGORY>
  <BASE-TYPE-SIZE>8</BASE-TYPE-SIZE>
  <BASE-TYPE-ENCODING>2C</BASE-TYPE-ENCODING>
  <NATIVE-DECLARATION>sint8</NATIVE-DECLARATION>
</SW-BASE-TYPE>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseType)
        self.assertEqual(elem.name, 'sint8')
        self.assertEqual(elem.category, 'FIXED_LENGTH')
        self.assertEqual(elem.size, 8)
        self.assertEqual(elem.encoding, '2C')
        self.assertEqual(elem.native_declaration, 'sint8')


class TestSwAddrMethod(unittest.TestCase):

    def test_write_default(self):
        element = ar_element.SwAddrMethod('DEFAULT')
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-ADDR-METHOD>
  <SHORT-NAME>DEFAULT</SHORT-NAME>
</SW-ADDR-METHOD>''')

    def test_read_default(self):
        xml = '''<SW-ADDR-METHOD>
  <SHORT-NAME>DEFAULT</SHORT-NAME>
</SW-ADDR-METHOD>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwAddrMethod)
        self.assertEqual(elem.name, 'DEFAULT')


class TestSwBaseTypeRef(unittest.TestCase):
    def test_write_default(self):
        element = ar_element.SwBaseTypeRef('/Package/ElementName')
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element),
                         '<BASE-TYPE-REF DEST="SW-BASE-TYPE">/Package/ElementName</BASE-TYPE-REF>')

    def test_read_default(self):
        xml = '<BASE-TYPE-REF DEST="SW-BASE-TYPE">/Package/ElementName</BASE-TYPE-REF>'
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBaseTypeRef)
        self.assertEqual(elem.value, '/Package/ElementName')


class TestSwBitRepresentation(unittest.TestCase):
    def test_write_empty(self):
        element = ar_element.SwBitRepresentation()
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element),
                         '<SW-BIT-REPRESENTATION/>')

    def test_read_empty(self):
        xml = '<SW-BIT-REPRESENTATION/>'
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.SwBitRepresentation)

    def test_write_bit_position(self):
        element = ar_element.SwBitRepresentation(position=3)
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BIT-REPRESENTATION>
  <BIT-POSITION>3</BIT-POSITION>
</SW-BIT-REPRESENTATION>''')

    def test_read_bit_position(self):
        xml = '''
<SW-BIT-REPRESENTATION>
  <BIT-POSITION>3</BIT-POSITION>
</SW-BIT-REPRESENTATION>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBitRepresentation)
        self.assertEqual(elem.position, 3)

    def test_write_number_of_bits(self):
        element = ar_element.SwBitRepresentation(num_bits=1)
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), '''<SW-BIT-REPRESENTATION>
  <NUMBER-OF-BITS>1</NUMBER-OF-BITS>
</SW-BIT-REPRESENTATION>''')

    def test_read__number_of_bits(self):
        xml = '''
<SW-BIT-REPRESENTATION>
  <NUMBER-OF-BITS>1</NUMBER-OF-BITS>
</SW-BIT-REPRESENTATION>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwBitRepresentation)
        self.assertEqual(elem.num_bits, 1)


class TestSwTextProps(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.SwTextProps()
        writer = autosar.xml.Writer()
        xml = '<SW-TEXT-PROPS/>'
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.SwTextProps)

    def test_read_write_array_size_semantics(self):
        element = ar_element.SwTextProps(array_size_semantics=ar_enum.ArraySizeSemantics.VARIABLE_SIZE)
        writer = autosar.xml.Writer()
        xml = '''<SW-TEXT-PROPS>
  <ARRAY-SIZE-SEMANTICS>VARIABLE-SIZE</ARRAY-SIZE-SEMANTICS>
</SW-TEXT-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwTextProps)
        self.assertEqual(elem.array_size_semantics, ar_enum.ArraySizeSemantics.VARIABLE_SIZE)

    def test_read_write_max_text_size(self):
        element = ar_element.SwTextProps(max_text_size=32)
        writer = autosar.xml.Writer()
        xml = '''<SW-TEXT-PROPS>
  <SW-MAX-TEXT-SIZE>32</SW-MAX-TEXT-SIZE>
</SW-TEXT-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwTextProps)
        self.assertEqual(elem.max_text_size, 32)

    def test_read_write_base_type_ref(self):
        element = ar_element.SwTextProps(base_type_ref=ar_element.SwBaseTypeRef('/Package/ElementName'))
        writer = autosar.xml.Writer()
        xml = '''<SW-TEXT-PROPS>
  <BASE-TYPE-REF DEST="SW-BASE-TYPE">/Package/ElementName</BASE-TYPE-REF>
</SW-TEXT-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwTextProps)
        self.assertEqual(str(elem.base_type_ref), '/Package/ElementName')

    def test_read_write_fill_char(self):
        # Not yet possible to choose integer base in Writer output
        # for selected elements. Use to decimal for now.
        element = ar_element.SwTextProps(fill_char=0x30)
        writer = autosar.xml.Writer()
        xml = '''<SW-TEXT-PROPS>
  <SW-FILL-CHARACTER>48</SW-FILL-CHARACTER>
</SW-TEXT-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwTextProps)
        self.assertEqual(elem.fill_char, 0x30)

    def test_read_hex_literal_fill_char(self):
        # Verify that we can process fill-char when
        # expressed as hex-literal
        xml = '''<SW-TEXT-PROPS>
  <SW-FILL-CHARACTER>0x30</SW-FILL-CHARACTER>
</SW-TEXT-PROPS>'''
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwTextProps)
        self.assertEqual(elem.fill_char, 0x30)


class TestSwPointerTargetProps(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.SwPointerTargetProps()
        writer = autosar.xml.Writer()
        xml = '<SW-POINTER-TARGET-PROPS/>'
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.SwPointerTargetProps)

    def test_read_write_target_category(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwPointerTargetProps(target_category="DATA")
        xml = '''<SW-POINTER-TARGET-PROPS>
  <TARGET-CATEGORY>DATA</TARGET-CATEGORY>
</SW-POINTER-TARGET-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwPointerTargetProps)
        self.assertEqual(elem.target_category, "DATA")

    def test_read_write_function_ptr_signagure_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwPointerTargetProps(function_ptr_signature_ref="/BSW/FunctionName")
        xml = '''<SW-POINTER-TARGET-PROPS>
  <FUNCTION-POINTER-SIGNATURE-REF DEST="BSW-MODULE-ENTRY">/BSW/FunctionName</FUNCTION-POINTER-SIGNATURE-REF>
</SW-POINTER-TARGET-PROPS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwPointerTargetProps)
        ref = elem.function_ptr_signature_ref
        assert isinstance(ref, ar_element.FunctionPtrSignatureRef)
        self.assertEqual(ref.value, '/BSW/FunctionName')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.BSW_MODULE_ENTRY)


class TestDataDefPropsConditional(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.SwDataDefPropsConditional()
        writer = autosar.xml.Writer()
        xml = '<SW-DATA-DEF-PROPS-CONDITIONAL/>'
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.SwDataDefPropsConditional)

    def test_read_write_display_presentation_continous(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            display_presentation=ar_enum.DisplayPresentation.CONTINUOUS)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <DISPLAY-PRESENTATION>PRESENTATION-CONTINUOUS</DISPLAY-PRESENTATION>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.display_presentation,
                         ar_enum.DisplayPresentation.CONTINUOUS)

    def test_read_write_display_presentation_discrete(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            display_presentation=ar_enum.DisplayPresentation.DISCRETE)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <DISPLAY-PRESENTATION>PRESENTATION-DISCRETE</DISPLAY-PRESENTATION>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.display_presentation,
                         ar_enum.DisplayPresentation.DISCRETE)

    def test_read_write_step_size(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(step_size=1)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <STEP-SIZE>1</STEP-SIZE>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.step_size, 1.0)

    def test_read_write_annotations(self):
        writer = autosar.xml.Writer()
        annotation = ar_element.Annotation(text=ar_element.DocumentationBlock(
            ar_element.MultiLanguageParagraph((ar_enum.Language.EN, 'Some Annotation'))))
        element = ar_element.SwDataDefPropsConditional(annotations=annotation)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <ANNOTATIONS>
    <ANNOTATION>
      <ANNOTATION-TEXT>
        <P>
          <L-1 L="EN">Some Annotation</L-1>
        </P>
      </ANNOTATION-TEXT>
    </ANNOTATION>
  </ANNOTATIONS>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        annotation = elem.annotations[0]
        self.assertIsInstance(annotation, ar_element.Annotation)
        annotation_text = annotation.text
        assert isinstance(annotation_text, ar_element.DocumentationBlock)
        self.assertIsInstance(annotation_text, ar_element.DocumentationBlock)
        self.assertEqual(
            annotation_text.elements[0].elements[0].parts[0], "Some Annotation")
        self.assertEqual(
            annotation_text.elements[0].elements[0].language, ar_enum.Language.EN)

    def test_read_write_sw_addr_method_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            sw_addr_method_ref=ar_element.SwAddrMethodRef('/SwAddrMethods/DEFAULT'))
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ADDR-METHOD-REF DEST="SW-ADDR-METHOD">/SwAddrMethods/DEFAULT</SW-ADDR-METHOD-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.sw_addr_method_ref
        assert isinstance(ref, ar_element.SwAddrMethodRef)
        self.assertEqual(ref.value, '/SwAddrMethods/DEFAULT')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.SW_ADDR_METHOD)

    def test_write_sw_addr_method_ref_from_string(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            sw_addr_method_ref='/SwAddrMethods/DEFAULT')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ADDR-METHOD-REF DEST="SW-ADDR-METHOD">/SwAddrMethods/DEFAULT</SW-ADDR-METHOD-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)

    def test_read_write_sw_alignment_int(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(alignment=16)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ALIGNMENT>16</SW-ALIGNMENT>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''

        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.alignment, 16)

    def test_write_sw_alignment_hex_str(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(alignment='0x800')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ALIGNMENT>0x800</SW-ALIGNMENT>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)

    def test_write_sw_alignment_unspecified(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(alignment='UNSPECIFIED')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ALIGNMENT>UNSPECIFIED</SW-ALIGNMENT>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)

    def test_read_write_sw_alignment_ptr(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(alignment='PTR')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-ALIGNMENT>PTR</SW-ALIGNMENT>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.alignment, "PTR")

    def test_read_write_base_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(base_type_ref='/BaseTypes/TypeName')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <BASE-TYPE-REF DEST="SW-BASE-TYPE">/BaseTypes/TypeName</BASE-TYPE-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.base_type_ref
        assert isinstance(ref, ar_element.SwBaseTypeRef)
        self.assertEqual(ref.value, '/BaseTypes/TypeName')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.SW_BASE_TYPE)

    def test_read_write_sw_bit_representation(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            bit_representation=ar_element.SwBitRepresentation(position=1, num_bits=2))
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-BIT-REPRESENTATION>
    <BIT-POSITION>1</BIT-POSITION>
    <NUMBER-OF-BITS>2</NUMBER-OF-BITS>
  </SW-BIT-REPRESENTATION>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        child_elem = elem.bit_representation
        assert isinstance(child_elem, ar_element.SwBitRepresentation)
        self.assertEqual(child_elem.position, 1)
        self.assertEqual(child_elem.num_bits, 2)

    def test_read_write_sw_calibration_access(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            calibration_access=ar_enum.SwCalibrationAccess.READ_ONLY)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-CALIBRATION-ACCESS>READ-ONLY</SW-CALIBRATION-ACCESS>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.calibration_access, ar_enum.SwCalibrationAccess.READ_ONLY)

    def test_read_write_sw_text_props(self):
        writer = autosar.xml.Writer()
        text_props = ar_element.SwTextProps(array_size_semantics=ar_enum.ArraySizeSemantics.VARIABLE_SIZE,
                                            max_text_size=128,
                                            fill_char=0x30)
        element = ar_element.SwDataDefPropsConditional(text_props=text_props)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-TEXT-PROPS>
    <ARRAY-SIZE-SEMANTICS>VARIABLE-SIZE</ARRAY-SIZE-SEMANTICS>
    <SW-MAX-TEXT-SIZE>128</SW-MAX-TEXT-SIZE>
    <SW-FILL-CHARACTER>48</SW-FILL-CHARACTER>
  </SW-TEXT-PROPS>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)

        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        props = elem.text_props
        assert isinstance(props, ar_element.SwTextProps)
        self.assertEqual(props.array_size_semantics, ar_enum.ArraySizeSemantics.VARIABLE_SIZE)
        self.assertEqual(props.max_text_size, 128)
        self.assertEqual(props.fill_char, 0x30)

    def test_read_write_compu_method_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(compu_method_ref='/CompuMethods/CompuName')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <COMPU-METHOD-REF DEST="COMPU-METHOD">/CompuMethods/CompuName</COMPU-METHOD-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.compu_method_ref
        assert isinstance(ref, ar_element.CompuMethodRef)
        self.assertEqual(ref.value, '/CompuMethods/CompuName')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.COMPU_METHOD)

    def test_read_write_data_constraint_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(data_constraint_ref='/DataConstraints/ConstraintName')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <DATA-CONSTR-REF DEST="DATA-CONSTR">/DataConstraints/ConstraintName</DATA-CONSTR-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.data_constraint_ref
        assert isinstance(ref, ar_element.DataConstraintRef)
        self.assertEqual(ref.value, '/DataConstraints/ConstraintName')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.DATA_CONSTR)

    def test_read_write_impl_data_type_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(impl_data_type_ref='/DataTypes/TypeName')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">/DataTypes/TypeName</IMPLEMENTATION-DATA-TYPE-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.impl_data_type_ref
        assert isinstance(ref, ar_element.ImplementationDataTypeRef)
        self.assertEqual(ref.value, '/DataTypes/TypeName')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE)

    def test_read_write_unit_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(unit_ref='/Units/Kelvin')
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <UNIT-REF DEST="UNIT">/Units/Kelvin</UNIT-REF>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        ref = elem.unit_ref
        assert isinstance(ref, ar_element.UnitRef)
        self.assertEqual(ref.value, '/Units/Kelvin')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.UNIT)

    def test_read_write_display_format(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(display_format=r'%.02f')
        xml = r'''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <DISPLAY-FORMAT>%.02f</DISPLAY-FORMAT>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.display_format, r'%.02f')

    def test_read_write_impl_policy(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            impl_policy=ar_enum.SwImplPolicy.MEASUREMENT_POINT)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-IMPL-POLICY>MEASUREMENT-POINT</SW-IMPL-POLICY>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.impl_policy, ar_enum.SwImplPolicy.MEASUREMENT_POINT)

    def test_read_write_additional_native_type_qualifier(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(
            additional_native_type_qualifier="volatile")
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <ADDITIONAL-NATIVE-TYPE-QUALIFIER>volatile</ADDITIONAL-NATIVE-TYPE-QUALIFIER>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.additional_native_type_qualifier, "volatile")

    def test_read_write_intended_resolution(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(intended_resolution=0.03125)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-INTENDED-RESOLUTION>0.03125</SW-INTENDED-RESOLUTION>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.intended_resolution, 0.03125)

    def test_read_write_interpolation_method(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwDataDefPropsConditional(interpolation_method="STEPWISE-LINEAR")
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-INTERPOLATION-METHOD>STEPWISE-LINEAR</SW-INTERPOLATION-METHOD>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertEqual(elem.interpolation_method, "STEPWISE-LINEAR")

    def test_read_write_is_virtual(self):
        writer = autosar.xml.Writer()
        reader = autosar.xml.Reader()
        for value, text in ((True, "true"), (False, "false")):
            with self.subTest(value=value):
                element = ar_element.SwDataDefPropsConditional(is_virtual=value)
                xml = f'''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-IS-VIRTUAL>{text}</SW-IS-VIRTUAL>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
                self.assertEqual(writer.write_str_elem(element), xml)
                elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
                self.assertIs(elem.is_virtual, value)

    def test_is_virtual_rejects_non_boolean_values(self):
        for value in ("false", "0", 0, 1):
            with self.subTest(value=value):
                with self.assertRaisesRegex(AssignmentTypeError, "is_virtual"):
                    ar_element.SwDataDefPropsConditional(is_virtual=value)  # pyright: ignore[reportArgumentType]

    def test_read_write_sw_pointer_target_props(self):
        writer = autosar.xml.Writer()
        sw_props = ar_element.SwPointerTargetProps(target_category="MY-CATEGORY")
        element = ar_element.SwDataDefPropsConditional(ptr_target_props=sw_props)
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-POINTER-TARGET-PROPS>
    <TARGET-CATEGORY>MY-CATEGORY</TARGET-CATEGORY>
  </SW-POINTER-TARGET-PROPS>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        props = elem.ptr_target_props
        assert isinstance(props, ar_element.SwPointerTargetProps)
        self.assertEqual(props.target_category, "MY-CATEGORY")

    def test_read_write_invalid_value(self):
        writer = autosar.xml.Writer()
        reader = autosar.xml.Reader()
        inv_num = ar_element.NumericalValueSpecification(value=255)
        element = ar_element.SwDataDefPropsConditional(
            interpolation_method="LINEAR",
            invalid_value=inv_num,
            is_virtual=False,
        )
        xml = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <SW-INTERPOLATION-METHOD>LINEAR</SW-INTERPOLATION-METHOD>
  <INVALID-VALUE>
    <NUMERICAL-VALUE-SPECIFICATION>
      <VALUE>255</VALUE>
    </NUMERICAL-VALUE-SPECIFICATION>
  </INVALID-VALUE>
  <SW-IS-VIRTUAL>false</SW-IS-VIRTUAL>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        elem = read_as(reader, xml, ar_element.SwDataDefPropsConditional)
        self.assertIsInstance(elem.invalid_value, ar_element.NumericalValueSpecification)
        assert isinstance(elem.invalid_value, ar_element.NumericalValueSpecification)
        self.assertEqual(elem.invalid_value.value, 255)

        inv_ref = ar_element.ConstantReference("/Constants/InvalidConst")
        element_ref = ar_element.SwDataDefPropsConditional(invalid_value=inv_ref)
        xml_ref = '''<SW-DATA-DEF-PROPS-CONDITIONAL>
  <INVALID-VALUE>
    <CONSTANT-REFERENCE>
      <CONSTANT-REF DEST="CONSTANT-SPECIFICATION">/Constants/InvalidConst</CONSTANT-REF>
    </CONSTANT-REFERENCE>
  </INVALID-VALUE>
</SW-DATA-DEF-PROPS-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element_ref), xml_ref)
        elem_ref = read_as(reader, xml_ref, ar_element.SwDataDefPropsConditional)
        self.assertIsInstance(elem_ref.invalid_value, ar_element.ConstantReference)
        assert isinstance(elem_ref.invalid_value, ar_element.ConstantReference)
        self.assertEqual(str(elem_ref.invalid_value.constant_ref), "/Constants/InvalidConst")


class TestSymbolProps(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.SymbolProps('MyName')
        xml = '''<SYMBOL-PROPS>
  <SHORT-NAME>MyName</SHORT-NAME>
</SYMBOL-PROPS>'''
        self.assertEqual(writer.write_str_elem(element, "SYMBOL-PROPS"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SymbolProps)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_read_write_symbol(self):
        writer = autosar.xml.Writer()
        element = ar_element.SymbolProps('MyName', symbol="Symbol")
        xml = '''<SYMBOL-PROPS>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SYMBOL>Symbol</SYMBOL>
</SYMBOL-PROPS>'''
        self.assertEqual(writer.write_str_elem(element, "SYMBOL-PROPS"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.SymbolProps)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.symbol, 'Symbol')


class TestImplementationDataTypeElement(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName')
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertEqual(elem.short_name, 'ElementName')

    def test_read_write_array_impl_policy(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName',
                    array_impl_policy=ar_enum.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY)  # noqa E128
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-IMPL-POLICY>PAYLOAD-AS-POINTER-TO-ARRAY</ARRAY-IMPL-POLICY>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertEqual(elem.array_impl_policy, ar_enum.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY)

    def test_read_write_array_size(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                                           array_size=10)
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-SIZE>10</ARRAY-SIZE>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertEqual(elem.array_size, 10)

    def test_read_write_array_size_handling(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                              array_size_handling=ar_enum.ArraySizeHandling.ALL_INDICES_SAME_ARRAY_SIZE) # noqa E128 #pylint: disable=C0301
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-SIZE-HANDLING>ALL-INDICES-SAME-ARRAY-SIZE</ARRAY-SIZE-HANDLING>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertEqual(elem.array_size_handling, ar_enum.ArraySizeHandling.ALL_INDICES_SAME_ARRAY_SIZE)

    def test_read_write_array_size_semantics(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                              array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE) # noqa E128
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-SIZE-SEMANTICS>FIXED-SIZE</ARRAY-SIZE-SEMANTICS>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertEqual(elem.array_size_semantics, ar_enum.ArraySizeSemantics.FIXED_SIZE)

    def test_read_write_is_optional(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                                           is_optional=True) # noqa E501
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <IS-OPTIONAL>true</IS-OPTIONAL>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        self.assertTrue(elem.is_optional)

    def test_read_write_sub_elements(self):
        writer = autosar.xml.Writer()
        child1 = ar_element.ImplementationDataTypeElement('Child1', array_size=4)
        child2 = ar_element.ImplementationDataTypeElement('Child2', array_size=8, category="MyCategory")
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                                           sub_elements=[child1, child2])

        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Child1</SHORT-NAME>
      <ARRAY-SIZE>4</ARRAY-SIZE>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Child2</SHORT-NAME>
      <CATEGORY>MyCategory</CATEGORY>
      <ARRAY-SIZE>8</ARRAY-SIZE>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(len(elem.sub_elements), 2)
        sub_elem = elem.sub_elements[0]
        self.assertEqual(sub_elem.name, "Child1")
        self.assertEqual(sub_elem.array_size, 4)
        sub_elem = elem.sub_elements[1]
        self.assertEqual(sub_elem.name, "Child2")
        self.assertEqual(sub_elem.array_size, 8)
        self.assertEqual(sub_elem.category, "MyCategory")

    def test_read_write_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        uint8_ref = "/PlatformTypes/uint8"
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=ar_element.SwBaseTypeRef(uint8_ref))
        element = ar_element.ImplementationDataTypeElement('ElementName',
                                                           sw_data_def_props = sw_data_def_props) # noqa E501
        xml = '''<IMPLEMENTATION-DATA-TYPE-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <BASE-TYPE-REF DEST="SW-BASE-TYPE">/PlatformTypes/uint8</BASE-TYPE-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</IMPLEMENTATION-DATA-TYPE-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataTypeElement)
        self.assertEqual(elem.name, 'ElementName')
        assert isinstance(elem.sw_data_def_props, ar_element.SwDataDefProps)
        self.assertEqual(len(elem.sw_data_def_props), 1)
        self.assertEqual(str(elem.sw_data_def_props[0].base_type_ref), uint8_ref)


class TestImplementationDataType(unittest.TestCase):

    def test_nested_element_references_resolve(self):
        value = ar_element.ImplementationDataTypeElement("Value")
        field = ar_element.ImplementationDataTypeElement("Field")
        field.append(value)
        header = ar_element.ImplementationDataTypeElement("Header", sub_elements=field)
        datatype = ar_element.ImplementationDataType("Packet", sub_elements=[header])
        xml = autosar.xml.Writer().write_str_elem(datatype)
        restored = read_as(autosar.xml.Reader(), xml, ar_element.ImplementationDataType)

        for candidate in (datatype, restored):
            with self.subTest(restored=candidate is restored):
                workspace = autosar.xml.Workspace()
                workspace.create_package("Types").append(candidate)
                header = candidate.sub_elements[0]
                field = header.sub_elements[0]
                value = field.sub_elements[0]
                self.assertIs(header.parent, candidate)
                self.assertIs(field.parent, header)
                self.assertIs(value.parent, field)
                ref = value.ref()
                assert ref is not None
                self.assertEqual(str(ref), "/Types/Packet/Header/Field/Value")
                self.assertIs(workspace.find(ref), value)
                self.assertIs(candidate.find("Header"), header)
                self.assertIs(header.find("Field/Value"), value)
                self.assertIsNone(workspace.find("/Types/Packet/Header/Missing/Value"))
                self.assertIsNone(workspace.find(f"{ref}/Missing"))

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataType('TypeName')
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')

    def test_read_write_dynamic_array_size_profile(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataType('TypeName',
                                                    dynamic_array_size_profile="Profile")
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <DYNAMIC-ARRAY-SIZE-PROFILE>Profile</DYNAMIC-ARRAY-SIZE-PROFILE>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')
        self.assertEqual(elem.dynamic_array_size_profile, "Profile")

    def test_read_write_is_struct_with_optional_element(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataType('TypeName',
                                                    is_struct_with_optional_element=True)
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <IS-STRUCT-WITH-OPTIONAL-ELEMENT>true</IS-STRUCT-WITH-OPTIONAL-ELEMENT>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')
        self.assertTrue(elem.is_struct_with_optional_element)

    def test_read_write_sub_elements(self):
        writer = autosar.xml.Writer()
        child1 = ar_element.ImplementationDataTypeElement('Child1', array_size=4)
        child2 = ar_element.ImplementationDataTypeElement('Child2', array_size=8)
        element = ar_element.ImplementationDataType('TypeName',
                                                    sub_elements=[child1, child2])
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Child1</SHORT-NAME>
      <ARRAY-SIZE>4</ARRAY-SIZE>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Child2</SHORT-NAME>
      <ARRAY-SIZE>8</ARRAY-SIZE>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')
        self.assertEqual(len(elem.sub_elements), 2)
        sub_elem = elem.sub_elements[0]
        self.assertEqual(sub_elem.name, "Child1")
        self.assertEqual(sub_elem.array_size, 4)
        sub_elem = elem.sub_elements[1]
        self.assertEqual(sub_elem.name, "Child2")
        self.assertEqual(sub_elem.array_size, 8)

    def test_read_write_symbol_props(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataType("TypeName",
                                                    symbol_props=ar_element.SymbolProps("TypeName", "Symbol"))
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <SYMBOL-PROPS>
    <SHORT-NAME>TypeName</SHORT-NAME>
    <SYMBOL>Symbol</SYMBOL>
  </SYMBOL-PROPS>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, "TypeName")
        assert isinstance(elem.symbol_props, ar_element.SymbolProps)
        self.assertEqual(elem.symbol_props.name, "TypeName")
        self.assertEqual(elem.symbol_props.symbol, "Symbol")

    def test_read_write_type_emitter(self):
        writer = autosar.xml.Writer()
        element = ar_element.ImplementationDataType('TypeName',
                                                    type_emitter="RTE")
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <TYPE-EMITTER>RTE</TYPE-EMITTER>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')
        self.assertEqual(elem.type_emitter, "RTE")

    def test_read_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        uint8_ref = "/PlatformTypes/uint8"
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref=ar_element.SwBaseTypeRef(uint8_ref))
        element = ar_element.ImplementationDataType('TypeName',
                                                    sw_data_def_props=sw_data_def_props)
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <BASE-TYPE-REF DEST="SW-BASE-TYPE">/PlatformTypes/uint8</BASE-TYPE-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</IMPLEMENTATION-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'TypeName')
        assert isinstance(elem.sw_data_def_props, ar_element.SwDataDefProps)
        self.assertEqual(len(elem.sw_data_def_props), 1)
        self.assertEqual(str(elem.sw_data_def_props[0].base_type_ref), uint8_ref)


class TestCompleteImplementationDataType(unittest.TestCase):

    def test_array_data_type_with_value_element(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="/DataTypes/BaseTypes/uint8")
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="VALUE",
                                                               array_size=4,
                                                               sw_data_def_props=sw_data_def_props)
        element = ar_element.ImplementationDataType("U8Buf4_T",
                                                    category="ARRAY",
                                                    sub_elements=[sub_element])
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>U8Buf4_T</SHORT-NAME>
  <CATEGORY>ARRAY</CATEGORY>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Element</SHORT-NAME>
      <CATEGORY>VALUE</CATEGORY>
      <ARRAY-SIZE>4</ARRAY-SIZE>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <BASE-TYPE-REF DEST="SW-BASE-TYPE">/DataTypes/BaseTypes/uint8</BASE-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'U8Buf4_T')
        sub_elem = elem.find("Element")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Element")

    def test_array_data_type_with_ref_type_element(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref="/DataTypes/InactiveActive_T")
        sub_element = ar_element.ImplementationDataTypeElement("Element",
                                                               category="TYPE_REFERENCE",
                                                               array_size=2,
                                                               sw_data_def_props=sw_data_def_props)
        element = ar_element.ImplementationDataType("InactiveActiveArray2_T",
                                                    category="ARRAY",
                                                    sub_elements=[sub_element])
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>InactiveActiveArray2_T</SHORT-NAME>
  <CATEGORY>ARRAY</CATEGORY>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Element</SHORT-NAME>
      <CATEGORY>TYPE_REFERENCE</CATEGORY>
      <ARRAY-SIZE>2</ARRAY-SIZE>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <IMPLEMENTATION-DATA-TYPE-REF \
DEST="IMPLEMENTATION-DATA-TYPE">/DataTypes/InactiveActive_T</IMPLEMENTATION-DATA-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'InactiveActiveArray2_T')
        sub_elem = elem.find("Element")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Element")

    def test_struct_data_type_with_value_elements(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="/DataTypes/BaseTypes/uint8")
        elem1 = ar_element.ImplementationDataTypeElement("Elem1",
                                                         category="VALUE",
                                                         sw_data_def_props=sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="/DataTypes/BaseTypes/uint32")
        elem2 = ar_element.ImplementationDataTypeElement("Elem2",
                                                         category="VALUE",
                                                         sw_data_def_props=sw_data_def_props)
        element = ar_element.ImplementationDataType("RecordType_T",
                                                    category="STRUCTURE",
                                                    sub_elements=[elem1, elem2])
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>RecordType_T</SHORT-NAME>
  <CATEGORY>STRUCTURE</CATEGORY>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Elem1</SHORT-NAME>
      <CATEGORY>VALUE</CATEGORY>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <BASE-TYPE-REF DEST="SW-BASE-TYPE">/DataTypes/BaseTypes/uint8</BASE-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Elem2</SHORT-NAME>
      <CATEGORY>VALUE</CATEGORY>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <BASE-TYPE-REF DEST="SW-BASE-TYPE">/DataTypes/BaseTypes/uint32</BASE-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'RecordType_T')
        sub_elem = elem.find("Elem1")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Elem1")
        sub_elem = elem.find("Elem2")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Elem2")

    def test_struct_data_type_with_ref_type_elements(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/AUTOSAR_Platform/ImplementationTypes/uint8")
        elem1 = ar_element.ImplementationDataTypeElement("Elem1",
                                                         category="TYPE_REFERENCE",
                                                         sw_data_def_props=sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/AUTOSAR_Platform/ImplementationTypes/uint32")
        elem2 = ar_element.ImplementationDataTypeElement("Elem2",
                                                         category="TYPE_REFERENCE",
                                                         sw_data_def_props=sw_data_def_props)
        element = ar_element.ImplementationDataType("RecordType_T",
                                                    category="STRUCTURE",
                                                    sub_elements=[elem1, elem2])
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>RecordType_T</SHORT-NAME>
  <CATEGORY>STRUCTURE</CATEGORY>
  <SUB-ELEMENTS>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Elem1</SHORT-NAME>
      <CATEGORY>TYPE_REFERENCE</CATEGORY>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <IMPLEMENTATION-DATA-TYPE-REF \
DEST="IMPLEMENTATION-DATA-TYPE">/AUTOSAR_Platform/ImplementationTypes/uint8</IMPLEMENTATION-DATA-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
    <IMPLEMENTATION-DATA-TYPE-ELEMENT>
      <SHORT-NAME>Elem2</SHORT-NAME>
      <CATEGORY>TYPE_REFERENCE</CATEGORY>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <IMPLEMENTATION-DATA-TYPE-REF \
DEST="IMPLEMENTATION-DATA-TYPE">/AUTOSAR_Platform/ImplementationTypes/uint32</IMPLEMENTATION-DATA-TYPE-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </IMPLEMENTATION-DATA-TYPE-ELEMENT>
  </SUB-ELEMENTS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'RecordType_T')
        sub_elem = elem.find("Elem1")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertIsInstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Elem1")
        assert isinstance(sub_elem.sw_data_def_props, ar_element.SwDataDefProps)
        self.assertEqual(str(sub_elem.sw_data_def_props[0].impl_data_type_ref),
                         "/AUTOSAR_Platform/ImplementationTypes/uint8")
        sub_elem = elem.find("Elem2")
        assert isinstance(sub_elem, ar_element.ImplementationDataTypeElement)
        self.assertEqual(sub_elem.name, "Elem2")
        assert isinstance(sub_elem.sw_data_def_props, ar_element.SwDataDefProps)
        self.assertEqual(str(sub_elem.sw_data_def_props[0].impl_data_type_ref),
                         "/AUTOSAR_Platform/ImplementationTypes/uint32")

    def test_pointer_data_type_to_value_type(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="/DataTypes/BaseTypes/uint8")
        pointer_target_props = ar_element.SwPointerTargetProps("VALUE", sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(ptr_target_props=pointer_target_props)
        element = ar_element.ImplementationDataType("dataPtr_T",
                                                    category="DATA_REFERENCE",
                                                    sw_data_def_props=sw_data_def_props
                                                    )
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>dataPtr_T</SHORT-NAME>
  <CATEGORY>DATA_REFERENCE</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-POINTER-TARGET-PROPS>
          <TARGET-CATEGORY>VALUE</TARGET-CATEGORY>
          <SW-DATA-DEF-PROPS>
            <SW-DATA-DEF-PROPS-VARIANTS>
              <SW-DATA-DEF-PROPS-CONDITIONAL>
                <BASE-TYPE-REF DEST="SW-BASE-TYPE">/DataTypes/BaseTypes/uint8</BASE-TYPE-REF>
              </SW-DATA-DEF-PROPS-CONDITIONAL>
            </SW-DATA-DEF-PROPS-VARIANTS>
          </SW-DATA-DEF-PROPS>
        </SW-POINTER-TARGET-PROPS>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'dataPtr_T')
        assert elem.sw_data_def_props is not None
        ptr_target_props = elem.sw_data_def_props[0].ptr_target_props
        assert ptr_target_props is not None
        self.assertEqual(ptr_target_props.target_category, "VALUE")
        sw_data_def_props = ptr_target_props.sw_data_def_props
        assert sw_data_def_props is not None
        self.assertEqual(str(sw_data_def_props[0].base_type_ref), "/DataTypes/BaseTypes/uint8")

    def test_pointer_data_type_to_ref_type(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(
            impl_data_type_ref="/DataTypes/ImplementationTypes/InactiveActive_T")
        pointer_target_props = ar_element.SwPointerTargetProps("TYPE_REFERENCE", sw_data_def_props)
        sw_data_def_props = ar_element.SwDataDefPropsConditional(ptr_target_props=pointer_target_props)
        element = ar_element.ImplementationDataType("dataPtr_T",
                                                    category="DATA_REFERENCE",
                                                    sw_data_def_props=sw_data_def_props
                                                    )
        xml = '''<IMPLEMENTATION-DATA-TYPE>
  <SHORT-NAME>dataPtr_T</SHORT-NAME>
  <CATEGORY>DATA_REFERENCE</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-POINTER-TARGET-PROPS>
          <TARGET-CATEGORY>TYPE_REFERENCE</TARGET-CATEGORY>
          <SW-DATA-DEF-PROPS>
            <SW-DATA-DEF-PROPS-VARIANTS>
              <SW-DATA-DEF-PROPS-CONDITIONAL>
                <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">\
/DataTypes/ImplementationTypes/InactiveActive_T</IMPLEMENTATION-DATA-TYPE-REF>
              </SW-DATA-DEF-PROPS-CONDITIONAL>
            </SW-DATA-DEF-PROPS-VARIANTS>
          </SW-DATA-DEF-PROPS>
        </SW-POINTER-TARGET-PROPS>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</IMPLEMENTATION-DATA-TYPE>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ImplementationDataType)
        self.assertEqual(elem.name, 'dataPtr_T')
        assert elem.sw_data_def_props is not None
        ptr_target_props = elem.sw_data_def_props[0].ptr_target_props
        assert ptr_target_props is not None
        self.assertEqual(ptr_target_props.target_category, "TYPE_REFERENCE")
        sw_data_def_props = ptr_target_props.sw_data_def_props
        assert sw_data_def_props is not None
        self.assertEqual(str(sw_data_def_props[0].impl_data_type_ref),
                         "/DataTypes/ImplementationTypes/InactiveActive_T")


class TestApplicationPrimitiveDataType(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationPrimitiveDataType("TypeName")
        xml = '''<APPLICATION-PRIMITIVE-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
</APPLICATION-PRIMITIVE-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationPrimitiveDataType)
        self.assertEqual(elem.name, "TypeName")

    def test_read_write_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        sw_data_def_props = ar_element.SwDataDefPropsConditional(compu_method_ref="/CompuMethod/CompuName")
        element = ar_element.ApplicationPrimitiveDataType("TypeName",
                                                          category="VALUE",
                                                          sw_data_def_props=sw_data_def_props)
        xml = '''<APPLICATION-PRIMITIVE-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <CATEGORY>VALUE</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <COMPU-METHOD-REF DEST="COMPU-METHOD">/CompuMethod/CompuName</COMPU-METHOD-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</APPLICATION-PRIMITIVE-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationPrimitiveDataType)
        self.assertEqual(elem.name, "TypeName")
        self.assertEqual(elem.category, "VALUE")
        assert elem.sw_data_def_props is not None
        props: ar_element.SwDataDefPropsConditional = elem.sw_data_def_props[0]
        self.assertEqual(str(props.compu_method_ref), "/CompuMethod/CompuName")


class TestApplicationDataTypeRef(unittest.TestCase):

    def test_read_write_application_array_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-ARRAY-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE)

    def test_read_write_application_composite_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-COMPOSITE-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_COMPOSITE_DATA_TYPE)

    def test_read_write_application_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_DATA_TYPE)

    def test_read_write_application_deferred_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_DEFERRED_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-DEFERRED-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_DEFERRED_DATA_TYPE)

    def test_read_write_application_primitive_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)

    def test_read_write_application_record_data_type(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationDataTypeRef(
            "/Package/ShortName",
            ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_DATA_TYPE)
        xml = '''<APPLICATION-DATA-TYPE-REF DEST="APPLICATION-RECORD-DATA-TYPE">/Package/ShortName</APPLICATION-DATA-TYPE-REF>'''  # noqa E501 pylint: disable=C0301
        self.assertEqual(writer.write_str_elem(element, "APPLICATION-DATA-TYPE-REF"), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationDataTypeRef)
        self.assertEqual(elem.value, "/Package/ShortName")
        self.assertEqual(elem.dest, ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_DATA_TYPE)


class TestApplicationArrayElement(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement("ElementName")
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")

    def test_read_write_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(compu_method_ref="/CompuMethod/CompuName"))
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <CATEGORY>VALUE</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <COMPU-METHOD-REF DEST="COMPU-METHOD">/CompuMethod/CompuName</COMPU-METHOD-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(elem.category, "VALUE")
        assert elem.sw_data_def_props is not None
        props: ar_element.SwDataDefPropsConditional = elem.sw_data_def_props[0]
        self.assertEqual(str(props.compu_method_ref), "/CompuMethod/CompuName")

    def test_read_write_type_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            type_ref=ar_element.ApplicationDataTypeRef("/ApplicationTypes/TypeName",
                                                       ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE))
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <TYPE-TREF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/ApplicationTypes/TypeName</TYPE-TREF>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        assert elem.type_ref is not None
        self.assertEqual(elem.type_ref.value, "/ApplicationTypes/TypeName")
        self.assertEqual(elem.type_ref.dest, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)

    def test_read_write_array_size_handling(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            array_size_handling=ar_enum.ArraySizeHandling.ALL_INDICES_DIFFERENT_ARRAY_SIZE)
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-SIZE-HANDLING>ALL-INDICES-DIFFERENT-ARRAY-SIZE</ARRAY-SIZE-HANDLING>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(elem.array_size_handling, ar_enum.ArraySizeHandling.ALL_INDICES_DIFFERENT_ARRAY_SIZE)

    def test_read_write_array_size_semantics(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE)
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <ARRAY-SIZE-SEMANTICS>FIXED-SIZE</ARRAY-SIZE-SEMANTICS>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(elem.array_size_semantics, ar_enum.ArraySizeSemantics.FIXED_SIZE)

    def test_read_write_index_data_type_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            index_data_type_ref="/Package/TypeName")
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <INDEX-DATA-TYPE-REF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/Package/TypeName</INDEX-DATA-TYPE-REF>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(str(elem.index_data_type_ref), "/Package/TypeName")

    def test_read_write_max_number_of_elements(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            max_number_of_elements=100)
        xml = '''<ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <MAX-NUMBER-OF-ELEMENTS>100</MAX-NUMBER-OF-ELEMENTS>
</ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayElement, type_name="ApplicationArrayElement")
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(elem.max_number_of_elements, 100)


class TestApplicationRecordElement(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationRecordElement("ElementName")
        xml = '''<APPLICATION-RECORD-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
</APPLICATION-RECORD-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordElement)
        self.assertEqual(elem.name, "ElementName")

    def test_read_write_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationRecordElement(
            "ElementName",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(compu_method_ref="/CompuMethod/CompuName"))
        xml = '''<APPLICATION-RECORD-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <CATEGORY>VALUE</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <COMPU-METHOD-REF DEST="COMPU-METHOD">/CompuMethod/CompuName</COMPU-METHOD-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</APPLICATION-RECORD-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordElement)
        self.assertEqual(elem.name, "ElementName")
        self.assertEqual(elem.category, "VALUE")
        assert elem.sw_data_def_props is not None
        props: ar_element.SwDataDefPropsConditional = elem.sw_data_def_props[0]
        self.assertEqual(str(props.compu_method_ref), "/CompuMethod/CompuName")

    def test_read_write_type_ref(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationRecordElement(
            "ElementName",
            type_ref=ar_element.ApplicationDataTypeRef("/ApplicationTypes/TypeName",
                                                       ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE))
        xml = '''<APPLICATION-RECORD-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <TYPE-TREF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/ApplicationTypes/TypeName</TYPE-TREF>
</APPLICATION-RECORD-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordElement)
        self.assertEqual(elem.name, "ElementName")
        assert elem.type_ref is not None
        self.assertEqual(elem.type_ref.value, "/ApplicationTypes/TypeName")
        self.assertEqual(elem.type_ref.dest, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)

    def test_read_write_is_optional(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationRecordElement(
            "ElementName",
            is_optional=False)
        xml = '''<APPLICATION-RECORD-ELEMENT>
  <SHORT-NAME>ElementName</SHORT-NAME>
  <IS-OPTIONAL>false</IS-OPTIONAL>
</APPLICATION-RECORD-ELEMENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordElement)
        self.assertEqual(elem.name, "ElementName")
        self.assertFalse(elem.is_optional)


class TestApplicationArrayDataType(unittest.TestCase):

    def test_array_element_reference_resolves_until_replaced_or_removed(self):
        datatype = ar_element.ApplicationArrayDataType("Array", element=ar_element.ApplicationArrayElement("Item"))
        xml = autosar.xml.Writer().write_str_elem(datatype)
        restored = read_as(autosar.xml.Reader(), xml, ar_element.ApplicationArrayDataType)

        for candidate in (datatype, restored):
            with self.subTest(restored=candidate is restored):
                workspace = autosar.xml.Workspace()
                workspace.create_package("Types").append(candidate)
                element = candidate.element
                assert element is not None
                self.assertIs(element.parent, candidate)
                ref = element.ref()
                assert ref is not None
                self.assertEqual(str(ref), "/Types/Array/Item")
                self.assertIs(workspace.find(ref), element)
                self.assertIsNone(workspace.find(f"{ref}/Missing"))

                replacement = ar_element.ApplicationArrayElement("Replacement")
                candidate.element = replacement
                self.assertIsNone(element.ref())
                self.assertIsNone(workspace.find(ref))
                replacement_ref = replacement.ref()
                assert replacement_ref is not None
                self.assertIs(workspace.find(replacement_ref), replacement)

                candidate.element = None
                self.assertIsNone(replacement.ref())
                self.assertIsNone(workspace.find(replacement_ref))

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayDataType("TypeName")
        xml = '''<APPLICATION-ARRAY-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
</APPLICATION-ARRAY-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayDataType)
        self.assertEqual(elem.name, "TypeName")

    def test_read_write_dynamic_array_size_profile(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayDataType(
            "TypeName",
            dynamic_array_size_profile="Profile")
        xml = '''<APPLICATION-ARRAY-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <DYNAMIC-ARRAY-SIZE-PROFILE>Profile</DYNAMIC-ARRAY-SIZE-PROFILE>
</APPLICATION-ARRAY-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayDataType)
        self.assertEqual(elem.name, "TypeName")
        self.assertEqual(elem.dynamic_array_size_profile, "Profile")

    def test_read_write_element(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayElement(
            "ElementName",
            type_ref=ar_element.ApplicationDataTypeRef("/ApplicationTypes/TypeName",
                                                       ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE),
            max_number_of_elements=8)
        datatype1 = ar_element.ApplicationArrayDataType(
            "TypeName",
            element=element)
        xml = '''<APPLICATION-ARRAY-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <ELEMENT>
    <SHORT-NAME>ElementName</SHORT-NAME>
    <TYPE-TREF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/ApplicationTypes/TypeName</TYPE-TREF>
    <MAX-NUMBER-OF-ELEMENTS>8</MAX-NUMBER-OF-ELEMENTS>
  </ELEMENT>
</APPLICATION-ARRAY-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(datatype1), xml)
        reader = autosar.xml.Reader()
        datatype2 = read_as(reader, xml, ar_element.ApplicationArrayDataType)
        self.assertEqual(datatype2.name, "TypeName")
        element = datatype2.element
        assert element is not None
        self.assertEqual(element.name, "ElementName")
        assert element.type_ref is not None
        self.assertEqual(element.type_ref.value, "/ApplicationTypes/TypeName")
        self.assertEqual(element.type_ref.dest, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)
        self.assertEqual(element.max_number_of_elements, 8)

    def test_read_write_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationArrayDataType(
            "TypeName",
            category="ARRAY",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(compu_method_ref="/CompuMethod/CompuName"))
        xml = '''<APPLICATION-ARRAY-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <CATEGORY>ARRAY</CATEGORY>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <COMPU-METHOD-REF DEST="COMPU-METHOD">/CompuMethod/CompuName</COMPU-METHOD-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</APPLICATION-ARRAY-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationArrayDataType)
        self.assertEqual(elem.name, "TypeName")
        self.assertEqual(elem.category, "ARRAY")
        assert elem.sw_data_def_props is not None
        props: ar_element.SwDataDefPropsConditional = elem.sw_data_def_props[0]
        self.assertEqual(str(props.compu_method_ref), "/CompuMethod/CompuName")


class TestApplicationRecordDataType(unittest.TestCase):

    def test_rejects_invalid_element_types(self):
        with self.assertRaisesRegex(ElementTypeError, "'elements'"):
            ar_element.ApplicationRecordDataType("Record", elements=object())  # pyright: ignore[reportArgumentType]
        with self.assertRaisesRegex(ElementTypeError, "'element'"):
            ar_element.ApplicationRecordDataType("Record", elements=[object()])  # pyright: ignore[reportArgumentType]

    def test_record_element_references_resolve(self):
        datatype = ar_element.ApplicationRecordDataType(
            "Record", elements=[ar_element.ApplicationRecordElement("First")])
        datatype.append(ar_element.ApplicationRecordElement("Second"))
        xml = autosar.xml.Writer().write_str_elem(datatype)
        restored = read_as(autosar.xml.Reader(), xml, ar_element.ApplicationRecordDataType)

        for candidate in (datatype, restored):
            with self.subTest(restored=candidate is restored):
                workspace = autosar.xml.Workspace()
                workspace.create_package("Types").append(candidate)
                self.assertEqual([element.name for element in candidate.elements], ["First", "Second"])
                for element in candidate.elements:
                    self.assertIs(element.parent, candidate)
                    ref = element.ref()
                    assert ref is not None
                    self.assertEqual(str(ref), f"/Types/Record/{element.name}")
                    self.assertIs(workspace.find(ref), element)
                    self.assertIsNone(workspace.find(f"{ref}/Missing"))

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ApplicationRecordDataType("TypeName")
        xml = '''<APPLICATION-RECORD-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
</APPLICATION-RECORD-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordDataType)
        self.assertEqual(elem.name, "TypeName")

    def test_read_write_elements_directly_defined_using_sw_data_def_props(self):
        writer = autosar.xml.Writer()
        element1 = ar_element.ApplicationRecordElement(
            "Pitch",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                compu_method_ref="/DataTypes/CompuMethods/Pitch_T",
                data_constraint_ref="/DataTypes/DataConstrs/Pitch_DataConstr",
                unit_ref="/DataTypes/Units/deg"))
        element2 = ar_element.ApplicationRecordElement(
            "Yaw",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                compu_method_ref="/DataTypes/CompuMethods/Yaw_T",
                data_constraint_ref="/DataTypes/DataConstrs/Yaw_DataConstr",
                unit_ref="/DataTypes/Units/deg"))
        datatype = ar_element.ApplicationRecordDataType(
            "TypeName",
            elements=[element1, element2])
        xml = '''<APPLICATION-RECORD-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <ELEMENTS>
    <APPLICATION-RECORD-ELEMENT>
      <SHORT-NAME>Pitch</SHORT-NAME>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <COMPU-METHOD-REF DEST="COMPU-METHOD">/DataTypes/CompuMethods/Pitch_T</COMPU-METHOD-REF>
            <DATA-CONSTR-REF DEST="DATA-CONSTR">/DataTypes/DataConstrs/Pitch_DataConstr</DATA-CONSTR-REF>
            <UNIT-REF DEST="UNIT">/DataTypes/Units/deg</UNIT-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </APPLICATION-RECORD-ELEMENT>
    <APPLICATION-RECORD-ELEMENT>
      <SHORT-NAME>Yaw</SHORT-NAME>
      <SW-DATA-DEF-PROPS>
        <SW-DATA-DEF-PROPS-VARIANTS>
          <SW-DATA-DEF-PROPS-CONDITIONAL>
            <COMPU-METHOD-REF DEST="COMPU-METHOD">/DataTypes/CompuMethods/Yaw_T</COMPU-METHOD-REF>
            <DATA-CONSTR-REF DEST="DATA-CONSTR">/DataTypes/DataConstrs/Yaw_DataConstr</DATA-CONSTR-REF>
            <UNIT-REF DEST="UNIT">/DataTypes/Units/deg</UNIT-REF>
          </SW-DATA-DEF-PROPS-CONDITIONAL>
        </SW-DATA-DEF-PROPS-VARIANTS>
      </SW-DATA-DEF-PROPS>
    </APPLICATION-RECORD-ELEMENT>
  </ELEMENTS>
</APPLICATION-RECORD-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(datatype), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordDataType)
        self.assertEqual(elem.name, "TypeName")
        self.assertEqual(len(elem.elements), 2)
        child_elem = elem.elements[0]
        self.assertEqual(child_elem.name, "Pitch")
        child_elem = elem.elements[1]
        self.assertEqual(child_elem.name, "Yaw")

    def test_read_write_elements_by_reference(self):
        writer = autosar.xml.Writer()
        element1 = ar_element.ApplicationRecordElement(
            "Pitch",
            category="VALUE",
            type_ref=ar_element.ApplicationDataTypeRef(
                "/DataTypes/Pitch_T",
                ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE))
        element2 = ar_element.ApplicationRecordElement(
            "Yaw",
            category="VALUE",
            type_ref=ar_element.ApplicationDataTypeRef(
                "/DataTypes/Yaw_T",
                ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE))
        datatype = ar_element.ApplicationRecordDataType(
            "TypeName",
            category="STRUCTURE",
            elements=[element1, element2])
        xml = '''<APPLICATION-RECORD-DATA-TYPE>
  <SHORT-NAME>TypeName</SHORT-NAME>
  <CATEGORY>STRUCTURE</CATEGORY>
  <ELEMENTS>
    <APPLICATION-RECORD-ELEMENT>
      <SHORT-NAME>Pitch</SHORT-NAME>
      <CATEGORY>VALUE</CATEGORY>
      <TYPE-TREF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/DataTypes/Pitch_T</TYPE-TREF>
    </APPLICATION-RECORD-ELEMENT>
    <APPLICATION-RECORD-ELEMENT>
      <SHORT-NAME>Yaw</SHORT-NAME>
      <CATEGORY>VALUE</CATEGORY>
      <TYPE-TREF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">/DataTypes/Yaw_T</TYPE-TREF>
    </APPLICATION-RECORD-ELEMENT>
  </ELEMENTS>
</APPLICATION-RECORD-DATA-TYPE>'''
        self.assertEqual(writer.write_str_elem(datatype), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ApplicationRecordDataType)
        self.assertEqual(elem.name, "TypeName")
        self.assertEqual(len(elem.elements), 2)
        child_elem = elem.elements[0]
        self.assertEqual(child_elem.name, "Pitch")
        self.assertEqual(str(child_elem.type_ref), "/DataTypes/Pitch_T")
        child_elem = elem.elements[1]
        self.assertEqual(child_elem.name, "Yaw")
        self.assertEqual(str(child_elem.type_ref), "/DataTypes/Yaw_T")


class TestDataTypeMap(unittest.TestCase):
    def test_read_write_appplication_array_data_type_ref(self):
        element = ar_element.DataTypeMap(
            ar_element.ApplicationDataTypeRef("/ApplicationTypes/ShortName",
                                              ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE))
        xml = '''<DATA-TYPE-MAP>
  <APPLICATION-DATA-TYPE-REF DEST="APPLICATION-ARRAY-DATA-TYPE">/ApplicationTypes/ShortName</APPLICATION-DATA-TYPE-REF>
</DATA-TYPE-MAP>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.DataTypeMap)
        assert elem.appl_data_type_ref is not None
        self.assertEqual(str(elem.appl_data_type_ref), "/ApplicationTypes/ShortName")
        self.assertEqual(elem.appl_data_type_ref.dest, ar_enum.IdentifiableSubTypes.APPLICATION_ARRAY_DATA_TYPE)

    def test_read_write_primitive_appplication_data_type_ref(self):
        element = ar_element.DataTypeMap(
            ar_element.ApplicationDataTypeRef("/ApplicationTypes/ShortName",
                                              ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE))
        xml = '''<DATA-TYPE-MAP>
  <APPLICATION-DATA-TYPE-REF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">\
/ApplicationTypes/ShortName</APPLICATION-DATA-TYPE-REF>
</DATA-TYPE-MAP>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.DataTypeMap)
        assert elem.appl_data_type_ref is not None
        self.assertEqual(str(elem.appl_data_type_ref), "/ApplicationTypes/ShortName")
        self.assertEqual(elem.appl_data_type_ref.dest, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)

    def test_read_write_implementation_data_type_ref(self):
        element = ar_element.DataTypeMap(
            impl_data_type_ref=ar_element.ImplementationDataTypeRef("/ImplementationTypes/ShortName"))
        xml = '''<DATA-TYPE-MAP>
  <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">\
/ImplementationTypes/ShortName</IMPLEMENTATION-DATA-TYPE-REF>
</DATA-TYPE-MAP>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.DataTypeMap)
        assert elem.impl_data_type_ref is not None
        self.assertEqual(str(elem.impl_data_type_ref), "/ImplementationTypes/ShortName")
        self.assertEqual(elem.impl_data_type_ref.dest, ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE)


class TestDataTypeMappingSet(unittest.TestCase):

    def test_empty(self):
        element = ar_element.DataTypeMappingSet("ShortName")
        writer = autosar.xml.Writer()
        xml = '''<DATA-TYPE-MAPPING-SET>
  <SHORT-NAME>ShortName</SHORT-NAME>
</DATA-TYPE-MAPPING-SET>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.DataTypeMappingSet)

    def test_data_type_maps(self):
        appl_type_ref = "/ApplicationTypes/ShortName"
        impl_type_ref = "/ImplementationTypes/ShortName"
        data_type_map = ar_element.DataTypeMap(
            appl_data_type_ref=ar_element.ApplicationDataTypeRef(
                appl_type_ref, ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE),
            impl_data_type_ref=ar_element.ImplementationDataTypeRef(impl_type_ref))
        element = ar_element.DataTypeMappingSet("MappingSet", data_type_maps=data_type_map)
        xml = f'''<DATA-TYPE-MAPPING-SET>
  <SHORT-NAME>MappingSet</SHORT-NAME>
  <DATA-TYPE-MAPS>
    <DATA-TYPE-MAP>
      <APPLICATION-DATA-TYPE-REF DEST="APPLICATION-PRIMITIVE-DATA-TYPE">{appl_type_ref}</APPLICATION-DATA-TYPE-REF>
      <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">{impl_type_ref}</IMPLEMENTATION-DATA-TYPE-REF>
    </DATA-TYPE-MAP>
  </DATA-TYPE-MAPS>
</DATA-TYPE-MAPPING-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.DataTypeMappingSet)
        self.assertEqual(len(elem.data_type_maps), 1)
        data_type_map = elem.data_type_maps[0]
        assert data_type_map.appl_data_type_ref is not None
        self.assertEqual(str(data_type_map.appl_data_type_ref),
                         "/ApplicationTypes/ShortName")
        self.assertEqual(data_type_map.appl_data_type_ref.dest,
                         ar_enum.IdentifiableSubTypes.APPLICATION_PRIMITIVE_DATA_TYPE)
        assert data_type_map.impl_data_type_ref is not None
        self.assertEqual(str(data_type_map.impl_data_type_ref),
                         "/ImplementationTypes/ShortName")
        self.assertEqual(data_type_map.impl_data_type_ref.dest,
                         ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE)

    def test_mode_request_type_maps(self):
        impl_ref = "/ImplementationTypes/ShortName"
        mode_ref = "/ModeGroups/MyModeDeclarationGroup"
        mode_request_type_map = ar_element.ModeRequestTypeMap(
            implementation_data_type_ref=ar_element.ImplementationDataTypeRef(impl_ref),
            mode_group_ref=ar_element.ModeDeclarationGroupRef(mode_ref))
        element = ar_element.DataTypeMappingSet("MappingSet", mode_request_type_maps=mode_request_type_map)
        xml = f'''<DATA-TYPE-MAPPING-SET>
  <SHORT-NAME>MappingSet</SHORT-NAME>
  <MODE-REQUEST-TYPE-MAPS>
    <MODE-REQUEST-TYPE-MAP>
      <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">{impl_ref}</IMPLEMENTATION-DATA-TYPE-REF>
      <MODE-GROUP-REF DEST="MODE-DECLARATION-GROUP">{mode_ref}</MODE-GROUP-REF>
    </MODE-REQUEST-TYPE-MAP>
  </MODE-REQUEST-TYPE-MAPS>
</DATA-TYPE-MAPPING-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.DataTypeMappingSet)
        self.assertEqual(len(elem.mode_request_type_maps), 1)
        mode_request_type_map: ar_element.ModeRequestTypeMap = elem.mode_request_type_maps[0]
        assert mode_request_type_map.implementation_data_type_ref is not None
        self.assertEqual(str(mode_request_type_map.implementation_data_type_ref), impl_ref)
        self.assertEqual(mode_request_type_map.implementation_data_type_ref.dest,
                         ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE)
        assert mode_request_type_map.mode_group_ref is not None
        self.assertEqual(str(mode_request_type_map.mode_group_ref), mode_ref)
        self.assertEqual(mode_request_type_map.mode_group_ref.dest,
                         ar_enum.IdentifiableSubTypes.MODE_DECLARATION_GROUP)


class TestValueList(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.ValueList()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<SW-ARRAYSIZE/>')
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.ValueList)

    def test_read_write_int(self):
        element = ar_element.ValueList(values=[1, 2, 3])
        writer = autosar.xml.Writer()
        xml = '''<SW-ARRAYSIZE>
  <V>1</V>
  <V>2</V>
  <V>3</V>
</SW-ARRAYSIZE>'''

        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ValueList)
        self.assertEqual(elem.values, [1, 2, 3])

    def test_read_write_float(self):
        element = ar_element.ValueList(values=[1.5, 2.4])
        writer = autosar.xml.Writer()
        xml = '''<SW-ARRAYSIZE>
  <V>1.5</V>
  <V>2.4</V>
</SW-ARRAYSIZE>'''

        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ValueList)
        self.assertEqual(elem.values, [1.5, 2.4])

    def test_read_write_hex_literal(self):
        element = ar_element.ValueList(values=[ar_element.NumericalValue("0x10")])
        writer = autosar.xml.Writer()
        xml = '''<SW-ARRAYSIZE>
  <V>0x10</V>
</SW-ARRAYSIZE>'''

        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ValueList)
        self.assertEqual(len(elem.values), 1)
        number: ar_element.NumericalValue = elem.values[0]
        self.assertIsInstance(number, ar_element.NumericalValue)
        self.assertEqual(number.value, 16)
        self.assertEqual(number.value_format, ar_enum.ValueFormat.HEXADECIMAL)

    def test_init_single_value(self):
        element = ar_element.ValueList(1)
        self.assertEqual(element.values, [1])

        element = ar_element.ValueList(1.5)
        self.assertEqual(element.values, [1.5])

        element = ar_element.ValueList(ar_element.NumericalValue("0x10"))
        self.assertEqual(len(element.values), 1)
        self.assertIsInstance(element.values[0], ar_element.NumericalValue)
        self.assertEqual(element.values[0].value, 16)
        self.assertEqual(element.values[0].value_format, ar_enum.ValueFormat.HEXADECIMAL)


class TestVariableDataPrototype(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.VariableDataPrototype("ShortName")
        tag = "VARIABLE-DATA-PROTOTYPE"
        writer = autosar.xml.Writer()
        xml = '''<VARIABLE-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
</VARIABLE-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element, tag), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.VariableDataPrototype, type_name="VariableDataPrototype")
        self.assertEqual(elem.name, "ShortName")

    def test_read_write_sw_data_def_props(self):
        sw_data_def_props = ar_element.SwDataDefPropsConditional(base_type_ref="/DataTypes/BaseTypes/uint8")
        element = ar_element.VariableDataPrototype("ShortName",
                                                   sw_data_def_props=sw_data_def_props)
        tag = "VARIABLE-DATA-PROTOTYPE"
        writer = autosar.xml.Writer()
        xml = '''<VARIABLE-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <BASE-TYPE-REF DEST="SW-BASE-TYPE">/DataTypes/BaseTypes/uint8</BASE-TYPE-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</VARIABLE-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element, tag), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.VariableDataPrototype, type_name="VariableDataPrototype")
        restored_props = elem.sw_data_def_props
        assert isinstance(restored_props, ar_element.SwDataDefProps)
        self.assertEqual(str(restored_props.variants[0].base_type_ref), "/DataTypes/BaseTypes/uint8")

    def test_read_write_type_ref(self):
        type_ref = ar_element.AutosarDataTypeRef("DataTypes/uint16",
                                                 ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE)
        element = ar_element.VariableDataPrototype("ShortName", type_ref=type_ref)
        tag = "VARIABLE-DATA-PROTOTYPE"
        writer = autosar.xml.Writer()
        xml = '''<VARIABLE-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">DataTypes/uint16</TYPE-TREF>
</VARIABLE-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element, tag), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.VariableDataPrototype, type_name="VariableDataPrototype")
        self.assertEqual(str(elem.type_ref), "DataTypes/uint16")

    def test_read_write_init_value(self):
        init_value = ar_element.NumericalValueSpecification(value=4)
        element = ar_element.VariableDataPrototype("ShortName", init_value=init_value)
        tag = "VARIABLE-DATA-PROTOTYPE"
        writer = autosar.xml.Writer()
        xml = '''<VARIABLE-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <INIT-VALUE>
    <NUMERICAL-VALUE-SPECIFICATION>
      <VALUE>4</VALUE>
    </NUMERICAL-VALUE-SPECIFICATION>
  </INIT-VALUE>
</VARIABLE-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element, tag), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.VariableDataPrototype, type_name="VariableDataPrototype")
        assert isinstance(elem.init_value, ar_element.NumericalValueSpecification)
        self.assertEqual(elem.init_value.value, 4)


class TestArgumentDataPrototype(unittest.TestCase):

    def test_read_write_empty(self):
        element = ar_element.ArgumentDataPrototype("ShortName")
        writer = autosar.xml.Writer()
        xml = '''<ARGUMENT-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
</ARGUMENT-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ArgumentDataPrototype)
        self.assertEqual(elem.name, "ShortName")

    def test_read_write_sw_data_props(self):
        sw_data_props = ar_element.SwDataDefPropsConditional(
            calibration_access=ar_enum.SwCalibrationAccess.NOT_ACCESSIBLE)
        element = ar_element.ArgumentDataPrototype("ShortName", sw_data_def_props=sw_data_props)
        writer = autosar.xml.Writer()
        xml = '''<ARGUMENT-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-CALIBRATION-ACCESS>NOT-ACCESSIBLE</SW-CALIBRATION-ACCESS>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</ARGUMENT-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ArgumentDataPrototype)
        self.assertEqual(elem.name, "ShortName")
        assert elem.sw_data_def_props is not None
        props: ar_element.SwDataDefPropsConditional = elem.sw_data_def_props[0]
        self.assertEqual(props.calibration_access, ar_enum.SwCalibrationAccess.NOT_ACCESSIBLE)

    def test_read_write_direction(self):
        element = ar_element.ArgumentDataPrototype("ShortName",
                                                   direction=ar_enum.ArgumentDirection.OUT)
        writer = autosar.xml.Writer()
        xml = '''<ARGUMENT-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <DIRECTION>OUT</DIRECTION>
</ARGUMENT-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ArgumentDataPrototype)
        self.assertEqual(elem.name, "ShortName")
        self.assertEqual(elem.direction, ar_enum.ArgumentDirection.OUT)

    def test_read_write_server_arg_impl_policy(self):
        element = ar_element.ArgumentDataPrototype("ShortName",
                                                   server_arg_impl_policy=ar_enum.ServerArgImplPolicy.USE_ARGUMENT_TYPE)
        writer = autosar.xml.Writer()
        xml = '''<ARGUMENT-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <SERVER-ARGUMENT-IMPL-POLICY>USE-ARGUMENT-TYPE</SERVER-ARGUMENT-IMPL-POLICY>
</ARGUMENT-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ArgumentDataPrototype)
        self.assertEqual(elem.name, "ShortName")
        self.assertEqual(elem.server_arg_impl_policy, ar_enum.ServerArgImplPolicy.USE_ARGUMENT_TYPE)

        element = ar_element.ArgumentDataPrototype("ShortName",
                                                   server_arg_impl_policy=ar_enum.ServerArgImplPolicy.USE_VOID)
        xml = '''<ARGUMENT-DATA-PROTOTYPE>
  <SHORT-NAME>ShortName</SHORT-NAME>
  <SERVER-ARGUMENT-IMPL-POLICY>USE-VOID</SERVER-ARGUMENT-IMPL-POLICY>
</ARGUMENT-DATA-PROTOTYPE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        elem = read_as(reader, xml, ar_element.ArgumentDataPrototype)
        self.assertEqual(elem.server_arg_impl_policy, ar_enum.ServerArgImplPolicy.USE_VOID)


class TestModeRequestTypeMap(unittest.TestCase):

    def test_empty(self):
        element = ar_element.ModeRequestTypeMap()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<MODE-REQUEST-TYPE-MAP/>')
        reader = autosar.xml.Reader()
        read_as(reader, xml, ar_element.ModeRequestTypeMap)

    def test_implementation_data_type(self):
        impl_ref_str = "/DataTypes/TypeName"
        impl_type_ref = ar_element.ImplementationDataTypeRef(impl_ref_str)
        element = ar_element.ModeRequestTypeMap(impl_type_ref)
        xml = f'''<MODE-REQUEST-TYPE-MAP>
  <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">{impl_ref_str}</IMPLEMENTATION-DATA-TYPE-REF>
</MODE-REQUEST-TYPE-MAP>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ModeRequestTypeMap)
        self.assertEqual(str(elem.implementation_data_type_ref), impl_ref_str)

    def test_mode_group(self):
        mode_group_ref_str = "/ModeGrops/MyModeDeclarationGroup"
        mode_group_ref = ar_element.ModeDeclarationGroupRef(mode_group_ref_str)
        element = ar_element.ModeRequestTypeMap(mode_group_ref=mode_group_ref)
        xml = f'''<MODE-REQUEST-TYPE-MAP>
  <MODE-GROUP-REF DEST="MODE-DECLARATION-GROUP">{mode_group_ref_str}</MODE-GROUP-REF>
</MODE-REQUEST-TYPE-MAP>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem = read_as(reader, xml, ar_element.ModeRequestTypeMap)
        self.assertEqual(str(elem.mode_group_ref), mode_group_ref_str)


if __name__ == '__main__':
    unittest.main()
