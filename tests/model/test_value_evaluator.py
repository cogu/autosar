"""Unit tests for composite ValueSpecification evaluation, CompuMethod/Unit resolution, and SWC helpers."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from autosar.model import (  # noqa E402
    ComponentModel,
    ImplementationModel,
    ModelValidationError,
    RationalScalingInfo,
    ValueTableEntry,
    evaluate_value,
    extract_unit_display_name,
    rational_to_scaling,
    resolve_compu_method,
)
from autosar.model.value_evaluator import (  # noqa E402
    extract_scalar_value,
    is_boolean_type,
    is_character_type,
    is_float_type,
    is_string_array_type,
)
import autosar.xml as ar_xml  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402


def _make_base_workspace() -> tuple[
    ar_xml.Workspace,
    dict[str, ar_element.Package],
    dict[str, ar_element.ImplementationDataType],
]:
    ws = ar_xml.Workspace()
    pkgs: dict[str, ar_element.Package] = {
        "bt": ws.make_packages("DataTypes/BaseTypes"),
        "idt": ws.make_packages("DataTypes/ImplementationDataTypes"),
        "adt": ws.make_packages("DataTypes/ApplicationDataTypes"),
        "cm": ws.make_packages("DataTypes/CompuMethods"),
        "dc": ws.make_packages("DataTypes/DataConstrs"),
        "units": ws.make_packages("DataTypes/Units"),
        "const": ws.make_packages("Constants"),
        "dtm": ws.make_packages("DataTypeMappings"),
        "iface": ws.make_packages("PortInterfaces"),
        "swc": ws.make_packages("ComponentTypes"),
    }

    bt_bool = ar_element.SwBaseType(
        "boolean", size=8, encoding=ar_enum.BaseTypeEncoding.BOOLEAN, native_declaration="boolean"
    )
    bt_u8 = ar_element.SwBaseType(
        "uint8", size=8, encoding=ar_enum.BaseTypeEncoding.NONE, native_declaration="uint8"
    )
    bt_u16 = ar_element.SwBaseType(
        "uint16", size=16, encoding=ar_enum.BaseTypeEncoding.NONE, native_declaration="uint16"
    )
    bt_s16 = ar_element.SwBaseType(
        "sint16", size=16, encoding=ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, native_declaration="sint16"
    )
    bt_f32 = ar_element.SwBaseType(
        "float32", size=32, encoding=ar_enum.BaseTypeEncoding.IEEE754, native_declaration="float32"
    )
    bt_char = ar_element.SwBaseType(
        "char", size=8, encoding=ar_enum.BaseTypeEncoding.ISO_8859_1, native_declaration="char"
    )
    idts: dict[str, ar_element.ImplementationDataType] = {}
    for bt in (bt_bool, bt_u8, bt_u16, bt_s16, bt_f32, bt_char):
        pkgs["bt"].append(bt)
        idt = ar_element.ImplementationDataType(
            bt.name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt.ref()),
        )
        pkgs["idt"].append(idt)
        idts[bt.name] = idt

    return ws, pkgs, idts


class TestEvaluateValue(unittest.TestCase):

    def test_scalars_and_booleans(self):
        ws, _, _ = _make_base_workspace()
        impl_model = ImplementationModel(ws)
        bool_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/boolean")
        u8_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/uint8")
        f32_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/float32")
        char_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/char")

        self.assertTrue(is_boolean_type(bool_t))
        self.assertTrue(is_float_type(f32_t))
        self.assertTrue(is_character_type(char_t))

        val_false = evaluate_value(ar_element.NumericalValueSpecification(value=0), ws, impl_type=bool_t)
        val_true = evaluate_value(ar_element.NumericalValueSpecification(value=1), ws, impl_type=bool_t)
        self.assertIs(val_false, False)
        self.assertIs(val_true, True)

        self.assertEqual(evaluate_value(ar_element.NumericalValueSpecification(value=42), ws, impl_type=u8_t), 42)
        val_f = evaluate_value(ar_element.NumericalValueSpecification(value=3), ws, impl_type=f32_t)
        self.assertIsInstance(val_f, float)
        self.assertEqual(val_f, 3.0)

        self.assertIsNone(evaluate_value(None, ws))
        self.assertIsNone(evaluate_value(ar_element.NotAvailableValueSpecification(), ws))
        self.assertEqual(evaluate_value(ar_element.NotAvailableValueSpecification(default_pattern=0xFF), ws), 0xFF)

    def test_text_value_string_vs_texttable(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_tt = ar_element.CompuMethod(
            "CM_OnOff",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["OFF", "ON"]),
        )
        pkgs["cm"].append(cm_tt)

        # Enum RefType pointing to uint8 with TEXTTABLE
        idt_enum = ar_element.ImplementationDataType(
            "OnOff_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=idts["uint8"].ref(),
                compu_method_ref=cm_tt.ref(),
            ),
        )
        pkgs["idt"].append(idt_enum)

        # String array type: char[16]
        idt_str = ar_element.ImplementationDataType(
            "VinString_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Element",
                    category="TYPE_REFERENCE",
                    array_size=16,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=idts["char"].ref(),
                    ),
                )
            ],
        )
        pkgs["idt"].append(idt_str)

        # RefType alias to string array
        idt_str_alias = ar_element.ImplementationDataType(
            "VinAlias_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_str.ref()),
        )
        pkgs["idt"].append(idt_str_alias)

        impl_model = ImplementationModel(ws)
        enum_t = impl_model.create_from_element(idt_enum)
        str_t = impl_model.create_from_element(idt_str)
        str_alias_t = impl_model.create_from_element(idt_str_alias)
        u8_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/uint8")

        self.assertTrue(is_string_array_type(str_t))
        self.assertTrue(is_string_array_type(str_alias_t))
        self.assertFalse(is_string_array_type(u8_t))

        # TEXTTABLE label -> int via impl_type's CompuMethod
        self.assertEqual(evaluate_value(ar_element.TextValueSpecification(value="ON"), ws, impl_type=enum_t), 1)
        self.assertEqual(evaluate_value(ar_element.TextValueSpecification(value="OFF"), ws, impl_type=enum_t), 0)

        # Unknown TEXTTABLE label -> ModelValidationError
        with self.assertRaises(ModelValidationError):
            evaluate_value(ar_element.TextValueSpecification(value="BOGUS"), ws, impl_type=enum_t)

        # String array type -> raw Python str
        self.assertEqual(
            evaluate_value(ar_element.TextValueSpecification(value="YS2R4X20005"), ws, impl_type=str_t),
            "YS2R4X20005",
        )
        self.assertEqual(
            evaluate_value(ar_element.TextValueSpecification(value="ABC"), ws, impl_type=str_alias_t),
            "ABC",
        )

        # Untyped TextValueSpecification (no CompuMethod) -> raw Python str
        self.assertEqual(evaluate_value(ar_element.TextValueSpecification(value="Hello")), "Hello")

        # Boolean with TEXTTABLE -> Python bool
        cm_bool = ar_element.CompuMethod(
            "CM_Bool",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["FALSE", "TRUE"]),
        )
        pkgs["cm"].append(cm_bool)
        bool_t = impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/boolean")
        self.assertIs(
            evaluate_value(ar_element.TextValueSpecification(value="TRUE"), ws, compu_method=cm_bool, impl_type=bool_t),
            True,
        )
        self.assertIs(
            evaluate_value(
                ar_element.TextValueSpecification(value="FALSE"), ws, compu_method=cm_bool, impl_type=bool_t
            ),
            False,
        )

    def test_array_and_multidim_array_values(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_state = ar_element.CompuMethod(
            "CM_State",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["IDLE", "ACTIVE", "FAULT"]),
        )
        pkgs["cm"].append(cm_state)
        idt_state = ar_element.ImplementationDataType(
            "State_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=idts["uint8"].ref(),
                compu_method_ref=cm_state.ref(),
            ),
        )
        pkgs["idt"].append(idt_state)

        # 2x2 array of State_T
        idt_mat = ar_element.ImplementationDataType(
            "StateMatrix_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Row",
                    category="ARRAY",
                    array_size=2,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "Col",
                            category="TYPE_REFERENCE",
                            array_size=2,
                            array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                                impl_data_type_ref=idt_state.ref()
                            ),
                        )
                    ],
                )
            ],
        )
        pkgs["idt"].append(idt_mat)

        impl_model = ImplementationModel(ws)
        mat_t = impl_model.create_from_element(idt_mat)

        arr_spec = ar_element.ArrayValueSpecification(
            elements=[
                ar_element.ArrayValueSpecification(
                    elements=[
                        ar_element.TextValueSpecification(value="IDLE"),
                        ar_element.TextValueSpecification(value="ACTIVE"),
                    ]
                ),
                ar_element.ArrayValueSpecification(
                    elements=[
                        ar_element.TextValueSpecification(value="FAULT"),
                        ar_element.NumericalValueSpecification(value=0),
                    ]
                ),
            ]
        )
        self.assertEqual(evaluate_value(arr_spec, ws, impl_type=mat_t), [[0, 1], [2, 0]])

        # Empty array (e.g., dynamic array initializer)
        self.assertEqual(evaluate_value(ar_element.ArrayValueSpecification(), ws, impl_type=mat_t), [])

    def test_record_value_nested_constants_and_strings(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_gear = ar_element.CompuMethod(
            "CM_Gear",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["PARK", "REVERSE", "NEUTRAL", "DRIVE"]),
        )
        pkgs["cm"].append(cm_gear)
        idt_gear = ar_element.ImplementationDataType(
            "Gear_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=idts["uint8"].ref(),
                compu_method_ref=cm_gear.ref(),
            ),
        )
        idt_label = ar_element.ImplementationDataType(
            "Label_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Char",
                    category="TYPE_REFERENCE",
                    array_size=8,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=idts["char"].ref()
                    ),
                )
            ],
        )
        for item in (idt_gear, idt_label):
            pkgs["idt"].append(item)
        idt_rec = ar_element.ImplementationDataType(
            "Status_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "IsValid",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=idts["boolean"].ref()
                    ),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Gear",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_gear.ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Tag",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_label.ref()),
                ),
            ],
        )
        pkgs["idt"].append(idt_rec)

        # Nested ConstantSpecifications
        cs_gear = ar_element.ConstantSpecification("C_DefaultGear", ar_element.TextValueSpecification(value="NEUTRAL"))
        cs_tag = ar_element.ConstantSpecification("C_DefaultTag", ar_element.TextValueSpecification(value="INIT"))
        pkgs["const"].append(cs_gear)
        pkgs["const"].append(cs_tag)
        cs_rec = ar_element.ConstantSpecification(
            "C_DefaultStatus",
            ar_element.RecordValueSpecification(
                fields=[
                    ar_element.NumericalValueSpecification(value=1),
                    ar_element.ConstantReference(cs_gear.ref()),
                    ar_element.ConstantReference(cs_tag.ref()),
                ]
            ),
        )
        pkgs["const"].append(cs_rec)

        impl_model = ImplementationModel(ws)
        rec_t = impl_model.create_from_element(idt_rec)

        evaluated = evaluate_value(ar_element.ConstantReference(cs_rec.ref()), ws, impl_type=rec_t)
        self.assertEqual(evaluated, {"IsValid": True, "Gear": 2, "Tag": "INIT"})
        self.assertIs(evaluated["IsValid"], True)

        # Passing ConstantSpecification directly also works
        self.assertEqual(evaluate_value(cs_rec, ws, impl_type=rec_t), {"IsValid": True, "Gear": 2, "Tag": "INIT"})

        # Out-of-order labeled RecordValueSpecification matched by SHORT-LABEL
        labeled_rec = ar_element.RecordValueSpecification(
            fields=[
                ar_element.TextValueSpecification(label="Tag", value="OK"),
                ar_element.TextValueSpecification(label="Gear", value="DRIVE"),
                ar_element.NumericalValueSpecification(label="IsValid", value=0),
            ]
        )
        self.assertEqual(evaluate_value(labeled_rec, ws, impl_type=rec_t), {"Tag": "OK", "Gear": 3, "IsValid": False})

        # Untyped RecordValueSpecification: labeled -> dict, unlabeled -> list
        untyped_labeled = ar_element.RecordValueSpecification(
            fields=[
                ar_element.NumericalValueSpecification(label="x", value=10),
                ar_element.TextValueSpecification(label="name", value="foo"),
            ]
        )
        self.assertEqual(evaluate_value(untyped_labeled), {"x": 10, "name": "foo"})
        untyped_pos = ar_element.RecordValueSpecification(
            fields=[
                ar_element.NumericalValueSpecification(value=10),
                ar_element.NumericalValueSpecification(value=20),
            ]
        )
        self.assertEqual(evaluate_value(untyped_pos), [10, 20])

        # Too many fields raises ModelValidationError
        too_many = ar_element.RecordValueSpecification(
            fields=[ar_element.NumericalValueSpecification(value=i) for i in range(4)]
        )
        with self.assertRaises(ModelValidationError):
            evaluate_value(too_many, ws, impl_type=rec_t)

    def test_record_with_application_member_compu_method(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_lamp = ar_element.CompuMethod(
            "CM_Lamp",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["OFF", "LOW", "HIGH"]),
        )
        pkgs["cm"].append(cm_lamp)
        adt_lamp = ar_element.ApplicationPrimitiveDataType(
            "AppLamp_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(compu_method_ref=cm_lamp.ref()),
        )
        pkgs["adt"].append(adt_lamp)
        adt_rec = ar_element.ApplicationRecordDataType(
            "AppLampPair_T",
            elements=[
                ar_element.ApplicationRecordElement("Left", type_ref=adt_lamp.ref()),
                ar_element.ApplicationRecordElement("Right", type_ref=adt_lamp.ref()),
            ],
        )
        pkgs["adt"].append(adt_rec)
        idt_rec = ar_element.ImplementationDataType(
            "LampPair_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Left",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idts["uint8"].ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Right",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idts["uint8"].ref()),
                ),
            ],
        )
        pkgs["idt"].append(idt_rec)

        impl_model = ImplementationModel(ws)
        rec_t = impl_model.create_from_element(idt_rec)
        rec_val = ar_element.RecordValueSpecification(
            fields=[
                ar_element.TextValueSpecification(value="LOW"),
                ar_element.TextValueSpecification(value="HIGH"),
            ]
        )
        self.assertEqual(evaluate_value(rec_val, ws, impl_type=rec_t, app_type=adt_rec), {"Left": 1, "Right": 2})

    def test_application_value_specification(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_lin = ar_element.CompuMethod(
            "CM_Temp",
            category="LINEAR",
            int_to_phys=ar_element.Computation.make_rational(scaling_factor=0.5, offset=-40),
        )
        pkgs["cm"].append(cm_lin)
        idt_temp = ar_element.ImplementationDataType(
            "Temp_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=idts["uint8"].ref(),
                compu_method_ref=cm_lin.ref(),
            ),
        )
        pkgs["idt"].append(idt_temp)
        idt_arr = ar_element.ImplementationDataType(
            "TempList_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="TYPE_REFERENCE",
                    array_size=3,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_temp.ref()),
                )
            ],
        )
        idt_mat = ar_element.ImplementationDataType(
            "TempMatrix_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Row",
                    category="ARRAY",
                    array_size=2,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sub_elements=[
                        ar_element.ImplementationDataTypeElement(
                            "Col",
                            category="TYPE_REFERENCE",
                            array_size=2,
                            array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_temp.ref()),
                        )
                    ],
                )
            ],
        )
        idt_str = ar_element.ImplementationDataType(
            "Text_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Ch",
                    category="TYPE_REFERENCE",
                    array_size=8,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idts["char"].ref()),
                )
            ],
        )
        for item in (idt_arr, idt_mat, idt_str):
            pkgs["idt"].append(item)

        impl_model = ImplementationModel(ws)
        temp_t = impl_model.create_from_element(idt_temp)
        arr_t = impl_model.create_from_element(idt_arr)
        mat_t = impl_model.create_from_element(idt_mat)
        str_t = impl_model.create_from_element(idt_str)

        # Scalar physical value 20.0 -> internal (20 - (-40)) / 0.5 = 120
        app_scalar = ar_element.ApplicationValueSpecification(
            sw_value_cont=ar_element.SwValueCont(sw_values_phys=ar_element.SwValues([20.0]))
        )
        self.assertEqual(evaluate_value(app_scalar, ws, impl_type=temp_t), 120)

        # 1D array of physical values [-40.0, 0.0, 20.0] -> [0, 80, 120]
        app_arr = ar_element.ApplicationValueSpecification(
            sw_value_cont=ar_element.SwValueCont(sw_values_phys=ar_element.SwValues([-40.0, 0.0, 20.0]))
        )
        self.assertEqual(evaluate_value(app_arr, ws, impl_type=arr_t), [0, 80, 120])

        # 2x2 array reshaped from flat physical values
        app_mat = ar_element.ApplicationValueSpecification(
            sw_value_cont=ar_element.SwValueCont(sw_values_phys=ar_element.SwValues([-40.0, 0.0, 20.0, 40.0]))
        )
        self.assertEqual(evaluate_value(app_mat, ws, impl_type=mat_t), [[0, 80], [120, 160]])

        # String literal in ApplicationValueSpecification for char array
        app_str = ar_element.ApplicationValueSpecification(
            sw_value_cont=ar_element.SwValueCont(sw_values_phys=ar_element.SwValues(["READY"]))
        )
        self.assertEqual(evaluate_value(app_str, ws, impl_type=str_t), "READY")

    def test_constant_reference_cycle_and_errors(self):
        ws, pkgs, _ = _make_base_workspace()
        cs_a = ar_element.ConstantSpecification("C_A", ar_element.ConstantReference("/Constants/C_B"))
        cs_b = ar_element.ConstantSpecification("C_B", ar_element.ConstantReference("/Constants/C_A"))
        pkgs["const"].append(cs_a)
        pkgs["const"].append(cs_b)

        with self.assertRaises(ModelValidationError):
            evaluate_value(ar_element.ConstantReference(cs_a.ref()), ws)
        with self.assertRaises(ModelValidationError):
            extract_scalar_value(ar_element.ConstantReference(cs_a.ref()), ws)
        with self.assertRaises(ModelValidationError):
            evaluate_value(ar_element.ConstantReference("/Constants/DoesNotExist"), ws)
        with self.assertRaises(ModelValidationError):
            evaluate_value(ar_element.ConstantReference(cs_a.ref()), None)


class TestCompuMethodAndUnitResolution(unittest.TestCase):

    def test_extract_unit_display_name(self):
        self.assertIsNone(extract_unit_display_name(None))
        u_simple = ar_element.Unit("Kmh", display_name="km/h")
        self.assertEqual(extract_unit_display_name(u_simple), "km/h")

        u_sup = ar_element.Unit(
            "MetersPerSecondSquared",
            display_name=ar_element.SingleLanguageUnitNames(["m/s", ar_element.Superscript("2")]),
        )
        self.assertEqual(extract_unit_display_name(u_sup), "m/s^2")

        u_sub = ar_element.Unit(
            "CO2",
            display_name=ar_element.SingleLanguageUnitNames(["CO", ar_element.Subscript("2")]),
        )
        self.assertEqual(extract_unit_display_name(u_sub), "CO_2")

        u_fallback = ar_element.Unit("Rpm")
        self.assertEqual(extract_unit_display_name(u_fallback), "Rpm")

    def test_rational_to_scaling_exact_and_float_factors(self):
        # Exact integer rational: (0 + 1*x) / 64 -> offset=0, num=1, den=64
        rs = rational_to_scaling(ar_element.CompuRational([0, 1], [64]), lower_limit=0, upper_limit=0xFDFF, unit="km/h")
        self.assertEqual(rs, RationalScalingInfo(0, 0xFDFF, 0, 1, 64, "km/h"))

        # Reduced integer rational: (-80 + 2*x) / 4 -> offset=-20, num=1, den=2
        rs2 = rational_to_scaling(ar_element.CompuRational([-80, 2], [4]))
        self.assertEqual(rs2, RationalScalingInfo(None, None, -20, 1, 2, None))

        # Float scaling factor from Computation.make_rational(1/64, -40)
        rs3 = rational_to_scaling(ar_element.CompuRational([-40, 0.015625], [1]))
        self.assertEqual(rs3, RationalScalingInfo(None, None, -40, 1, 64, None))

        # Decimal float scaling factor 0.1 -> 1/10, offset -40.5
        rs4 = rational_to_scaling(ar_element.CompuRational([-40.5, 0.1], [1]))
        self.assertEqual(rs4, RationalScalingInfo(None, None, -40.5, 1, 10, None))

        # Negative denominator normalized to positive denominator
        rs5 = rational_to_scaling(ar_element.CompuRational([10, -2], [-4]))
        self.assertEqual(rs5, RationalScalingInfo(None, None, -2.5, 1, 2, None))

        # Non-linear quadratic rejected cleanly
        self.assertIsNone(rational_to_scaling(ar_element.CompuRational([0, 1, 2], [1])))
        # Non-constant denominator rejected cleanly
        self.assertIsNone(rational_to_scaling(ar_element.CompuRational([0, 1], [1, 2])))
        # Zero denominator rejected cleanly
        self.assertIsNone(rational_to_scaling(ar_element.CompuRational([0, 1], [0])))

    def test_resolve_compu_method_mixed_rational_and_texttable(self):
        ws, pkgs, _ = _make_base_workspace()
        unit_kmh = ar_element.Unit("KilometerPerHour", display_name="km/h")
        pkgs["units"].append(unit_kmh)

        # APX IDL v1.3 classic example: RS(0, 0xFDFF, 0, 1, 64, "km/h"),
        # VT(0xFE00, 0xFEFF, "Error"), VT(0xFF00, 0xFFFF, "NotAvailable")
        cm = ar_element.CompuMethod(
            "CM_VehicleSpeed",
            category="SCALE_LINEAR_AND_TEXTTABLE",
            unit_ref=unit_kmh.ref(),
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        content=ar_element.CompuRational([0, 1], [64]),
                        lower_limit=0,
                        upper_limit=0xFDFF,
                    ),
                    ar_element.CompuScale(
                        content=ar_element.CompuConst("Error"),
                        lower_limit=0xFE00,
                        upper_limit=0xFEFF,
                        label="Error",
                    ),
                    ar_element.CompuScale(
                        content=ar_element.CompuConst("NotAvailable"),
                        lower_limit=0xFF00,
                        upper_limit=0xFFFF,
                        label="NotAvailable",
                    ),
                ]
            ),
        )
        pkgs["cm"].append(cm)

        resolved = resolve_compu_method(cm, ws)
        self.assertTrue(resolved.is_fully_resolved)
        self.assertEqual(resolved.name, "CM_VehicleSpeed")
        self.assertEqual(resolved.category, "SCALE_LINEAR_AND_TEXTTABLE")
        self.assertEqual(resolved.unit, "km/h")
        self.assertEqual(
            resolved.rational_scales,
            (RationalScalingInfo(0, 0xFDFF, 0, 1, 64, "km/h"),),
        )
        self.assertEqual(
            resolved.value_table,
            (
                ValueTableEntry(0xFE00, 0xFEFF, "Error", symbol="Error"),
                ValueTableEntry(0xFF00, 0xFFFF, "NotAvailable", symbol="NotAvailable"),
            ),
        )
        self.assertTrue(resolved.value_table[0].is_range)

    def test_resolve_compu_method_open_limits_phys_to_int_and_categories(self):
        ws, pkgs, _ = _make_base_workspace()
        unit_c = ar_element.Unit("DegC", display_name="degC")
        pkgs["units"].append(unit_c)

        # phys_to_int only: raw = (80 + 2 * phys) / 1 -> phys = (1/2) * raw - 40
        cm_p2i = ar_element.CompuMethod(
            "CM_TempP2I",
            category="LINEAR",
            unit_ref=unit_c.ref(),
            phys_to_int=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        content=ar_element.CompuRational([80, 2], [1]),
                        lower_limit=-40,
                        upper_limit=85,
                    )
                ]
            ),
        )
        pkgs["cm"].append(cm_p2i)

        resolved = resolve_compu_method(cm_p2i, ws)
        self.assertTrue(resolved.is_fully_resolved)
        self.assertEqual(
            resolved.rational_scales,
            (RationalScalingInfo(0, 250, -40, 1, 2, "degC"),),
        )

        # Open interval bounds on CompuScale
        cm_open = ar_element.CompuMethod(
            "CM_Open",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        content=ar_element.CompuConst("Mid"),
                        lower_limit=0,
                        upper_limit=5,
                        lower_limit_type=ar_enum.IntervalType.OPEN,
                        upper_limit_type=ar_enum.IntervalType.OPEN,
                    )
                ]
            ),
        )
        res_open = resolve_compu_method(cm_open, ws)
        self.assertEqual(res_open.value_table, (ValueTableEntry(1, 4, "Mid"),))

        # IDENTICAL with unit is fully resolved
        cm_ident = ar_element.CompuMethod("CM_Ident", category="IDENTICAL", unit_ref=unit_c.ref())
        res_ident = resolve_compu_method(cm_ident, ws)
        self.assertTrue(res_ident.is_fully_resolved)
        self.assertEqual(res_ident.unit, "degC")
        self.assertEqual(res_ident.rational_scales, ())
        self.assertEqual(res_ident.value_table, ())

        # BITFIELD_TEXTTABLE preserves mask
        cm_bfl = ar_element.CompuMethod(
            "CM_Flags",
            category="BITFIELD_TEXTTABLE",
            int_to_phys=ar_element.Computation(
                compu_scales=[
                    ar_element.CompuScale(
                        content=ar_element.CompuConst("FLAG_A"),
                        lower_limit=1,
                        upper_limit=1,
                        label="FLAG_A",
                        mask=0x03,
                    )
                ]
            ),
        )
        res_bfl = resolve_compu_method(cm_bfl, ws)
        self.assertTrue(res_bfl.is_fully_resolved)
        self.assertEqual(res_bfl.value_table, (ValueTableEntry(1, 1, "FLAG_A", symbol="FLAG_A", mask=0x03),))
        self.assertFalse(res_bfl.value_table[0].is_range)

        # Non-linear RAT_FUNC and FORMULA mark is_fully_resolved=False without raising
        cm_nonlin = ar_element.CompuMethod(
            "CM_Quad",
            category="RAT_FUNC",
            int_to_phys=ar_element.Computation(
                compu_scales=[ar_element.CompuScale(content=ar_element.CompuRational([0, 1, 2], [1]))]
            ),
        )
        res_nonlin = resolve_compu_method(cm_nonlin, ws)
        self.assertFalse(res_nonlin.is_fully_resolved)
        self.assertEqual(res_nonlin.rational_scales, ())

        cm_formula = ar_element.CompuMethod("CM_Formula", category="FORMULA")
        res_formula = resolve_compu_method(cm_formula, ws)
        self.assertFalse(res_formula.is_fully_resolved)


class TestComponentModelSwcHelpers(unittest.TestCase):

    def test_explicit_data_type_mapping_refs_without_internal_behavior(self):
        ws, pkgs, idts = _make_base_workspace()
        unit_kmh = ar_element.Unit("Kmh", display_name="km/h")
        pkgs["units"].append(unit_kmh)

        cm_speed = ar_element.CompuMethod(
            "CM_Speed",
            category="LINEAR",
            unit_ref=unit_kmh.ref(),
            int_to_phys=ar_element.Computation.make_rational(
                scaling_factor=1 / 64, offset=0, lower_limit=0, upper_limit=0xFDFF
            ),
        )
        pkgs["cm"].append(cm_speed)

        dc_speed = ar_element.DataConstraint(
            "DC_Speed",
            rules=[ar_element.DataConstraintRule(internal=ar_element.InternalConstraint(0, 0xFDFF))],
        )
        pkgs["dc"].append(dc_speed)

        adt_speed = ar_element.ApplicationPrimitiveDataType(
            "AppVehicleSpeed_T",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                compu_method_ref=cm_speed.ref(),
                data_constraint_ref=dc_speed.ref(),
            ),
        )
        pkgs["adt"].append(adt_speed)

        dtm = ar_element.DataTypeMappingSet(
            "DTM_Vehicle",
            data_type_maps=[
                ar_element.DataTypeMap(adt_speed.ref(), idts["uint16"].ref()),
            ],
        )
        pkgs["dtm"].append(dtm)

        # S/R interface using ApplicationDataType
        sr_if = ar_element.SenderReceiverInterface("VehicleSpeed_I")
        de = sr_if.create_data_element("Speed", type_ref=adt_speed.ref())
        pkgs["iface"].append(sr_if)

        # SWC intentionally has NO SwcInternalBehavior
        swc = ar_element.ApplicationSoftwareComponentType("SpeedSensor")
        swc.create_provide_port(
            "VehicleSpeed",
            sr_if,
            com_spec=ar_element.NonqueuedSenderComSpec(
                data_element_ref=de.ref(),
                init_value=ar_element.NumericalValueSpecification(value=0),
            ),
        )
        pkgs["swc"].append(swc)

        # Without data_type_mapping_refs, ApplicationDataType mapping fails
        with self.assertRaises(ModelValidationError):
            ComponentModel.from_xml(ws, swc)

        # With explicit data_type_mapping_refs (single ref, sequence of strings, or DataTypeMappingSet)
        dtm_ref = dtm.ref()
        assert dtm_ref is not None
        for mapping_arg in (dtm_ref, [str(dtm_ref)], dtm):
            comp = ComponentModel.from_xml(ws, swc, data_type_mapping_refs=mapping_arg)
            self.assertIsNone(comp.internal_behavior)
            self.assertEqual(len(comp.ports), 1)
            port_de = comp.ports[0].data_elements[0]
            self.assertEqual(port_de.impl_type.name, "uint16")
            self.assertIs(port_de.app_type, adt_speed)

            # Metadata helpers work cleanly on (impl_type, app_type)
            self.assertIs(comp.find_compu_method(port_de.impl_type, port_de.app_type), cm_speed)
            self.assertIs(comp.find_data_constraint(port_de.impl_type, port_de.app_type), dc_speed)
            resolved_cm = comp.get_type_compu_method(port_de.impl_type, port_de.app_type)
            self.assertIsNotNone(resolved_cm)
            assert resolved_cm is not None
            self.assertEqual(resolved_cm.unit, "km/h")
            self.assertEqual(
                resolved_cm.rational_scales,
                (RationalScalingInfo(0, 0xFDFF, 0, 1, 64, "km/h"),),
            )
            self.assertEqual(comp.get_type_limits(port_de.impl_type, port_de.app_type), (0, 0xFDFF))
            self.assertEqual(comp.evaluate_init_value(port_de), 0)

    def test_component_evaluate_composite_init_value_and_reftype_metadata(self):
        ws, pkgs, idts = _make_base_workspace()
        cm_mode = ar_element.CompuMethod(
            "CM_Mode",
            category="TEXTTABLE",
            int_to_phys=ar_element.Computation.make_value_table(["SLEEP", "RUN"]),
        )
        pkgs["cm"].append(cm_mode)
        dc_mode = ar_element.DataConstraint(
            "DC_Mode",
            rules=[ar_element.DataConstraintRule(internal=ar_element.InternalConstraint(0, 1))],
        )
        pkgs["dc"].append(dc_mode)
        idt_mode = ar_element.ImplementationDataType(
            "Mode_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(
                impl_data_type_ref=idts["uint8"].ref(),
                compu_method_ref=cm_mode.ref(),
                data_constraint_ref=dc_mode.ref(),
            ),
        )
        pkgs["idt"].append(idt_mode)
        idt_mode_alias = ar_element.ImplementationDataType(
            "ModeAlias_T",
            category="TYPE_REFERENCE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_mode.ref()),
        )
        idt_name = ar_element.ImplementationDataType(
            "Name_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Ch",
                    category="TYPE_REFERENCE",
                    array_size=12,
                    array_size_semantics=ar_enum.ArraySizeSemantics.FIXED_SIZE,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=idts["char"].ref()
                    ),
                )
            ],
        )
        for item in (idt_mode_alias, idt_name):
            pkgs["idt"].append(item)
        idt_cfg = ar_element.ImplementationDataType(
            "NodeConfig_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Enabled",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=idts["boolean"].ref()
                    ),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Mode",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_mode_alias.ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Name",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_name.ref()),
                ),
            ],
        )
        pkgs["idt"].append(idt_cfg)

        cs_cfg = ar_element.ConstantSpecification(
            "C_NodeConfig",
            ar_element.RecordValueSpecification(
                fields=[
                    ar_element.NumericalValueSpecification(value=1),
                    ar_element.TextValueSpecification(value="RUN"),
                    ar_element.TextValueSpecification(value="MainNode"),
                ]
            ),
        )
        pkgs["const"].append(cs_cfg)

        sr_if = ar_element.SenderReceiverInterface("NodeConfig_I")
        de = sr_if.create_data_element("Config", type_ref=idt_cfg.ref())
        de_mode = sr_if.create_data_element("Mode", type_ref=idt_mode_alias.ref())
        pkgs["iface"].append(sr_if)

        swc = ar_element.ApplicationSoftwareComponentType("ConfigProvider")
        swc.create_provide_port(
            "NodeConfig",
            sr_if,
            com_spec=[
                ar_element.NonqueuedSenderComSpec(
                    data_element_ref=de.ref(),
                    init_value=ar_element.ConstantReference(cs_cfg.ref()),
                ),
                ar_element.NonqueuedSenderComSpec(
                    data_element_ref=de_mode.ref(),
                    init_value=ar_element.TextValueSpecification(value="RUN"),
                ),
            ],
        )
        pkgs["swc"].append(swc)

        comp = ComponentModel.from_xml(ws, swc)
        port_de = comp.ports[0].data_elements[0]
        self.assertEqual(
            comp.evaluate_init_value(port_de),
            {"Enabled": True, "Mode": 1, "Name": "MainNode"},
        )

        # Scalar init value on multi-hop RefType (ModeAlias_T -> Mode_T -> uint8) resolves via find_compu_method
        self.assertEqual(len(comp.init_values), 1)
        self.assertEqual(comp.init_values[0].macro_name, "Rte_InitValue_NodeConfig_Mode")
        self.assertEqual(comp.init_values[0].value, 1)

        # RefType chain lookup for ModeAlias_T -> Mode_T finds CM_Mode and DC_Mode
        mode_alias_model = comp.impl_model.create_from_element(idt_mode_alias)
        self.assertEqual(comp.get_type_limits(mode_alias_model), (0, 1))
        mode_cm = comp.get_type_compu_method(mode_alias_model)
        self.assertIsNotNone(mode_cm)
        assert mode_cm is not None
        self.assertEqual(
            mode_cm.value_table,
            (
                ValueTableEntry(0, 0, "SLEEP", symbol="SLEEP"),
                ValueTableEntry(1, 1, "RUN", symbol="RUN"),
            ),
        )

        # Invalid explicit mapping ref raises ModelValidationError
        with self.assertRaises(ModelValidationError):
            ComponentModel.from_xml(ws, swc, data_type_mapping_refs="/DataTypeMappings/Missing")


if __name__ == "__main__":
    unittest.main()
