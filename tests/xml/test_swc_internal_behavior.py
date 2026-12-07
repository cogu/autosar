"""Unit tests for internal behavior elements"""

# pylint: disable=missing-class-docstring, missing-function-docstring, too-many-public-methods
import os
import sys
import unittest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
import autosar.xml.enumeration as ar_enum # noqa E402
import autosar.xml.element as ar_element # noqa E402
import autosar.xml.exception as ar_except # noqa E402
import autosar # noqa E402


class TestArVariableInImplementationDataInstanceRef(unittest.TestCase):

    def __init__(self, methodName: str = "runTest") -> None:
        super().__init__(methodName)
        self.xml_tag = "AUTOSAR-VARIABLE-IN-IMPL-DATATYPE"

    def test_empty(self):
        element = ar_element.ArVariableInImplementationDataInstanceRef()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element, self.xml_tag)
        self.assertEqual(xml, '<AUTOSAR-VARIABLE-IN-IMPL-DATATYPE/>')
        reader = autosar.xml.Reader()
        elem: ar_element.ArVariableInImplementationDataInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ArVariableInImplementationDataInstanceRef)

    def test_port_prototype_ref(self):
        ref_str = "/Components/SwcName/PortName"
        port_ref = ar_element.PortPrototypeRef(ref_str,
                                               ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.ArVariableInImplementationDataInstanceRef(port_prototype_ref=port_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
  <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{ref_str}</PORT-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ArVariableInImplementationDataInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ArVariableInImplementationDataInstanceRef)
        self.assertEqual(str(elem.port_prototype_ref), ref_str)

    def test_root_variable_data_prototype_ref(self):
        ref_str = "/Components/SwcName/VariableName"
        variable_ref = ar_element.VariableDataPrototypeRef(ref_str)
        element = ar_element.ArVariableInImplementationDataInstanceRef(root_variable_data_prototype_ref=variable_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
  <ROOT-VARIABLE-DATA-PROTOTYPE-REF DEST="VARIABLE-DATA-PROTOTYPE">{ref_str}</ROOT-VARIABLE-DATA-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ArVariableInImplementationDataInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ArVariableInImplementationDataInstanceRef)
        self.assertEqual(str(elem.root_variable_data_prototype_ref), ref_str)

    def test_context_data_prototype_refs_single(self):
        ref_str = "/DataTypes/RecordTypeName/ElementName"
        dest = ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE_ELEMENT
        element_ref = ar_element.AbstractImplementationDataTypeElementRef(ref_str, dest)
        element = ar_element.ArVariableInImplementationDataInstanceRef(context_data_prototype_refs=element_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
  <CONTEXT-DATA-PROTOTYPE-REFS>
    <CONTEXT-DATA-PROTOTYPE-REF DEST="IMPLEMENTATION-DATA-TYPE-ELEMENT">{ref_str}</CONTEXT-DATA-PROTOTYPE-REF>
  </CONTEXT-DATA-PROTOTYPE-REFS>
</AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ArVariableInImplementationDataInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ArVariableInImplementationDataInstanceRef)
        self.assertEqual(len(elem.context_data_prototype_refs), 1)
        self.assertCountEqual(str(elem.context_data_prototype_refs[0]), ref_str)

    def test_target_data_prototype_ref(self):
        ref_str = "/DataTypes/RecordTypeName/ElementName"
        dest = ar_enum.IdentifiableSubTypes.IMPLEMENTATION_DATA_TYPE_ELEMENT
        element_ref = ar_element.AbstractImplementationDataTypeElementRef(ref_str, dest)
        element = ar_element.ArVariableInImplementationDataInstanceRef(target_data_prototype_ref=element_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
  <TARGET-DATA-PROTOTYPE-REF DEST="IMPLEMENTATION-DATA-TYPE-ELEMENT">{ref_str}</TARGET-DATA-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ArVariableInImplementationDataInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ArVariableInImplementationDataInstanceRef)
        self.assertEqual(str(elem.target_data_prototype_ref), ref_str)


class TestVariableInAtomicSWCTypeInstanceRef(unittest.TestCase):

    def test_empty(self):
        element = ar_element.VariableInAtomicSWCTypeInstanceRef()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<AUTOSAR-VARIABLE-IREF/>')
        reader = autosar.xml.Reader()
        elem: ar_element.VariableInAtomicSWCTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.VariableInAtomicSWCTypeInstanceRef)

    def test_port_prototype_ref(self):
        ref_str = "/Components/SwcName/PortName"
        port_ref = ar_element.PortPrototypeRef(ref_str,
                                               ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IREF>
  <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{ref_str}</PORT-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IREF>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.VariableInAtomicSWCTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.VariableInAtomicSWCTypeInstanceRef)
        self.assertEqual(str(elem.port_prototype_ref), ref_str)

    def test_root_variable_data_prototype_ref(self):
        ref_str = "/Components/SwcName/VariableName"
        variable_ref = ar_element.VariableDataPrototypeRef(ref_str)
        element = ar_element.VariableInAtomicSWCTypeInstanceRef(root_variable_data_prototype_ref=variable_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IREF>
  <ROOT-VARIABLE-DATA-PROTOTYPE-REF DEST="VARIABLE-DATA-PROTOTYPE">{ref_str}</ROOT-VARIABLE-DATA-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IREF>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.VariableInAtomicSWCTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.VariableInAtomicSWCTypeInstanceRef)
        self.assertEqual(str(elem.root_variable_data_prototype_ref), ref_str)

    def test_context_data_prototype_refs_single(self):
        ref_str = "/DataTypes/RecordTypeName/ElementName"
        dest = ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT
        element_ref = ar_element.ApplicationCompositeElementDataPrototypeRef(ref_str, dest)
        element = ar_element.VariableInAtomicSWCTypeInstanceRef(context_data_prototype_refs=element_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IREF>
  <CONTEXT-DATA-PROTOTYPE-REF DEST="APPLICATION-RECORD-ELEMENT">{ref_str}</CONTEXT-DATA-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IREF>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.VariableInAtomicSWCTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.VariableInAtomicSWCTypeInstanceRef)
        self.assertEqual(len(elem.context_data_prototype_refs), 1)
        self.assertCountEqual(str(elem.context_data_prototype_refs[0]), ref_str)

    def test_target_data_prototype_ref(self):
        ref_str = "/DataTypes/RecordTypeName/ElementName"
        dest = ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT
        element_ref = ar_element.DataPrototypeRef(ref_str, dest)
        element = ar_element.VariableInAtomicSWCTypeInstanceRef(target_data_prototype_ref=element_ref)
        writer = autosar.xml.Writer()
        xml = f'''<AUTOSAR-VARIABLE-IREF>
  <TARGET-DATA-PROTOTYPE-REF DEST="APPLICATION-RECORD-ELEMENT">{ref_str}</TARGET-DATA-PROTOTYPE-REF>
</AUTOSAR-VARIABLE-IREF>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.VariableInAtomicSWCTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.VariableInAtomicSWCTypeInstanceRef)
        self.assertEqual(str(elem.target_data_prototype_ref), ref_str)


class TestAutosarVariableRef(unittest.TestCase):

    def __init__(self, methodName: str = "runTest") -> None:
        super().__init__(methodName)
        self.xml_tag = "ACCESSED-VARIABLE"

    def test_empty(self):
        element = ar_element.AutosarVariableRef()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element, self.xml_tag)
        self.assertEqual(xml, '<ACCESSED-VARIABLE/>')
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarVariableRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AutosarVariableRef)

    def test_ar_variable_in_impl_datatype(self):
        ref_str = "/Components/SwcName/PortName"
        port_ref = ar_element.PortPrototypeRef(ref_str,
                                               ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        variable_dataprototype = ar_element.ArVariableInImplementationDataInstanceRef(port_prototype_ref=port_ref)
        element = ar_element.AutosarVariableRef(ar_variable_in_impl_datatype=variable_dataprototype)
        writer = autosar.xml.Writer()
        xml = f'''<ACCESSED-VARIABLE>
  <AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
    <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{ref_str}</PORT-PROTOTYPE-REF>
  </AUTOSAR-VARIABLE-IN-IMPL-DATATYPE>
</ACCESSED-VARIABLE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarVariableRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AutosarVariableRef)
        self.assertIsInstance(elem.ar_variable_in_impl_datatype, ar_element.ArVariableInImplementationDataInstanceRef)

    def test_ar_variable_iref(self):
        ref_str = "/Components/SwcName/PortName"
        port_ref = ar_element.PortPrototypeRef(ref_str,
                                               ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_ref)
        element = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        writer = autosar.xml.Writer()
        xml = f'''<ACCESSED-VARIABLE>
  <AUTOSAR-VARIABLE-IREF>
    <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{ref_str}</PORT-PROTOTYPE-REF>
  </AUTOSAR-VARIABLE-IREF>
</ACCESSED-VARIABLE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarVariableRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AutosarVariableRef)
        self.assertIsInstance(elem.ar_variable_iref, ar_element.VariableInAtomicSWCTypeInstanceRef)

    def test_local_variable_ref(self):
        ref_str = "/Components/SwcName/VariableName"
        variable_ref = ar_element.VariableDataPrototypeRef(ref_str)
        element = ar_element.AutosarVariableRef(local_variable_ref=variable_ref)
        writer = autosar.xml.Writer()
        xml = f'''<ACCESSED-VARIABLE>
  <LOCAL-VARIABLE-REF DEST="VARIABLE-DATA-PROTOTYPE">{ref_str}</LOCAL-VARIABLE-REF>
</ACCESSED-VARIABLE>'''
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarVariableRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AutosarVariableRef)
        self.assertIsInstance(elem.local_variable_ref, ar_element.VariableDataPrototypeRef)


class TestExecutableEntityActivationReason(unittest.TestCase):

    def test_read_write_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ExecutableEntityActivationReason('MyName')
        xml = '''<EXECUTABLE-ENTITY-ACTIVATION-REASON>
  <SHORT-NAME>MyName</SHORT-NAME>
</EXECUTABLE-ENTITY-ACTIVATION-REASON>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExecutableEntityActivationReason = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExecutableEntityActivationReason)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_read_write_bit_position(self):
        writer = autosar.xml.Writer()
        element = ar_element.ExecutableEntityActivationReason('MyName', bit_position=0)
        xml = '''<EXECUTABLE-ENTITY-ACTIVATION-REASON>
  <SHORT-NAME>MyName</SHORT-NAME>
  <BIT-POSITION>0</BIT-POSITION>
</EXECUTABLE-ENTITY-ACTIVATION-REASON>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExecutableEntityActivationReason = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExecutableEntityActivationReason)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.bit_position, 0)


class TestExclusiveAreaRefConditional(unittest.TestCase):

    def test_empty(self):
        element = ar_element.ExclusiveAreaRefConditional()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<EXCLUSIVE-AREA-REF-CONDITIONAL/>')
        reader = autosar.xml.Reader()
        elem: ar_element.ExclusiveAreaRefConditional = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExclusiveAreaRefConditional)

    def test_exclusive_area_from_str(self):
        ref_str = "/ExclusiveAreas/AreaName"
        element = ar_element.ExclusiveAreaRefConditional(exclusive_area_ref=ref_str)
        writer = autosar.xml.Writer()
        xml = f'''<EXCLUSIVE-AREA-REF-CONDITIONAL>
  <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
</EXCLUSIVE-AREA-REF-CONDITIONAL>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExclusiveAreaRefConditional = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(elem.exclusive_area_ref), ref_str)


class TestExclusiveArea(unittest.TestCase):

    def test_read_write(self):
        element = ar_element.ExclusiveArea("Area1")
        writer = autosar.xml.Writer()
        xml = '''<EXCLUSIVE-AREA>
  <SHORT-NAME>Area1</SHORT-NAME>
</EXCLUSIVE-AREA>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExclusiveArea = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExclusiveArea)
        self.assertEqual(elem.name, "Area1")


class TestExclusiveAreaNestingOrder(unittest.TestCase):

    def test_ref_without_parent(self):
        element = ar_element.ExclusiveAreaNestingOrder("Order")
        self.assertIsNone(element.ref())

    def test_read_write_empty(self):
        element = ar_element.ExclusiveAreaNestingOrder("Order1")
        writer = autosar.xml.Writer()
        xml = '''<EXCLUSIVE-AREA-NESTING-ORDER>
  <SHORT-NAME>Order1</SHORT-NAME>
</EXCLUSIVE-AREA-NESTING-ORDER>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExclusiveAreaNestingOrder = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExclusiveAreaNestingOrder)
        self.assertEqual(elem.name, "Order1")
        self.assertEqual(len(elem.exclusive_area), 0)

    def test_read_write_with_exclusive_areas(self):
        ref1 = "/Swc/Behavior/Area1"
        ref2 = "/Swc/Behavior/Area2"
        element = ar_element.ExclusiveAreaNestingOrder("Order1", exclusive_area=[ref1, ref2])
        writer = autosar.xml.Writer()
        xml = f'''<EXCLUSIVE-AREA-NESTING-ORDER>
  <SHORT-NAME>Order1</SHORT-NAME>
  <EXCLUSIVE-AREA-REFS>
    <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref1}</EXCLUSIVE-AREA-REF>
    <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref2}</EXCLUSIVE-AREA-REF>
  </EXCLUSIVE-AREA-REFS>
</EXCLUSIVE-AREA-NESTING-ORDER>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExclusiveAreaNestingOrder = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExclusiveAreaNestingOrder)
        self.assertEqual(len(elem.exclusive_area), 2)
        self.assertEqual(str(elem.exclusive_area[0]), ref1)
        self.assertEqual(str(elem.exclusive_area[1]), ref2)

    def test_append_invalid_type(self):
        element = ar_element.ExclusiveAreaNestingOrder("Order1")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append(123)
        with self.assertRaises(TypeError):
            ar_element.ExclusiveAreaNestingOrder("Order1", exclusive_area=123)


class TestSwcExclusiveAreaPolicy(unittest.TestCase):

    def test_empty(self):
        element = ar_element.SwcExclusiveAreaPolicy()
        writer = autosar.xml.Writer()
        xml = '<SWC-EXCLUSIVE-AREA-POLICY/>'
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcExclusiveAreaPolicy = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcExclusiveAreaPolicy)
        self.assertIsNone(elem.api_principle)
        self.assertIsNone(elem.exclusive_area_ref)

    def test_read_write_common(self):
        ref_str = "/Component/Behavior/Area1"
        element = ar_element.SwcExclusiveAreaPolicy(exclusive_area_ref=ref_str,
                                                    api_principle=ar_enum.ApiPrinciple.COMMON)
        writer = autosar.xml.Writer()
        xml = f'''<SWC-EXCLUSIVE-AREA-POLICY>
  <API-PRINCIPLE>COMMON</API-PRINCIPLE>
  <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
</SWC-EXCLUSIVE-AREA-POLICY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcExclusiveAreaPolicy = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcExclusiveAreaPolicy)
        self.assertEqual(elem.api_principle, ar_enum.ApiPrinciple.COMMON)
        self.assertEqual(str(elem.exclusive_area_ref), ref_str)

    def test_read_write_per_executable(self):
        ref_str = "/Component/Behavior/Area2"
        element = ar_element.SwcExclusiveAreaPolicy(exclusive_area_ref=ref_str,
                                                    api_principle=ar_enum.ApiPrinciple.PER_EXECUTABLE)
        writer = autosar.xml.Writer()
        xml = f'''<SWC-EXCLUSIVE-AREA-POLICY>
  <API-PRINCIPLE>PER-EXECUTABLE</API-PRINCIPLE>
  <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
</SWC-EXCLUSIVE-AREA-POLICY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcExclusiveAreaPolicy = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcExclusiveAreaPolicy)
        self.assertEqual(elem.api_principle, ar_enum.ApiPrinciple.PER_EXECUTABLE)
        self.assertEqual(str(elem.exclusive_area_ref), ref_str)


class TestAsynchronousServerCallPoint(unittest.TestCase):
    """
    Also tests base classes ServerCallPoint and AbstractAccessPoint
    """

    def test_name_only(self):
        element = ar_element.AsynchronousServerCallPoint('MyName')
        xml = '''<ASYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</ASYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallPoint)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_return_value_provision(self):
        return_value_provision = ar_enum.RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED
        element = ar_element.AsynchronousServerCallPoint('MyName', return_value_provision=return_value_provision)
        xml = '''<ASYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RETURN-VALUE-PROVISION>NO-RETURN-VALUE-PROVIDED</RETURN-VALUE-PROVISION>
</ASYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertEqual(elem.return_value_provision, return_value_provision)

    def test_operation(self):
        dest_str1 = "R-PORT-PROTOTYPE"
        dest_str2 = "CLIENT-SERVER-OPERATION"
        context_port_ref_str = "/ComponentTypes/MyComponent/StoredData"
        target_operation_ref_str = "/PortInterfaces/StoredData_I/Read"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_operation = ar_element.ClientServerOperationRef(target_operation_ref_str)
        operation = ar_element.ROperationInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                                target_required_operation_ref=target_operation)
        element = ar_element.AsynchronousServerCallPoint('MyName', operation=operation)
        xml = f'''<ASYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <OPERATION-IREF>
    <CONTEXT-R-PORT-REF DEST="{dest_str1}">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-REQUIRED-OPERATION-REF DEST="{dest_str2}">{target_operation_ref_str}</TARGET-REQUIRED-OPERATION-REF>
  </OPERATION-IREF>
</ASYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallPoint)
        inner: ar_element.POperationInAtomicSwcInstanceRef = elem.operation
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_required_operation_ref), target_operation_ref_str)

    def test_timeout_from_int(self):
        element = ar_element.AsynchronousServerCallPoint('MyName', timeout=1)
        xml = '''<ASYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TIMEOUT>1</TIMEOUT>
</ASYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertAlmostEqual(elem.timeout, 1.0)

    def test_timeout_from_float(self):
        element = ar_element.AsynchronousServerCallPoint('MyName', timeout=2.5)
        xml = '''<ASYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TIMEOUT>2.5</TIMEOUT>
</ASYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertAlmostEqual(elem.timeout, 2.5)


class SynchronousServerCallPoint(unittest.TestCase):
    def test_name_only(self):
        element = ar_element.SynchronousServerCallPoint('MyName')
        xml = '''<SYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</SYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SynchronousServerCallPoint)
        self.assertEqual(elem.name, 'MyName')

    def test_called_from_within_exclusive_area(self):
        dest_str = "EXCLUSIVE-AREA-NESTING-ORDER"
        ref_str = "/ExclusiveAreas/ExclusiveAreaName"
        element = ar_element.SynchronousServerCallPoint('MyName', called_from_within_exclusive_area_ref=ref_str)
        xml = f'''<SYNCHRONOUS-SERVER-CALL-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CALLED-FROM-WITHIN-EXCLUSIVE-AREA-REF DEST="{dest_str}">{ref_str}</CALLED-FROM-WITHIN-EXCLUSIVE-AREA-REF>
</SYNCHRONOUS-SERVER-CALL-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SynchronousServerCallPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SynchronousServerCallPoint)
        self.assertIsInstance(elem.called_from_within_exclusive_area_ref, ar_element.ExclusiveAreaNestingOrderRef)
        self.assertEqual(str(elem.called_from_within_exclusive_area_ref), ref_str)


class TestExternalTriggeringPoint(unittest.TestCase):
    def test_empty(self):
        element = ar_element.ExternalTriggeringPoint()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<EXTERNAL-TRIGGERING-POINT/>')
        reader = autosar.xml.Reader()
        elem: ar_element.ExternalTriggeringPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExternalTriggeringPoint)

    def test_ident(self):
        ident = ar_element.ExternalTriggeringPointIdent("MyName")
        element = ar_element.ExternalTriggeringPoint(ident=ident)

        xml = '''<EXTERNAL-TRIGGERING-POINT>
  <IDENT>
    <SHORT-NAME>MyName</SHORT-NAME>
  </IDENT>
</EXTERNAL-TRIGGERING-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExternalTriggeringPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem.ident, ar_element.ExternalTriggeringPointIdent)
        self.assertEqual(elem.ident.name, "MyName")


class TestInternalTriggeringPoint(unittest.TestCase):

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.InternalTriggeringPoint('MyName')
        xml = '''<INTERNAL-TRIGGERING-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</INTERNAL-TRIGGERING-POINT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InternalTriggeringPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InternalTriggeringPoint)
        self.assertEqual(elem.name, 'MyName')

    def test_sw_impl_policy(self):
        writer = autosar.xml.Writer()
        element = ar_element.InternalTriggeringPoint('MyName', sw_impl_policy=ar_enum.SwImplPolicy.QUEUED)
        xml = '''<INTERNAL-TRIGGERING-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SW-IMPL-POLICY>QUEUED</SW-IMPL-POLICY>
</INTERNAL-TRIGGERING-POINT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InternalTriggeringPoint = reader.read_str_elem(xml)
        self.assertEqual(elem.sw_impl_policy, ar_enum.SwImplPolicy.QUEUED)


class TestModeAccessPoint(unittest.TestCase):

    def test_empty(self):
        element = ar_element.ModeAccessPoint()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<MODE-ACCESS-POINT/>')
        reader = autosar.xml.Reader()
        elem: ar_element.ModeAccessPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ModeAccessPoint)

    def test_ident(self):
        return_value_provision = ar_enum.RteApiReturnValueProvision.RETURN_VALUE_PROVIDED
        ident = ar_element.ModeAccessPointIdent("MyName",
                                                return_value_provision=return_value_provision)
        element = ar_element.ModeAccessPoint(ident=ident)

        xml = '''<MODE-ACCESS-POINT>
  <IDENT>
    <SHORT-NAME>MyName</SHORT-NAME>
    <RETURN-VALUE-PROVISION>RETURN-VALUE-PROVIDED</RETURN-VALUE-PROVISION>
  </IDENT>
</MODE-ACCESS-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeAccessPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem.ident, ar_element.ModeAccessPointIdent)
        self.assertEqual(elem.ident.name, "MyName")
        self.assertEqual(elem.ident.return_value_provision, return_value_provision)

    def test_mode_group_with_p_port(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_group_iref = ar_element.PModeGroupInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            target_mode_group_ref=context_mode_decl_group_ref_str)
        element = ar_element.ModeAccessPoint(mode_group=mode_group_iref)
        long_tag = "TARGET-MODE-GROUP-REF"
        xml = f'''<MODE-ACCESS-POINT>
  <MODE-GROUP-IREF>
    <P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
      <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
      <{long_tag} DEST="MODE-DECLARATION-GROUP-PROTOTYPE">{context_mode_decl_group_ref_str}</{long_tag}>
    </P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
  </MODE-GROUP-IREF>
</MODE-ACCESS-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeAccessPoint = reader.read_str_elem(xml)
        mode_group: ar_element.PModeGroupInAtomicSwcInstanceRef = elem.mode_group
        self.assertIsInstance(mode_group, ar_element.PModeGroupInAtomicSwcInstanceRef)
        self.assertEqual(str(mode_group.context_port_ref), context_port_ref_str)
        self.assertEqual(mode_group.context_port_ref.dest, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        self.assertEqual(str(mode_group.target_mode_group_ref), context_mode_decl_group_ref_str)

    def test_mode_group_with_r_port(self):
        context_port_ref_str = "/Components/ComponentName/RequirePortName"
        target_mode_group_ref_str = "/ModeDeclarationGroups/ModeDeclarationGroupName"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_mode_group_ref = ar_element.ModeDeclarationGroupPrototypeRef(target_mode_group_ref_str)
        mode_group_iref = ar_element.RModeGroupInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            target_mode_group_ref=target_mode_group_ref)
        element = ar_element.ModeAccessPoint(mode_group=mode_group_iref)

        xml = f'''<MODE-ACCESS-POINT>
  <MODE-GROUP-IREF>
    <R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
      <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
      <TARGET-MODE-GROUP-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">{target_mode_group_ref_str}</TARGET-MODE-GROUP-REF>
    </R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
  </MODE-GROUP-IREF>
</MODE-ACCESS-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeAccessPoint = reader.read_str_elem(xml)
        mode_group: ar_element.RModeGroupInAtomicSwcInstanceRef = elem.mode_group
        self.assertIsInstance(mode_group, ar_element.RModeGroupInAtomicSwcInstanceRef)
        self.assertEqual(str(mode_group.context_port_ref), context_port_ref_str)
        self.assertEqual(mode_group.context_port_ref.dest, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        self.assertEqual(str(mode_group.target_mode_group_ref), target_mode_group_ref_str)


class TestModeSwitchPoint(unittest.TestCase):

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ModeSwitchPoint('MyName')
        xml = '''<MODE-SWITCH-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</MODE-SWITCH-POINT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeSwitchPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ModeSwitchPoint)
        self.assertEqual(elem.name, 'MyName')

    def test_mode_group(self):
        context_port_ref_str = "/Components/ComponentName/ProvidePortName"
        context_mode_decl_group_ref_str = "/ModeDeclarationGroups/ModeDeclarationGroupName"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_group_iref = ar_element.PModeGroupInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            target_mode_group_ref=context_mode_decl_group_ref_str)
        element = ar_element.ModeSwitchPoint("MyName", mode_group=mode_group_iref)
        long_tag = "TARGET-MODE-GROUP-REF"
        xml = f'''<MODE-SWITCH-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-GROUP-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <{long_tag} DEST="MODE-DECLARATION-GROUP-PROTOTYPE">{context_mode_decl_group_ref_str}</{long_tag}>
  </MODE-GROUP-IREF>
</MODE-SWITCH-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeSwitchPoint = reader.read_str_elem(xml)
        mode_group: ar_element.PModeGroupInAtomicSwcInstanceRef = elem.mode_group
        self.assertIsInstance(mode_group, ar_element.PModeGroupInAtomicSwcInstanceRef)
        self.assertEqual(str(mode_group.context_port_ref), context_port_ref_str)
        self.assertEqual(mode_group.context_port_ref.dest, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        self.assertEqual(str(mode_group.target_mode_group_ref), context_mode_decl_group_ref_str)


class TestParameterInAtomicSwcTypeInstanceRef(unittest.TestCase):

    def test_empty(self):
        element = ar_element.ParameterInAtomicSwcTypeInstanceRef()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<AUTOSAR-PARAMETER-IREF/>')
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterInAtomicSwcTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ParameterInAtomicSwcTypeInstanceRef)

    def test_port_prototype(self):
        port_ref_str = "/ComponentTypes/MyComponent/ParameterPort"
        port_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.ParameterInAtomicSwcTypeInstanceRef(port_prototype_ref=port_ref)
        xml = f'''<AUTOSAR-PARAMETER-IREF>
  <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{port_ref_str}</PORT-PROTOTYPE-REF>
</AUTOSAR-PARAMETER-IREF>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterInAtomicSwcTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.port_prototype_ref, ar_element.PortPrototypeRef)
        self.assertEqual(str(elem.port_prototype_ref), port_ref_str)

    def test_root_parameter_data_prototype(self):
        ref_str = "/DataTypes/ParameterDataPrototype/ElementName"
        dest = ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE
        element_ref = ar_element.DataPrototypeRef(ref_str, dest)
        element = ar_element.ParameterInAtomicSwcTypeInstanceRef(root_parameter_data_prototype_ref=element_ref)
        xml = f'''<AUTOSAR-PARAMETER-IREF>
  <ROOT-PARAMETER-DATA-PROTOTYPE-REF DEST="PARAMETER-DATA-PROTOTYPE">{ref_str}</ROOT-PARAMETER-DATA-PROTOTYPE-REF>
</AUTOSAR-PARAMETER-IREF>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterInAtomicSwcTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.root_parameter_data_prototype_ref, ar_element.DataPrototypeRef)
        self.assertEqual(str(elem.root_parameter_data_prototype_ref), ref_str)

    def test_context_data_prototype(self):
        ref_str = "/DataTypes/RecordTypeName/ElementName"
        dest = ar_enum.IdentifiableSubTypes.APPLICATION_RECORD_ELEMENT
        element_ref = ar_element.ApplicationCompositeElementDataPrototypeRef(ref_str, dest)
        element = ar_element.ParameterInAtomicSwcTypeInstanceRef(context_data_prototype_ref=element_ref)
        xml = f'''<AUTOSAR-PARAMETER-IREF>
  <CONTEXT-DATA-PROTOTYPE-REF DEST="APPLICATION-RECORD-ELEMENT">{ref_str}</CONTEXT-DATA-PROTOTYPE-REF>
</AUTOSAR-PARAMETER-IREF>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterInAtomicSwcTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.context_data_prototype_ref, ar_element.ApplicationCompositeElementDataPrototypeRef)
        self.assertEqual(str(elem.context_data_prototype_ref), ref_str)

    def test_target_data_prototype(self):
        ref_str = "/DataTypes/ParameterDataPrototype/ElementName"
        dest = ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE
        parameter_ref = ar_element.DataPrototypeRef(ref_str, dest)
        element = ar_element.ParameterInAtomicSwcTypeInstanceRef(target_data_prototype_ref=parameter_ref)
        xml = f'''<AUTOSAR-PARAMETER-IREF>
  <TARGET-DATA-PROTOTYPE-REF DEST="PARAMETER-DATA-PROTOTYPE">{ref_str}</TARGET-DATA-PROTOTYPE-REF>
</AUTOSAR-PARAMETER-IREF>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterInAtomicSwcTypeInstanceRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.target_data_prototype_ref, ar_element.DataPrototypeRef)
        self.assertEqual(str(elem.target_data_prototype_ref), ref_str)


class TestAutosarParameterRef(unittest.TestCase):

    def __init__(self, methodName: str = "runTest") -> None:
        super().__init__(methodName)
        self.xml_tag = "ACCESSED-PARAMETER"

    def test_empty(self):
        element = ar_element.AutosarParameterRef()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element, self.xml_tag)
        self.assertEqual(xml, '<ACCESSED-PARAMETER/>')
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarParameterRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AutosarParameterRef)

    def test_autosar_parameter(self):
        port_ref_str = "/ComponentTypes/MyComponent/ParameterPort"
        port_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        parameter = ar_element.ParameterInAtomicSwcTypeInstanceRef(port_prototype_ref=port_ref)
        element = ar_element.AutosarParameterRef(autosar_parameter=parameter)
        xml = f'''<ACCESSED-PARAMETER>
  <AUTOSAR-PARAMETER-IREF>
    <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">{port_ref_str}</PORT-PROTOTYPE-REF>
  </AUTOSAR-PARAMETER-IREF>
</ACCESSED-PARAMETER>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarParameterRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.autosar_parameter, ar_element.ParameterInAtomicSwcTypeInstanceRef)

    def test_local_parameter(self):
        ref_str = "/DataTypes/ParameterDataPrototype"
        dest = ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE
        parameter_ref = ar_element.DataPrototypeRef(ref_str, dest)
        element = ar_element.AutosarParameterRef(local_parameter_ref=parameter_ref)
        xml = f'''<ACCESSED-PARAMETER>
  <LOCAL-PARAMETER-REF DEST="PARAMETER-DATA-PROTOTYPE">{ref_str}</LOCAL-PARAMETER-REF>
</ACCESSED-PARAMETER>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element, self.xml_tag), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AutosarParameterRef = reader.read_str_elem(xml)
        self.assertIsInstance(elem.local_parameter_ref, ar_element.DataPrototypeRef)
        self.assertEqual(str(elem.local_parameter_ref), ref_str)


class TestParameterAccess(unittest.TestCase):

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ParameterAccess('MyName')
        xml = '''<PARAMETER-ACCESS>
  <SHORT-NAME>MyName</SHORT-NAME>
</PARAMETER-ACCESS>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterAccess = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ParameterAccess)
        self.assertEqual(elem.name, 'MyName')

    def test_accessed_parameter(self):
        ref_str = "/DataTypes/ParameterDataPrototype"
        dest = ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE
        local_param = ar_element.DataPrototypeRef(ref_str, dest)
        parameter = ar_element.AutosarParameterRef(local_parameter_ref=local_param)
        element = ar_element.ParameterAccess('MyName', accessed_parameter=parameter)
        xml = f'''<PARAMETER-ACCESS>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ACCESSED-PARAMETER>
    <LOCAL-PARAMETER-REF DEST="PARAMETER-DATA-PROTOTYPE">{ref_str}</LOCAL-PARAMETER-REF>
  </ACCESSED-PARAMETER>
</PARAMETER-ACCESS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterAccess = reader.read_str_elem(xml)
        self.assertIsInstance(elem.accessed_parameter, ar_element.AutosarParameterRef)

    def test_sw_data_def_props(self):
        ref_str = "/DataTypes/TypeName"
        impl_type_ref = ar_element.ImplementationDataTypeRef(ref_str)
        props = ar_element.SwDataDefProps(
            ar_element.SwDataDefPropsConditional(impl_data_type_ref=impl_type_ref))
        element = ar_element.ParameterAccess('MyName', sw_data_def_props=props)
        xml = f'''<PARAMETER-ACCESS>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <IMPLEMENTATION-DATA-TYPE-REF DEST="IMPLEMENTATION-DATA-TYPE">{ref_str}</IMPLEMENTATION-DATA-TYPE-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</PARAMETER-ACCESS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ParameterAccess = reader.read_str_elem(xml)
        self.assertIsInstance(elem.sw_data_def_props, ar_element.SwDataDefProps)


class TestAsynchronousServerCallResultPoint(unittest.TestCase):
    def test_name_only(self):
        element = ar_element.AsynchronousServerCallResultPoint('MyName')
        xml = '''<ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallResultPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallResultPoint)
        self.assertEqual(elem.name, 'MyName')

    def test_async_server_call_point(self):
        dest_str = "ASYNCHRONOUS-SERVER-CALL-POINT"
        ref_str = "/MyPackage/MySwc/MyServerCallPoint"
        element = ar_element.AsynchronousServerCallResultPoint('MyName', async_server_call_point_ref=ref_str)
        xml = f'''<ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ASYNCHRONOUS-SERVER-CALL-POINT-REF DEST="{dest_str}">{ref_str}</ASYNCHRONOUS-SERVER-CALL-POINT-REF>
</ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallResultPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallResultPoint)
        self.assertIsInstance(elem.async_server_call_point_ref, ar_element.AsynchronousServerCallPointRef)
        self.assertEqual(str(elem.async_server_call_point_ref), ref_str)


class TestWaitPoint(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.WaitPoint('MyName')
        xml = '''<WAIT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
</WAIT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.WaitPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.WaitPoint)
        self.assertEqual(elem.name, 'MyName')

    def test_timeout_from_int(self):
        element = ar_element.WaitPoint('MyName', timeout=2)
        xml = '''<WAIT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TIMEOUT>2</TIMEOUT>
</WAIT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.WaitPoint = reader.read_str_elem(xml)
        self.assertAlmostEqual(elem.timeout, 2.0)

    def test_timeout_from_float(self):
        element = ar_element.WaitPoint('MyName', timeout=2.5)
        xml = '''<WAIT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TIMEOUT>2.5</TIMEOUT>
</WAIT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.WaitPoint = reader.read_str_elem(xml)
        self.assertAlmostEqual(elem.timeout, 2.5)

    def test_trigger(self):
        ref_str = "/ComponentTypes/MyComponent/InternalBehavior/RunnableName"
        dest_str = "INTERNAL-TRIGGER-OCCURRED-EVENT"
        rte_event_ref = ar_element.RteEventRef(ref_str, ar_enum.IdentifiableSubTypes.INTERNAL_TRIGGER_OCCURRED_EVENT)
        element = ar_element.WaitPoint('MyName', trigger_ref=rte_event_ref)
        xml = f'''<WAIT-POINT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TRIGGER-REF DEST="{dest_str}">{ref_str}</TRIGGER-REF>
</WAIT-POINT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.WaitPoint = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.WaitPoint)
        self.assertIsInstance(elem.trigger_ref, ar_element.RteEventRef)
        self.assertEqual(elem.trigger_ref.value, ref_str)
        self.assertEqual(elem.trigger_ref.dest, ar_enum.IdentifiableSubTypes.INTERNAL_TRIGGER_OCCURRED_EVENT)


class TestExecutableEntity(unittest.TestCase):
    """
    ExecutableEntity is a base class.
    Use RunnableEntity for unit testing.
    """

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName')
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_activation_reasons_from_element(self):
        writer = autosar.xml.Writer()
        reason = ar_element.ExecutableEntityActivationReason("MyReason", 1, symbol="MySymbol")
        element = ar_element.RunnableEntity('MyName', activation_reasons=reason)
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ACTIVATION-REASONS>
    <EXECUTABLE-ENTITY-ACTIVATION-REASON>
      <SHORT-NAME>MyReason</SHORT-NAME>
      <SYMBOL>MySymbol</SYMBOL>
      <BIT-POSITION>1</BIT-POSITION>
    </EXECUTABLE-ENTITY-ACTIVATION-REASON>
  </ACTIVATION-REASONS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.activation_reasons), 1)
        activation_reason = elem.activation_reasons[0]
        self.assertIsInstance(activation_reason, ar_element.ExecutableEntityActivationReason)
        self.assertEqual(activation_reason.name, 'MyReason')

    def test_activation_reasons_from_list(self):
        writer = autosar.xml.Writer()
        reasons = [ar_element.ExecutableEntityActivationReason("MyReason1", 0, symbol="MySymbol1"),
                   ar_element.ExecutableEntityActivationReason("MyReason2", 1, symbol="MySymbol2")]
        element = ar_element.RunnableEntity('MyName', activation_reasons=reasons)
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ACTIVATION-REASONS>
    <EXECUTABLE-ENTITY-ACTIVATION-REASON>
      <SHORT-NAME>MyReason1</SHORT-NAME>
      <SYMBOL>MySymbol1</SYMBOL>
      <BIT-POSITION>0</BIT-POSITION>
    </EXECUTABLE-ENTITY-ACTIVATION-REASON>
    <EXECUTABLE-ENTITY-ACTIVATION-REASON>
      <SHORT-NAME>MyReason2</SHORT-NAME>
      <SYMBOL>MySymbol2</SYMBOL>
      <BIT-POSITION>1</BIT-POSITION>
    </EXECUTABLE-ENTITY-ACTIVATION-REASON>
  </ACTIVATION-REASONS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.activation_reasons), 2)
        activation_reason = elem.activation_reasons[0]
        self.assertIsInstance(activation_reason, ar_element.ExecutableEntityActivationReason)
        self.assertEqual(activation_reason.name, 'MyReason1')
        activation_reason = elem.activation_reasons[1]
        self.assertIsInstance(activation_reason, ar_element.ExecutableEntityActivationReason)
        self.assertEqual(activation_reason.name, 'MyReason2')

    def test_can_enters_from_element(self):
        # CAN-ENTERS is used for XML schema version >= 50
        ref_str = "/MyPackage/MySwc/MyExclusiveArea"
        writer = autosar.xml.Writer()
        exclusive_area_cond = ar_element.ExclusiveAreaRefConditional(ref_str)
        element = ar_element.RunnableEntity('MyName', can_enter_leave=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTERS>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </CAN-ENTERS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.can_enter_leave), 1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str)

    def test_can_enters_from_list(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveArea1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveArea2"
        writer = autosar.xml.Writer()
        exclusive_area_cond = [ar_element.ExclusiveAreaRefConditional(ref_str1),
                               ar_element.ExclusiveAreaRefConditional(ref_str2)]
        element = ar_element.RunnableEntity('MyName', can_enter_leave=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTERS>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str1}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str2}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </CAN-ENTERS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.can_enter_leave), 2)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[1]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str2)

    def test_can_enter_exclusive_area_from_element(self):
        # CAN-ENTER-EXCLUSIVE-AREA-REFS is used for XML schema version < 50
        ref_str = "/MyPackage/MySwc/MyExclusiveArea"
        writer = autosar.xml.Writer(schema_version=49)
        exclusive_area_cond = ar_element.ExclusiveAreaRefConditional(ref_str)
        element = ar_element.RunnableEntity('MyName', can_enter_leave=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTER-EXCLUSIVE-AREA-REFS>
    <CAN-ENTER-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</CAN-ENTER-EXCLUSIVE-AREA-REF>
  </CAN-ENTER-EXCLUSIVE-AREA-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader(schema_version=49)
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.can_enter_leave), 1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str)

    def test_can_enter_exclusive_area_from_list(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveArea1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveArea2"
        writer = autosar.xml.Writer(schema_version=49)
        exclusive_area_cond = [ar_element.ExclusiveAreaRefConditional(ref_str1),
                               ar_element.ExclusiveAreaRefConditional(ref_str2)]
        element = ar_element.RunnableEntity('MyName', can_enter_leave=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTER-EXCLUSIVE-AREA-REFS>
    <CAN-ENTER-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str1}</CAN-ENTER-EXCLUSIVE-AREA-REF>
    <CAN-ENTER-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str2}</CAN-ENTER-EXCLUSIVE-AREA-REF>
  </CAN-ENTER-EXCLUSIVE-AREA-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader(schema_version=49)
        # During XML reading, elements of type ExclusiveAreaRef are automatically wrapped
        # inside the newer ExclusiveAreaRefConditional element
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.can_enter_leave), 2)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.can_enter_leave[1]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str2)

    def test_can_enter_create_directly_from_reference_string(self):
        ref_str = "/MyPackage/MySwc/MyExclusiveArea"
        writer = autosar.xml.Writer()
        exclusive_area_cond = ar_element.ExclusiveAreaRefConditional(ref_str)
        element = ar_element.RunnableEntity('MyName', can_enter_leave=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTERS>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </CAN-ENTERS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)

    def test_can_enter_create_from_list_of_reference_strings(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveArea1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveArea2"
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName', can_enter_leave=[ref_str1, ref_str2])
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-ENTERS>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str1}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str2}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </CAN-ENTERS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)

    def test_exclusive_area_nesting_order_refs_from_element(self):
        ref_str = "/MyPackage/MySwc/MyExclusiveAreaNestingOrder"
        writer = autosar.xml.Writer()
        exclusive_area_nesting_order = ar_element.ExclusiveAreaNestingOrderRef(ref_str)
        element = ar_element.RunnableEntity('MyName', exclusive_area_nesting_order=exclusive_area_nesting_order)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-NESTING-ORDER-REFS>
    <EXCLUSIVE-AREA-NESTING-ORDER-REF DEST="EXCLUSIVE-AREA-NESTING-ORDER">{ref_str}</EXCLUSIVE-AREA-NESTING-ORDER-REF>
  </EXCLUSIVE-AREA-NESTING-ORDER-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.exclusive_area_nesting_order), 1)
        nesting_order: ar_element.ExclusiveAreaNestingOrderRef = elem.exclusive_area_nesting_order[0]
        self.assertIsInstance(nesting_order, ar_element.ExclusiveAreaNestingOrderRef)
        self.assertEqual(str(nesting_order), ref_str)

    def test_exclusive_area_nesting_order_refs_from_list(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveAreaNestingOrder1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveAreaNestingOrder1"
        writer = autosar.xml.Writer()
        exclusive_area_nesting_order = [ar_element.ExclusiveAreaNestingOrderRef(ref_str1),
                                        ar_element.ExclusiveAreaNestingOrderRef(ref_str1)]
        element = ar_element.RunnableEntity('MyName', exclusive_area_nesting_order=exclusive_area_nesting_order)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-NESTING-ORDER-REFS>
    <EXCLUSIVE-AREA-NESTING-ORDER-REF DEST="EXCLUSIVE-AREA-NESTING-ORDER">{ref_str1}</EXCLUSIVE-AREA-NESTING-ORDER-REF>
    <EXCLUSIVE-AREA-NESTING-ORDER-REF DEST="EXCLUSIVE-AREA-NESTING-ORDER">{ref_str2}</EXCLUSIVE-AREA-NESTING-ORDER-REF>
  </EXCLUSIVE-AREA-NESTING-ORDER-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.exclusive_area_nesting_order), 2)
        nesting_order: ar_element.ExclusiveAreaNestingOrderRef = elem.exclusive_area_nesting_order[0]
        self.assertIsInstance(nesting_order, ar_element.ExclusiveAreaNestingOrderRef)
        self.assertEqual(str(nesting_order), ref_str1)
        nesting_order = elem.exclusive_area_nesting_order[1]
        self.assertIsInstance(nesting_order, ar_element.ExclusiveAreaNestingOrderRef)
        self.assertEqual(str(nesting_order), ref_str2)

    def test_minimum_start_interval_100ms(self):
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName', minimum_start_interval=0.1)
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MINIMUM-START-INTERVAL>0.1</MINIMUM-START-INTERVAL>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertAlmostEqual(elem.minimum_start_interval, 0.1)

    def test_minimum_start_interval_2s(self):
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName', minimum_start_interval=2)
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MINIMUM-START-INTERVAL>2</MINIMUM-START-INTERVAL>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(elem.minimum_start_interval, 2)

    def test_reentrancy_level(self):
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName',
                                            reentrancy_level=ar_enum.ReentrancyLevel.SINGLE_CORE_REENTRANT)
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <REENTRANCY-LEVEL>SINGLE-CORE-REENTRANT</REENTRANCY-LEVEL>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(elem.reentrancy_level, ar_enum.ReentrancyLevel.SINGLE_CORE_REENTRANT)

    def test_runs_insides_from_element(self):
        # RUNS-INSIDES is used for XML schema version >= 50
        ref_str = "/MyPackage/MySwc/MyExclusiveArea"
        writer = autosar.xml.Writer()
        exclusive_area_cond = ar_element.ExclusiveAreaRefConditional(ref_str)
        element = ar_element.RunnableEntity('MyName', runs_insides=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNS-INSIDES>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </RUNS-INSIDES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.runs_insides), 1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str)

    def test_runs_insides_from_list(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveArea1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveArea2"
        writer = autosar.xml.Writer()
        exclusive_area_cond = [ar_element.ExclusiveAreaRefConditional(ref_str1),
                               ar_element.ExclusiveAreaRefConditional(ref_str2)]
        element = ar_element.RunnableEntity('MyName', runs_insides=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNS-INSIDES>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str1}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
    <EXCLUSIVE-AREA-REF-CONDITIONAL>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str2}</EXCLUSIVE-AREA-REF>
    </EXCLUSIVE-AREA-REF-CONDITIONAL>
  </RUNS-INSIDES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.runs_insides), 2)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[1]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str2)

    def test_runs_inside_exclusive_area_from_element(self):
        # RUNS-INSIDE-EXCLUSIVE-AREA-REFS is used for XML schema version < 50
        ref_str = "/MyPackage/MySwc/MyExclusiveArea"
        writer = autosar.xml.Writer(schema_version=49)
        exclusive_area_cond = ar_element.ExclusiveAreaRefConditional(ref_str)
        element = ar_element.RunnableEntity('MyName', runs_insides=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNS-INSIDE-EXCLUSIVE-AREA-REFS>
    <RUNS-INSIDE-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str}</RUNS-INSIDE-EXCLUSIVE-AREA-REF>
  </RUNS-INSIDE-EXCLUSIVE-AREA-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader(schema_version=49)
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.runs_insides), 1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str)

    def test_run_insides_exclusive_area_from_list(self):
        ref_str1 = "/MyPackage/MySwc/MyExclusiveArea1"
        ref_str2 = "/MyPackage/MySwc/MyExclusiveArea2"
        writer = autosar.xml.Writer(schema_version=49)
        exclusive_area_cond = [ar_element.ExclusiveAreaRefConditional(ref_str1),
                               ar_element.ExclusiveAreaRefConditional(ref_str2)]
        element = ar_element.RunnableEntity('MyName', runs_insides=exclusive_area_cond)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNS-INSIDE-EXCLUSIVE-AREA-REFS>
    <RUNS-INSIDE-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str1}</RUNS-INSIDE-EXCLUSIVE-AREA-REF>
    <RUNS-INSIDE-EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">{ref_str2}</RUNS-INSIDE-EXCLUSIVE-AREA-REF>
  </RUNS-INSIDE-EXCLUSIVE-AREA-REFS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader(schema_version=49)
        # During XML reading, elements of type ExclusiveAreaRef are automatically wrapped
        # inside the newer ExclusiveAreaRefConditional element
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        self.assertEqual(len(elem.runs_insides), 2)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[0]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str1)
        conditional: ar_element.ExclusiveAreaRefConditional = elem.runs_insides[1]
        self.assertIsInstance(conditional, ar_element.ExclusiveAreaRefConditional)
        self.assertEqual(str(conditional.exclusive_area_ref), ref_str2)

    def test_sw_addr_method_from_element(self):
        ref_str = '/SwAddrMethods/DEFAULT'
        writer = autosar.xml.Writer()
        element = ar_element.RunnableEntity('MyName',
                                            sw_addr_method_ref=ar_element.SwAddrMethodRef(ref_str))
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SW-ADDR-METHOD-REF DEST="SW-ADDR-METHOD">{ref_str}</SW-ADDR-METHOD-REF>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.RunnableEntity)
        ref = elem.sw_addr_method_ref
        self.assertEqual(ref.value, '/SwAddrMethods/DEFAULT')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.SW_ADDR_METHOD)

    def test_create_sw_addr_method_from_string(self):
        ref_str = '/SwAddrMethods/DEFAULT'
        element = ar_element.RunnableEntity('MyName', sw_addr_method_ref=ref_str)
        ref = element.sw_addr_method_ref
        self.assertEqual(ref.value, '/SwAddrMethods/DEFAULT')
        self.assertEqual(ref.dest, ar_enum.IdentifiableSubTypes.SW_ADDR_METHOD)

    def test_create_runnable_forwards_sw_addr_method(self):
        behavior = ar_element.SwcInternalBehavior('Behavior')
        ref_str = '/SwAddrMethods/DEFAULT'
        runnable = behavior.create_runnable('MyName', sw_addr_method=ref_str)
        self.assertEqual(str(runnable.sw_addr_method_ref), ref_str)


class TestRunnablePortAccess(unittest.TestCase):

    def setUp(self):
        self.workspace = autosar.xml.Workspace()
        self.settings = ar_element.BehaviorSettings()
        self.settings.parameter_access_prefix = "Param"
        self.workspace.behavior_settings = self.settings
        self.package = self.workspace.create_package("Test")
        self.component = ar_element.ApplicationSoftwareComponentType("Component")
        self.package.append(self.component)
        self.behavior = self.component.create_internal_behavior("Behavior")
        self.runnable = self.behavior.create_runnable("Run")

    def test_single_parameter_port_and_mixed_access_arguments(self):
        interface = ar_element.ParameterInterface("Parameters", parameters=ar_element.ParameterDataPrototype("Value"))
        self.package.append(interface)
        self.component.append_port(ar_element.RequirePortPrototype("Parameters", interface.ref()))
        self.runnable.create_port_access(["Parameters", ("Parameters/Value", {"name": "Explicit"})])
        self.assertEqual([item.name for item in self.runnable.parameter_access],
                         ["Param_Parameters_Value", "Explicit"])
        for item in self.runnable.parameter_access:
            self.assertIs(item.parent, self.runnable)
        xml = autosar.xml.Writer().write_str_elem(self.runnable)
        self.assertIn('DEST="PARAMETER-DATA-PROTOTYPE"', xml)
        restored = autosar.xml.Reader().read_str_elem(xml)
        self.assertEqual(len(restored.parameter_access), 2)

    def test_internal_trigger_port_access(self):
        interface = ar_element.TriggerInterface("Triggers", triggers=ar_element.Trigger("Trigger"))
        self.package.append(interface)
        port = ar_element.ProvidePortPrototype("Triggers", interface.ref())
        self.component.append_port(port)
        self.runnable._create_trigger_port_access(
            port, interface, "", self.settings, ar_enum.TriggerPoint.INTERNAL, {"name": "Internal"})
        self.assertEqual(len(self.runnable.internal_triggering_point), 1)
        self.assertEqual(len(self.runnable.external_triggering_point), 0)
        point = self.runnable.internal_triggering_point[0]
        self.assertIs(point.parent, self.runnable)
        self.assertEqual(str(point.ref()), "/Test/Component/Behavior/Run/Internal")

    def test_external_trigger_port_access(self):
        interface = ar_element.TriggerInterface("Triggers", triggers=ar_element.Trigger("Trigger"))
        self.package.append(interface)
        port = ar_element.ProvidePortPrototype("Triggers", interface.ref())
        self.component.append_port(port)
        self.runnable.create_port_access(("EXTERNAL:Triggers", {"name": "External"}))
        self.assertEqual(len(self.runnable.external_triggering_point), 1)
        self.assertEqual(len(self.runnable.internal_triggering_point), 0)
        ident = self.runnable.external_triggering_point[0].ident
        assert ident is not None
        self.assertEqual(ident.name, "External")

    def test_missing_mode_group(self):
        interface = ar_element.ModeSwitchInterface("Modes")
        self.package.append(interface)
        self.component.append_port(ar_element.RequirePortPrototype("Modes", interface.ref()))
        with self.assertRaisesRegex(RuntimeError, "Unable to find a ModeDeclarationGroupPrototype"):
            self.runnable.create_port_access("Modes/Missing")

    def test_missing_port_interface_reference(self):
        self.component.append_port(ar_element.RequirePortPrototype("NoInterface"))
        with self.assertRaises(ar_except.InvalidReferenceError):
            self.runnable.create_port_access("NoInterface")

    def test_unknown_port(self):
        with self.assertRaisesRegex(ValueError, "Invalid port name"):
            self.runnable.create_port_access("Missing")

    def test_nested_reference_and_root_collection(self):
        order = self.behavior.create_exclusive_area_nesting_order("Order")
        self.assertEqual(str(order.ref()), "/Test/Component/Behavior/Order")
        self.assertIs(order.root_collection(), self.workspace)
        self.assertEqual(str(self.runnable.ref()), "/Test/Component/Behavior/Run")

    def test_incomplete_parent_tree(self):
        behavior = ar_element.SwcInternalBehavior("Unattached")
        order = behavior.create_exclusive_area_nesting_order("Order")
        self.assertIsNone(order.ref())
        self.assertIsNone(order.root_collection())

    def test_exclusive_area_reference_by_name(self):
        self.behavior.create_exclusive_area("Area")
        runnable = self.behavior.create_runnable("WithArea", can_enter_leave="Area")
        self.assertEqual([str(item.exclusive_area_ref) for item in runnable.can_enter_leave],
                         ["/Test/Component/Behavior/Area"])

    def test_unattached_exclusive_area_reference(self):
        behavior = ar_element.SwcInternalBehavior("Unattached", exclusive_area=ar_element.ExclusiveArea("Area"))
        with self.assertRaises(ar_except.InvalidReferenceError):
            behavior.create_runnable("Run", can_enter_leave="Area")

    def test_data_received_event_with_pr_port(self):
        interface = ar_element.SenderReceiverInterface("Data", data_elements=ar_element.VariableDataPrototype("Value"))
        self.package.append(interface)
        self.component.append_port(ar_element.PRPortPrototype("Data", interface.ref()))
        event = self.behavior.create_data_received_event("Run", "Data", event_name="Received")
        assert event.data is not None
        assert event.data.context_port_ref is not None
        self.assertEqual(str(event.data.target_data_element_ref), "/Test/Data/Value")
        self.assertEqual(event.data.context_port_ref.dest, ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE)

    def test_operation_invoked_event_with_port_only(self):
        interface = ar_element.ClientServerInterface("Operations", operations=ar_element.ClientServerOperation("Read"))
        self.package.append(interface)
        self.component.append_port(ar_element.ProvidePortPrototype("Operations", interface.ref()))
        event = self.behavior.create_operation_invoked_event("Run", "Operations", event_name="Invoked")
        assert event.operation is not None
        self.assertEqual(str(event.operation.target_provided_operation_ref), "/Test/Operations/Read")

    def _create_mode_port(self):
        group = ar_element.ModeDeclarationGroup("ModeGroup", mode_declarations=["Off"])
        self.package.append(group)
        interface = ar_element.ModeSwitchInterface("Modes")
        interface.create_mode_group("Group", group.ref())
        self.package.append(interface)
        self.component.append_port(ar_element.PRPortPrototype("Modes", interface.ref()))
        return group

    def test_mode_switch_event_with_pr_port(self):
        self._create_mode_port()
        event = self.behavior.create_swc_mode_mode_switch_event(
            "Run", "Modes/Off", ar_enum.ModeActivationKind.ON_ENTRY, "Switch")
        assert isinstance(event.mode, ar_element.RModeInAtomicSwcInstanceRef)
        assert event.mode.context_port_ref is not None
        self.assertEqual(event.mode.context_port_ref.dest, ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE)
        self.assertEqual(str(event.mode.target_mode_declaration_ref), "/Test/ModeGroup/Off")

    def test_mode_transition_is_not_a_mode_declaration(self):
        group = self._create_mode_port()
        group.append_mode_transition(ar_element.ModeTransition("Transition"))
        with self.assertRaisesRegex(ValueError, "does not name a valid mode declaration"):
            self.behavior.create_swc_mode_mode_switch_event("Run", "Modes/Transition", event_name="Invalid")

    def test_missing_mode_group_type_reference(self):
        interface = ar_element.ModeSwitchInterface("Modes")
        interface.create_mode_group("Group")
        self.package.append(interface)
        self.component.append_port(ar_element.RequirePortPrototype("Modes", interface.ref()))
        with self.assertRaises(ar_except.InvalidReferenceError):
            self.behavior.create_swc_mode_mode_switch_event("Run", "Modes/Off", event_name="Invalid")

    def test_event_string_reference(self):
        event = ar_element.InitEvent("Event", start_on_event_ref="/Test/Component/Behavior/Run")
        self.assertIsInstance(event.start_on_event_ref, ar_element.RunnableEntityRef)
        self.assertEqual(str(event.start_on_event_ref), "/Test/Component/Behavior/Run")

    def test_unique_names_accept_an_iterable(self):
        element = ar_element.Referrable("Name")
        self.assertEqual(ar_element.make_unique_name_in_list(iter([element]), "Name"), "Name_1")
        self.assertEqual(element.name, "Name_0")

    def test_port_reference_conversion_preserves_destination_validation(self):
        provided = [ar_element.POperationInAtomicSwcInstanceRef, ar_element.PModeGroupInAtomicSwcInstanceRef,
                    ar_element.PTriggerInAtomicSwcTypeInstanceRef]
        required = [ar_element.ROperationInAtomicSwcInstanceRef, ar_element.RModeInAtomicSwcInstanceRef,
                    ar_element.RModeGroupInAtomicSwcInstanceRef, ar_element.RVariableInAtomicSwcInstanceRef,
                    ar_element.RTriggerInAtomicSwcInstanceRef]
        p_port = ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE
        r_port = ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE
        for classes, valid_dest, invalid_dest in [(provided, p_port, r_port), (required, r_port, p_port)]:
            for reference_type in classes:
                for dest in [valid_dest, ar_enum.IdentifiableSubTypes.PR_PORT_PROTOTYPE]:
                    with self.subTest(reference_type=reference_type, dest=dest):
                        instance = reference_type(ar_element.PortPrototypeRef("/Test/Port", dest))
                        self.assertIsNotNone(instance.context_port_ref)
                        if instance.context_port_ref is not None:
                            self.assertEqual(instance.context_port_ref.dest, dest)
                            self.assertEqual(str(instance.context_port_ref), "/Test/Port")
                with self.subTest(reference_type=reference_type, invalid_dest=invalid_dest):
                    with self.assertRaises(TypeError):
                        reference_type(ar_element.PortPrototypeRef("/Test/Port", invalid_dest))


class TestRunnableEntity(unittest.TestCase):
    """
    Tests elements not already found in base class
    """

    def test_argument_from_single_element(self):
        symbol = "SymbolName"
        argument = ar_element.RunnableEntityArgument(symbol)
        element = ar_element.RunnableEntity("MyName", argument=argument)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ARGUMENTS>
    <RUNNABLE-ENTITY-ARGUMENT>
      <SYMBOL>{symbol}</SYMBOL>
    </RUNNABLE-ENTITY-ARGUMENT>
  </ARGUMENTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.argument), 1)
        child: ar_element.RunnableEntityArgument = elem.argument[0]
        self.assertEqual(child.symbol, symbol)

    def test_argument_from_list(self):
        symbol1 = "SymbolName1"
        symbol2 = "SymbolName2"
        argument1 = ar_element.RunnableEntityArgument(symbol1)
        argument2 = ar_element.RunnableEntityArgument(symbol2)
        element = ar_element.RunnableEntity("MyName", argument=[argument1, argument2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ARGUMENTS>
    <RUNNABLE-ENTITY-ARGUMENT>
      <SYMBOL>{symbol1}</SYMBOL>
    </RUNNABLE-ENTITY-ARGUMENT>
    <RUNNABLE-ENTITY-ARGUMENT>
      <SYMBOL>{symbol2}</SYMBOL>
    </RUNNABLE-ENTITY-ARGUMENT>
  </ARGUMENTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.argument), 2)
        child: ar_element.RunnableEntityArgument = elem.argument[0]
        self.assertEqual(child.symbol, symbol1)
        child = elem.argument[1]
        self.assertEqual(child.symbol, symbol2)

    def test_async_server_call_result_point_from_single_element(self):
        dest_str = "ASYNCHRONOUS-SERVER-CALL-POINT"
        ref_str = "/MyPackage/MySwc/MyServerCallPoint"
        async_server_call_result_point = ar_element.AsynchronousServerCallResultPoint("MyCallResultPoint", ref_str)
        element = ar_element.RunnableEntity("MyName", async_server_call_result_point=async_server_call_result_point)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS>
    <ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
      <SHORT-NAME>MyCallResultPoint</SHORT-NAME>
      <ASYNCHRONOUS-SERVER-CALL-POINT-REF DEST="{dest_str}">{ref_str}</ASYNCHRONOUS-SERVER-CALL-POINT-REF>
    </ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
  </ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.async_server_call_result_point), 1)
        child: ar_element.AsynchronousServerCallResultPoint = elem.async_server_call_result_point[0]
        self.assertEqual(child.name, "MyCallResultPoint")
        self.assertEqual(str(child.async_server_call_point_ref), ref_str)

    def test_async_server_call_result_point_from_list(self):
        dest_str = "ASYNCHRONOUS-SERVER-CALL-POINT"
        ref_str1 = "/MyPackage/MySwc/MyServerCallPoint1"
        ref_str2 = "/MyPackage/MySwc/MyServerCallPoint1"
        # construct first reference from string, the other from AsynchronousServerCallPointRef object
        call_result_point1 = ar_element.AsynchronousServerCallResultPoint("MyCallResultPoint1", ref_str1)
        call_result_point2 = ar_element.AsynchronousServerCallResultPoint(
            "MyCallResultPoint2",
            ar_element.AsynchronousServerCallPointRef(ref_str2))
        element = ar_element.RunnableEntity("MyName",
                                            async_server_call_result_point=[call_result_point1, call_result_point2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS>
    <ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
      <SHORT-NAME>MyCallResultPoint1</SHORT-NAME>
      <ASYNCHRONOUS-SERVER-CALL-POINT-REF DEST="{dest_str}">{ref_str1}</ASYNCHRONOUS-SERVER-CALL-POINT-REF>
    </ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
    <ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
      <SHORT-NAME>MyCallResultPoint2</SHORT-NAME>
      <ASYNCHRONOUS-SERVER-CALL-POINT-REF DEST="{dest_str}">{ref_str2}</ASYNCHRONOUS-SERVER-CALL-POINT-REF>
    </ASYNCHRONOUS-SERVER-CALL-RESULT-POINT>
  </ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.async_server_call_result_point), 2)
        child: ar_element.AsynchronousServerCallResultPoint = elem.async_server_call_result_point[0]
        self.assertEqual(child.name, "MyCallResultPoint1")
        self.assertEqual(str(child.async_server_call_point_ref), ref_str1)
        child = elem.async_server_call_result_point[1]
        self.assertEqual(child.name, "MyCallResultPoint2")
        self.assertEqual(str(child.async_server_call_point_ref), ref_str2)

    def test_can_be_invoked_concurrently(self):
        element = ar_element.RunnableEntity("MyName", can_be_invoked_concurrently=True)
        writer = autosar.xml.Writer()
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CAN-BE-INVOKED-CONCURRENTLY>true</CAN-BE-INVOKED-CONCURRENTLY>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertTrue(elem.can_be_invoked_concurrently)

    def test_data_read_access_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "R-PORT-PROTOTYPE"
        data_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref = ar_element.DataPrototypeRef(data_ref_str,
                                                         ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref,
                                                                      target_data_prototype_ref=data_prototype_ref)
        autosar_variable = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", data_read_access=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-READ-ACCESSS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-READ-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_read_access), 1)
        child: ar_element.VariableAccess = elem.data_read_access[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str)

    def test_data_read_access_from_list(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        data_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        data_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref1 = ar_element.DataPrototypeRef(data_ref_str1,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref1 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref1,
                                                                       target_data_prototype_ref=data_prototype_ref1)
        autosar_variable1 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref1)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref2 = ar_element.DataPrototypeRef(data_ref_str2,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref2 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref2,
                                                                       target_data_prototype_ref=data_prototype_ref2)
        autosar_variable2 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", data_read_access=[variable_access1, variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-READ-ACCESSS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-READ-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_read_access), 2)
        child: ar_element.VariableAccess = elem.data_read_access[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str1)
        child = elem.data_read_access[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str2)

    def test_data_receive_point_by_argument_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "R-PORT-PROTOTYPE"
        data_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref = ar_element.DataPrototypeRef(data_ref_str,
                                                         ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref,
                                                                      target_data_prototype_ref=data_prototype_ref)
        autosar_variable = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", data_receive_point_by_argument=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-RECEIVE-POINT-BY-ARGUMENTS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-RECEIVE-POINT-BY-ARGUMENTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_receive_point_by_argument), 1)
        child: ar_element.VariableAccess = elem.data_receive_point_by_argument[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str)

    def test_data_receive_point_by_argument_from_list(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        data_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        data_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref1 = ar_element.DataPrototypeRef(data_ref_str1,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref1 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref1,
                                                                       target_data_prototype_ref=data_prototype_ref1)
        autosar_variable1 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref1)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref2 = ar_element.DataPrototypeRef(data_ref_str2,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref2 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref2,
                                                                       target_data_prototype_ref=data_prototype_ref2)
        autosar_variable2 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", data_receive_point_by_argument=[variable_access1,
                                                                                      variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-RECEIVE-POINT-BY-ARGUMENTS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-RECEIVE-POINT-BY-ARGUMENTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_receive_point_by_argument), 2)
        child: ar_element.VariableAccess = elem.data_receive_point_by_argument[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str1)
        child = elem.data_receive_point_by_argument[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str2)

    def test_data_receive_point_by_value_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "R-PORT-PROTOTYPE"
        data_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref = ar_element.DataPrototypeRef(data_ref_str,
                                                         ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref,
                                                                      target_data_prototype_ref=data_prototype_ref)
        autosar_variable = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", data_receive_point_by_value=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-RECEIVE-POINT-BY-VALUES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-RECEIVE-POINT-BY-VALUES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_receive_point_by_value), 1)
        child: ar_element.VariableAccess = elem.data_receive_point_by_value[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str)

    def test_data_receive_point_by_value_from_list(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        data_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        data_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref1 = ar_element.DataPrototypeRef(data_ref_str1,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref1 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref1,
                                                                       target_data_prototype_ref=data_prototype_ref1)
        autosar_variable1 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref1)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        data_prototype_ref2 = ar_element.DataPrototypeRef(data_ref_str2,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref2 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref2,
                                                                       target_data_prototype_ref=data_prototype_ref2)
        autosar_variable2 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", data_receive_point_by_value=[variable_access1,
                                                                                   variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-RECEIVE-POINT-BY-VALUES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-RECEIVE-POINT-BY-VALUES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_receive_point_by_value), 2)
        child: ar_element.VariableAccess = elem.data_receive_point_by_value[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str1)
        child = elem.data_receive_point_by_value[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str2)

    def test_data_send_point_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "P-PORT-PROTOTYPE"
        data_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref = ar_element.DataPrototypeRef(data_ref_str,
                                                         ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref,
                                                                      target_data_prototype_ref=data_prototype_ref)
        autosar_variable = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", data_send_point=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-SEND-POINTS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-SEND-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_send_point), 1)
        child: ar_element.VariableAccess = elem.data_send_point[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str)

    def test_data_send_point_from_list(self):
        port_dest_str = "P-PORT-PROTOTYPE"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        data_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        data_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref1 = ar_element.DataPrototypeRef(data_ref_str1,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref1 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref1,
                                                                       target_data_prototype_ref=data_prototype_ref1)
        autosar_variable1 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref1)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref2 = ar_element.DataPrototypeRef(data_ref_str2,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref2 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref2,
                                                                       target_data_prototype_ref=data_prototype_ref2)
        autosar_variable2 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", data_send_point=[variable_access1,
                                                                       variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-SEND-POINTS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-SEND-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_send_point), 2)
        child: ar_element.VariableAccess = elem.data_send_point[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str1)
        child = elem.data_send_point[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str2)

    def test_data_write_access_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "P-PORT-PROTOTYPE"
        data_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref = ar_element.DataPrototypeRef(data_ref_str,
                                                         ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref,
                                                                      target_data_prototype_ref=data_prototype_ref)
        autosar_variable = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", data_write_access=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-WRITE-ACCESSS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-WRITE-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_write_access), 1)
        child: ar_element.VariableAccess = elem.data_write_access[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str)

    def test_data_write_access_from_list(self):
        port_dest_str = "P-PORT-PROTOTYPE"
        data_dest_str = "VARIABLE-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        data_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        data_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref1 = ar_element.DataPrototypeRef(data_ref_str1,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref1 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref1,
                                                                       target_data_prototype_ref=data_prototype_ref1)
        autosar_variable1 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref1)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        data_prototype_ref2 = ar_element.DataPrototypeRef(data_ref_str2,
                                                          ar_enum.IdentifiableSubTypes.VARIABLE_DATA_PROTOTYPE)
        variable_iref2 = ar_element.VariableInAtomicSWCTypeInstanceRef(port_prototype_ref=port_prototype_ref2,
                                                                       target_data_prototype_ref=data_prototype_ref2)
        autosar_variable2 = ar_element.AutosarVariableRef(ar_variable_iref=variable_iref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", data_write_access=[variable_access1,
                                                                         variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-WRITE-ACCESSS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <AUTOSAR-VARIABLE-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{data_dest_str}">{data_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-VARIABLE-IREF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </DATA-WRITE-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.data_write_access), 2)
        child: ar_element.VariableAccess = elem.data_write_access[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str1)
        child = elem.data_write_access[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_variable.ar_variable_iref.target_data_prototype_ref), data_ref_str2)

    def test_external_triggering_point_from_single_element(self):
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        port_dest_str = "P-PORT-PROTOTYPE"
        trigger_ref_str = "/Triggers/MyTrigger"
        trigger_dest_str = "TRIGGER"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)

        trigger_ref = ar_element.TriggerRef(trigger_ref_str)
        trigger = ar_element.PTriggerInAtomicSwcTypeInstanceRef(port_prototype_ref, trigger_ref)
        external_trigger_point = ar_element.ExternalTriggeringPoint(
            ar_element.ExternalTriggeringPointIdent("MyExternalTriggerPoint"), trigger=trigger)
        element = ar_element.RunnableEntity("MyName", external_triggering_point=external_trigger_point)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXTERNAL-TRIGGERING-POINTS>
    <EXTERNAL-TRIGGERING-POINT>
      <IDENT>
        <SHORT-NAME>MyExternalTriggerPoint</SHORT-NAME>
      </IDENT>
      <TRIGGER-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str}</CONTEXT-P-PORT-REF>
        <TARGET-TRIGGER-REF DEST="{trigger_dest_str}">{trigger_ref_str}</TARGET-TRIGGER-REF>
      </TRIGGER-IREF>
    </EXTERNAL-TRIGGERING-POINT>
  </EXTERNAL-TRIGGERING-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.external_triggering_point), 1)
        child: ar_element.ExternalTriggeringPoint = elem.external_triggering_point[0]
        self.assertIsInstance(child, ar_element.ExternalTriggeringPoint)
        self.assertEqual(str(child.trigger.context_port_ref), port_ref_str)
        self.assertEqual(str(child.trigger.target_trigger_ref), trigger_ref_str)

    def test_external_triggering_point_from_list(self):
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        port_dest_str = "P-PORT-PROTOTYPE"
        trigger_ref_str1 = "/Triggers/MyTrigger1"
        trigger_ref_str2 = "/Triggers/MyTrigger2"
        trigger_dest_str = "TRIGGER"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        trigger_ref1 = ar_element.TriggerRef(trigger_ref_str1)
        trigger_ref2 = ar_element.TriggerRef(trigger_ref_str2)
        trigger1 = ar_element.PTriggerInAtomicSwcTypeInstanceRef(port_prototype_ref1, trigger_ref1)
        trigger2 = ar_element.PTriggerInAtomicSwcTypeInstanceRef(port_prototype_ref2, trigger_ref2)
        external_trigger_point1 = ar_element.ExternalTriggeringPoint(
            ar_element.ExternalTriggeringPointIdent("MyExternalTriggerPoint1"), trigger=trigger1)
        external_trigger_point2 = ar_element.ExternalTriggeringPoint(
            ar_element.ExternalTriggeringPointIdent("MyExternalTriggerPoint2"), trigger=trigger2)
        element = ar_element.RunnableEntity("MyName", external_triggering_point=[external_trigger_point1,
                                                                                 external_trigger_point2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXTERNAL-TRIGGERING-POINTS>
    <EXTERNAL-TRIGGERING-POINT>
      <IDENT>
        <SHORT-NAME>MyExternalTriggerPoint1</SHORT-NAME>
      </IDENT>
      <TRIGGER-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str1}</CONTEXT-P-PORT-REF>
        <TARGET-TRIGGER-REF DEST="{trigger_dest_str}">{trigger_ref_str1}</TARGET-TRIGGER-REF>
      </TRIGGER-IREF>
    </EXTERNAL-TRIGGERING-POINT>
    <EXTERNAL-TRIGGERING-POINT>
      <IDENT>
        <SHORT-NAME>MyExternalTriggerPoint2</SHORT-NAME>
      </IDENT>
      <TRIGGER-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str2}</CONTEXT-P-PORT-REF>
        <TARGET-TRIGGER-REF DEST="{trigger_dest_str}">{trigger_ref_str2}</TARGET-TRIGGER-REF>
      </TRIGGER-IREF>
    </EXTERNAL-TRIGGERING-POINT>
  </EXTERNAL-TRIGGERING-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.external_triggering_point), 2)
        child: ar_element.ExternalTriggeringPoint = elem.external_triggering_point[0]
        self.assertIsInstance(child, ar_element.ExternalTriggeringPoint)
        self.assertEqual(str(child.trigger.context_port_ref), port_ref_str1)
        self.assertEqual(str(child.trigger.target_trigger_ref), trigger_ref_str1)
        child = elem.external_triggering_point[1]
        self.assertIsInstance(child, ar_element.ExternalTriggeringPoint)
        self.assertEqual(str(child.trigger.context_port_ref), port_ref_str2)
        self.assertEqual(str(child.trigger.target_trigger_ref), trigger_ref_str2)

    def test_internal_triggering_point_from_single_element(self):
        triggering_point = ar_element.InternalTriggeringPoint("MyTriggerPoint")
        element = ar_element.RunnableEntity("MyName", internal_triggering_point=triggering_point)
        writer = autosar.xml.Writer()
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INTERNAL-TRIGGERING-POINTS>
    <INTERNAL-TRIGGERING-POINT>
      <SHORT-NAME>MyTriggerPoint</SHORT-NAME>
    </INTERNAL-TRIGGERING-POINT>
  </INTERNAL-TRIGGERING-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.internal_triggering_point), 1)
        child: ar_element.InternalTriggeringPoint = elem.internal_triggering_point[0]
        self.assertIsInstance(child, ar_element.InternalTriggeringPoint)
        self.assertEqual(child.name, "MyTriggerPoint")

    def test_internal_triggering_point_from_list(self):
        triggering_point1 = ar_element.InternalTriggeringPoint("MyTriggerPoint1")
        triggering_point2 = ar_element.InternalTriggeringPoint("MyTriggerPoint2")
        element = ar_element.RunnableEntity("MyName", internal_triggering_point=[triggering_point1, triggering_point2])
        writer = autosar.xml.Writer()
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INTERNAL-TRIGGERING-POINTS>
    <INTERNAL-TRIGGERING-POINT>
      <SHORT-NAME>MyTriggerPoint1</SHORT-NAME>
    </INTERNAL-TRIGGERING-POINT>
    <INTERNAL-TRIGGERING-POINT>
      <SHORT-NAME>MyTriggerPoint2</SHORT-NAME>
    </INTERNAL-TRIGGERING-POINT>
  </INTERNAL-TRIGGERING-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.internal_triggering_point), 2)
        child: ar_element.InternalTriggeringPoint = elem.internal_triggering_point[0]
        self.assertIsInstance(child, ar_element.InternalTriggeringPoint)
        self.assertEqual(child.name, "MyTriggerPoint1")
        child = elem.internal_triggering_point[1]
        self.assertIsInstance(child, ar_element.InternalTriggeringPoint)
        self.assertEqual(child.name, "MyTriggerPoint2")

    def test_mode_access_point_from_single_element(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        mode_dest_str = "MODE-DECLARATION-GROUP-PROTOTYPE"
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName1"
        mode_group_ref_str = "/ModeDeclarations/MyModeDeclarationGroup"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        mode_group_iref = ar_element.RModeGroupInAtomicSwcInstanceRef(port_prototype_ref, mode_group_ref_str)
        mode_access = ar_element.ModeAccessPoint(ar_element.ModeAccessPointIdent("MyAccessPoint"), mode_group_iref)
        element = ar_element.RunnableEntity("MyName", mode_access_point=mode_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-ACCESS-POINTS>
    <MODE-ACCESS-POINT>
      <IDENT>
        <SHORT-NAME>MyAccessPoint</SHORT-NAME>
      </IDENT>
      <MODE-GROUP-IREF>
        <R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
          <CONTEXT-R-PORT-REF DEST="{port_dest_str}">{port_ref_str}</CONTEXT-R-PORT-REF>
          <TARGET-MODE-GROUP-REF DEST="{mode_dest_str}">{mode_group_ref_str}</TARGET-MODE-GROUP-REF>
        </R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
      </MODE-GROUP-IREF>
    </MODE-ACCESS-POINT>
  </MODE-ACCESS-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.mode_access_point), 1)
        child: ar_element.ModeAccessPoint = elem.mode_access_point[0]
        self.assertIsInstance(child, ar_element.ModeAccessPoint)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str)

    def test_mode_access_point_from_list(self):
        r_port_dest_str = "R-PORT-PROTOTYPE"
        p_port_dest_str = "P-PORT-PROTOTYPE"
        mode_dest_str = "MODE-DECLARATION-GROUP-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        mode_group_ref_str1 = "/ModeDeclarations/MyModeDeclarationGroup1"
        mode_group_ref_str2 = "/ModeDeclarations/MyModeDeclarationGroup2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_group_iref1 = ar_element.RModeGroupInAtomicSwcInstanceRef(port_prototype_ref1, mode_group_ref_str1)
        mode_group_iref2 = ar_element.PModeGroupInAtomicSwcInstanceRef(port_prototype_ref2, mode_group_ref_str2)
        mode_access1 = ar_element.ModeAccessPoint(ar_element.ModeAccessPointIdent("MyAccessPoint1"), mode_group_iref1)
        mode_access2 = ar_element.ModeAccessPoint(ar_element.ModeAccessPointIdent("MyAccessPoint2"), mode_group_iref2)
        element = ar_element.RunnableEntity("MyName", mode_access_point=[mode_access1, mode_access2])
        long_tag = "TARGET-MODE-GROUP-REF"
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-ACCESS-POINTS>
    <MODE-ACCESS-POINT>
      <IDENT>
        <SHORT-NAME>MyAccessPoint1</SHORT-NAME>
      </IDENT>
      <MODE-GROUP-IREF>
        <R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
          <CONTEXT-R-PORT-REF DEST="{r_port_dest_str}">{port_ref_str1}</CONTEXT-R-PORT-REF>
          <TARGET-MODE-GROUP-REF DEST="{mode_dest_str}">{mode_group_ref_str1}</TARGET-MODE-GROUP-REF>
        </R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
      </MODE-GROUP-IREF>
    </MODE-ACCESS-POINT>
    <MODE-ACCESS-POINT>
      <IDENT>
        <SHORT-NAME>MyAccessPoint2</SHORT-NAME>
      </IDENT>
      <MODE-GROUP-IREF>
        <P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
          <CONTEXT-P-PORT-REF DEST="{p_port_dest_str}">{port_ref_str2}</CONTEXT-P-PORT-REF>
          <{long_tag} DEST="{mode_dest_str}">{mode_group_ref_str2}</{long_tag}>
        </P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF>
      </MODE-GROUP-IREF>
    </MODE-ACCESS-POINT>
  </MODE-ACCESS-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.mode_access_point), 2)
        child: ar_element.ModeAccessPoint = elem.mode_access_point[0]
        self.assertIsInstance(child, ar_element.ModeAccessPoint)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str1)
        self.assertIsInstance(child.mode_group, ar_element.RModeGroupInAtomicSwcInstanceRef)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str1)
        child = elem.mode_access_point[1]
        self.assertIsInstance(child, ar_element.ModeAccessPoint)
        self.assertIsInstance(child.mode_group, ar_element.PModeGroupInAtomicSwcInstanceRef)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str2)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str2)

    def test_mode_switch_point_from_single_element(self):
        port_dest_str = "P-PORT-PROTOTYPE"
        mode_dest_str = "MODE-DECLARATION-GROUP-PROTOTYPE"
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        mode_group_ref_str = "/ModeDeclarations/MyModeDeclarationGroup"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_group_iref = ar_element.PModeGroupInAtomicSwcInstanceRef(port_prototype_ref, mode_group_ref_str)
        mode_switch = ar_element.ModeSwitchPoint("MyModeSwitchPoint", mode_group_iref)
        element = ar_element.RunnableEntity("MyName", mode_switch_point=mode_switch)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-SWITCH-POINTS>
    <MODE-SWITCH-POINT>
      <SHORT-NAME>MyModeSwitchPoint</SHORT-NAME>
      <MODE-GROUP-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str}</CONTEXT-P-PORT-REF>
        <TARGET-MODE-GROUP-REF DEST="{mode_dest_str}">{mode_group_ref_str}</TARGET-MODE-GROUP-REF>
      </MODE-GROUP-IREF>
    </MODE-SWITCH-POINT>
  </MODE-SWITCH-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.mode_switch_point), 1)
        child: ar_element.ModeSwitchPoint = elem.mode_switch_point[0]
        self.assertIsInstance(child, ar_element.ModeSwitchPoint)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str)

    def test_mode_switch_point_from_list(self):
        port_dest_str = "P-PORT-PROTOTYPE"
        mode_dest_str = "MODE-DECLARATION-GROUP-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        mode_group_ref_str1 = "/ModeDeclarations/MyModeDeclarationGroup1"
        mode_group_ref_str2 = "/ModeDeclarations/MyModeDeclarationGroup2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_group_iref1 = ar_element.PModeGroupInAtomicSwcInstanceRef(port_prototype_ref1, mode_group_ref_str1)
        mode_group_iref2 = ar_element.PModeGroupInAtomicSwcInstanceRef(port_prototype_ref2, mode_group_ref_str2)
        mode_switch1 = ar_element.ModeSwitchPoint("MyModeSwitchPoint1", mode_group_iref1)
        mode_switch2 = ar_element.ModeSwitchPoint("MyModeSwitchPoint2", mode_group_iref2)
        element = ar_element.RunnableEntity("MyName", mode_switch_point=[mode_switch1, mode_switch2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-SWITCH-POINTS>
    <MODE-SWITCH-POINT>
      <SHORT-NAME>MyModeSwitchPoint1</SHORT-NAME>
      <MODE-GROUP-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str1}</CONTEXT-P-PORT-REF>
        <TARGET-MODE-GROUP-REF DEST="{mode_dest_str}">{mode_group_ref_str1}</TARGET-MODE-GROUP-REF>
      </MODE-GROUP-IREF>
    </MODE-SWITCH-POINT>
    <MODE-SWITCH-POINT>
      <SHORT-NAME>MyModeSwitchPoint2</SHORT-NAME>
      <MODE-GROUP-IREF>
        <CONTEXT-P-PORT-REF DEST="{port_dest_str}">{port_ref_str2}</CONTEXT-P-PORT-REF>
        <TARGET-MODE-GROUP-REF DEST="{mode_dest_str}">{mode_group_ref_str2}</TARGET-MODE-GROUP-REF>
      </MODE-GROUP-IREF>
    </MODE-SWITCH-POINT>
  </MODE-SWITCH-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.mode_switch_point), 2)
        child: ar_element.ModeSwitchPoint = elem.mode_switch_point[0]
        self.assertIsInstance(child, ar_element.ModeSwitchPoint)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str1)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str1)
        child = elem.mode_switch_point[1]
        self.assertIsInstance(child, ar_element.ModeSwitchPoint)
        self.assertEqual(str(child.mode_group.context_port_ref), port_ref_str2)
        self.assertEqual(str(child.mode_group.target_mode_group_ref), mode_group_ref_str2)

    def test_parameter_access_from_single_element(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        parameter_dest_str = "PARAMETER-DATA-PROTOTYPE"
        port_ref_str = "/ComponentTypes/MyComponentName/MyPortName"
        parameter_ref_str = "/PortInterfaces/MyInterfaceName/MyElementName"
        port_prototype_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        paramater_prototype_ref = ar_element.ParameterDataPrototypeRef(parameter_ref_str)
        parameter_iref = ar_element.ParameterInAtomicSwcTypeInstanceRef(
            port_prototype_ref, target_data_prototype_ref=paramater_prototype_ref)
        parameter_ref = ar_element.AutosarParameterRef(parameter_iref)
        parameter_access = ar_element.ParameterAccess("MyParameterAccess", parameter_ref)
        element = ar_element.RunnableEntity("MyName", parameter_access=parameter_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PARAMETER-ACCESSS>
    <PARAMETER-ACCESS>
      <SHORT-NAME>MyParameterAccess</SHORT-NAME>
      <ACCESSED-PARAMETER>
        <AUTOSAR-PARAMETER-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{parameter_dest_str}">{parameter_ref_str}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-PARAMETER-IREF>
      </ACCESSED-PARAMETER>
    </PARAMETER-ACCESS>
  </PARAMETER-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.parameter_access), 1)
        child: ar_element.ParameterAccess = elem.parameter_access[0]
        self.assertIsInstance(child, ar_element.ParameterAccess)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.port_prototype_ref), port_ref_str)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.target_data_prototype_ref), parameter_ref_str)

    def test_parameter_access_from_list(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        parameter_dest_str = "PARAMETER-DATA-PROTOTYPE"
        port_ref_str1 = "/ComponentTypes/MyComponentName/MyPortName1"
        port_ref_str2 = "/ComponentTypes/MyComponentName/MyPortName2"
        parameter_ref_str1 = "/PortInterfaces/MyInterfaceName/MyElementName1"
        parameter_ref_str2 = "/PortInterfaces/MyInterfaceName/MyElementName2"
        port_prototype_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        port_prototype_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        paramater_prototype_ref1 = ar_element.ParameterDataPrototypeRef(parameter_ref_str1)
        paramater_prototype_ref2 = ar_element.ParameterDataPrototypeRef(parameter_ref_str2)
        parameter_iref1 = ar_element.ParameterInAtomicSwcTypeInstanceRef(
            port_prototype_ref1, target_data_prototype_ref=paramater_prototype_ref1)
        parameter_iref2 = ar_element.ParameterInAtomicSwcTypeInstanceRef(
            port_prototype_ref2, target_data_prototype_ref=paramater_prototype_ref2)
        parameter_ref1 = ar_element.AutosarParameterRef(parameter_iref1)
        parameter_ref2 = ar_element.AutosarParameterRef(parameter_iref2)
        parameter_access1 = ar_element.ParameterAccess("MyParameterAccess1", parameter_ref1)
        parameter_access2 = ar_element.ParameterAccess("MyParameterAccess2", parameter_ref2)
        element = ar_element.RunnableEntity("MyName", parameter_access=[parameter_access1, parameter_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PARAMETER-ACCESSS>
    <PARAMETER-ACCESS>
      <SHORT-NAME>MyParameterAccess1</SHORT-NAME>
      <ACCESSED-PARAMETER>
        <AUTOSAR-PARAMETER-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str1}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{parameter_dest_str}">{parameter_ref_str1}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-PARAMETER-IREF>
      </ACCESSED-PARAMETER>
    </PARAMETER-ACCESS>
    <PARAMETER-ACCESS>
      <SHORT-NAME>MyParameterAccess2</SHORT-NAME>
      <ACCESSED-PARAMETER>
        <AUTOSAR-PARAMETER-IREF>
          <PORT-PROTOTYPE-REF DEST="{port_dest_str}">{port_ref_str2}</PORT-PROTOTYPE-REF>
          <TARGET-DATA-PROTOTYPE-REF DEST="{parameter_dest_str}">{parameter_ref_str2}</TARGET-DATA-PROTOTYPE-REF>
        </AUTOSAR-PARAMETER-IREF>
      </ACCESSED-PARAMETER>
    </PARAMETER-ACCESS>
  </PARAMETER-ACCESSS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.parameter_access), 2)
        child: ar_element.ParameterAccess = elem.parameter_access[0]
        self.assertIsInstance(child, ar_element.ParameterAccess)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.port_prototype_ref), port_ref_str1)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.target_data_prototype_ref), parameter_ref_str1)
        child = elem.parameter_access[1]
        self.assertIsInstance(child, ar_element.ParameterAccess)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.port_prototype_ref), port_ref_str2)
        self.assertEqual(str(child.accessed_parameter.autosar_parameter.target_data_prototype_ref), parameter_ref_str2)

    def test_read_local_variable_from_single_element(self):
        local_var_dest_str = "VARIABLE-DATA-PROTOTYPE"
        local_var_ref_str = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable"
        local_variable_ref = ar_element.VariableDataPrototypeRef(local_var_ref_str)
        autosar_variable = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", read_local_variable=variable_access)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <READ-LOCAL-VARIABLES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </READ-LOCAL-VARIABLES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.read_local_variable), 1)
        child: ar_element.VariableAccess = elem.read_local_variable[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str)

    def test_read_local_variable_from_list(self):
        local_var_dest_str = "VARIABLE-DATA-PROTOTYPE"
        local_var_ref_str1 = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable1"
        local_var_ref_str2 = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable2"
        local_variable_ref1 = ar_element.VariableDataPrototypeRef(local_var_ref_str1)
        local_variable_ref2 = ar_element.VariableDataPrototypeRef(local_var_ref_str2)
        autosar_variable1 = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref1)
        autosar_variable2 = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", read_local_variable=[variable_access1, variable_access2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <READ-LOCAL-VARIABLES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str1}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str2}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </READ-LOCAL-VARIABLES>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.read_local_variable), 2)
        child: ar_element.VariableAccess = elem.read_local_variable[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str1)
        child = elem.read_local_variable[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str2)

    def test_read_server_call_point_from_async_element(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        operation_dest_str = "CLIENT-SERVER-OPERATION"
        port_ref_str = "/ComponentTypes/MyComponentType/MyPort"
        operation_ref_str = "PortInterfaces/MyPortInterface/MyOperation"
        port_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        operation_iref = ar_element.ROperationInAtomicSwcInstanceRef(port_ref, operation_ref_str)
        server_call_point = ar_element.AsynchronousServerCallPoint("MyServerCallPoint",
                                                                   operation=operation_iref,
                                                                   timeout=0)
        element = ar_element.RunnableEntity("MyName", server_call_point=server_call_point)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SERVER-CALL-POINTS>
    <ASYNCHRONOUS-SERVER-CALL-POINT>
      <SHORT-NAME>MyServerCallPoint</SHORT-NAME>
      <OPERATION-IREF>
        <CONTEXT-R-PORT-REF DEST="{port_dest_str}">{port_ref_str}</CONTEXT-R-PORT-REF>
        <TARGET-REQUIRED-OPERATION-REF DEST="{operation_dest_str}">{operation_ref_str}</TARGET-REQUIRED-OPERATION-REF>
      </OPERATION-IREF>
      <TIMEOUT>0</TIMEOUT>
    </ASYNCHRONOUS-SERVER-CALL-POINT>
  </SERVER-CALL-POINTS>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.server_call_point), 1)
        child: ar_element.AsynchronousServerCallPoint = elem.server_call_point[0]
        self.assertIsInstance(child, ar_element.AsynchronousServerCallPoint)
        self.assertEqual(str(child.operation.context_port_ref), port_ref_str)
        self.assertEqual(str(child.operation.target_required_operation_ref), operation_ref_str)
        self.assertEqual(child.timeout, 0.0)

    def test_read_server_call_point_from_sync_element(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        operation_dest_str = "CLIENT-SERVER-OPERATION"
        port_ref_str = "/ComponentTypes/MyComponentType/MyPort"
        operation_ref_str = "PortInterfaces/MyPortInterface/MyOperation"
        port_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        operation_iref = ar_element.ROperationInAtomicSwcInstanceRef(port_ref, operation_ref_str)
        server_call_point = ar_element.SynchronousServerCallPoint("MyServerCallPoint", operation=operation_iref)
        element = ar_element.RunnableEntity("MyName", server_call_point=server_call_point)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SERVER-CALL-POINTS>
    <SYNCHRONOUS-SERVER-CALL-POINT>
      <SHORT-NAME>MyServerCallPoint</SHORT-NAME>
      <OPERATION-IREF>
        <CONTEXT-R-PORT-REF DEST="{port_dest_str}">{port_ref_str}</CONTEXT-R-PORT-REF>
        <TARGET-REQUIRED-OPERATION-REF DEST="{operation_dest_str}">{operation_ref_str}</TARGET-REQUIRED-OPERATION-REF>
      </OPERATION-IREF>
    </SYNCHRONOUS-SERVER-CALL-POINT>
  </SERVER-CALL-POINTS>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.server_call_point), 1)
        child: ar_element.SynchronousServerCallPoint = elem.server_call_point[0]
        self.assertIsInstance(child, ar_element.SynchronousServerCallPoint)
        self.assertEqual(str(child.operation.context_port_ref), port_ref_str)
        self.assertEqual(str(child.operation.target_required_operation_ref), operation_ref_str)

    def test_read_server_call_point_from_mixed_element_list(self):
        port_dest_str = "R-PORT-PROTOTYPE"
        operation_dest_str = "CLIENT-SERVER-OPERATION"
        port_ref_str1 = "/ComponentTypes/MyComponentType/MyPort1"
        port_ref_str2 = "/ComponentTypes/MyComponentType/MyPort2"
        operation_ref_str1 = "PortInterfaces/MyPortInterface/MyOperation1"
        operation_ref_str2 = "PortInterfaces/MyPortInterface/MyOperation2"
        port_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        operation_iref1 = ar_element.ROperationInAtomicSwcInstanceRef(port_ref1, operation_ref_str1)
        port_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        operation_iref2 = ar_element.ROperationInAtomicSwcInstanceRef(port_ref2, operation_ref_str2)
        server_call_point1 = ar_element.SynchronousServerCallPoint("MyServerCallPoint1", operation=operation_iref1)
        server_call_point2 = ar_element.AsynchronousServerCallPoint("MyServerCallPoint2",
                                                                    operation=operation_iref2,
                                                                    timeout=1.0)
        element = ar_element.RunnableEntity("MyName", server_call_point=[server_call_point1, server_call_point2])
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SERVER-CALL-POINTS>
    <SYNCHRONOUS-SERVER-CALL-POINT>
      <SHORT-NAME>MyServerCallPoint1</SHORT-NAME>
      <OPERATION-IREF>
        <CONTEXT-R-PORT-REF DEST="{port_dest_str}">{port_ref_str1}</CONTEXT-R-PORT-REF>
        <TARGET-REQUIRED-OPERATION-REF DEST="{operation_dest_str}">{operation_ref_str1}</TARGET-REQUIRED-OPERATION-REF>
      </OPERATION-IREF>
    </SYNCHRONOUS-SERVER-CALL-POINT>
    <ASYNCHRONOUS-SERVER-CALL-POINT>
      <SHORT-NAME>MyServerCallPoint2</SHORT-NAME>
      <OPERATION-IREF>
        <CONTEXT-R-PORT-REF DEST="{port_dest_str}">{port_ref_str2}</CONTEXT-R-PORT-REF>
        <TARGET-REQUIRED-OPERATION-REF DEST="{operation_dest_str}">{operation_ref_str2}</TARGET-REQUIRED-OPERATION-REF>
      </OPERATION-IREF>
      <TIMEOUT>1</TIMEOUT>
    </ASYNCHRONOUS-SERVER-CALL-POINT>
  </SERVER-CALL-POINTS>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.server_call_point), 2)
        child: ar_element.ServerCallPoint = elem.server_call_point[0]
        self.assertIsInstance(child, ar_element.SynchronousServerCallPoint)
        self.assertEqual(str(child.operation.context_port_ref), port_ref_str1)
        self.assertEqual(str(child.operation.target_required_operation_ref), operation_ref_str1)
        child = elem.server_call_point[1]
        self.assertIsInstance(child, ar_element.AsynchronousServerCallPoint)
        self.assertEqual(str(child.operation.context_port_ref), port_ref_str2)
        self.assertEqual(str(child.operation.target_required_operation_ref), operation_ref_str2)
        self.assertAlmostEqual(child.timeout, 1.0)

    def test_symbol(self):
        element = ar_element.RunnableEntity("MyName", symbol="MySymbol")
        xml = '''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SYMBOL>MySymbol</SYMBOL>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(elem.symbol, "MySymbol")

    def test_wait_point_from_single_element(self):
        event_dest_str = "DATA-WRITE-COMPLETED-EVENT"
        event_ref_str = "/ComponentTypes/MyComponentName/InternalBehaviot/MyEventName"
        event_ref = ar_element.RteEventRef(event_ref_str, ar_enum.IdentifiableSubTypes.DATA_WRITE_COMPLETED_EVENT)
        wait_point = ar_element.WaitPoint("MyWaitPoint", event_ref)
        element = ar_element.RunnableEntity("MyName", wait_point=wait_point)
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <WAIT-POINTS>
    <WAIT-POINT>
      <SHORT-NAME>MyWaitPoint</SHORT-NAME>
      <TRIGGER-REF DEST="{event_dest_str}">{event_ref_str}</TRIGGER-REF>
    </WAIT-POINT>
  </WAIT-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.wait_point), 1)
        child: ar_element.WaitPoint = elem.wait_point[0]
        self.assertIsInstance(child, ar_element.WaitPoint)
        self.assertEqual(child.trigger_ref.value, event_ref_str)
        self.assertEqual(child.trigger_ref.dest, ar_enum.IdentifiableSubTypes.DATA_WRITE_COMPLETED_EVENT)

    def test_wait_point_from_list(self):
        event_dest_str1 = "DATA-RECEIVED-EVENT"
        event_dest_str2 = "DATA-RECEIVE-ERROR-EVENT"
        event_ref_str1 = "/ComponentTypes/MyComponentName/InternalBehaviot/MyEventName1"
        event_ref_str2 = "/ComponentTypes/MyComponentName/InternalBehaviot/MyEventName2"
        event_ref1 = ar_element.RteEventRef(event_ref_str1, ar_enum.IdentifiableSubTypes.DATA_RECEIVED_EVENT)
        event_ref2 = ar_element.RteEventRef(event_ref_str2, ar_enum.IdentifiableSubTypes.DATA_RECEIVE_ERROR_EVENT)
        wait_point1 = ar_element.WaitPoint("MyWaitPoint1", event_ref1)
        wait_point2 = ar_element.WaitPoint("MyWaitPoint2", event_ref2)
        element = ar_element.RunnableEntity("MyName", wait_point=[wait_point1, wait_point2])
        writer = autosar.xml.Writer()
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <WAIT-POINTS>
    <WAIT-POINT>
      <SHORT-NAME>MyWaitPoint1</SHORT-NAME>
      <TRIGGER-REF DEST="{event_dest_str1}">{event_ref_str1}</TRIGGER-REF>
    </WAIT-POINT>
    <WAIT-POINT>
      <SHORT-NAME>MyWaitPoint2</SHORT-NAME>
      <TRIGGER-REF DEST="{event_dest_str2}">{event_ref_str2}</TRIGGER-REF>
    </WAIT-POINT>
  </WAIT-POINTS>
</RUNNABLE-ENTITY>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.wait_point), 2)
        child: ar_element.WaitPoint = elem.wait_point[0]
        self.assertIsInstance(child, ar_element.WaitPoint)
        self.assertEqual(child.trigger_ref.value, event_ref_str1)
        self.assertEqual(child.trigger_ref.dest, ar_enum.IdentifiableSubTypes.DATA_RECEIVED_EVENT)
        child: ar_element.WaitPoint = elem.wait_point[1]
        self.assertIsInstance(child, ar_element.WaitPoint)
        self.assertEqual(child.trigger_ref.value, event_ref_str2)
        self.assertEqual(child.trigger_ref.dest, ar_enum.IdentifiableSubTypes.DATA_RECEIVE_ERROR_EVENT)

    def test_write_local_variable_from_single_element(self):
        local_var_dest_str = "VARIABLE-DATA-PROTOTYPE"
        local_var_ref_str = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable"
        local_variable_ref = ar_element.VariableDataPrototypeRef(local_var_ref_str)
        autosar_variable = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref)
        variable_access = ar_element.VariableAccess("MyAccessName", autosar_variable)
        element = ar_element.RunnableEntity("MyName", write_local_variable=variable_access)
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <WRITTEN-LOCAL-VARIABLES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </WRITTEN-LOCAL-VARIABLES>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.write_local_variable), 1)
        child: ar_element.VariableAccess = elem.write_local_variable[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str)

    def test_write_local_variable_from_list(self):
        local_var_dest_str = "VARIABLE-DATA-PROTOTYPE"
        local_var_ref_str1 = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable1"
        local_var_ref_str2 = "/ComponentTypes/MyComponentType/InternalBehavior/MyLocalVariable2"
        local_variable_ref1 = ar_element.VariableDataPrototypeRef(local_var_ref_str1)
        local_variable_ref2 = ar_element.VariableDataPrototypeRef(local_var_ref_str2)
        autosar_variable1 = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref1)
        autosar_variable2 = ar_element.AutosarVariableRef(local_variable_ref=local_variable_ref2)
        variable_access1 = ar_element.VariableAccess("MyAccessName1", autosar_variable1)
        variable_access2 = ar_element.VariableAccess("MyAccessName2", autosar_variable2)
        element = ar_element.RunnableEntity("MyName", write_local_variable=[variable_access1, variable_access2])
        xml = f'''<RUNNABLE-ENTITY>
  <SHORT-NAME>MyName</SHORT-NAME>
  <WRITTEN-LOCAL-VARIABLES>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName1</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str1}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
    <VARIABLE-ACCESS>
      <SHORT-NAME>MyAccessName2</SHORT-NAME>
      <ACCESSED-VARIABLE>
        <LOCAL-VARIABLE-REF DEST="{local_var_dest_str}">{local_var_ref_str2}</LOCAL-VARIABLE-REF>
      </ACCESSED-VARIABLE>
    </VARIABLE-ACCESS>
  </WRITTEN-LOCAL-VARIABLES>
</RUNNABLE-ENTITY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.RunnableEntity = reader.read_str_elem(xml)
        self.assertEqual(len(elem.write_local_variable), 2)
        child: ar_element.VariableAccess = elem.write_local_variable[0]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str1)
        child = elem.write_local_variable[1]
        self.assertIsInstance(child, ar_element.VariableAccess)
        self.assertEqual(str(child.accessed_variable.local_variable_ref), local_var_ref_str2)


class TestInitEvent(unittest.TestCase):
    """
    Tests elements from RTEEvent base class.
    InitEvent doesn't have any additional elements except those inherited
    from RTEEvent.
    """

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.InitEvent('MyName')
        xml = '''<INIT-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</INIT-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InitEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InitEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_disabled_modes_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        target_mode_decl_ref_str = "/ModeDclrGroups/BswM_Mode/POSTRUN"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        context_mode_decl_group = ar_element.ModeDeclarationGroupPrototypeRef(context_mode_decl_group_ref_str)
        target_mode_decl = ar_element.ModeDeclarationRef(target_mode_decl_ref_str)
        disabled_mode = ar_element.RModeInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            context_mode_declaration_group_prototype_ref=context_mode_decl_group,
            target_mode_declaration_ref=target_mode_decl)
        element = ar_element.InitEvent('MyName',
                                       disabled_modes=disabled_mode)
        writer = autosar.xml.Writer()
        xml = f'''<INIT-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DISABLED-MODE-IREFS>
    <DISABLED-MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_ref_str}</TARGET-MODE-DECLARATION-REF>
    </DISABLED-MODE-IREF>
  </DISABLED-MODE-IREFS>
</INIT-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InitEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InitEvent)
        self.assertEqual(len(elem.disabled_modes), 1)
        child = elem.disabled_modes[0]
        self.assertIsInstance(child, ar_element.RModeInAtomicSwcInstanceRef)
        self.assertEqual(str(child.target_mode_declaration_ref), target_mode_decl_ref_str)

    def test_disabled_modes_from_list(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        target_mode_decl_refs = ["/ModeDclrGroups/BswM_Mode/POSTRUN",
                                 "/ModeDclrGroups/BswM_Mode/STARTUP",
                                 "/ModeDclrGroups/BswM_Mode/SHUTDOWN",
                                 ]
        disabled_modes = []
        for target_mode_decl_ref in target_mode_decl_refs:
            context_port = ar_element.PortPrototypeRef(context_port_ref_str,
                                                       ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
            context_mode_decl_group = ar_element.ModeDeclarationGroupPrototypeRef(context_mode_decl_group_ref_str)
            target_mode_decl = ar_element.ModeDeclarationRef(target_mode_decl_ref)
            disabled_modes.append(ar_element.RModeInAtomicSwcInstanceRef(
                context_port_ref=context_port,
                context_mode_declaration_group_prototype_ref=context_mode_decl_group,
                target_mode_declaration_ref=target_mode_decl))
        element = ar_element.InitEvent('MyName',
                                       disabled_modes=disabled_modes)
        writer = autosar.xml.Writer()
        xml = f'''<INIT-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DISABLED-MODE-IREFS>
    <DISABLED-MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_refs[0]}</TARGET-MODE-DECLARATION-REF>
    </DISABLED-MODE-IREF>
    <DISABLED-MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_refs[1]}</TARGET-MODE-DECLARATION-REF>
    </DISABLED-MODE-IREF>
    <DISABLED-MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_refs[2]}</TARGET-MODE-DECLARATION-REF>
    </DISABLED-MODE-IREF>
  </DISABLED-MODE-IREFS>
</INIT-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InitEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InitEvent)
        self.assertEqual(len(elem.disabled_modes), 3)
        child = elem.disabled_modes[0]
        self.assertIsInstance(child, ar_element.RModeInAtomicSwcInstanceRef)
        self.assertEqual(str(child.target_mode_declaration_ref), target_mode_decl_refs[0])
        child = elem.disabled_modes[1]
        self.assertIsInstance(child, ar_element.RModeInAtomicSwcInstanceRef)
        self.assertEqual(str(child.target_mode_declaration_ref), target_mode_decl_refs[1])
        child = elem.disabled_modes[2]
        self.assertIsInstance(child, ar_element.RModeInAtomicSwcInstanceRef)
        self.assertEqual(str(child.target_mode_declaration_ref), target_mode_decl_refs[2])

    def test_start_on_event(self):
        ref_str = '/ComponentTypes/MyComponent/MyComponent_InternalBehavior/MyComponent_Init'
        element = ar_element.InitEvent('MyName',
                                       start_on_event_ref=ar_element.RunnableEntityRef(ref_str))
        writer = autosar.xml.Writer()
        xml = f'''<INIT-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{ref_str}</START-ON-EVENT-REF>
</INIT-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InitEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InitEvent)
        self.assertEqual(str(elem.start_on_event_ref), ref_str)


class TestDataReceiveErrorEvent(unittest.TestCase):
    """
    Base elements are tested in TestInitEvent
    """

    def test_name_only(self):
        element = ar_element.DataReceiveErrorEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<DATA-RECEIVE-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</DATA-RECEIVE-ERROR-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceiveErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataReceiveErrorEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_data_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/CurrentWorkload"
        target_data_element_str = "/PortInterfaces/CurrentWorkload_I/CurrentWorkload"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_data_element = ar_element.VariableDataPrototypeRef(target_data_element_str)
        data = ar_element.RVariableInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                          target_data_element_ref=target_data_element)
        element = ar_element.DataReceiveErrorEvent('MyName',
                                                   data=data)
        xml = f'''<DATA-RECEIVE-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-DATA-ELEMENT-REF DEST="VARIABLE-DATA-PROTOTYPE">{target_data_element_str}</TARGET-DATA-ELEMENT-REF>
  </DATA-IREF>
</DATA-RECEIVE-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceiveErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataReceiveErrorEvent)
        inner: ar_element.RVariableInAtomicSwcInstanceRef = elem.data
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_data_element_ref), target_data_element_str)

    def test_create_using_conveneince_method(self):
        start_on_event_ref_str = "/ComponentTypes/MyComponent/InternalBehavior/MyRunnable"
        context_port_ref_str = "/ComponentTypes/MyComponent/CurrentWorkload"
        target_data_element_str = "/PortInterfaces/CurrentWorkload_I/CurrentWorkload"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.DataReceiveErrorEvent.make('MyName',
                                                        start_on_event_ref_str,
                                                        context_port,
                                                        target_data_element_str)
        xml = f'''<DATA-RECEIVE-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{start_on_event_ref_str}</START-ON-EVENT-REF>
  <DATA-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-DATA-ELEMENT-REF DEST="VARIABLE-DATA-PROTOTYPE">{target_data_element_str}</TARGET-DATA-ELEMENT-REF>
  </DATA-IREF>
</DATA-RECEIVE-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceiveErrorEvent = reader.read_str_elem(xml)
        self.assertEqual(str(elem.start_on_event_ref), start_on_event_ref_str)
        self.assertIsInstance(elem, ar_element.DataReceiveErrorEvent)
        inner: ar_element.RVariableInAtomicSwcInstanceRef = elem.data
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_data_element_ref), target_data_element_str)


class TestDataReceivedEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.DataReceivedEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<DATA-RECEIVED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</DATA-RECEIVED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceivedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataReceivedEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_data_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/CurrentWorkload"
        target_data_element_str = "/PortInterfaces/CurrentWorkload_I/CurrentWorkload"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_data_element = ar_element.VariableDataPrototypeRef(target_data_element_str)
        data = ar_element.RVariableInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                          target_data_element_ref=target_data_element)
        element = ar_element.DataReceivedEvent('MyName',
                                               data=data)
        xml = f'''<DATA-RECEIVED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-DATA-ELEMENT-REF DEST="VARIABLE-DATA-PROTOTYPE">{target_data_element_str}</TARGET-DATA-ELEMENT-REF>
  </DATA-IREF>
</DATA-RECEIVED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceivedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataReceivedEvent)
        inner: ar_element.RVariableInAtomicSwcInstanceRef = elem.data
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_data_element_ref), target_data_element_str)

    def test_create_using_conveneince_method(self):
        start_on_event_ref_str = "/ComponentTypes/MyComponent/InternalBehavior/MyRunnable"
        context_port_ref_str = "/ComponentTypes/MyComponent/CurrentWorkload"
        target_data_element_str = "/PortInterfaces/CurrentWorkload_I/CurrentWorkload"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.DataReceivedEvent.make('MyName',
                                                    start_on_event_ref_str,
                                                    context_port,
                                                    target_data_element_str)
        xml = f'''<DATA-RECEIVED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{start_on_event_ref_str}</START-ON-EVENT-REF>
  <DATA-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-DATA-ELEMENT-REF DEST="VARIABLE-DATA-PROTOTYPE">{target_data_element_str}</TARGET-DATA-ELEMENT-REF>
  </DATA-IREF>
</DATA-RECEIVED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataReceivedEvent = reader.read_str_elem(xml)
        self.assertEqual(str(elem.start_on_event_ref), start_on_event_ref_str)
        self.assertIsInstance(elem, ar_element.DataReceivedEvent)
        inner: ar_element.RVariableInAtomicSwcInstanceRef = elem.data
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_data_element_ref), target_data_element_str)


class TestDataSendCompletedEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.DataSendCompletedEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<DATA-SEND-COMPLETED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</DATA-SEND-COMPLETED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataSendCompletedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataSendCompletedEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_event_source(self):
        runnable_ref_str = "/ComponentTypes/MyComponent/MyComponent_InternalBehavior/run"
        variable_access_ref_str = "/ComponentTypes/MyComponent/MyComponent_InternalBehavior/run/SEND_ButtonPressed"
        variable_access_ref = ar_element.VariableAccessRef(variable_access_ref_str)
        element = ar_element.DataSendCompletedEvent('MyName',
                                                    start_on_event_ref=runnable_ref_str,
                                                    event_source_ref=variable_access_ref)
        xml = f'''<DATA-SEND-COMPLETED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{runnable_ref_str}</START-ON-EVENT-REF>
  <EVENT-SOURCE-REF DEST="VARIABLE-ACCESS">{variable_access_ref_str}</EVENT-SOURCE-REF>
</DATA-SEND-COMPLETED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataSendCompletedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataSendCompletedEvent)
        self.assertEqual(str(elem.start_on_event_ref), runnable_ref_str)
        self.assertEqual(str(elem.event_source_ref), variable_access_ref_str)


class TestDataWriteCompletedEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.DataWriteCompletedEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<DATA-WRITE-COMPLETED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</DATA-WRITE-COMPLETED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataWriteCompletedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataWriteCompletedEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_event_source(self):
        variable_access_ref_str = "/ComponentTypes/MyComponent/MyComponent_InternalBehavior/run/SEND_ButtonPressed"
        variable_access_ref = ar_element.VariableAccessRef(variable_access_ref_str)
        element = ar_element.DataWriteCompletedEvent('MyName', event_source_ref=variable_access_ref)
        xml = f'''<DATA-WRITE-COMPLETED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENT-SOURCE-REF DEST="VARIABLE-ACCESS">{variable_access_ref_str}</EVENT-SOURCE-REF>
</DATA-WRITE-COMPLETED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.DataWriteCompletedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.DataWriteCompletedEvent)
        self.assertEqual(str(elem.event_source_ref), variable_access_ref_str)


class TestModeSwitchedAckEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.ModeSwitchedAckEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<MODE-SWITCHED-ACK-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</MODE-SWITCHED-ACK-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeSwitchedAckEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ModeSwitchedAckEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_event_source(self):
        mode_switch_point_ref_str = "/ComponentTypes/MyComponent/MyComponent_InternalBehavior" \
            "/ack/SWITCH_ModePortName_ModeGroupName"
        variable_access_ref = ar_element.ModeSwitchPointRef(mode_switch_point_ref_str)
        element = ar_element.ModeSwitchedAckEvent('MyName', event_source_ref=variable_access_ref)
        xml = f'''<MODE-SWITCHED-ACK-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENT-SOURCE-REF DEST="MODE-SWITCH-POINT">{mode_switch_point_ref_str}</EVENT-SOURCE-REF>
</MODE-SWITCHED-ACK-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ModeSwitchedAckEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ModeSwitchedAckEvent)
        self.assertEqual(str(elem.event_source_ref), mode_switch_point_ref_str)


class TestOperationInvokedEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.OperationInvokedEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<OPERATION-INVOKED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</OPERATION-INVOKED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.OperationInvokedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.OperationInvokedEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_operation_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/StoredData"
        target_operation_ref_str = "/PortInterfaces/StoredData_I/Read"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        target_operation = ar_element.ClientServerOperationRef(target_operation_ref_str)
        operation = ar_element.POperationInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                                target_provided_operation_ref=target_operation)
        element = ar_element.OperationInvokedEvent('MyName',
                                                   operation=operation)
        dest_str = "CLIENT-SERVER-OPERATION"
        xml = f'''<OPERATION-INVOKED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <OPERATION-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <TARGET-PROVIDED-OPERATION-REF DEST="{dest_str}">{target_operation_ref_str}</TARGET-PROVIDED-OPERATION-REF>
  </OPERATION-IREF>
</OPERATION-INVOKED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.OperationInvokedEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.OperationInvokedEvent)
        inner: ar_element.POperationInAtomicSwcInstanceRef = elem.operation
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_provided_operation_ref), target_operation_ref_str)

    def test_create_using_conveneince_method(self):
        start_on_event_ref_str = "/ComponentTypes/MyComponent/InternalBehavior/MyRunnable"
        context_port_ref_str = "/ComponentTypes/MyComponent/StoredData"
        target_operation_ref_str = "/PortInterfaces/StoredData_I/Read"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        element = ar_element.OperationInvokedEvent.make('MyName',
                                                        start_on_event_ref_str,
                                                        context_port,
                                                        target_operation_ref_str)
        dest_str = "CLIENT-SERVER-OPERATION"
        xml = f'''<OPERATION-INVOKED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{start_on_event_ref_str}</START-ON-EVENT-REF>
  <OPERATION-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <TARGET-PROVIDED-OPERATION-REF DEST="{dest_str}">{target_operation_ref_str}</TARGET-PROVIDED-OPERATION-REF>
  </OPERATION-IREF>
</OPERATION-INVOKED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.OperationInvokedEvent = reader.read_str_elem(xml)
        self.assertEqual(str(elem.start_on_event_ref), start_on_event_ref_str)
        self.assertIsInstance(elem, ar_element.OperationInvokedEvent)
        inner: ar_element.POperationInAtomicSwcInstanceRef = elem.operation
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_provided_operation_ref), target_operation_ref_str)


class TestSwcModeSwitchEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.SwcModeSwitchEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<SWC-MODE-SWITCH-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</SWC-MODE-SWITCH-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeSwitchEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeSwitchEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_activation(self):
        element = ar_element.SwcModeSwitchEvent('MyName',
                                                activation=ar_enum.ModeActivationKind.ON_ENTRY)
        writer = autosar.xml.Writer()
        xml = '''<SWC-MODE-SWITCH-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <ACTIVATION>ON-ENTRY</ACTIVATION>
</SWC-MODE-SWITCH-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeSwitchEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeSwitchEvent)
        self.assertEqual(elem.activation, ar_enum.ModeActivationKind.ON_ENTRY)

    def test_mode_from_single_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        target_mode_decl_ref_str = "/ModeDclrGroups/BswM_Mode/POSTRUN"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        context_mode_decl_group = ar_element.ModeDeclarationGroupPrototypeRef(context_mode_decl_group_ref_str)
        target_mode_decl = ar_element.ModeDeclarationRef(target_mode_decl_ref_str)
        mode_instance = ar_element.RModeInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            context_mode_declaration_group_prototype_ref=context_mode_decl_group,
            target_mode_declaration_ref=target_mode_decl)
        element = ar_element.SwcModeSwitchEvent('MyName',
                                                mode=mode_instance)
        xml = f'''<SWC-MODE-SWITCH-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-IREFS>
    <MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_ref_str}</TARGET-MODE-DECLARATION-REF>
    </MODE-IREF>
  </MODE-IREFS>
</SWC-MODE-SWITCH-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeSwitchEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeSwitchEvent)
        mode: ar_element.RModeInAtomicSwcInstanceRef = elem.mode
        self.assertEqual(str(mode.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode.context_mode_declaration_group_prototype_ref), context_mode_decl_group_ref_str)
        self.assertEqual(str(mode.target_mode_declaration_ref), target_mode_decl_ref_str)

    def test_mode_from_tuple_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        target_mode_decl_ref_str1 = "/ModeDclrGroups/BswM_Mode/RUN"
        target_mode_decl_ref_str2 = "/ModeDclrGroups/BswM_Mode/POSTRUN"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        context_mode_decl_group = ar_element.ModeDeclarationGroupPrototypeRef(context_mode_decl_group_ref_str)
        target_mode_decl1 = ar_element.ModeDeclarationRef(target_mode_decl_ref_str1)
        target_mode_decl2 = ar_element.ModeDeclarationRef(target_mode_decl_ref_str2)
        mode_instance1 = ar_element.RModeInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            context_mode_declaration_group_prototype_ref=context_mode_decl_group,
            target_mode_declaration_ref=target_mode_decl1)
        mode_instance2 = ar_element.RModeInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            context_mode_declaration_group_prototype_ref=context_mode_decl_group,
            target_mode_declaration_ref=target_mode_decl2)
        element = ar_element.SwcModeSwitchEvent('MyName',
                                                mode=(mode_instance1, mode_instance2))
        xml = f'''<SWC-MODE-SWITCH-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-IREFS>
    <MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_ref_str1}</TARGET-MODE-DECLARATION-REF>
    </MODE-IREF>
    <MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_ref_str2}</TARGET-MODE-DECLARATION-REF>
    </MODE-IREF>
  </MODE-IREFS>
</SWC-MODE-SWITCH-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeSwitchEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeSwitchEvent)
        mode: ar_element.RModeInAtomicSwcInstanceRef = elem.mode[0]
        self.assertEqual(str(mode.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode.context_mode_declaration_group_prototype_ref), context_mode_decl_group_ref_str)
        self.assertEqual(str(mode.target_mode_declaration_ref), target_mode_decl_ref_str1)
        mode = elem.mode[1]
        self.assertEqual(str(mode.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode.context_mode_declaration_group_prototype_ref), context_mode_decl_group_ref_str)
        self.assertEqual(str(mode.target_mode_declaration_ref), target_mode_decl_ref_str2)

    def test_create_using_conveneince_method(self):
        start_on_event_ref_str = "/ComponentTypes/MyComponent/InternalBehavior/MyRunnable"
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        target_mode_decl_ref_str = "/ModeDclrGroups/BswM_Mode/RUN"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        context_mode_decl_group = ar_element.ModeDeclarationGroupPrototypeRef(context_mode_decl_group_ref_str)
        target_mode_decl = ar_element.ModeDeclarationRef(target_mode_decl_ref_str)
        element = ar_element.SwcModeSwitchEvent.make('MyName',
                                                     start_on_event_ref_str,
                                                     ar_enum.ModeActivationKind.ON_ENTRY,
                                                     context_port,
                                                     context_mode_decl_group,
                                                     target_mode_decl)
        xml = f'''<SWC-MODE-SWITCH-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{start_on_event_ref_str}</START-ON-EVENT-REF>
  <ACTIVATION>ON-ENTRY</ACTIVATION>
  <MODE-IREFS>
    <MODE-IREF>
      <CONTEXT-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-PORT-REF>
      <CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF DEST="MODE-DECLARATION-GROUP-PROTOTYPE">\
{context_mode_decl_group_ref_str}</CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF>
      <TARGET-MODE-DECLARATION-REF DEST="MODE-DECLARATION">{target_mode_decl_ref_str}</TARGET-MODE-DECLARATION-REF>
    </MODE-IREF>
  </MODE-IREFS>
</SWC-MODE-SWITCH-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeSwitchEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeSwitchEvent)
        mode: ar_element.RModeInAtomicSwcInstanceRef = elem.mode
        self.assertEqual(str(mode.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode.context_mode_declaration_group_prototype_ref), context_mode_decl_group_ref_str)
        self.assertEqual(str(mode.target_mode_declaration_ref), target_mode_decl_ref_str)


class TestTimingEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.TimingEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<TIMING-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</TIMING-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TimingEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TimingEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_offset_from_int(self):
        offset = 1
        element = ar_element.TimingEvent('MyName', offset=offset)
        xml = f'''<TIMING-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <OFFSET>{offset}</OFFSET>
</TIMING-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TimingEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TimingEvent)
        self.assertAlmostEqual(elem.offset, offset)

    def test_offset_from_float(self):
        offset = 0.1
        element = ar_element.TimingEvent('MyName', offset=offset)
        xml = f'''<TIMING-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <OFFSET>{offset}</OFFSET>
</TIMING-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TimingEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TimingEvent)
        self.assertAlmostEqual(elem.offset, offset)

    def test_period_from_int(self):
        period = 1
        element = ar_element.TimingEvent('MyName', period=period)
        xml = f'''<TIMING-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PERIOD>{period}</PERIOD>
</TIMING-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TimingEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TimingEvent)
        self.assertAlmostEqual(elem.period, period)

    def test_period_from_float(self):
        period = 0.1
        element = ar_element.TimingEvent('MyName', period=period)
        xml = f'''<TIMING-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PERIOD>{period}</PERIOD>
</TIMING-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TimingEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TimingEvent)
        self.assertAlmostEqual(elem.period, period)


class TestAsynchronousServerCallReturnsEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.AsynchronousServerCallReturnsEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallReturnsEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallReturnsEvent)
        self.assertEqual(elem.name, 'MyName')

    def test_event_source(self):
        srv_call_result_point_ref_str = "/ComponentTypes/MyComponent/MyComponent_InternalBehavior/SRV_ResultPoint"
        srv_call_result_point_ref = ar_element.AsynchronousServerCallResultPointRef(srv_call_result_point_ref_str)
        element = ar_element.AsynchronousServerCallReturnsEvent('MyName', event_source_ref=srv_call_result_point_ref)
        dest_str = "ASYNCHRONOUS-SERVER-CALL-RESULT-POINT"
        xml = f'''<ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENT-SOURCE-REF DEST="{dest_str}">{srv_call_result_point_ref_str}</EVENT-SOURCE-REF>
</ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.AsynchronousServerCallReturnsEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.AsynchronousServerCallReturnsEvent)
        self.assertEqual(str(elem.event_source_ref), srv_call_result_point_ref_str)


class TestBackgroundEvent(unittest.TestCase):
    """
    This event doesn't have any additional elements outside its base class.
    """

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.BackgroundEvent('MyName')
        xml = '''<BACKGROUND-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</BACKGROUND-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.BackgroundEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.BackgroundEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')


class TestOsTaskExecutionEvent(unittest.TestCase):
    """
    This event doesn't have any additional elements outside its base class.
    """

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.OsTaskExecutionEvent('MyName')
        xml = '''<OS-TASK-EXECUTION-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</OS-TASK-EXECUTION-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.OsTaskExecutionEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.OsTaskExecutionEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')


class TestExternalTriggerOccurredEvent(unittest.TestCase):

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.ExternalTriggerOccurredEvent('MyName')
        xml = '''<EXTERNAL-TRIGGER-OCCURRED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</EXTERNAL-TRIGGER-OCCURRED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExternalTriggerOccurredEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExternalTriggerOccurredEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_data_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/MyPort"
        target_trigger_ref_str = "/Triggers/MyTrigger"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_trigger = ar_element.TriggerRef(target_trigger_ref_str)
        trigger = ar_element.RTriggerInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                            target_trigger_ref=target_trigger)
        element = ar_element.ExternalTriggerOccurredEvent('MyName',
                                                          trigger=trigger)
        xml = f'''<EXTERNAL-TRIGGER-OCCURRED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TRIGGER-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-TRIGGER-REF DEST="TRIGGER">{target_trigger_ref_str}</TARGET-TRIGGER-REF>
  </TRIGGER-IREF>
</EXTERNAL-TRIGGER-OCCURRED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExternalTriggerOccurredEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExternalTriggerOccurredEvent)
        inner: ar_element.RTriggerInAtomicSwcInstanceRef = elem.trigger
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_trigger_ref), target_trigger_ref_str)

    def test_create_using_conveneince_method(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/MyPort"
        target_trigger_ref_str = "/Triggers/MyTrigger"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.ExternalTriggerOccurredEvent.make('MyName',
                                                               context_port=context_port,
                                                               target_trigger=target_trigger_ref_str)
        xml = f'''<EXTERNAL-TRIGGER-OCCURRED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TRIGGER-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-TRIGGER-REF DEST="TRIGGER">{target_trigger_ref_str}</TARGET-TRIGGER-REF>
  </TRIGGER-IREF>
</EXTERNAL-TRIGGER-OCCURRED-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.ExternalTriggerOccurredEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.ExternalTriggerOccurredEvent)
        inner: ar_element.RTriggerInAtomicSwcInstanceRef = elem.trigger
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_trigger_ref), target_trigger_ref_str)


class TestInternalTriggerOccurredEvent(unittest.TestCase):

    def test_name_only(self):
        element = ar_element.InternalTriggerOccurredEvent('MyName')
        writer = autosar.xml.Writer()
        xml = '''<INTERNAL-TRIGGER-OCCURRED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</INTERNAL-TRIGGER-OCCURRED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InternalTriggerOccurredEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InternalTriggerOccurredEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_event_source(self):
        target_trigger_ref_str = "/Triggers/MyTrigger"
        writer = autosar.xml.Writer()
        element = ar_element.InternalTriggerOccurredEvent('MyName',
                                                          event_source_ref=target_trigger_ref_str)
        xml = f'''<INTERNAL-TRIGGER-OCCURRED-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENT-SOURCE-REF DEST="INTERNAL-TRIGGERING-POINT">{target_trigger_ref_str}</EVENT-SOURCE-REF>
</INTERNAL-TRIGGER-OCCURRED-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InternalTriggerOccurredEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InternalTriggerOccurredEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')


class TestSwcModeManagerErrorEvent(unittest.TestCase):

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwcModeManagerErrorEvent('MyName')
        xml = '''<SWC-MODE-MANAGER-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</SWC-MODE-MANAGER-ERROR-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeManagerErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeManagerErrorEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_mode_group_from_element(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        mode_instance = ar_element.PModeGroupInAtomicSwcInstanceRef(
            context_port_ref=context_port,
            target_mode_group_ref=context_mode_decl_group_ref_str)
        element = ar_element.SwcModeManagerErrorEvent('MyName',
                                                      mode_group=mode_instance)
        long_tag = "TARGET-MODE-GROUP-REF"
        xml = f'''<SWC-MODE-MANAGER-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <MODE-GROUP-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <{long_tag} DEST="MODE-DECLARATION-GROUP-PROTOTYPE">{context_mode_decl_group_ref_str}</{long_tag}>
  </MODE-GROUP-IREF>
</SWC-MODE-MANAGER-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeManagerErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeManagerErrorEvent)
        mode_group: ar_element.PModeGroupInAtomicSwcInstanceRef = elem.mode_group
        self.assertEqual(str(mode_group.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode_group.target_mode_group_ref), context_mode_decl_group_ref_str)

    def test_mode_group_using_convenience_method(self):
        start_on_event_ref_str = "/ComponentTypes/MyComponent/InternalBehavior/MyRunnable"
        context_port_ref_str = "/ComponentTypes/MyComponent/BswM_Mode"
        context_mode_decl_group_ref_str = "/PortInterfaces/BswM_ModeSwitchInterface/BswM_Mode"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        element = ar_element.SwcModeManagerErrorEvent.make('MyName',
                                                           start_on_event_ref_str,
                                                           context_port,
                                                           context_mode_decl_group_ref_str)
        long_tag = "TARGET-MODE-GROUP-REF"
        xml = f'''<SWC-MODE-MANAGER-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <START-ON-EVENT-REF DEST="RUNNABLE-ENTITY">{start_on_event_ref_str}</START-ON-EVENT-REF>
  <MODE-GROUP-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <{long_tag} DEST="MODE-DECLARATION-GROUP-PROTOTYPE">{context_mode_decl_group_ref_str}</{long_tag}>
  </MODE-GROUP-IREF>
</SWC-MODE-MANAGER-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcModeManagerErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcModeManagerErrorEvent)
        self.assertEqual(str(elem.start_on_event_ref), start_on_event_ref_str)
        mode_group: ar_element.PModeGroupInAtomicSwcInstanceRef = elem.mode_group
        self.assertEqual(str(mode_group.context_port_ref), context_port_ref_str)
        self.assertEqual(str(mode_group.target_mode_group_ref), context_mode_decl_group_ref_str)


class TestTransformerHardErrorEvent(unittest.TestCase):
    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.TransformerHardErrorEvent('MyName')
        xml = '''<TRANSFORMER-HARD-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
</TRANSFORMER-HARD-ERROR-EVENT>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TransformerHardErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TransformerHardErrorEvent)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    def test_operation(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/StoredData"
        target_operation_ref_str = "/PortInterfaces/PortInterfaceName/OperationName"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        target_operation = ar_element.ClientServerOperationRef(target_operation_ref_str)
        operation = ar_element.POperationInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                                target_provided_operation_ref=target_operation)
        element = ar_element.TransformerHardErrorEvent('MyName',
                                                       operation=operation)
        dest_str = "CLIENT-SERVER-OPERATION"
        xml = f'''<TRANSFORMER-HARD-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <OPERATION-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <TARGET-PROVIDED-OPERATION-REF DEST="{dest_str}">{target_operation_ref_str}</TARGET-PROVIDED-OPERATION-REF>
  </OPERATION-IREF>
</TRANSFORMER-HARD-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TransformerHardErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TransformerHardErrorEvent)
        inner: ar_element.POperationInAtomicSwcInstanceRef = elem.operation
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_provided_operation_ref), target_operation_ref_str)

    def test_required_trigger(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/MyPort"
        target_trigger_ref_str = "/Triggers/MyTrigger"
        context_port = ar_element.PortPrototypeRef(context_port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        target_trigger = ar_element.TriggerRef(target_trigger_ref_str)
        trigger = ar_element.RTriggerInAtomicSwcInstanceRef(context_port_ref=context_port,
                                                            target_trigger_ref=target_trigger)
        element = ar_element.TransformerHardErrorEvent('MyName',
                                                       required_trigger=trigger)
        xml = f'''<TRANSFORMER-HARD-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <REQUIRED-TRIGGER-IREF>
    <CONTEXT-R-PORT-REF DEST="R-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-R-PORT-REF>
    <TARGET-TRIGGER-REF DEST="TRIGGER">{target_trigger_ref_str}</TARGET-TRIGGER-REF>
  </REQUIRED-TRIGGER-IREF>
</TRANSFORMER-HARD-ERROR-EVENT>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.TransformerHardErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TransformerHardErrorEvent)
        inner: ar_element.RTriggerInAtomicSwcInstanceRef = elem.required_trigger
        self.assertEqual(str(inner.context_port_ref), context_port_ref_str)
        self.assertEqual(str(inner.target_trigger_ref), target_trigger_ref_str)

    def test_trigger(self):
        context_port_ref_str = "/ComponentTypes/MyComponent/MyPort"
        target_trigger_ref_str = "/Triggers/MyTrigger"
        xml = f'''<TRANSFORMER-HARD-ERROR-EVENT>
  <SHORT-NAME>MyName</SHORT-NAME>
  <TRIGGER-IREF>
    <CONTEXT-P-PORT-REF DEST="P-PORT-PROTOTYPE">{context_port_ref_str}</CONTEXT-P-PORT-REF>
    <TARGET-TRIGGER-REF DEST="TRIGGER">{target_trigger_ref_str}</TARGET-TRIGGER-REF>
  </TRIGGER-IREF>
</TRANSFORMER-HARD-ERROR-EVENT>'''
        reader = autosar.xml.Reader()
        elem: ar_element.TransformerHardErrorEvent = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.TransformerHardErrorEvent)
        self.assertEqual(elem.name, 'MyName')


class TestPortDefinedArgumentValue(unittest.TestCase):
    def test_empty(self):
        element = ar_element.PortDefinedArgumentValue()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<PORT-DEFINED-ARGUMENT-VALUE/>')
        reader = autosar.xml.Reader()
        elem: ar_element.PortDefinedArgumentValue = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.PortDefinedArgumentValue)

    def test_value(self):
        value = ar_element.NumericalValueSpecification(value=10)
        element = ar_element.PortDefinedArgumentValue(value=value)
        writer = autosar.xml.Writer()
        xml = '''<PORT-DEFINED-ARGUMENT-VALUE>
  <VALUE>
    <NUMERICAL-VALUE-SPECIFICATION>
      <VALUE>10</VALUE>
    </NUMERICAL-VALUE-SPECIFICATION>
  </VALUE>
</PORT-DEFINED-ARGUMENT-VALUE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortDefinedArgumentValue = reader.read_str_elem(xml)
        self.assertIsInstance(elem.value, ar_element.NumericalValueSpecification)
        self.assertEqual(elem.value.value, 10)

    def test_value_type(self):
        ref_str = "/DataTypes/TypeName"
        impl_type_ref = ar_element.ImplementationDataTypeRef(ref_str)
        element = ar_element.PortDefinedArgumentValue(value_type=impl_type_ref)
        writer = autosar.xml.Writer()
        xml = f'''<PORT-DEFINED-ARGUMENT-VALUE>
  <VALUE-TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">{ref_str}</VALUE-TYPE-TREF>
</PORT-DEFINED-ARGUMENT-VALUE>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortDefinedArgumentValue = reader.read_str_elem(xml)
        self.assertIsInstance(elem.value_type, ar_element.ImplementationDataTypeRef)
        self.assertEqual(str(elem.value_type), ref_str)


class TestCommunicationBufferLocking(unittest.TestCase):
    def test_empty(self):
        element = ar_element.CommunicationBufferLocking()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<COMMUNICATION-BUFFER-LOCKING/>')
        reader = autosar.xml.Reader()
        elem: ar_element.CommunicationBufferLocking = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.CommunicationBufferLocking)

    def test_support_buffer_locking(self):
        buffer_locking = ar_enum.SupportBufferLocking.SUPPORTS_BUFFER_LOCKING
        element = ar_element.CommunicationBufferLocking(support_buffer_locking=buffer_locking)
        writer = autosar.xml.Writer()
        xml = '''<COMMUNICATION-BUFFER-LOCKING>
  <SUPPORT-BUFFER-LOCKING>SUPPORTS-BUFFER-LOCKING</SUPPORT-BUFFER-LOCKING>
</COMMUNICATION-BUFFER-LOCKING>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.CommunicationBufferLocking = reader.read_str_elem(xml)
        self.assertEqual(elem.support_buffer_locking, ar_enum.SupportBufferLocking.SUPPORTS_BUFFER_LOCKING)


class TestPortApiOption(unittest.TestCase):
    def test_empty(self):
        element = ar_element.PortApiOption()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<PORT-API-OPTION/>')
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.PortApiOption)

    def test_enable_take_address(self):
        element = ar_element.PortApiOption(enable_take_address=True)
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <ENABLE-TAKE-ADDRESS>true</ENABLE-TAKE-ADDRESS>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertTrue(elem.enable_take_address)

    def test_error_handling(self):
        error_handling = ar_enum.DataTransformationErrorHandling.TRANSFORMER_ERROR_HANDLING
        element = ar_element.PortApiOption(error_handling=error_handling)
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <ERROR-HANDLING>TRANSFORMER-ERROR-HANDLING</ERROR-HANDLING>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(elem.error_handling, error_handling)

    def test_indirect_handling(self):
        element = ar_element.PortApiOption(indirect_api=True)
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <INDIRECT-API>true</INDIRECT-API>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertTrue(elem.indirect_api)

    def test_port_arg_value_from_single_element(self):
        value = ar_element.NumericalValueSpecification(value=0)
        type_ref_str = "/DataTypes/TypeName"
        port_arg_value = ar_element.PortDefinedArgumentValue(value=value, value_type=type_ref_str)
        element = ar_element.PortApiOption(port_arg_values=port_arg_value)
        writer = autosar.xml.Writer()
        xml = f'''<PORT-API-OPTION>
  <PORT-ARG-VALUES>
    <PORT-DEFINED-ARGUMENT-VALUE>
      <VALUE>
        <NUMERICAL-VALUE-SPECIFICATION>
          <VALUE>0</VALUE>
        </NUMERICAL-VALUE-SPECIFICATION>
      </VALUE>
      <VALUE-TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">{type_ref_str}</VALUE-TYPE-TREF>
    </PORT-DEFINED-ARGUMENT-VALUE>
  </PORT-ARG-VALUES>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(len(elem.port_arg_values), 1)
        child: ar_element.PortDefinedArgumentValue = elem.port_arg_values[0]
        self.assertEqual(child.value.value, 0)
        self.assertEqual(str(child.value_type), type_ref_str)

    def test_port_arg_value_from_list(self):
        value1 = ar_element.NumericalValueSpecification(value=1)
        type_ref_str1 = "/DataTypes/TypeName1"
        value2 = ar_element.NumericalValueSpecification(value=2)
        type_ref_str2 = "/DataTypes/TypeName2"
        port_arg_values = [
            ar_element.PortDefinedArgumentValue(value=value1, value_type=type_ref_str1),
            ar_element.PortDefinedArgumentValue(value=value2, value_type=type_ref_str2),
        ]
        element = ar_element.PortApiOption(port_arg_values=port_arg_values)
        writer = autosar.xml.Writer()
        xml = f'''<PORT-API-OPTION>
  <PORT-ARG-VALUES>
    <PORT-DEFINED-ARGUMENT-VALUE>
      <VALUE>
        <NUMERICAL-VALUE-SPECIFICATION>
          <VALUE>1</VALUE>
        </NUMERICAL-VALUE-SPECIFICATION>
      </VALUE>
      <VALUE-TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">{type_ref_str1}</VALUE-TYPE-TREF>
    </PORT-DEFINED-ARGUMENT-VALUE>
    <PORT-DEFINED-ARGUMENT-VALUE>
      <VALUE>
        <NUMERICAL-VALUE-SPECIFICATION>
          <VALUE>2</VALUE>
        </NUMERICAL-VALUE-SPECIFICATION>
      </VALUE>
      <VALUE-TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">{type_ref_str2}</VALUE-TYPE-TREF>
    </PORT-DEFINED-ARGUMENT-VALUE>
  </PORT-ARG-VALUES>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(len(elem.port_arg_values), 2)
        child: ar_element.PortDefinedArgumentValue = elem.port_arg_values[0]
        self.assertEqual(child.value.value, 1)
        self.assertEqual(str(child.value_type), type_ref_str1)
        child = elem.port_arg_values[1]
        self.assertEqual(child.value.value, 2)
        self.assertEqual(str(child.value_type), type_ref_str2)

    def test_port(self):
        port_ref_str = "/ComponentTypes/ComponentName/PortName"
        port = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        element = ar_element.PortApiOption(port_ref=port)
        writer = autosar.xml.Writer()
        xml = f'''<PORT-API-OPTION>
  <PORT-REF DEST="R-PORT-PROTOTYPE">{port_ref_str}</PORT-REF>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(str(elem.port_ref), port_ref_str)

    def test_supported_features_from_single_element(self):
        supported_feature = ar_element.CommunicationBufferLocking(
            ar_enum.SupportBufferLocking.DOES_NOT_SUPPORT_BUFFER_LOCKING)
        element = ar_element.PortApiOption(supported_features=supported_feature)
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <SUPPORTED-FEATURES>
    <COMMUNICATION-BUFFER-LOCKING>
      <SUPPORT-BUFFER-LOCKING>DOES-NOT-SUPPORT-BUFFER-LOCKING</SUPPORT-BUFFER-LOCKING>
    </COMMUNICATION-BUFFER-LOCKING>
  </SUPPORTED-FEATURES>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(len(elem.supported_features), 1)
        child: ar_element.CommunicationBufferLocking = elem.supported_features[0]
        self.assertEqual(child.support_buffer_locking, ar_enum.SupportBufferLocking.DOES_NOT_SUPPORT_BUFFER_LOCKING)

    def test_supported_features_from_list(self):
        supported_feature = ar_element.CommunicationBufferLocking(
            ar_enum.SupportBufferLocking.DOES_NOT_SUPPORT_BUFFER_LOCKING)
        element = ar_element.PortApiOption(supported_features=[supported_feature])
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <SUPPORTED-FEATURES>
    <COMMUNICATION-BUFFER-LOCKING>
      <SUPPORT-BUFFER-LOCKING>DOES-NOT-SUPPORT-BUFFER-LOCKING</SUPPORT-BUFFER-LOCKING>
    </COMMUNICATION-BUFFER-LOCKING>
  </SUPPORTED-FEATURES>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(len(elem.supported_features), 1)
        child: ar_element.CommunicationBufferLocking = elem.supported_features[0]
        self.assertEqual(child.support_buffer_locking, ar_enum.SupportBufferLocking.DOES_NOT_SUPPORT_BUFFER_LOCKING)

    def test_transformer_status_forwarding(self):
        status_forwarding = ar_enum.DataTransformationStatusForwarding.NO_TRANSFORMER_STATUS_FORWARDING
        element = ar_element.PortApiOption(transformer_status_forwarding=status_forwarding)
        writer = autosar.xml.Writer()
        xml = '''<PORT-API-OPTION>
  <TRANSFORMER-STATUS-FORWARDING>NO-TRANSFORMER-STATUS-FORWARDING</TRANSFORMER-STATUS-FORWARDING>
</PORT-API-OPTION>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PortApiOption = reader.read_str_elem(xml)
        self.assertEqual(elem.transformer_status_forwarding, status_forwarding)


class TestIncludedDataTypeSet(unittest.TestCase):

    def test_empty(self):
        element = ar_element.IncludedDataTypeSet()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<INCLUDED-DATA-TYPE-SET/>')
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedDataTypeSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedDataTypeSet)
        self.assertEqual(elem.data_type, [])
        self.assertIsNone(elem.literal_prefix)

    def test_literal_prefix(self):
        element = ar_element.IncludedDataTypeSet(literal_prefix="Prefix_")
        writer = autosar.xml.Writer()
        xml = '''<INCLUDED-DATA-TYPE-SET>
  <LITERAL-PREFIX>Prefix_</LITERAL-PREFIX>
</INCLUDED-DATA-TYPE-SET>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedDataTypeSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedDataTypeSet)
        self.assertEqual(elem.literal_prefix, "Prefix_")

    def test_data_type_from_str(self):
        element = ar_element.IncludedDataTypeSet(data_type="/DataTypes/MyType", literal_prefix="Prefix_")
        xml = '''<INCLUDED-DATA-TYPE-SET>
  <DATA-TYPE-REFS>
    <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/MyType</DATA-TYPE-REF>
  </DATA-TYPE-REFS>
  <LITERAL-PREFIX>Prefix_</LITERAL-PREFIX>
</INCLUDED-DATA-TYPE-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedDataTypeSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedDataTypeSet)
        self.assertEqual(len(elem.data_type), 1)
        self.assertIsInstance(elem.data_type[0], ar_element.AutosarDataTypeRef)
        self.assertEqual(str(elem.data_type[0]), "/DataTypes/MyType")
        self.assertEqual(elem.literal_prefix, "Prefix_")

    def test_data_type_from_list(self):
        ref1 = ar_element.AutosarDataTypeRef("/DataTypes/Type1", ar_enum.IdentifiableSubTypes.AUTOSAR_DATA_TYPE)
        ref2 = "/DataTypes/Type2"
        element = ar_element.IncludedDataTypeSet(data_type=[ref1, ref2])
        xml = '''<INCLUDED-DATA-TYPE-SET>
  <DATA-TYPE-REFS>
    <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/Type1</DATA-TYPE-REF>
    <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/Type2</DATA-TYPE-REF>
  </DATA-TYPE-REFS>
</INCLUDED-DATA-TYPE-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedDataTypeSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedDataTypeSet)
        self.assertEqual(len(elem.data_type), 2)
        self.assertEqual(str(elem.data_type[0]), "/DataTypes/Type1")
        self.assertEqual(str(elem.data_type[1]), "/DataTypes/Type2")

    def test_append(self):
        element = ar_element.IncludedDataTypeSet()
        element.append("/DataTypes/Type1")
        element.append(ar_element.AutosarDataTypeRef("/DataTypes/Type2",
                                                     ar_enum.IdentifiableSubTypes.AUTOSAR_DATA_TYPE))
        self.assertEqual(len(element.data_type), 2)
        with self.assertRaises(ar_except.ElementTypeError):
            element.append(123)

    def test_invalid_types(self):
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.IncludedDataTypeSet(literal_prefix=123)
        with self.assertRaises(TypeError):
            ar_element.IncludedDataTypeSet(data_type=123)


class TestIncludedModeDeclarationGroupSet(unittest.TestCase):

    def test_empty(self):
        element = ar_element.IncludedModeDeclarationGroupSet()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<INCLUDED-MODE-DECLARATION-GROUP-SET/>')
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedModeDeclarationGroupSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(elem.mode_declaration_group, [])
        self.assertIsNone(elem.prefix)

    def test_prefix(self):
        element = ar_element.IncludedModeDeclarationGroupSet(prefix="Prefix_")
        writer = autosar.xml.Writer()
        xml = '''<INCLUDED-MODE-DECLARATION-GROUP-SET>
  <PREFIX>Prefix_</PREFIX>
</INCLUDED-MODE-DECLARATION-GROUP-SET>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedModeDeclarationGroupSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(elem.prefix, "Prefix_")

    def test_mode_declaration_group_from_str(self):
        element = ar_element.IncludedModeDeclarationGroupSet(
            mode_declaration_group="/ModeDeclarations/MyModes", prefix="Prefix_")
        xml = '''<INCLUDED-MODE-DECLARATION-GROUP-SET>
  <MODE-DECLARATION-GROUP-REFS>
    <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/MyModes</MODE-DECLARATION-GROUP-REF>
  </MODE-DECLARATION-GROUP-REFS>
  <PREFIX>Prefix_</PREFIX>
</INCLUDED-MODE-DECLARATION-GROUP-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedModeDeclarationGroupSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(len(elem.mode_declaration_group), 1)
        self.assertIsInstance(elem.mode_declaration_group[0], ar_element.ModeDeclarationGroupRef)
        self.assertEqual(str(elem.mode_declaration_group[0]), "/ModeDeclarations/MyModes")
        self.assertEqual(elem.prefix, "Prefix_")

    def test_mode_declaration_group_from_list(self):
        ref1 = ar_element.ModeDeclarationGroupRef("/ModeDeclarations/Mode1")
        ref2 = "/ModeDeclarations/Mode2"
        element = ar_element.IncludedModeDeclarationGroupSet(mode_declaration_group=[ref1, ref2])
        xml = '''<INCLUDED-MODE-DECLARATION-GROUP-SET>
  <MODE-DECLARATION-GROUP-REFS>
    <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/Mode1</MODE-DECLARATION-GROUP-REF>
    <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/Mode2</MODE-DECLARATION-GROUP-REF>
  </MODE-DECLARATION-GROUP-REFS>
</INCLUDED-MODE-DECLARATION-GROUP-SET>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.IncludedModeDeclarationGroupSet = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(len(elem.mode_declaration_group), 2)
        self.assertEqual(str(elem.mode_declaration_group[0]), "/ModeDeclarations/Mode1")
        self.assertEqual(str(elem.mode_declaration_group[1]), "/ModeDeclarations/Mode2")

    def test_append(self):
        element = ar_element.IncludedModeDeclarationGroupSet()
        element.append("/ModeDeclarations/Mode1")
        element.append(ar_element.ModeDeclarationGroupRef("/ModeDeclarations/Mode2"))
        self.assertEqual(len(element.mode_declaration_group), 2)
        with self.assertRaises(ar_except.ElementTypeError):
            element.append(123)

    def test_invalid_types(self):
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.IncludedModeDeclarationGroupSet(prefix=123)
        with self.assertRaises(TypeError):
            ar_element.IncludedModeDeclarationGroupSet(mode_declaration_group=123)


class TestInstantiationDataDefProps(unittest.TestCase):

    def test_empty(self):
        element = ar_element.InstantiationDataDefProps()
        writer = autosar.xml.Writer()
        xml = writer.write_str_elem(element)
        self.assertEqual(xml, '<INSTANTIATION-DATA-DEF-PROPS/>')
        reader = autosar.xml.Reader()
        elem: ar_element.InstantiationDataDefProps = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InstantiationDataDefProps)
        self.assertIsNone(elem.parameter_instance)
        self.assertIsNone(elem.sw_data_def_props)
        self.assertIsNone(elem.variable_instance)

    def test_parameter_instance(self):
        param_iref = ar_element.ParameterInAtomicSwcTypeInstanceRef(
            port_prototype_ref=ar_element.PortPrototypeRef("/Port1", ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE))
        param_ref = ar_element.AutosarParameterRef(autosar_parameter=param_iref)
        element = ar_element.InstantiationDataDefProps(parameter_instance=param_ref)
        xml = '''<INSTANTIATION-DATA-DEF-PROPS>
  <PARAMETER-INSTANCE>
    <AUTOSAR-PARAMETER-IREF>
      <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">/Port1</PORT-PROTOTYPE-REF>
    </AUTOSAR-PARAMETER-IREF>
  </PARAMETER-INSTANCE>
</INSTANTIATION-DATA-DEF-PROPS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InstantiationDataDefProps = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InstantiationDataDefProps)
        self.assertIsNotNone(elem.parameter_instance)
        self.assertIsNotNone(elem.parameter_instance.autosar_parameter)
        self.assertEqual(str(elem.parameter_instance.autosar_parameter.port_prototype_ref), "/Port1")

    def test_sw_data_def_props(self):
        sw_props = ar_element.SwDataDefProps(
            ar_element.SwDataDefPropsConditional(calibration_access=ar_enum.SwCalibrationAccess.READ_ONLY))
        element = ar_element.InstantiationDataDefProps(sw_data_def_props=sw_props)
        xml = '''<INSTANTIATION-DATA-DEF-PROPS>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-CALIBRATION-ACCESS>READ-ONLY</SW-CALIBRATION-ACCESS>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
</INSTANTIATION-DATA-DEF-PROPS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InstantiationDataDefProps = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InstantiationDataDefProps)
        self.assertIsNotNone(elem.sw_data_def_props)
        self.assertEqual(elem.sw_data_def_props.variants[0].calibration_access, ar_enum.SwCalibrationAccess.READ_ONLY)

    def test_variable_instance(self):
        var_iref = ar_element.VariableInAtomicSWCTypeInstanceRef(
            port_prototype_ref=ar_element.PortPrototypeRef("/Port1", ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE))
        var_ref = ar_element.AutosarVariableRef(ar_variable_iref=var_iref)
        element = ar_element.InstantiationDataDefProps(variable_instance=var_ref)
        xml = '''<INSTANTIATION-DATA-DEF-PROPS>
  <VARIABLE-INSTANCE>
    <AUTOSAR-VARIABLE-IREF>
      <PORT-PROTOTYPE-REF DEST="R-PORT-PROTOTYPE">/Port1</PORT-PROTOTYPE-REF>
    </AUTOSAR-VARIABLE-IREF>
  </VARIABLE-INSTANCE>
</INSTANTIATION-DATA-DEF-PROPS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InstantiationDataDefProps = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InstantiationDataDefProps)
        self.assertIsNotNone(elem.variable_instance)
        self.assertIsNotNone(elem.variable_instance.ar_variable_iref)
        self.assertEqual(str(elem.variable_instance.ar_variable_iref.port_prototype_ref), "/Port1")

    def test_all_properties(self):
        param_ref = ar_element.AutosarParameterRef(
            local_parameter_ref=ar_element.DataPrototypeRef(
                "/Data1", ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE))
        sw_props = ar_element.SwDataDefPropsConditional(calibration_access=ar_enum.SwCalibrationAccess.READ_ONLY)
        var_ref = ar_element.AutosarVariableRef(
            local_variable_ref=ar_element.VariableDataPrototypeRef("/Var1"))
        element = ar_element.InstantiationDataDefProps(
            parameter_instance=param_ref,
            sw_data_def_props=sw_props,
            variable_instance=var_ref)
        xml = '''<INSTANTIATION-DATA-DEF-PROPS>
  <PARAMETER-INSTANCE>
    <LOCAL-PARAMETER-REF DEST="PARAMETER-DATA-PROTOTYPE">/Data1</LOCAL-PARAMETER-REF>
  </PARAMETER-INSTANCE>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-CALIBRATION-ACCESS>READ-ONLY</SW-CALIBRATION-ACCESS>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
  <VARIABLE-INSTANCE>
    <LOCAL-VARIABLE-REF DEST="VARIABLE-DATA-PROTOTYPE">/Var1</LOCAL-VARIABLE-REF>
  </VARIABLE-INSTANCE>
</INSTANTIATION-DATA-DEF-PROPS>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.InstantiationDataDefProps = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.InstantiationDataDefProps)
        self.assertEqual(str(elem.parameter_instance.local_parameter_ref), "/Data1")
        self.assertEqual(elem.sw_data_def_props.variants[0].calibration_access, ar_enum.SwCalibrationAccess.READ_ONLY)
        self.assertEqual(str(elem.variable_instance.local_variable_ref), "/Var1")

    def test_invalid_types(self):
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.InstantiationDataDefProps(parameter_instance="invalid")
        with self.assertRaises(TypeError):
            ar_element.InstantiationDataDefProps(sw_data_def_props="invalid")
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.InstantiationDataDefProps(variable_instance="invalid")


class TestPerInstanceMemory(unittest.TestCase):

    def test_empty(self):
        element = ar_element.PerInstanceMemory("Pim1")
        xml = '''<PER-INSTANCE-MEMORY>
  <SHORT-NAME>Pim1</SHORT-NAME>
</PER-INSTANCE-MEMORY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PerInstanceMemory = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.PerInstanceMemory)
        self.assertEqual(elem.name, "Pim1")
        self.assertIsNone(elem.init_value)
        self.assertIsNone(elem.sw_data_def_props)
        self.assertIsNone(elem.type)
        self.assertIsNone(elem.type_definition)

    def test_full(self):
        props = ar_element.SwDataDefPropsConditional(sw_addr_method_ref="/Mode/SwAddrMethod")
        element = ar_element.PerInstanceMemory("Pim1",
                                               init_value="0",
                                               sw_data_def_props=props,
                                               type="uint32",
                                               type_definition="typedef uint32 my_uint32;")
        xml = '''<PER-INSTANCE-MEMORY>
  <SHORT-NAME>Pim1</SHORT-NAME>
  <INIT-VALUE>0</INIT-VALUE>
  <SW-DATA-DEF-PROPS>
    <SW-DATA-DEF-PROPS-VARIANTS>
      <SW-DATA-DEF-PROPS-CONDITIONAL>
        <SW-ADDR-METHOD-REF DEST="SW-ADDR-METHOD">/Mode/SwAddrMethod</SW-ADDR-METHOD-REF>
      </SW-DATA-DEF-PROPS-CONDITIONAL>
    </SW-DATA-DEF-PROPS-VARIANTS>
  </SW-DATA-DEF-PROPS>
  <TYPE>uint32</TYPE>
  <TYPE-DEFINITION>typedef uint32 my_uint32;</TYPE-DEFINITION>
</PER-INSTANCE-MEMORY>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.PerInstanceMemory = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.PerInstanceMemory)
        self.assertEqual(elem.name, "Pim1")
        self.assertEqual(elem.init_value, "0")
        self.assertIsInstance(elem.sw_data_def_props, ar_element.SwDataDefProps)
        self.assertEqual(str(elem.sw_data_def_props[0].sw_addr_method_ref), "/Mode/SwAddrMethod")
        self.assertEqual(elem.type, "uint32")
        self.assertEqual(elem.type_definition, "typedef uint32 my_uint32;")

    def test_invalid_types(self):
        with self.assertRaises(TypeError):
            ar_element.PerInstanceMemory("Pim1", sw_data_def_props=123)
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.PerInstanceMemory("Pim1", init_value=123)
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.PerInstanceMemory("Pim1", type=123)
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.PerInstanceMemory("Pim1", type_definition=123)


class TestInternalBehavior(unittest.TestCase):
    """
    Use SwcInternalBehavior as test class since InternalBehavior is abstract.
    """

    def test_constant_memory_from_element(self):
        param = ar_element.ParameterDataPrototype("MyConstantMemory")
        element = ar_element.SwcInternalBehavior("MyName", constant_memory=param)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CONSTANT-MEMORYS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>MyConstantMemory</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </CONSTANT-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.constant_memory), 1)
        param_elem = elem.constant_memory[0]
        self.assertIsInstance(param_elem, ar_element.ParameterDataPrototype)
        self.assertEqual(param_elem.name, "MyConstantMemory")
        self.assertIs(param_elem.parent, elem)

    def test_constant_memory_from_list(self):
        param1 = ar_element.ParameterDataPrototype("Const1")
        param2 = ar_element.ParameterDataPrototype("Const2")
        element = ar_element.SwcInternalBehavior("MyName", constant_memory=[param1, param2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CONSTANT-MEMORYS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>Const1</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>Const2</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </CONSTANT-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.constant_memory), 2)
        self.assertEqual(elem.constant_memory[0].name, "Const1")
        self.assertEqual(elem.constant_memory[1].name, "Const2")
        self.assertIs(elem.constant_memory[0].parent, elem)
        self.assertIs(elem.constant_memory[1].parent, elem)

    def test_create_constant_memory(self):
        element = ar_element.SwcInternalBehavior("MyName")
        param = element.create_constant_memory("MyConstant")
        self.assertIsInstance(param, ar_element.ParameterDataPrototype)
        self.assertEqual(param.name, "MyConstant")
        self.assertIs(param.parent, element)
        self.assertEqual(len(element.constant_memory), 1)
        self.assertIs(element.constant_memory[0], param)

    def test_append_constant_memory_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_constant_memory("InvalidType")

    def test_append_data_type_mapping_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_data_type_mapping(123)

    def test_append_exclusive_area_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_exclusive_area("NotAnExclusiveArea")

    def test_append_exclusive_area_nesting_order_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_exclusive_area_nesting_order("NotAnOrder")

    def test_exclusive_area_nesting_orders_from_element(self):
        order = ar_element.ExclusiveAreaNestingOrder("Order1", exclusive_area="/Swc/Area1")
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area_nesting_order=order)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-NESTING-ORDERS>
    <EXCLUSIVE-AREA-NESTING-ORDER>
      <SHORT-NAME>Order1</SHORT-NAME>
      <EXCLUSIVE-AREA-REFS>
        <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">/Swc/Area1</EXCLUSIVE-AREA-REF>
      </EXCLUSIVE-AREA-REFS>
    </EXCLUSIVE-AREA-NESTING-ORDER>
  </EXCLUSIVE-AREA-NESTING-ORDERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area_nesting_order), 1)
        order_elem = elem.exclusive_area_nesting_order[0]
        self.assertIsInstance(order_elem, ar_element.ExclusiveAreaNestingOrder)
        self.assertEqual(order_elem.name, "Order1")
        self.assertIs(order_elem.parent, elem)

    def test_exclusive_area_nesting_orders_from_list(self):
        order1 = ar_element.ExclusiveAreaNestingOrder("Order1")
        order2 = ar_element.ExclusiveAreaNestingOrder("Order2")
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area_nesting_order=[order1, order2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-NESTING-ORDERS>
    <EXCLUSIVE-AREA-NESTING-ORDER>
      <SHORT-NAME>Order1</SHORT-NAME>
    </EXCLUSIVE-AREA-NESTING-ORDER>
    <EXCLUSIVE-AREA-NESTING-ORDER>
      <SHORT-NAME>Order2</SHORT-NAME>
    </EXCLUSIVE-AREA-NESTING-ORDER>
  </EXCLUSIVE-AREA-NESTING-ORDERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area_nesting_order), 2)
        self.assertEqual(elem.exclusive_area_nesting_order[0].name, "Order1")
        self.assertEqual(elem.exclusive_area_nesting_order[1].name, "Order2")
        self.assertIs(elem.exclusive_area_nesting_order[0].parent, elem)
        self.assertIs(elem.exclusive_area_nesting_order[1].parent, elem)

    def test_create_exclusive_area_nesting_order(self):
        element = ar_element.SwcInternalBehavior("MyName")
        order = element.create_exclusive_area_nesting_order("Order1", exclusive_area="/Swc/Area1")
        self.assertIsInstance(order, ar_element.ExclusiveAreaNestingOrder)
        self.assertEqual(order.name, "Order1")
        self.assertIs(order.parent, element)
        self.assertEqual(len(element.exclusive_area_nesting_order), 1)
        self.assertIs(element.exclusive_area_nesting_order[0], order)

    def test_static_memory_from_element(self):
        var = ar_element.VariableDataPrototype("MyStaticMemory")
        element = ar_element.SwcInternalBehavior("MyName", static_memory=var)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <STATIC-MEMORYS>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>MyStaticMemory</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </STATIC-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.static_memory), 1)
        var_elem = elem.static_memory[0]
        self.assertIsInstance(var_elem, ar_element.VariableDataPrototype)
        self.assertEqual(var_elem.name, "MyStaticMemory")
        self.assertIs(var_elem.parent, elem)

    def test_static_memory_from_list(self):
        var1 = ar_element.VariableDataPrototype("Static1")
        var2 = ar_element.VariableDataPrototype("Static2")
        element = ar_element.SwcInternalBehavior("MyName", static_memory=[var1, var2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <STATIC-MEMORYS>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Static1</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Static2</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </STATIC-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.static_memory), 2)
        self.assertEqual(elem.static_memory[0].name, "Static1")
        self.assertEqual(elem.static_memory[1].name, "Static2")
        self.assertIs(elem.static_memory[0].parent, elem)
        self.assertIs(elem.static_memory[1].parent, elem)

    def test_create_static_memory(self):
        element = ar_element.SwcInternalBehavior("MyName")
        var = element.create_static_memory("MyStatic")
        self.assertIsInstance(var, ar_element.VariableDataPrototype)
        self.assertEqual(var.name, "MyStatic")
        self.assertIs(var.parent, element)
        self.assertEqual(len(element.static_memory), 1)
        self.assertIs(element.static_memory[0], var)

    def test_append_static_memory_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_static_memory("InvalidType")

    def test_ar_typed_per_instance_memory_from_element(self):
        var = ar_element.VariableDataPrototype("MyPim")
        element = ar_element.SwcInternalBehavior("MyName", ar_typed_per_instance_memory=var)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <AR-TYPED-PER-INSTANCE-MEMORYS>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>MyPim</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </AR-TYPED-PER-INSTANCE-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.ar_typed_per_instance_memory), 1)
        var_elem = elem.ar_typed_per_instance_memory[0]
        self.assertIsInstance(var_elem, ar_element.VariableDataPrototype)
        self.assertEqual(var_elem.name, "MyPim")
        self.assertIs(var_elem.parent, elem)

    def test_ar_typed_per_instance_memory_from_list(self):
        var1 = ar_element.VariableDataPrototype("Pim1")
        var2 = ar_element.VariableDataPrototype("Pim2")
        element = ar_element.SwcInternalBehavior("MyName", ar_typed_per_instance_memory=[var1, var2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <AR-TYPED-PER-INSTANCE-MEMORYS>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Pim1</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Pim2</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </AR-TYPED-PER-INSTANCE-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.ar_typed_per_instance_memory), 2)
        self.assertEqual(elem.ar_typed_per_instance_memory[0].name, "Pim1")
        self.assertEqual(elem.ar_typed_per_instance_memory[1].name, "Pim2")
        self.assertIs(elem.ar_typed_per_instance_memory[0].parent, elem)
        self.assertIs(elem.ar_typed_per_instance_memory[1].parent, elem)

    def test_create_ar_typed_per_instance_memory(self):
        element = ar_element.SwcInternalBehavior("MyName")
        var = element.create_ar_typed_per_instance_memory("MyPim")
        self.assertIsInstance(var, ar_element.VariableDataPrototype)
        self.assertEqual(var.name, "MyPim")
        self.assertIs(var.parent, element)
        self.assertEqual(len(element.ar_typed_per_instance_memory), 1)
        self.assertIs(element.ar_typed_per_instance_memory[0], var)

    def test_append_ar_typed_per_instance_memory_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_ar_typed_per_instance_memory("InvalidType")

    def test_exclusive_area_policy_from_element(self):
        policy = ar_element.SwcExclusiveAreaPolicy(exclusive_area_ref="/Swc/Area1",
                                                   api_principle=ar_enum.ApiPrinciple.COMMON)
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area_policy=policy)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-POLICYS>
    <SWC-EXCLUSIVE-AREA-POLICY>
      <API-PRINCIPLE>COMMON</API-PRINCIPLE>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">/Swc/Area1</EXCLUSIVE-AREA-REF>
    </SWC-EXCLUSIVE-AREA-POLICY>
  </EXCLUSIVE-AREA-POLICYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area_policy), 1)
        policy_elem = elem.exclusive_area_policy[0]
        self.assertIsInstance(policy_elem, ar_element.SwcExclusiveAreaPolicy)
        self.assertEqual(policy_elem.api_principle, ar_enum.ApiPrinciple.COMMON)
        self.assertEqual(str(policy_elem.exclusive_area_ref), "/Swc/Area1")

    def test_exclusive_area_policy_from_list(self):
        policy1 = ar_element.SwcExclusiveAreaPolicy(exclusive_area_ref="/Swc/Area1",
                                                    api_principle=ar_enum.ApiPrinciple.COMMON)
        policy2 = ar_element.SwcExclusiveAreaPolicy(exclusive_area_ref="/Swc/Area2",
                                                    api_principle=ar_enum.ApiPrinciple.PER_EXECUTABLE)
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area_policy=[policy1, policy2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREA-POLICYS>
    <SWC-EXCLUSIVE-AREA-POLICY>
      <API-PRINCIPLE>COMMON</API-PRINCIPLE>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">/Swc/Area1</EXCLUSIVE-AREA-REF>
    </SWC-EXCLUSIVE-AREA-POLICY>
    <SWC-EXCLUSIVE-AREA-POLICY>
      <API-PRINCIPLE>PER-EXECUTABLE</API-PRINCIPLE>
      <EXCLUSIVE-AREA-REF DEST="EXCLUSIVE-AREA">/Swc/Area2</EXCLUSIVE-AREA-REF>
    </SWC-EXCLUSIVE-AREA-POLICY>
  </EXCLUSIVE-AREA-POLICYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area_policy), 2)
        self.assertEqual(elem.exclusive_area_policy[0].api_principle, ar_enum.ApiPrinciple.COMMON)
        self.assertEqual(elem.exclusive_area_policy[1].api_principle, ar_enum.ApiPrinciple.PER_EXECUTABLE)

    def test_create_exclusive_area_policy(self):
        element = ar_element.SwcInternalBehavior("MyName")
        policy = element.create_exclusive_area_policy(exclusive_area="/Swc/Area1",
                                                      api_principle=ar_enum.ApiPrinciple.COMMON)
        self.assertIsInstance(policy, ar_element.SwcExclusiveAreaPolicy)
        self.assertEqual(policy.api_principle, ar_enum.ApiPrinciple.COMMON)
        self.assertEqual(str(policy.exclusive_area_ref), "/Swc/Area1")
        self.assertEqual(len(element.exclusive_area_policy), 1)
        self.assertIs(element.exclusive_area_policy[0], policy)

    def test_append_exclusive_area_policy_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_exclusive_area_policy("InvalidType")

    def test_explicit_inter_runnable_variable_from_element(self):
        var = ar_element.VariableDataPrototype("MyVar")
        element = ar_element.SwcInternalBehavior("MyName", explicit_inter_runnable_variable=var)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXPLICIT-INTER-RUNNABLE-VARIABLES>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>MyVar</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </EXPLICIT-INTER-RUNNABLE-VARIABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.explicit_inter_runnable_variable), 1)
        var_elem = elem.explicit_inter_runnable_variable[0]
        self.assertIsInstance(var_elem, ar_element.VariableDataPrototype)
        self.assertEqual(var_elem.name, "MyVar")
        self.assertIs(var_elem.parent, elem)

    def test_explicit_inter_runnable_variable_from_list(self):
        var1 = ar_element.VariableDataPrototype("Var1")
        var2 = ar_element.VariableDataPrototype("Var2")
        element = ar_element.SwcInternalBehavior("MyName", explicit_inter_runnable_variable=[var1, var2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXPLICIT-INTER-RUNNABLE-VARIABLES>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Var1</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Var2</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </EXPLICIT-INTER-RUNNABLE-VARIABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.explicit_inter_runnable_variable), 2)
        self.assertEqual(elem.explicit_inter_runnable_variable[0].name, "Var1")
        self.assertEqual(elem.explicit_inter_runnable_variable[1].name, "Var2")
        self.assertIs(elem.explicit_inter_runnable_variable[0].parent, elem)
        self.assertIs(elem.explicit_inter_runnable_variable[1].parent, elem)

    def test_create_explicit_inter_runnable_variable(self):
        element = ar_element.SwcInternalBehavior("MyName")
        var = element.create_explicit_inter_runnable_variable("MyVar")
        self.assertIsInstance(var, ar_element.VariableDataPrototype)
        self.assertEqual(var.name, "MyVar")
        self.assertIs(var.parent, element)
        self.assertEqual(len(element.explicit_inter_runnable_variable), 1)
        self.assertIs(element.explicit_inter_runnable_variable[0], var)

    def test_append_explicit_inter_runnable_variable_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_explicit_inter_runnable_variable("InvalidType")

    def test_handle_termination_and_restart_can_be_restarted(self):
        element = ar_element.SwcInternalBehavior(
            "MyName",
            handle_termination_and_restart=ar_enum.HandleTerminationAndRestart.CAN_BE_TERMINATED_AND_RESTARTED)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <HANDLE-TERMINATION-AND-RESTART>CAN-BE-TERMINATED-AND-RESTARTED</HANDLE-TERMINATION-AND-RESTART>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(elem.handle_termination_and_restart,
                         ar_enum.HandleTerminationAndRestart.CAN_BE_TERMINATED_AND_RESTARTED)

    def test_handle_termination_and_restart_can_be_terminated(self):
        element = ar_element.SwcInternalBehavior(
            "MyName",
            handle_termination_and_restart=ar_enum.HandleTerminationAndRestart.CAN_BE_TERMINATED)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <HANDLE-TERMINATION-AND-RESTART>CAN-BE-TERMINATED</HANDLE-TERMINATION-AND-RESTART>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(elem.handle_termination_and_restart,
                         ar_enum.HandleTerminationAndRestart.CAN_BE_TERMINATED)

    def test_handle_termination_and_restart_no_support(self):
        element = ar_element.SwcInternalBehavior(
            "MyName",
            handle_termination_and_restart=ar_enum.HandleTerminationAndRestart.NO_SUPPORT)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <HANDLE-TERMINATION-AND-RESTART>NO-SUPPORT</HANDLE-TERMINATION-AND-RESTART>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(elem.handle_termination_and_restart,
                         ar_enum.HandleTerminationAndRestart.NO_SUPPORT)

    def test_handle_termination_and_restart_invalid_type(self):
        with self.assertRaises(ar_except.AssignmentTypeError):
            ar_element.SwcInternalBehavior("MyName", handle_termination_and_restart=123)

    def test_implicit_inter_runnable_variable_from_element(self):
        var = ar_element.VariableDataPrototype("MyVar")
        element = ar_element.SwcInternalBehavior("MyName", implicit_inter_runnable_variable=var)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <IMPLICIT-INTER-RUNNABLE-VARIABLES>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>MyVar</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </IMPLICIT-INTER-RUNNABLE-VARIABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.implicit_inter_runnable_variable), 1)
        var_elem = elem.implicit_inter_runnable_variable[0]
        self.assertIsInstance(var_elem, ar_element.VariableDataPrototype)
        self.assertEqual(var_elem.name, "MyVar")
        self.assertIs(var_elem.parent, elem)

    def test_implicit_inter_runnable_variable_from_list(self):
        var1 = ar_element.VariableDataPrototype("Var1")
        var2 = ar_element.VariableDataPrototype("Var2")
        element = ar_element.SwcInternalBehavior("MyName", implicit_inter_runnable_variable=[var1, var2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <IMPLICIT-INTER-RUNNABLE-VARIABLES>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Var1</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
    <VARIABLE-DATA-PROTOTYPE>
      <SHORT-NAME>Var2</SHORT-NAME>
    </VARIABLE-DATA-PROTOTYPE>
  </IMPLICIT-INTER-RUNNABLE-VARIABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.implicit_inter_runnable_variable), 2)
        self.assertEqual(elem.implicit_inter_runnable_variable[0].name, "Var1")
        self.assertEqual(elem.implicit_inter_runnable_variable[1].name, "Var2")
        self.assertIs(elem.implicit_inter_runnable_variable[0].parent, elem)
        self.assertIs(elem.implicit_inter_runnable_variable[1].parent, elem)

    def test_create_implicit_inter_runnable_variable(self):
        element = ar_element.SwcInternalBehavior("MyName")
        var = element.create_implicit_inter_runnable_variable("MyVar")
        self.assertIsInstance(var, ar_element.VariableDataPrototype)
        self.assertEqual(var.name, "MyVar")
        self.assertIs(var.parent, element)
        self.assertEqual(len(element.implicit_inter_runnable_variable), 1)
        self.assertIs(element.implicit_inter_runnable_variable[0], var)

    def test_append_implicit_inter_runnable_variable_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_implicit_inter_runnable_variable("InvalidType")

    def test_included_data_type_sets_from_element(self):
        data_type_set = ar_element.IncludedDataTypeSet(data_type="/DataTypes/MyType", literal_prefix="Prefix_")
        element = ar_element.SwcInternalBehavior("MyName", included_data_type_set=data_type_set)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INCLUDED-DATA-TYPE-SETS>
    <INCLUDED-DATA-TYPE-SET>
      <DATA-TYPE-REFS>
        <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/MyType</DATA-TYPE-REF>
      </DATA-TYPE-REFS>
      <LITERAL-PREFIX>Prefix_</LITERAL-PREFIX>
    </INCLUDED-DATA-TYPE-SET>
  </INCLUDED-DATA-TYPE-SETS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.included_data_type_set), 1)
        child = elem.included_data_type_set[0]
        self.assertIsInstance(child, ar_element.IncludedDataTypeSet)
        self.assertEqual(len(child.data_type), 1)
        self.assertEqual(str(child.data_type[0]), "/DataTypes/MyType")
        self.assertEqual(child.literal_prefix, "Prefix_")

    def test_included_data_type_sets_from_list(self):
        set1 = ar_element.IncludedDataTypeSet(data_type="/DataTypes/Type1", literal_prefix="P1_")
        set2 = ar_element.IncludedDataTypeSet(data_type="/DataTypes/Type2", literal_prefix="P2_")
        element = ar_element.SwcInternalBehavior("MyName", included_data_type_set=[set1, set2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INCLUDED-DATA-TYPE-SETS>
    <INCLUDED-DATA-TYPE-SET>
      <DATA-TYPE-REFS>
        <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/Type1</DATA-TYPE-REF>
      </DATA-TYPE-REFS>
      <LITERAL-PREFIX>P1_</LITERAL-PREFIX>
    </INCLUDED-DATA-TYPE-SET>
    <INCLUDED-DATA-TYPE-SET>
      <DATA-TYPE-REFS>
        <DATA-TYPE-REF DEST="AUTOSAR-DATA-TYPE">/DataTypes/Type2</DATA-TYPE-REF>
      </DATA-TYPE-REFS>
      <LITERAL-PREFIX>P2_</LITERAL-PREFIX>
    </INCLUDED-DATA-TYPE-SET>
  </INCLUDED-DATA-TYPE-SETS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.included_data_type_set), 2)
        self.assertEqual(elem.included_data_type_set[0].literal_prefix, "P1_")
        self.assertEqual(elem.included_data_type_set[1].literal_prefix, "P2_")

    def test_create_included_data_type_set(self):
        element = ar_element.SwcInternalBehavior("MyName")
        item = element.create_included_data_type_set(data_type="/DataTypes/MyType", literal_prefix="Prefix_")
        self.assertIsInstance(item, ar_element.IncludedDataTypeSet)
        self.assertEqual(item.literal_prefix, "Prefix_")
        self.assertEqual(len(item.data_type), 1)
        self.assertEqual(str(item.data_type[0]), "/DataTypes/MyType")
        self.assertEqual(len(element.included_data_type_set), 1)
        self.assertIs(element.included_data_type_set[0], item)

    def test_append_included_data_type_set_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_included_data_type_set("InvalidType")

    def test_included_mode_declaration_group_sets_from_element(self):
        mdg_set = ar_element.IncludedModeDeclarationGroupSet(
            mode_declaration_group="/ModeDeclarations/MyModes", prefix="Prefix_")
        element = ar_element.SwcInternalBehavior("MyName", included_mode_declaration_group_set=mdg_set)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INCLUDED-MODE-DECLARATION-GROUP-SETS>
    <INCLUDED-MODE-DECLARATION-GROUP-SET>
      <MODE-DECLARATION-GROUP-REFS>
        <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/MyModes</MODE-DECLARATION-GROUP-REF>
      </MODE-DECLARATION-GROUP-REFS>
      <PREFIX>Prefix_</PREFIX>
    </INCLUDED-MODE-DECLARATION-GROUP-SET>
  </INCLUDED-MODE-DECLARATION-GROUP-SETS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.included_mode_declaration_group_set), 1)
        child = elem.included_mode_declaration_group_set[0]
        self.assertIsInstance(child, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(len(child.mode_declaration_group), 1)
        self.assertEqual(str(child.mode_declaration_group[0]), "/ModeDeclarations/MyModes")
        self.assertEqual(child.prefix, "Prefix_")

    def test_included_mode_declaration_group_sets_from_list(self):
        set1 = ar_element.IncludedModeDeclarationGroupSet(
            mode_declaration_group="/ModeDeclarations/Mode1", prefix="P1_")
        set2 = ar_element.IncludedModeDeclarationGroupSet(
            mode_declaration_group="/ModeDeclarations/Mode2", prefix="P2_")
        element = ar_element.SwcInternalBehavior("MyName", included_mode_declaration_group_set=[set1, set2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <INCLUDED-MODE-DECLARATION-GROUP-SETS>
    <INCLUDED-MODE-DECLARATION-GROUP-SET>
      <MODE-DECLARATION-GROUP-REFS>
        <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/Mode1</MODE-DECLARATION-GROUP-REF>
      </MODE-DECLARATION-GROUP-REFS>
      <PREFIX>P1_</PREFIX>
    </INCLUDED-MODE-DECLARATION-GROUP-SET>
    <INCLUDED-MODE-DECLARATION-GROUP-SET>
      <MODE-DECLARATION-GROUP-REFS>
        <MODE-DECLARATION-GROUP-REF DEST="MODE-DECLARATION-GROUP">/ModeDeclarations/Mode2</MODE-DECLARATION-GROUP-REF>
      </MODE-DECLARATION-GROUP-REFS>
      <PREFIX>P2_</PREFIX>
    </INCLUDED-MODE-DECLARATION-GROUP-SET>
  </INCLUDED-MODE-DECLARATION-GROUP-SETS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.included_mode_declaration_group_set), 2)
        self.assertEqual(elem.included_mode_declaration_group_set[0].prefix, "P1_")
        self.assertEqual(elem.included_mode_declaration_group_set[1].prefix, "P2_")

    def test_create_included_mode_declaration_group_set(self):
        element = ar_element.SwcInternalBehavior("MyName")
        item = element.create_included_mode_declaration_group_set(
            mode_declaration_group="/ModeDeclarations/MyModes", prefix="Prefix_")
        self.assertIsInstance(item, ar_element.IncludedModeDeclarationGroupSet)
        self.assertEqual(item.prefix, "Prefix_")
        self.assertEqual(len(item.mode_declaration_group), 1)
        self.assertEqual(str(item.mode_declaration_group[0]), "/ModeDeclarations/MyModes")
        self.assertEqual(len(element.included_mode_declaration_group_set), 1)
        self.assertIs(element.included_mode_declaration_group_set[0], item)

    def test_append_included_mode_declaration_group_set_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_included_mode_declaration_group_set("InvalidType")

    def test_shared_parameter_from_element(self):
        param = ar_element.ParameterDataPrototype("MySharedParam")
        element = ar_element.SwcInternalBehavior("MyName", shared_parameter=param)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SHARED-PARAMETERS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>MySharedParam</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </SHARED-PARAMETERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.shared_parameter), 1)
        self.assertIsInstance(elem.shared_parameter[0], ar_element.ParameterDataPrototype)
        self.assertEqual(elem.shared_parameter[0].name, "MySharedParam")

    def test_shared_parameter_from_list(self):
        p1 = ar_element.ParameterDataPrototype("P1")
        p2 = ar_element.ParameterDataPrototype("P2")
        element = ar_element.SwcInternalBehavior("MyName", shared_parameter=[p1, p2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SHARED-PARAMETERS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>P1</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>P2</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </SHARED-PARAMETERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.shared_parameter), 2)
        self.assertEqual(elem.shared_parameter[0].name, "P1")
        self.assertEqual(elem.shared_parameter[1].name, "P2")

    def test_create_shared_parameter(self):
        element = ar_element.SwcInternalBehavior("MyName")
        param = element.create_shared_parameter("MySharedParam")
        self.assertIsInstance(param, ar_element.ParameterDataPrototype)
        self.assertEqual(param.name, "MySharedParam")
        self.assertEqual(len(element.shared_parameter), 1)
        self.assertIs(element.shared_parameter[0], param)

    def test_append_shared_parameter_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_shared_parameter("InvalidType")

    def test_supports_multiple_instantiation_true(self):
        element = ar_element.SwcInternalBehavior("MyName", supports_multiple_instantiation=True)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SUPPORTS-MULTIPLE-INSTANTIATION>true</SUPPORTS-MULTIPLE-INSTANTIATION>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertIs(elem.supports_multiple_instantiation, True)

    def test_supports_multiple_instantiation_false(self):
        element = ar_element.SwcInternalBehavior("MyName", supports_multiple_instantiation=False)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <SUPPORTS-MULTIPLE-INSTANTIATION>false</SUPPORTS-MULTIPLE-INSTANTIATION>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertIs(elem.supports_multiple_instantiation, False)

    def test_per_instance_memory_from_element(self):
        pim = ar_element.PerInstanceMemory("Pim1", type="uint32")
        element = ar_element.SwcInternalBehavior("MyName", per_instance_memory=pim)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PER-INSTANCE-MEMORYS>
    <PER-INSTANCE-MEMORY>
      <SHORT-NAME>Pim1</SHORT-NAME>
      <TYPE>uint32</TYPE>
    </PER-INSTANCE-MEMORY>
  </PER-INSTANCE-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.per_instance_memory), 1)
        self.assertIsInstance(elem.per_instance_memory[0], ar_element.PerInstanceMemory)
        self.assertEqual(elem.per_instance_memory[0].name, "Pim1")
        self.assertEqual(elem.per_instance_memory[0].type, "uint32")

    def test_per_instance_memory_from_list(self):
        pim1 = ar_element.PerInstanceMemory("Pim1", type="uint32")
        pim2 = ar_element.PerInstanceMemory("Pim2", type="uint8")
        element = ar_element.SwcInternalBehavior("MyName", per_instance_memory=[pim1, pim2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PER-INSTANCE-MEMORYS>
    <PER-INSTANCE-MEMORY>
      <SHORT-NAME>Pim1</SHORT-NAME>
      <TYPE>uint32</TYPE>
    </PER-INSTANCE-MEMORY>
    <PER-INSTANCE-MEMORY>
      <SHORT-NAME>Pim2</SHORT-NAME>
      <TYPE>uint8</TYPE>
    </PER-INSTANCE-MEMORY>
  </PER-INSTANCE-MEMORYS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.per_instance_memory), 2)
        self.assertEqual(elem.per_instance_memory[0].name, "Pim1")
        self.assertEqual(elem.per_instance_memory[1].name, "Pim2")

    def test_create_per_instance_memory(self):
        element = ar_element.SwcInternalBehavior("MyName")
        pim = element.create_per_instance_memory("Pim1", type="uint32")
        self.assertIsInstance(pim, ar_element.PerInstanceMemory)
        self.assertEqual(pim.name, "Pim1")
        self.assertEqual(pim.type, "uint32")
        self.assertEqual(len(element.per_instance_memory), 1)
        self.assertIs(element.per_instance_memory[0], pim)

    def test_append_per_instance_memory_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_per_instance_memory("InvalidType")

    def test_append_constant_value_mapping_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_constant_value_mapping(123)

    def test_constant_value_mapping_refs_from_str(self):
        dest_str = "CONSTANT-SPECIFICATION-MAPPING-SET"
        ref_str = "/Constants/Mappings/MyMapping"
        element = ar_element.SwcInternalBehavior("MyName", constant_value_mapping=ref_str)
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CONSTANT-VALUE-MAPPING-REFS>
    <CONSTANT-VALUE-MAPPING-REF DEST="{dest_str}">{ref_str}</CONSTANT-VALUE-MAPPING-REF>
  </CONSTANT-VALUE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.constant_value_mapping), 1)
        mapping_set = elem.constant_value_mapping[0]
        self.assertIsInstance(mapping_set, ar_element.ConstantSpecificationMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str)

    def test_constant_value_mapping_refs_from_element(self):
        dest_str = "CONSTANT-SPECIFICATION-MAPPING-SET"
        ref_str = "/Constants/Mappings/MyMapping"
        mapping_set_ref = ar_element.ConstantSpecificationMappingSetRef(ref_str)
        element = ar_element.SwcInternalBehavior("MyName", constant_value_mapping=mapping_set_ref)
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CONSTANT-VALUE-MAPPING-REFS>
    <CONSTANT-VALUE-MAPPING-REF DEST="{dest_str}">{ref_str}</CONSTANT-VALUE-MAPPING-REF>
  </CONSTANT-VALUE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.constant_value_mapping), 1)
        mapping_set = elem.constant_value_mapping[0]
        self.assertIsInstance(mapping_set, ar_element.ConstantSpecificationMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str)

    def test_constant_value_mapping_refs_from_list(self):
        dest_str = "CONSTANT-SPECIFICATION-MAPPING-SET"
        ref_str1 = "/Constants/Mappings/MyMapping1"
        ref_str2 = "/Constants/Mappings/MyMapping2"
        mapping_set_ref1 = ar_element.ConstantSpecificationMappingSetRef(ref_str1)
        mapping_set_ref2 = ar_element.ConstantSpecificationMappingSetRef(ref_str2)
        element = ar_element.SwcInternalBehavior("MyName", constant_value_mapping=[mapping_set_ref1, mapping_set_ref2])
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <CONSTANT-VALUE-MAPPING-REFS>
    <CONSTANT-VALUE-MAPPING-REF DEST="{dest_str}">{ref_str1}</CONSTANT-VALUE-MAPPING-REF>
    <CONSTANT-VALUE-MAPPING-REF DEST="{dest_str}">{ref_str2}</CONSTANT-VALUE-MAPPING-REF>
  </CONSTANT-VALUE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.constant_value_mapping), 2)
        self.assertEqual(str(elem.constant_value_mapping[0]), ref_str1)
        self.assertEqual(str(elem.constant_value_mapping[1]), ref_str2)

    def test_data_type_mapping_refs_from_str(self):
        dest_str = "DATA-TYPE-MAPPING-SET"
        ref_str = "/DataTypes/Mappings/MyMapping"
        element = ar_element.SwcInternalBehavior("MyName", data_type_mapping=ref_str)
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-TYPE-MAPPING-REFS>
    <DATA-TYPE-MAPPING-REF DEST="{dest_str}">{ref_str}</DATA-TYPE-MAPPING-REF>
  </DATA-TYPE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.data_type_mapping), 1)
        mapping_set = elem.data_type_mapping[0]
        self.assertIsInstance(mapping_set, ar_element.DataTypeMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str)

    def test_data_type_mapping_refs_from_element(self):
        dest_str = "DATA-TYPE-MAPPING-SET"
        ref_str = "/DataTypes/Mappings/MyMapping"
        mapping_set_ref = ar_element.DataTypeMappingSetRef(ref_str)
        element = ar_element.SwcInternalBehavior("MyName", data_type_mapping=mapping_set_ref)
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-TYPE-MAPPING-REFS>
    <DATA-TYPE-MAPPING-REF DEST="{dest_str}">{ref_str}</DATA-TYPE-MAPPING-REF>
  </DATA-TYPE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.data_type_mapping), 1)
        mapping_set = elem.data_type_mapping[0]
        self.assertIsInstance(mapping_set, ar_element.DataTypeMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str)

    def test_data_type_mapping_refs_from_list(self):
        dest_str = "DATA-TYPE-MAPPING-SET"
        ref_str1 = "/DataTypes/Mappings/MyMapping1"
        ref_str2 = "/DataTypes/Mappings/MyMapping1"
        mapping_set_ref1 = ar_element.DataTypeMappingSetRef(ref_str1)
        mapping_set_ref2 = ar_element.DataTypeMappingSetRef(ref_str2)
        element = ar_element.SwcInternalBehavior("MyName", data_type_mapping=[mapping_set_ref1, mapping_set_ref2])
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <DATA-TYPE-MAPPING-REFS>
    <DATA-TYPE-MAPPING-REF DEST="{dest_str}">{ref_str1}</DATA-TYPE-MAPPING-REF>
    <DATA-TYPE-MAPPING-REF DEST="{dest_str}">{ref_str2}</DATA-TYPE-MAPPING-REF>
  </DATA-TYPE-MAPPING-REFS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.data_type_mapping), 2)
        mapping_set = elem.data_type_mapping[0]
        self.assertIsInstance(mapping_set, ar_element.DataTypeMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str1)
        mapping_set = elem.data_type_mapping[1]
        self.assertIsInstance(mapping_set, ar_element.DataTypeMappingSetRef)
        self.assertEqual(str(mapping_set), ref_str2)

    def test_data_exclusive_area_from_element(self):
        exclusive_area = ar_element.ExclusiveArea("MyExclusiveArea")
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area=exclusive_area)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREAS>
    <EXCLUSIVE-AREA>
      <SHORT-NAME>MyExclusiveArea</SHORT-NAME>
    </EXCLUSIVE-AREA>
  </EXCLUSIVE-AREAS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area), 1)
        exclusive_area = elem.exclusive_area[0]
        self.assertIsInstance(exclusive_area, ar_element.ExclusiveArea)
        self.assertEqual(exclusive_area.name, "MyExclusiveArea")

    def test_data_exclusive_area_from_list(self):
        exclusive_area1 = ar_element.ExclusiveArea("MyExclusiveArea1")
        exclusive_area2 = ar_element.ExclusiveArea("MyExclusiveArea2")
        element = ar_element.SwcInternalBehavior("MyName", exclusive_area=[exclusive_area1, exclusive_area2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EXCLUSIVE-AREAS>
    <EXCLUSIVE-AREA>
      <SHORT-NAME>MyExclusiveArea1</SHORT-NAME>
    </EXCLUSIVE-AREA>
    <EXCLUSIVE-AREA>
      <SHORT-NAME>MyExclusiveArea2</SHORT-NAME>
    </EXCLUSIVE-AREA>
  </EXCLUSIVE-AREAS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.exclusive_area), 2)
        exclusive_area = elem.exclusive_area[0]
        self.assertIsInstance(exclusive_area, ar_element.ExclusiveArea)
        self.assertEqual(exclusive_area.name, "MyExclusiveArea1")
        exclusive_area = elem.exclusive_area[1]
        self.assertIsInstance(exclusive_area, ar_element.ExclusiveArea)
        self.assertEqual(exclusive_area.name, "MyExclusiveArea2")

    # IMPLEMENT LATER: EXCLUSIVE-AREA-NESTING-ORDERS
    # IMPLEMENT LATER: STATIC-MEMORYS


class TestSwcInternalBehavior(unittest.TestCase):
    """
    Most elements are not implemented yet
    """

    def test_name_only(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwcInternalBehavior('MyName')
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
</SWC-INTERNAL-BEHAVIOR>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(elem.name, 'MyName')
        self.assertEqual(elem.short_name, 'MyName')

    # Class elements
    # IMPLEMENT LATER: AR-TYPED-PER-INSTANCE-MEMORYS

    # EVENTS
    def test_init_event_from_element(self):
        element = ar_element.SwcInternalBehavior('MyName', event=ar_element.InitEvent("MyEvent"))
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENTS>
    <INIT-EVENT>
      <SHORT-NAME>MyEvent</SHORT-NAME>
    </INIT-EVENT>
  </EVENTS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.event), 1)
        event = elem.event[0]
        self.assertIsInstance(event, ar_element.InitEvent)
        self.assertEqual(event.name, "MyEvent")

    def test_os_task_execution_event_from_element(self):
        event = ar_element.OsTaskExecutionEvent("MyEvent")
        element = ar_element.SwcInternalBehavior('MyName', event=event)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENTS>
    <OS-TASK-EXECUTION-EVENT>
      <SHORT-NAME>MyEvent</SHORT-NAME>
    </OS-TASK-EXECUTION-EVENT>
  </EVENTS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.event), 1)
        event = elem.event[0]
        self.assertIsInstance(event, ar_element.OsTaskExecutionEvent)
        self.assertEqual(event.name, "MyEvent")

    def test_timing_event_from_element(self):
        element = ar_element.SwcInternalBehavior('MyName', event=ar_element.TimingEvent("MyEvent"))
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENTS>
    <TIMING-EVENT>
      <SHORT-NAME>MyEvent</SHORT-NAME>
    </TIMING-EVENT>
  </EVENTS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.event), 1)
        event = elem.event[0]
        self.assertIsInstance(event, ar_element.TimingEvent)
        self.assertEqual(event.name, "MyEvent")

    def test_events_from_list(self):
        init_event = ar_element.SwcModeSwitchEvent("InitEvent")
        exit_event = ar_element.SwcModeSwitchEvent("ExitEvent")
        periodic_event = ar_element.TimingEvent("PeriodicEvent")
        element = ar_element.SwcInternalBehavior('MyName', event=[init_event,
                                                                  exit_event,
                                                                  periodic_event])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <EVENTS>
    <SWC-MODE-SWITCH-EVENT>
      <SHORT-NAME>InitEvent</SHORT-NAME>
    </SWC-MODE-SWITCH-EVENT>
    <SWC-MODE-SWITCH-EVENT>
      <SHORT-NAME>ExitEvent</SHORT-NAME>
    </SWC-MODE-SWITCH-EVENT>
    <TIMING-EVENT>
      <SHORT-NAME>PeriodicEvent</SHORT-NAME>
    </TIMING-EVENT>
  </EVENTS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.event), 3)
        self.assertIsInstance(elem.event[0], ar_element.SwcModeSwitchEvent)
        self.assertEqual(elem.event[0].name, "InitEvent")
        self.assertIsInstance(elem.event[1], ar_element.SwcModeSwitchEvent)
        self.assertEqual(elem.event[1].name, "ExitEvent")
        self.assertIsInstance(elem.event[2], ar_element.TimingEvent)
        self.assertEqual(elem.event[2].name, "PeriodicEvent")

    # IMPLEMENT LATER: EXCLUSIVE-AREA-POLICYS
    # IMPLEMENT LATER: EXPLICIT-INTER-RUNNABLE-VARIABLES
    # IMPLEMENT LATER: HANDLE-TERMINATION-AND-RESTART
    # IMPLEMENT LATER: IMPLICIT-INTER-RUNNABLE-VARIABLES
    # IMPLEMENT LATER: INCLUDED-DATA-TYPE-SETS
    # IMPLEMENT LATER: INCLUDED-MODE-DECLARATION-GROUP-SETS
    # IMPLEMENT LATER: INSTANTIATION-DATA-DEF-PROPSS
    # IMPLEMENT LATER: PER-INSTANCE-MEMORYS
    # IMPLEMENT LATER: PER-INSTANCE-PARAMETERS

    def test_port_api_option_from_element(self):
        port_ref_str = "/Components/MyComponent/MyPortName"
        port_ref = ar_element.PortPrototypeRef(port_ref_str, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        options = ar_element.PortApiOption(port_ref, enable_take_address=True, indirect_api=False)
        element = ar_element.SwcInternalBehavior('MyName', port_api_option=options)
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PORT-API-OPTIONS>
    <PORT-API-OPTION>
      <ENABLE-TAKE-ADDRESS>true</ENABLE-TAKE-ADDRESS>
      <INDIRECT-API>false</INDIRECT-API>
      <PORT-REF DEST="R-PORT-PROTOTYPE">{port_ref_str}</PORT-REF>
    </PORT-API-OPTION>
  </PORT-API-OPTIONS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.port_api_option), 1)
        child: ar_element.PortApiOption = elem.port_api_option["MyPortName"]
        self.assertIsInstance(child, ar_element.PortApiOption)
        self.assertTrue(child.enable_take_address)
        self.assertFalse(child.indirect_api)
        self.assertEqual(str(child.port_ref), port_ref_str)

    def test_port_api_option_from_list(self):
        port_ref_str1 = "/Components/MyComponent/MyPortName2"
        port_ref_str2 = "/Components/MyComponent/MyPortName1"
        port_ref1 = ar_element.PortPrototypeRef(port_ref_str1, ar_enum.IdentifiableSubTypes.R_PORT_PROTOTYPE)
        port_ref2 = ar_element.PortPrototypeRef(port_ref_str2, ar_enum.IdentifiableSubTypes.P_PORT_PROTOTYPE)
        options1 = ar_element.PortApiOption(port_ref1, enable_take_address=True, indirect_api=False)
        options2 = ar_element.PortApiOption(port_ref2, enable_take_address=False, indirect_api=True)
        element = ar_element.SwcInternalBehavior('MyName', port_api_option=[options1, options2])
        xml = f'''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PORT-API-OPTIONS>
    <PORT-API-OPTION>
      <ENABLE-TAKE-ADDRESS>true</ENABLE-TAKE-ADDRESS>
      <INDIRECT-API>false</INDIRECT-API>
      <PORT-REF DEST="R-PORT-PROTOTYPE">{port_ref_str1}</PORT-REF>
    </PORT-API-OPTION>
    <PORT-API-OPTION>
      <ENABLE-TAKE-ADDRESS>false</ENABLE-TAKE-ADDRESS>
      <INDIRECT-API>true</INDIRECT-API>
      <PORT-REF DEST="P-PORT-PROTOTYPE">{port_ref_str2}</PORT-REF>
    </PORT-API-OPTION>
  </PORT-API-OPTIONS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.port_api_option), 2)
        items = list(elem.port_api_option.values())
        child: ar_element.PortApiOption = items[0]
        self.assertIsInstance(child, ar_element.PortApiOption)
        self.assertTrue(child.enable_take_address)
        self.assertFalse(child.indirect_api)
        self.assertEqual(str(child.port_ref), port_ref_str1)
        child = items[1]
        self.assertIsInstance(child, ar_element.PortApiOption)
        self.assertFalse(child.enable_take_address)
        self.assertTrue(child.indirect_api)
        self.assertEqual(str(child.port_ref), port_ref_str2)
    # RUNNABLES

    def test_runnables_from_element(self):
        writer = autosar.xml.Writer()
        element = ar_element.SwcInternalBehavior('MyName', runnable=ar_element.RunnableEntity("MyRunnable"))
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNNABLES>
    <RUNNABLE-ENTITY>
      <SHORT-NAME>MyRunnable</SHORT-NAME>
    </RUNNABLE-ENTITY>
  </RUNNABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.runnable), 1)
        runnable = elem.runnable[0]
        self.assertIsInstance(runnable, ar_element.RunnableEntity)

    def test_runnables_from_list(self):
        writer = autosar.xml.Writer()
        runnable1 = ar_element.RunnableEntity("MyRunnable1")
        runnable2 = ar_element.RunnableEntity("MyRunnable2")
        runnable3 = ar_element.RunnableEntity("MyRunnable3")
        element = ar_element.SwcInternalBehavior('MyName', runnable=[runnable1,
                                                                     runnable2,
                                                                     runnable3])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <RUNNABLES>
    <RUNNABLE-ENTITY>
      <SHORT-NAME>MyRunnable1</SHORT-NAME>
    </RUNNABLE-ENTITY>
    <RUNNABLE-ENTITY>
      <SHORT-NAME>MyRunnable2</SHORT-NAME>
    </RUNNABLE-ENTITY>
    <RUNNABLE-ENTITY>
      <SHORT-NAME>MyRunnable3</SHORT-NAME>
    </RUNNABLE-ENTITY>
  </RUNNABLES>
</SWC-INTERNAL-BEHAVIOR>'''
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.runnable), 3)
        runnable = elem.runnable[0]
        self.assertIsInstance(runnable, ar_element.RunnableEntity)
        self.assertEqual(runnable.name, "MyRunnable1")
        runnable = elem.runnable[1]
        self.assertIsInstance(runnable, ar_element.RunnableEntity)
        self.assertEqual(runnable.name, "MyRunnable2")
        runnable = elem.runnable[2]
        self.assertIsInstance(runnable, ar_element.RunnableEntity)
        self.assertEqual(runnable.name, "MyRunnable3")

    # INSTANTIATION-DATA-DEF-PROPSS

    def test_instantiation_data_def_props_from_element(self):
        var_ref = ar_element.AutosarVariableRef(
            local_variable_ref=ar_element.VariableDataPrototypeRef("/Var1"))
        item = ar_element.InstantiationDataDefProps(variable_instance=var_ref)
        element = ar_element.SwcInternalBehavior('MyBehavior', instantiation_data_def_props=item)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyBehavior</SHORT-NAME>
  <INSTANTIATION-DATA-DEF-PROPSS>
    <INSTANTIATION-DATA-DEF-PROPS>
      <VARIABLE-INSTANCE>
        <LOCAL-VARIABLE-REF DEST="VARIABLE-DATA-PROTOTYPE">/Var1</LOCAL-VARIABLE-REF>
      </VARIABLE-INSTANCE>
    </INSTANTIATION-DATA-DEF-PROPS>
  </INSTANTIATION-DATA-DEF-PROPSS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.instantiation_data_def_props), 1)
        child = elem.instantiation_data_def_props[0]
        self.assertIsInstance(child, ar_element.InstantiationDataDefProps)
        self.assertEqual(str(child.variable_instance.local_variable_ref), "/Var1")

    def test_instantiation_data_def_props_from_list(self):
        item1 = ar_element.InstantiationDataDefProps(
            variable_instance=ar_element.AutosarVariableRef(
                local_variable_ref=ar_element.VariableDataPrototypeRef("/Var1")))
        item2 = ar_element.InstantiationDataDefProps(
            parameter_instance=ar_element.AutosarParameterRef(
                local_parameter_ref=ar_element.DataPrototypeRef(
                    "/Param1", ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE)))
        element = ar_element.SwcInternalBehavior('MyBehavior', instantiation_data_def_props=[item1, item2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyBehavior</SHORT-NAME>
  <INSTANTIATION-DATA-DEF-PROPSS>
    <INSTANTIATION-DATA-DEF-PROPS>
      <VARIABLE-INSTANCE>
        <LOCAL-VARIABLE-REF DEST="VARIABLE-DATA-PROTOTYPE">/Var1</LOCAL-VARIABLE-REF>
      </VARIABLE-INSTANCE>
    </INSTANTIATION-DATA-DEF-PROPS>
    <INSTANTIATION-DATA-DEF-PROPS>
      <PARAMETER-INSTANCE>
        <LOCAL-PARAMETER-REF DEST="PARAMETER-DATA-PROTOTYPE">/Param1</LOCAL-PARAMETER-REF>
      </PARAMETER-INSTANCE>
    </INSTANTIATION-DATA-DEF-PROPS>
  </INSTANTIATION-DATA-DEF-PROPSS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.instantiation_data_def_props), 2)
        self.assertEqual(str(elem.instantiation_data_def_props[0].variable_instance.local_variable_ref), "/Var1")
        self.assertEqual(str(elem.instantiation_data_def_props[1].parameter_instance.local_parameter_ref), "/Param1")

    def test_create_instantiation_data_def_props(self):
        element = ar_element.SwcInternalBehavior('MyBehavior')
        item = element.create_instantiation_data_def_props(
            variable_instance=ar_element.AutosarVariableRef(
                local_variable_ref=ar_element.VariableDataPrototypeRef("/Var1")))
        self.assertIsInstance(item, ar_element.InstantiationDataDefProps)
        self.assertEqual(len(element.instantiation_data_def_props), 1)
        self.assertIs(element.instantiation_data_def_props[0], item)

    def test_append_instantiation_data_def_props_invalid(self):
        element = ar_element.SwcInternalBehavior('MyBehavior')
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_instantiation_data_def_props("invalid")

    # PER-INSTANCE-PARAMETERS

    def test_per_instance_parameter_from_element(self):
        param = ar_element.ParameterDataPrototype("MyPerInstanceParam")
        element = ar_element.SwcInternalBehavior("MyName", per_instance_parameter=param)
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PER-INSTANCE-PARAMETERS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>MyPerInstanceParam</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </PER-INSTANCE-PARAMETERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.per_instance_parameter), 1)
        self.assertIsInstance(elem.per_instance_parameter[0], ar_element.ParameterDataPrototype)
        self.assertEqual(elem.per_instance_parameter[0].name, "MyPerInstanceParam")

    def test_per_instance_parameter_from_list(self):
        p1 = ar_element.ParameterDataPrototype("P1")
        p2 = ar_element.ParameterDataPrototype("P2")
        element = ar_element.SwcInternalBehavior("MyName", per_instance_parameter=[p1, p2])
        xml = '''<SWC-INTERNAL-BEHAVIOR>
  <SHORT-NAME>MyName</SHORT-NAME>
  <PER-INSTANCE-PARAMETERS>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>P1</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
    <PARAMETER-DATA-PROTOTYPE>
      <SHORT-NAME>P2</SHORT-NAME>
    </PARAMETER-DATA-PROTOTYPE>
  </PER-INSTANCE-PARAMETERS>
</SWC-INTERNAL-BEHAVIOR>'''
        writer = autosar.xml.Writer()
        self.assertEqual(writer.write_str_elem(element), xml)
        reader = autosar.xml.Reader()
        elem: ar_element.SwcInternalBehavior = reader.read_str_elem(xml)
        self.assertIsInstance(elem, ar_element.SwcInternalBehavior)
        self.assertEqual(len(elem.per_instance_parameter), 2)
        self.assertEqual(elem.per_instance_parameter[0].name, "P1")
        self.assertEqual(elem.per_instance_parameter[1].name, "P2")

    def test_create_per_instance_parameter(self):
        element = ar_element.SwcInternalBehavior("MyName")
        param = element.create_per_instance_parameter("MyPerInstanceParam")
        self.assertIsInstance(param, ar_element.ParameterDataPrototype)
        self.assertEqual(param.name, "MyPerInstanceParam")
        self.assertEqual(len(element.per_instance_parameter), 1)
        self.assertIs(element.per_instance_parameter[0], param)

    def test_append_per_instance_parameter_invalid_type(self):
        element = ar_element.SwcInternalBehavior("MyName")
        with self.assertRaises(ar_except.ElementTypeError):
            element.append_per_instance_parameter("InvalidType")

    # IMPLEMENT LATER: SERVICE-DEPENDENCYS"
    # IMPLEMENT LATER: SHARED-PARAMETERS
    # IMPLEMENT LATER: SUPPORTS-MULTIPLE-INSTANTIATION
    # NOT SUPPORTED: VARIATION-POINT-PROXYS
    # NOT SUPPORTED:  VARIATION-POINT


if __name__ == '__main__':
    unittest.main()
