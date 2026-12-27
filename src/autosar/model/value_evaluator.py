"""Value evaluation, CompuMethod conversion, and C literal suffix helpers ([SWS_Rte_03619], [SWS_Rte_07038])."""

from dataclasses import dataclass
from fractions import Fraction
import math
import re
from typing import Any
import autosar.model.element as rte_element
from autosar.model.exception import ModelValidationError
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum

_C_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

_STRING_ENCODINGS = frozenset({
    ar_enum.BaseTypeEncoding.ISO_8859_1,
    ar_enum.BaseTypeEncoding.ISO_8859_2,
    ar_enum.BaseTypeEncoding.WINDOWS_1252,
    ar_enum.BaseTypeEncoding.UTF_8,
    ar_enum.BaseTypeEncoding.UTF_16,
    ar_enum.BaseTypeEncoding.UCS_2,
    "ASCII",
    "UTF8",
    "UTF16",
})

_UNSUPPORTED_COMPU_CATEGORIES = frozenset({
    "FORMULA",
    "TAB_NOINTP",
})


@dataclass(frozen=True)
class RationalScalingInfo:
    """Resolved linear/rational scaling segment.

    Represents the physical conversion:
    ``physical_value = raw_value * (numerator / denominator) + offset``
    for raw integer values within ``[lower_limit, upper_limit]`` (inclusive,
    or unbounded when ``None``).
    """

    lower_limit: int | None
    upper_limit: int | None
    offset: int | float
    numerator: int
    denominator: int
    unit: str | None = None


@dataclass(frozen=True)
class ValueTableEntry:
    """Single value or contiguous range entry resolved from a CompuMethod text table."""

    lower_limit: int
    upper_limit: int
    label: str
    symbol: str | None = None
    mask: int | None = None

    @property
    def is_range(self) -> bool:
        """Return True if this entry maps a range (``lower_limit < upper_limit``)."""
        return self.lower_limit < self.upper_limit


@dataclass(frozen=True)
class ResolvedCompuMethod:
    """Resolved CompuMethod combining rational scaling segments, value-table entries, and optional unit."""

    name: str
    category: str | None = None
    rational_scales: tuple[RationalScalingInfo, ...] = ()
    value_table: tuple[ValueTableEntry, ...] = ()
    unit: str | None = None
    is_fully_resolved: bool = True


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


def is_boolean_type(impl_type: rte_element.ImplementationType | None) -> bool:
    """Return True if ``impl_type`` resolves to a scalar with BOOLEAN encoding."""
    base_type = get_base_type(impl_type)
    return base_type is not None and (base_type.encoding or "").upper() == ar_enum.BaseTypeEncoding.BOOLEAN


def is_float_type(impl_type: rte_element.ImplementationType | None) -> bool:
    """Return True if ``impl_type`` resolves to a scalar with IEEE754 floating-point encoding."""
    base_type = get_base_type(impl_type)
    return base_type is not None and (base_type.encoding or "").upper() == ar_enum.BaseTypeEncoding.IEEE754


def is_character_type(impl_type: rte_element.ImplementationType | None) -> bool:
    """Return True if ``impl_type`` resolves to a scalar with character/string encoding."""
    base_type = get_base_type(impl_type)
    return base_type is not None and (base_type.encoding or "").upper() in _STRING_ENCODINGS


def is_string_array_type(impl_type: rte_element.ImplementationType | None) -> bool:
    """Return True if ``impl_type`` resolves to a 1-D array of character-encoded elements."""
    if impl_type is None:
        return False
    resolved = impl_type.resolve()
    if isinstance(resolved, rte_element.ArrayType) and len(resolved.sub_elements) == 1:
        return is_character_type(resolved.element_type)
    return False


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


def extract_unit_display_name(unit: ar_element.Unit | None) -> str | None:
    """Extract a human-readable display string from an AUTOSAR :class:`~autosar.xml.element.Unit`.

    Uses ``unit.display_name`` when populated (formatting superscripts as ``^text``
    and subscripts as ``_text``), falling back to ``unit.name``.
    """
    if unit is None:
        return None
    if unit.display_name is not None and unit.display_name.parts:
        pieces: list[str] = []
        for part in unit.display_name.parts:
            if isinstance(part, str):
                pieces.append(part)
            elif isinstance(part, ar_element.Superscript):
                pieces.append(f"^{part.text}")
            elif isinstance(part, ar_element.Subscript):
                pieces.append(f"_{part.text}")
        joined = "".join(pieces)
        if joined:
            return joined
    return unit.name if unit.name else None


def _strip_trailing_zeros(coeffs: tuple[int | float, ...] | None) -> list[int | float]:
    if not coeffs:
        return []
    trimmed = list(coeffs)
    while len(trimmed) > 1 and trimmed[-1] == 0:
        trimmed.pop()
    return trimmed


def _is_exact_int(val: int | float) -> bool:
    if isinstance(val, bool):
        return False
    if isinstance(val, int):
        return True
    return isinstance(val, float) and math.isfinite(val) and val.is_integer()


def _to_closed_int_limit(
    limit: int | float | str | None,
    interval_type: ar_enum.IntervalType,
    is_lower: bool,
) -> int | None:
    if limit is None or isinstance(limit, str):
        return None
    if not _is_exact_int(limit):
        return None
    int_val = int(limit)
    if interval_type == ar_enum.IntervalType.OPEN:
        int_val += 1 if is_lower else -1
    return int_val


def _coeffs_to_offset_and_fraction(
    n0: int | float,
    n1: int | float,
    d0: int | float,
    max_denominator: int = 1_000_000,
) -> tuple[int | float, int, int] | None:
    if d0 == 0 or not (math.isfinite(float(n0)) and math.isfinite(float(n1)) and math.isfinite(float(d0))):
        return None

    # Compute offset = n0 / d0
    offset: int | float
    if _is_exact_int(n0) and _is_exact_int(d0):
        in0, id0 = int(n0), int(d0)
        offset = in0 // id0 if in0 % id0 == 0 else in0 / id0
    else:
        offset_f = float(n0) / float(d0)
        if not math.isfinite(offset_f):
            return None
        offset = int(offset_f) if offset_f.is_integer() else offset_f

    # Compute reduced integer rational slope = n1 / d0
    if _is_exact_int(n1) and _is_exact_int(d0):
        num = int(n1)
        den = int(d0)
        if den < 0:
            num = -num
            den = -den
        gcd = math.gcd(abs(num), den)
        num //= gcd
        den //= gcd
        return offset, num, den

    slope = float(n1) / float(d0)
    if not math.isfinite(slope):
        return None
    frac = Fraction(slope).limit_denominator(max_denominator)
    if not math.isclose(float(frac), slope, rel_tol=1e-9, abs_tol=1e-12):
        return None
    return offset, frac.numerator, frac.denominator


def rational_to_scaling(
    coeffs: ar_element.CompuRational,
    *,
    lower_limit: int | None = None,
    upper_limit: int | None = None,
    unit: str | None = None,
    max_denominator: int = 1_000_000,
) -> RationalScalingInfo | None:
    """Convert a linear :class:`~autosar.xml.element.CompuRational` into a :class:`RationalScalingInfo`.

    Supports linear AUTOSAR rational formulas ``y = (n0 + n1 * x) / d0`` and converts
    both exact integer ratios and floating-point scaling factors (such as ``0.015625`` ->
    ``1/64`` or ``0.1`` -> ``1/10``) into reduced integer ``(numerator, denominator)`` pairs.

    Returns ``None`` if ``coeffs`` is empty, non-linear, has a zero denominator, or
    cannot be approximated accurately within ``max_denominator``.
    """
    num_coeffs = _strip_trailing_zeros(coeffs.numerator)
    den_coeffs = _strip_trailing_zeros(coeffs.denominator) if coeffs.denominator else [1]
    if not num_coeffs or len(num_coeffs) > 2 or len(den_coeffs) > 1:
        return None

    n0 = num_coeffs[0]
    n1: int | float = num_coeffs[1] if len(num_coeffs) == 2 else 0
    d0 = den_coeffs[0]

    converted = _coeffs_to_offset_and_fraction(n0, n1, d0, max_denominator=max_denominator)
    if converted is None:
        return None
    offset, num, den = converted
    return RationalScalingInfo(
        lower_limit=lower_limit,
        upper_limit=upper_limit,
        offset=offset,
        numerator=num,
        denominator=den,
        unit=unit,
    )


def _invert_phys_to_int_scale(
    scale: ar_element.CompuScale,
    unit: str | None,
    max_denominator: int,
) -> RationalScalingInfo | None:
    """Invert a linear phys-to-int CompuScale ``raw = (p0 + p1 * phys) / q0`` to int-to-phys."""
    if not isinstance(scale.content, ar_element.CompuRational):
        return None
    p_coeffs = _strip_trailing_zeros(scale.content.numerator)
    q_coeffs = _strip_trailing_zeros(scale.content.denominator) if scale.content.denominator else [1]
    if len(p_coeffs) != 2 or len(q_coeffs) != 1:
        return None
    p0, p1 = p_coeffs[0], p_coeffs[1]
    q0 = q_coeffs[0]
    if p1 == 0 or q0 == 0:
        return None

    # phys = (q0 / p1) * raw + (-p0 / p1)
    converted = _coeffs_to_offset_and_fraction(-p0, q0, p1, max_denominator=max_denominator)
    if converted is None:
        return None
    offset, num, den = converted

    lower: int | None = None
    upper: int | None = None
    if isinstance(scale.lower_limit, (int, float)):
        raw_lo = (float(p0) + float(p1) * float(scale.lower_limit)) / float(q0)
        rounded_lo = round(raw_lo)
        if math.isclose(raw_lo, rounded_lo, rel_tol=1e-9, abs_tol=1e-9):
            lower = rounded_lo
            if scale.lower_limit_type == ar_enum.IntervalType.OPEN:
                lower += 1 if (float(p1) / float(q0)) > 0 else -1
    if isinstance(scale.upper_limit, (int, float)):
        raw_hi = (float(p0) + float(p1) * float(scale.upper_limit)) / float(q0)
        rounded_hi = round(raw_hi)
        if math.isclose(raw_hi, rounded_hi, rel_tol=1e-9, abs_tol=1e-9):
            upper = rounded_hi
            if scale.upper_limit_type == ar_enum.IntervalType.OPEN:
                upper -= 1 if (float(p1) / float(q0)) > 0 else -1
    if lower is not None and upper is not None and lower > upper:
        lower, upper = upper, lower

    return RationalScalingInfo(
        lower_limit=lower,
        upper_limit=upper,
        offset=offset,
        numerator=num,
        denominator=den,
        unit=unit,
    )


def resolve_compu_method(
    compu_method: ar_element.CompuMethod,
    workspace: Workspace | None = None,
    *,
    max_denominator: int = 1_000_000,
) -> ResolvedCompuMethod:
    """Resolve an AUTOSAR :class:`~autosar.xml.element.CompuMethod` into rational scales,
    value-table entries, and optional unit display name.

    Handles ``IDENTICAL``, ``TEXTTABLE``, ``BITFIELD_TEXTTABLE``, ``LINEAR``, ``RAT_FUNC``,
    ``SCALE_LINEAR_AND_TEXTTABLE``, and ``SCALE_RATIONAL_AND_TEXTTABLE`` methods, including
    ``phys_to_int``-only linear definitions. Non-linear or unsupported scales set
    ``is_fully_resolved=False`` rather than raising.
    """
    unit_name: str | None = None
    if compu_method.unit_ref is not None and workspace is not None:
        unit_obj = workspace.find(str(compu_method.unit_ref))
        if isinstance(unit_obj, ar_element.Unit):
            unit_name = extract_unit_display_name(unit_obj)

    category = compu_method.category
    if category in _UNSUPPORTED_COMPU_CATEGORIES:
        return ResolvedCompuMethod(
            name=compu_method.name,
            category=category,
            unit=unit_name,
            is_fully_resolved=False,
        )

    rational_scales: list[RationalScalingInfo] = []
    value_table: list[ValueTableEntry] = []
    fully_resolved = True

    if compu_method.int_to_phys is not None and compu_method.int_to_phys.compu_scales:
        for scale in compu_method.int_to_phys.compu_scales:
            lower = _to_closed_int_limit(scale.lower_limit, scale.lower_limit_type, is_lower=True)
            upper = _to_closed_int_limit(scale.upper_limit, scale.upper_limit_type, is_lower=False)
            if isinstance(scale.content, ar_element.CompuConst) and isinstance(scale.content.value, str):
                if lower is None:
                    fully_resolved = False
                    continue
                resolved_upper = lower if upper is None else upper
                symbol = scale.symbol or scale.label
                value_table.append(
                    ValueTableEntry(
                        lower_limit=lower,
                        upper_limit=resolved_upper,
                        label=scale.content.value,
                        symbol=symbol,
                        mask=scale.mask,
                    )
                )
            elif isinstance(scale.content, ar_element.CompuRational):
                rs = rational_to_scaling(
                    scale.content,
                    lower_limit=lower,
                    upper_limit=upper,
                    unit=unit_name,
                    max_denominator=max_denominator,
                )
                if rs is not None:
                    rational_scales.append(rs)
                else:
                    fully_resolved = False
            else:
                fully_resolved = False
    elif compu_method.phys_to_int is not None and compu_method.phys_to_int.compu_scales:
        for scale in compu_method.phys_to_int.compu_scales:
            rs = _invert_phys_to_int_scale(scale, unit_name, max_denominator)
            if rs is not None:
                rational_scales.append(rs)
            else:
                fully_resolved = False
    elif category not in (None, "IDENTICAL"):
        fully_resolved = False

    return ResolvedCompuMethod(
        name=compu_method.name,
        category=category,
        rational_scales=tuple(rational_scales),
        value_table=tuple(value_table),
        unit=unit_name,
        is_fully_resolved=fully_resolved,
    )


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
    prefer_int = not is_float_type(impl_type)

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


def _extract_scalar_value_impl(
    value_spec: Any,
    workspace: Workspace,
    compu_method: ar_element.CompuMethod | None,
    impl_type: rte_element.ImplementationType | None,
    visited: frozenset[str],
) -> int | float | None:
    prefer_int = not is_float_type(impl_type)

    if isinstance(value_spec, ar_element.ConstantReference) and value_spec.constant_ref is not None:
        ref_str = str(value_spec.constant_ref)
        if ref_str in visited:
            raise ModelValidationError(f"Cyclic ConstantReference detected involving '{ref_str}'")
        const_spec = workspace.find(ref_str)
        if isinstance(const_spec, ar_element.ConstantSpecification):
            return _extract_scalar_value_impl(
                const_spec.value, workspace, compu_method, impl_type, visited | {ref_str}
            )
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
            raw = _unwrap_sw_value(first)
            if isinstance(raw, (int, float, str)):
                result = phys_to_internal(raw, compu_method, prefer_int=prefer_int)
    return result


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
    return _extract_scalar_value_impl(value_spec, workspace, compu_method, impl_type, frozenset())


def _unwrap_sw_value(item: Any) -> Any:
    raw = item
    if isinstance(raw, ar_element.NumericalOrText):
        raw = raw.vf if raw.vf is not None else raw.vt
    if isinstance(raw, ar_element.NumericalValue):
        raw = raw.value
    return raw


def _get_first_props_cond(
    props: ar_element.SwDataDefProps | None,
) -> ar_element.SwDataDefPropsConditional | None:
    if props is not None and props.variants:
        return props.variants[0]
    return None


def find_compu_method_for_type(
    workspace: Workspace | None,
    impl_type: rte_element.ImplementationType | None = None,
    app_type: ar_element.ApplicationDataType | None = None,
) -> ar_element.CompuMethod | None:
    """Find the XML :class:`~autosar.xml.element.CompuMethod` associated with a data type.

    Checks ``app_type`` first (when an ``ApplicationPrimitiveDataType`` defines one),
    then walks ``impl_type`` along any ``TYPE_REFERENCE`` (``RefType``) chain.
    """
    if workspace is None:
        return None
    if isinstance(app_type, ar_element.ApplicationPrimitiveDataType):
        cond = _get_first_props_cond(app_type.sw_data_def_props)
        if cond is not None and cond.compu_method_ref is not None:
            obj = workspace.find(str(cond.compu_method_ref))
            if isinstance(obj, ar_element.CompuMethod):
                return obj

    current = impl_type
    visited: set[str] = set()
    while current is not None and current.ref not in visited:
        visited.add(current.ref)
        if current.compu_method_ref is not None:
            obj = workspace.find(str(current.compu_method_ref))
            if isinstance(obj, ar_element.CompuMethod):
                return obj
        if isinstance(current, rte_element.RefType):
            current = current.impl_type
        else:
            break
    return None


def find_data_constraint_for_type(
    workspace: Workspace | None,
    impl_type: rte_element.ImplementationType | None = None,
    app_type: ar_element.ApplicationDataType | None = None,
) -> ar_element.DataConstraint | None:
    """Find the XML :class:`~autosar.xml.element.DataConstraint` associated with a data type.

    Checks ``app_type`` first (when an ``ApplicationPrimitiveDataType`` defines one),
    then walks ``impl_type`` along any ``TYPE_REFERENCE`` (``RefType``) chain.
    """
    if workspace is None:
        return None
    if isinstance(app_type, ar_element.ApplicationPrimitiveDataType):
        cond = _get_first_props_cond(app_type.sw_data_def_props)
        if cond is not None and cond.data_constraint_ref is not None:
            obj = workspace.find(str(cond.data_constraint_ref))
            if isinstance(obj, ar_element.DataConstraint):
                return obj

    current = impl_type
    visited: set[str] = set()
    while current is not None and current.ref not in visited:
        visited.add(current.ref)
        if current.data_constraint_ref is not None:
            obj = workspace.find(str(current.data_constraint_ref))
            if isinstance(obj, ar_element.DataConstraint):
                return obj
        if isinstance(current, rte_element.RefType):
            current = current.impl_type
        else:
            break
    return None


def _has_text_table(compu_method: ar_element.CompuMethod | None) -> bool:
    if compu_method is None or compu_method.int_to_phys is None:
        return False
    for scale in compu_method.int_to_phys.compu_scales or ():
        if isinstance(scale.content, ar_element.CompuConst) and isinstance(scale.content.value, str):
            return True
    return False


def _coerce_numeric_for_type(
    value: int | float,
    impl_type: rte_element.ImplementationType | None,
) -> int | float | bool:
    if is_boolean_type(impl_type):
        return bool(value)
    if is_float_type(impl_type):
        return float(value)
    return value


def _evaluate_text_value(
    text: str,
    compu_method: ar_element.CompuMethod | None,
    impl_type: rte_element.ImplementationType | None,
) -> int | float | bool | str:
    if is_string_array_type(impl_type) or is_character_type(impl_type):
        return str(text)
    if _has_text_table(compu_method):
        mapped = phys_to_internal(text, compu_method, prefer_int=not is_float_type(impl_type))
        return _coerce_numeric_for_type(mapped, impl_type)
    return str(text)


def _reshape_list(items: list[Any], dims: list[int]) -> list[Any]:
    if len(dims) <= 1:
        return items
    stride = math.prod(dims[1:])
    return [
        _reshape_list(items[idx * stride:(idx + 1) * stride], dims[1:])
        for idx in range(dims[0])
    ]


def _resolve_app_array_element_type(
    workspace: Workspace | None,
    app_type: ar_element.ApplicationDataType | None,
) -> ar_element.ApplicationDataType | None:
    if workspace is None or not isinstance(app_type, ar_element.ApplicationArrayDataType):
        return None
    if app_type.element is not None and app_type.element.type_ref is not None:
        elem_obj = workspace.find(str(app_type.element.type_ref))
        if isinstance(elem_obj, ar_element.ApplicationDataType):
            return elem_obj
    return None


def _resolve_app_record_member_types(
    workspace: Workspace | None,
    app_type: ar_element.ApplicationDataType | None,
) -> dict[str, ar_element.ApplicationDataType]:
    result: dict[str, ar_element.ApplicationDataType] = {}
    if workspace is None or not isinstance(app_type, ar_element.ApplicationRecordDataType):
        return result
    for rec_elem in app_type.elements:
        if rec_elem.type_ref is not None:
            member_obj = workspace.find(str(rec_elem.type_ref))
            if isinstance(member_obj, ar_element.ApplicationDataType):
                result[rec_elem.name] = member_obj
    return result


def _evaluate_array_value(
    value_spec: ar_element.ArrayValueSpecification,
    workspace: Workspace | None,
    impl_type: rte_element.ImplementationType | None,
    app_type: ar_element.ApplicationDataType | None,
    dim_index: int,
    visited: frozenset[str],
) -> list[Any]:
    resolved_impl = impl_type.resolve() if impl_type is not None else None
    elem_impl: rte_element.ImplementationType | None = None
    elem_app: ar_element.ApplicationDataType | None = None
    next_dim_index = 0

    if isinstance(resolved_impl, rte_element.ArrayType):
        if dim_index + 1 < len(resolved_impl.sub_elements):
            elem_impl = resolved_impl
            elem_app = app_type
            next_dim_index = dim_index + 1
        else:
            elem_impl = resolved_impl.element_type
            elem_app = _resolve_app_array_element_type(workspace, app_type)
    else:
        elem_app = _resolve_app_array_element_type(workspace, app_type)

    return [
        _evaluate_value_impl(
            elem_spec,
            workspace,
            compu_method=None,
            impl_type=elem_impl,
            app_type=elem_app,
            dim_index=next_dim_index,
            visited=visited,
        )
        for elem_spec in value_spec.elements
    ]


def _evaluate_record_value(
    value_spec: ar_element.RecordValueSpecification,
    workspace: Workspace | None,
    impl_type: rte_element.ImplementationType | None,
    app_type: ar_element.ApplicationDataType | None,
    visited: frozenset[str],
) -> dict[str, Any] | list[Any]:
    resolved_impl = impl_type.resolve() if impl_type is not None else None
    if isinstance(resolved_impl, (rte_element.RecordType, rte_element.UnionType)):
        app_members = _resolve_app_record_member_types(workspace, app_type)
        members = [m for m in resolved_impl.sub_elements if m.name is not None]
        member_by_name = {m.name: m for m in members if m.name is not None}

        # Match by SHORT-LABEL when all fields carry unique labels matching member names.
        field_labels = [f.label for f in value_spec.fields]
        use_labels = (
            bool(value_spec.fields)
            and all(isinstance(lbl, str) and lbl in member_by_name for lbl in field_labels)
            and len(set(field_labels)) == len(field_labels)
        )
        result: dict[str, Any] = {}
        if use_labels:
            for field_spec in value_spec.fields:
                assert field_spec.label is not None
                member = member_by_name[field_spec.label]
                assert member.name is not None
                result[member.name] = _evaluate_value_impl(
                    field_spec,
                    workspace,
                    compu_method=None,
                    impl_type=member.data_type,
                    app_type=app_members.get(member.name),
                    dim_index=0,
                    visited=visited,
                )
            return result

        if len(value_spec.fields) > len(members):
            raise ModelValidationError(
                f"RecordValueSpecification has {len(value_spec.fields)} fields, "
                f"exceeding {len(members)} members of '{resolved_impl.name}'"
            )
        for member, field_spec in zip(members, value_spec.fields):
            assert member.name is not None
            result[member.name] = _evaluate_value_impl(
                field_spec,
                workspace,
                compu_method=None,
                impl_type=member.data_type,
                app_type=app_members.get(member.name),
                dim_index=0,
                visited=visited,
            )
        return result

    # Untyped RecordValueSpecification fallback
    if not value_spec.fields:
        return {}
    labels = [f.label for f in value_spec.fields]
    if all(isinstance(lbl, str) and bool(lbl) for lbl in labels) and len(set(labels)) == len(labels):
        return {
            str(field_spec.label): _evaluate_value_impl(
                field_spec,
                workspace,
                compu_method=None,
                impl_type=None,
                app_type=None,
                dim_index=0,
                visited=visited,
            )
            for field_spec in value_spec.fields
        }
    return [
        _evaluate_value_impl(
            field_spec,
            workspace,
            compu_method=None,
            impl_type=None,
            app_type=None,
            dim_index=0,
            visited=visited,
        )
        for field_spec in value_spec.fields
    ]


def _evaluate_application_value(
    value_spec: ar_element.ApplicationValueSpecification,
    workspace: Workspace | None,
    compu_method: ar_element.CompuMethod | None,
    impl_type: rte_element.ImplementationType | None,
    app_type: ar_element.ApplicationDataType | None,
) -> Any:
    cont = value_spec.sw_value_cont
    if cont is None or cont.sw_values_phys is None or not cont.sw_values_phys.values:
        return None

    raw_items = [_unwrap_sw_value(v) for v in cont.sw_values_phys.values]
    resolved_impl = impl_type.resolve() if impl_type is not None else None

    if isinstance(resolved_impl, rte_element.ArrayType):
        if is_string_array_type(resolved_impl) and len(raw_items) == 1 and isinstance(raw_items[0], str):
            return str(raw_items[0])
        elem_impl = resolved_impl.element_type
        elem_app = _resolve_app_array_element_type(workspace, app_type)
        elem_compu = find_compu_method_for_type(workspace, elem_impl, elem_app)
        prefer_int = not is_float_type(elem_impl)
        converted: list[Any] = []
        for raw in raw_items:
            if isinstance(raw, str):
                converted.append(_evaluate_text_value(raw, elem_compu, elem_impl))
            elif isinstance(raw, (int, float)):
                internal = phys_to_internal(raw, elem_compu, prefer_int=prefer_int)
                converted.append(_coerce_numeric_for_type(internal, elem_impl))
            else:
                converted.append(raw)
        dims = resolved_impl.dimensions
        if len(dims) > 1 and math.prod(dims) == len(converted):
            return _reshape_list(converted, dims)
        return converted

    effective_compu = compu_method if compu_method is not None else find_compu_method_for_type(
        workspace, impl_type, app_type
    )
    prefer_int = not is_float_type(impl_type)

    def _convert_single(raw: Any) -> Any:
        if isinstance(raw, str):
            return _evaluate_text_value(raw, effective_compu, impl_type)
        if isinstance(raw, (int, float)):
            internal = phys_to_internal(raw, effective_compu, prefer_int=prefer_int)
            return _coerce_numeric_for_type(internal, impl_type)
        return raw

    if len(raw_items) == 1:
        return _convert_single(raw_items[0])
    return [_convert_single(raw) for raw in raw_items]


def _evaluate_value_impl(  # pylint: disable=too-many-arguments,too-many-return-statements,too-many-branches
    value_spec: Any,
    workspace: Workspace | None,
    *,
    compu_method: ar_element.CompuMethod | None,
    impl_type: rte_element.ImplementationType | None,
    app_type: ar_element.ApplicationDataType | None,
    dim_index: int,
    visited: frozenset[str],
) -> Any:
    if value_spec is None:
        return None

    if isinstance(value_spec, ar_element.ConstantSpecification):
        spec_ref = str(value_spec.ref()) if value_spec.ref() is not None else None
        next_visited = visited | {spec_ref} if spec_ref is not None else visited
        return _evaluate_value_impl(
            value_spec.value,
            workspace,
            compu_method=compu_method,
            impl_type=impl_type,
            app_type=app_type,
            dim_index=dim_index,
            visited=next_visited,
        )

    if isinstance(value_spec, ar_element.ConstantReference):
        if value_spec.constant_ref is None:
            return None
        ref_str = str(value_spec.constant_ref)
        if ref_str in visited:
            raise ModelValidationError(f"Cyclic ConstantReference detected involving '{ref_str}'")
        if workspace is None:
            raise ModelValidationError(f"Workspace is required to resolve ConstantReference '{ref_str}'")
        const_spec = workspace.find(ref_str)
        if not isinstance(const_spec, ar_element.ConstantSpecification):
            raise ModelValidationError(f"Unresolved ConstantReference '{ref_str}'")
        return _evaluate_value_impl(
            const_spec.value,
            workspace,
            compu_method=compu_method,
            impl_type=impl_type,
            app_type=app_type,
            dim_index=dim_index,
            visited=visited | {ref_str},
        )

    if isinstance(value_spec, ar_element.NumericalValueSpecification):
        if isinstance(value_spec.value, (int, float)):
            return _coerce_numeric_for_type(value_spec.value, impl_type)
        return None

    if isinstance(value_spec, ar_element.TextValueSpecification):
        if not isinstance(value_spec.value, str):
            return None
        effective_compu = compu_method if compu_method is not None else find_compu_method_for_type(
            workspace, impl_type, app_type
        )
        return _evaluate_text_value(value_spec.value, effective_compu, impl_type)

    if isinstance(value_spec, ar_element.ArrayValueSpecification):
        return _evaluate_array_value(value_spec, workspace, impl_type, app_type, dim_index, visited)

    if isinstance(value_spec, ar_element.RecordValueSpecification):
        return _evaluate_record_value(value_spec, workspace, impl_type, app_type, visited)

    if isinstance(value_spec, ar_element.ApplicationValueSpecification):
        return _evaluate_application_value(value_spec, workspace, compu_method, impl_type, app_type)

    if isinstance(value_spec, ar_element.NotAvailableValueSpecification):
        return value_spec.default_pattern

    return None


def evaluate_value(
    value_spec: Any,
    workspace: Workspace | None = None,
    *,
    compu_method: ar_element.CompuMethod | None = None,
    impl_type: rte_element.ImplementationType | None = None,
    app_type: ar_element.ApplicationDataType | None = None,
) -> Any:
    """Recursively evaluate a :class:`~autosar.xml.element.ValueSpecification` into native Python values.

    Handles scalar and composite specifications:

    * :class:`~autosar.xml.element.NumericalValueSpecification` -> ``int | float | bool``
    * :class:`~autosar.xml.element.TextValueSpecification` -> ``str`` (for character/string types
      or when no text-table ``CompuMethod`` applies) or ``int | float | bool`` (for ``TEXTTABLE`` labels)
    * :class:`~autosar.xml.element.ArrayValueSpecification` -> ``list`` (including multi-dimensional arrays)
    * :class:`~autosar.xml.element.RecordValueSpecification` -> ``dict[str, Any]`` (keyed by struct member
      names when ``impl_type`` is a ``RecordType``/``UnionType`` or when unique ``SHORT-LABEL`` values exist,
      otherwise ``list``)
    * :class:`~autosar.xml.element.ApplicationValueSpecification` -> scalar, ``str``, or ``list``
    * :class:`~autosar.xml.element.ConstantReference` / :class:`~autosar.xml.element.ConstantSpecification`
      -> recursively resolved with cycle detection
    * :class:`~autosar.xml.element.NotAvailableValueSpecification` -> ``default_pattern`` or ``None``
    """
    return _evaluate_value_impl(
        value_spec,
        workspace,
        compu_method=compu_method,
        impl_type=impl_type,
        app_type=app_type,
        dim_index=0,
        visited=frozenset(),
    )
