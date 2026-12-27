"""Unit tests for AUTOSAR XML StrEnum definitions and conversion helpers."""

from enum import StrEnum
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))

import autosar.xml.enumeration as ar_enum  # noqa: E402
import autosar.xml.exception as ar_exc  # noqa: E402


class TestXmlEnumerations(unittest.TestCase):
    """Tests for StrEnum XML enumerations, aliases, and schema versioning."""

    def test_all_xml_str_enums_round_trip(self):
        for name, obj in vars(ar_enum).items():
            if isinstance(obj, type) and issubclass(obj, StrEnum) and obj is not StrEnum:
                for member in obj:
                    xml_text = ar_enum.enum_to_xml(member)
                    self.assertIsInstance(xml_text, str)
                    self.assertEqual(xml_text, member.value)
                    self.assertIs(ar_enum.xml_to_enum(obj, xml_text), member)
                    self.assertIs(ar_enum.xml_to_enum(name, xml_text), member)

    def test_custom_python_names(self):
        self.assertEqual(ar_enum.ByteOrder.BIG_ENDIAN, "MOST-SIGNIFICANT-BYTE-FIRST")
        self.assertEqual(ar_enum.ByteOrder.LITTLE_ENDIAN, "MOST-SIGNIFICANT-BYTE-LAST")
        self.assertIs(
            ar_enum.xml_to_enum(ar_enum.ByteOrder, "MOST-SIGNIFICANT-BYTE-FIRST"),
            ar_enum.ByteOrder.BIG_ENDIAN,
        )
        self.assertEqual(ar_enum.DisplayPresentation.CONTINUOUS, "PRESENTATION-CONTINUOUS")
        self.assertEqual(ar_enum.DisplayPresentation.DISCRETE, "PRESENTATION-DISCRETE")
        self.assertEqual(
            ar_enum.IdentifiableSubTypes.E2E_PROFILE_COMPATIBILITY_PROPS,
            "E-2-E-PROFILE-COMPATIBILITY-PROPS",
        )

    def test_service_kind_round_trip(self):
        self.assertEqual(ar_enum.ServiceKind.ECU_MANAGER, "ECU-MANAGER")
        self.assertEqual(ar_enum.ServiceKind.J1939_DCM, "J-1939-DCM")
        self.assertEqual(ar_enum.ServiceKind.V2X_MANAGEMENT, "V-2-X-MANAGEMENT")
        self.assertIs(
            ar_enum.xml_to_enum(ar_enum.ServiceKind, "J-1939-DCM"),
            ar_enum.ServiceKind.J1939_DCM,
        )

    def test_calibration_axis_category_aliases(self):
        for canonical, alias, member in [
            ("COM_AXIS", "COM-AXIS", ar_enum.CalibrationAxisCategory.COM_AXIS),
            ("FIX_AXIS", "FIX-AXIS", ar_enum.CalibrationAxisCategory.FIX_AXIS),
            ("RES_AXIS", "RES-AXIS", ar_enum.CalibrationAxisCategory.RES_AXIS),
            ("STD_AXIS", "STD-AXIS", ar_enum.CalibrationAxisCategory.STD_AXIS),
        ]:
            self.assertIs(ar_enum.xml_to_enum(ar_enum.CalibrationAxisCategory, canonical), member)
            self.assertIs(ar_enum.xml_to_enum(ar_enum.CalibrationAxisCategory, alias), member)
            self.assertEqual(ar_enum.enum_to_xml(member), canonical)

    def test_diagnostic_denominator_condition_alias(self):
        member = ar_enum.DiagnosticDenominatorCondition.CONDITION_500_MILES
        self.assertIs(ar_enum.xml_to_enum(ar_enum.DiagnosticDenominatorCondition, "-500-MILES"), member)
        self.assertIs(ar_enum.xml_to_enum(ar_enum.DiagnosticDenominatorCondition, "500-MILES"), member)
        self.assertEqual(ar_enum.enum_to_xml(member), "-500-MILES")

    def test_versioned_array_impl_policy(self):
        member = ar_enum.ArrayImplPolicy.PAYLOAD_AS_POINTER_TO_ARRAY
        for valid_ver in (49, 50, 51, 52):
            self.assertIs(
                ar_enum.xml_to_enum(ar_enum.ArrayImplPolicy, "PAYLOAD-AS-POINTER-TO-ARRAY", valid_ver),
                member,
            )
            self.assertEqual(ar_enum.enum_to_xml(member, valid_ver), "PAYLOAD-AS-POINTER-TO-ARRAY")

        with self.assertRaises(ar_exc.VersionError):
            ar_enum.xml_to_enum(ar_enum.ArrayImplPolicy, "PAYLOAD-AS-POINTER-TO-ARRAY", schema_version=48)
        with self.assertRaises(ar_exc.VersionError):
            ar_enum.enum_to_xml(member, schema_version=48)

    def test_versioned_diagnostic_denominator_condition_r23_11(self):
        member = ar_enum.DiagnosticDenominatorCondition.EVAP_PURGE_FLOW
        self.assertIs(
            ar_enum.xml_to_enum(ar_enum.DiagnosticDenominatorCondition, "EVAPPURGEFLOW", schema_version=52),
            member,
        )
        self.assertEqual(ar_enum.enum_to_xml(member, schema_version=52), "EVAPPURGEFLOW")

        for old_ver in (48, 49, 50, 51):
            with self.assertRaises(ar_exc.VersionError):
                ar_enum.xml_to_enum(ar_enum.DiagnosticDenominatorCondition, "EVAPPURGEFLOW", schema_version=old_ver)
            with self.assertRaises(ar_exc.VersionError):
                ar_enum.enum_to_xml(member, schema_version=old_ver)

    def test_invalid_enum_or_literal_raises_key_error(self):
        with self.assertRaises(KeyError):
            ar_enum.xml_to_enum(ar_enum.ArgumentDirection, "INVALID")
        with self.assertRaises(KeyError):
            ar_enum.xml_to_enum("NonExistentEnum", "IN")

    def test_identifiable_sub_types_unique_values(self):
        values = [m.value for m in ar_enum.IdentifiableSubTypes]
        self.assertEqual(len(values), len(set(values)))


if __name__ == "__main__":
    unittest.main()
