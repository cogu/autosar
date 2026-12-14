"""Value evaluation, CompuMethod conversion, and C literal suffix helpers ([SWS_Rte_03619], [SWS_Rte_07038])."""

import math
import re
from typing import Any
import autosar.model.element as rte_element
from autosar.model.exception import ModelValidationError
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum

_C_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def is_valid_c_identifier(text: str) -> bool:
    """Return True if text is a syntactically valid C identifier."""
    return bool(_C_IDENT_RE.match(text))


def get_base_type(impl_type: rte_element.ImplementationType | None) -> rte_element.BaseType | None:
    """Resolve an ImplementationType down to its underlying BaseType, if scalar."""
    if impl_type is None:
        return None
    resolved = impl_type.resolve()
    if isinstance(resolved, rte_element.ScalarType):
        return resolved.base_type
    return None


def get_literal_suffix(impl_type: rte_element.ImplementationType | None) -> str:
    """Return the AUTOSAR C literal suffix for an ImplementationType per [SWS_Rte_03619]."""
    base_type = get_base_type(impl_type)
    if base_type is None or base_type.encoding is None:
        return ""

    encoding = base_type.encoding.upper()
    size = base_type.size
    suffix = ""

    if encoding == ar_enum.BaseTypeEncoding.UNSIGNED:
        if size is None or size <= 16:
            suffix = "U"
        elif size <= 32:
            suffix = "UL"
        else:
            suffix = "ULL"
    elif encoding == ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT:
        if size is not None and size > 32:
            suffix = "LL"
        elif size is not None and size > 16:
            suffix = "L"
    elif encoding == ar_enum.BaseTypeEncoding.IEEE754:
        if size is not None and size <= 32:
            suffix = "F"
    return suffix


def format_c_literal(
    value: int | float,
    suffix: str = "",
    parenthesize_negative: bool = False,
    parenthesize: bool = False,
) -> str:
    """Format a numeric value with an AUTOSAR C literal suffix."""
    if isinstance(value, bool):
        raw = f"{int(value)}{suffix}"
        return f"({raw})" if parenthesize else raw
    if isinstance(value, int):
        raw = f"{float(value)}F" if suffix == "F" else f"{value}{suffix}"
    elif isinstance(value, float):
        if suffix in ("U", "UL", "ULL", "L", "LL") and value.is_integer():
            raw = f"{int(value)}{suffix}"
        else:
            raw = f"{value}{suffix}"
    else:
        raise TypeError(f"Unsupported literal value type: {type(value)}")
    if parenthesize or (parenthesize_negative and value < 0):
        return f"({raw})"
    return raw


def _eval_rational(coeffs: ar_element.CompuRational, x_val: float) -> float:
    numerator = coeffs.numerator or ()
    denominator = coeffs.denominator or (1,)
    num = sum(c * (x_val ** idx) for idx, c in enumerate(numerator))
    den = sum(c * (x_val ** idx) for idx, c in enumerate(denominator))
    if den == 0:
        raise ModelValidationError("Division by zero in CompuRational evaluation")
    return num / den


def _invert_linear_rational(coeffs: ar_element.CompuRational, phys_val: float) -> float:
    """Invert y = (n0 + n1 * x) / d0 to x = (y * d0 - n0) / n1."""
    numerator = coeffs.numerator or ()
    denominator = coeffs.denominator or (1,)
    if len(numerator) > 2 or len(denominator) > 1:
        raise ModelValidationError("Cannot invert non-linear CompuRational without phys_to_int")
    n0 = float(numerator[0]) if len(numerator) >= 1 else 0.0
    n1 = float(numerator[1]) if len(numerator) >= 2 else 0.0
    d0 = float(denominator[0]) if len(denominator) >= 1 else 1.0
    if n1 == 0.0:
        raise ModelValidationError("Cannot invert constant CompuRational with zero slope")
    return (phys_val * d0 - n0) / n1


def _normalize_number(val: float, prefer_int: bool) -> int | float:
    if prefer_int:
        rounded = round(val)
        if math.isclose(val, rounded, rel_tol=1e-9, abs_tol=1e-9):
            return rounded
    if isinstance(val, float) and val.is_integer() and prefer_int:
        return int(val)
    return val


def phys_to_internal(
    value: int | float | str,
    compu_method: ar_element.CompuMethod | None,
    prefer_int: bool = True,
) -> int | float:
    """Convert a physical value (or text-table label) to its internal numeric representation ([SWS_Rte_07038])."""
    if isinstance(value, str):
        if compu_method is not None and compu_method.int_to_phys is not None:
            for scale in compu_method.int_to_phys.compu_scales or []:
                if isinstance(scale.content, ar_element.CompuConst) and scale.content.value == value:
                    if isinstance(scale.lower_limit, (int, float)):
                        return scale.lower_limit
        raise ModelValidationError(f"Unable to map text value '{value}' via CompuMethod")

    if compu_method is None or compu_method.category in (None, "IDENTICAL"):
        return value

    # Prefer explicit phys_to_int computation when available.
    if compu_method.phys_to_int is not None and compu_method.phys_to_int.compu_scales:
        for scale in compu_method.phys_to_int.compu_scales:
            if isinstance(scale.content, ar_element.CompuRational):
                return _normalize_number(_eval_rational(scale.content, float(value)), prefer_int)

    # Otherwise invert linear int_to_phys rational computation.
    if compu_method.int_to_phys is not None and compu_method.int_to_phys.compu_scales:
        for scale in compu_method.int_to_phys.compu_scales:
            if isinstance(scale.content, ar_element.CompuRational):
                return _normalize_number(_invert_linear_rational(scale.content, float(value)), prefer_int)

    return value


def extract_closed_limits(
    constraint: ar_element.DataConstraint,
    compu_method: ar_element.CompuMethod | None,
    impl_type: rte_element.ImplementationType | None,
) -> tuple[int | float | None, int | float | None]:
    """
    Extract closed-interval (lower_limit, upper_limit) internal values from a DataConstraint
    per [SWS_Rte_05052].
    """
    base_type = get_base_type(impl_type)
    is_float = base_type is not None and (base_type.encoding or "").upper() == ar_enum.BaseTypeEncoding.IEEE754
    prefer_int = not is_float

    lower: int | float | None = None
    upper: int | float | None = None

    for rule in constraint.rules:
        if rule.physical is not None:
            phys = rule.physical
            if phys.lower_limit is not None:
                val = phys_to_internal(phys.lower_limit, compu_method, prefer_int=prefer_int)
                if phys.lower_limit_type == ar_enum.IntervalType.OPEN and isinstance(val, int):
                    val += 1
                lower = val
            if phys.upper_limit is not None:
                val = phys_to_internal(phys.upper_limit, compu_method, prefer_int=prefer_int)
                if phys.upper_limit_type == ar_enum.IntervalType.OPEN and isinstance(val, int):
                    val -= 1
                upper = val
            if lower is not None or upper is not None:
                break
        if rule.internal is not None:
            internal = rule.internal
            if internal.lower_limit is not None:
                val = internal.lower_limit
                if internal.lower_limit_type == ar_enum.IntervalType.OPEN and isinstance(val, int):
                    val += 1
                lower = val
            if internal.upper_limit is not None:
                val = internal.upper_limit
                if internal.upper_limit_type == ar_enum.IntervalType.OPEN and isinstance(val, int):
                    val -= 1
                upper = val
            if lower is not None or upper is not None:
                break

    return lower, upper


def extract_bitfield_metrics(mask: int) -> tuple[int, int] | None:
    """
    For a bitfield mask ([SWS_Rte_07411], [SWS_Rte_07412]), return (start_bit, bit_length)
    if mask is a single contiguous run of 1-bits, otherwise None.
    """
    if mask <= 0:
        return None
    start_bit = (mask & -mask).bit_length() - 1
    shifted = mask >> start_bit
    if (shifted & (shifted + 1)) != 0:
        return None
    return start_bit, shifted.bit_length()


def extract_scalar_value(
    value_spec: Any,
    workspace: Workspace,
    compu_method: ar_element.CompuMethod | None = None,
    impl_type: rte_element.ImplementationType | None = None,
) -> int | float | None:
    """
    Extract a scalar numeric internal value from a ValueSpecification
    (e.g., invalidValue or initValue), applying CompuMethod conversion when physical.
    """
    base_type = get_base_type(impl_type)
    is_float = base_type is not None and (base_type.encoding or "").upper() == ar_enum.BaseTypeEncoding.IEEE754
    prefer_int = not is_float

    if isinstance(value_spec, ar_element.ConstantReference) and value_spec.constant_ref is not None:
        const_spec = workspace.find(str(value_spec.constant_ref))
        if isinstance(const_spec, ar_element.ConstantSpecification):
            return extract_scalar_value(const_spec.value, workspace, compu_method, impl_type)
        return None

    result: int | float | None = None
    if isinstance(value_spec, ar_element.NumericalValueSpecification):
        if isinstance(value_spec.value, (int, float)):
            result = value_spec.value
    elif isinstance(value_spec, ar_element.TextValueSpecification):
        if isinstance(value_spec.value, str):
            result = phys_to_internal(value_spec.value, compu_method, prefer_int=prefer_int)
    elif isinstance(value_spec, ar_element.ApplicationValueSpecification):
        cont = value_spec.sw_value_cont
        if cont is not None and cont.sw_values_phys is not None and cont.sw_values_phys.values:
            first = cont.sw_values_phys.values[0]
            raw: Any = first
            if isinstance(first, ar_element.NumericalOrText):
                raw = first.vf if first.vf is not None else first.vt
            if isinstance(raw, ar_element.NumericalValue):
                raw = raw.value
            if isinstance(raw, (int, float, str)):
                result = phys_to_internal(raw, compu_method, prefer_int=prefer_int)
    return result
