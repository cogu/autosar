"""Computation method elements."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Unpack

from autosar.xml.base import ARObject, convenience_function
from autosar.xml.element._base import ARElement, _IdentifiableKwargs
from autosar.xml.element.documentation import MultiLanguageOverviewParagraph
import autosar.xml.enumeration as ar_enum
import autosar.xml.exception as ar_except
from autosar.xml.reference import CompuMethodRef, UnitRef


_Coefficients = list[int] | list[float] | list[int | float] | tuple[int | float, ...]


class CompuRational(ARObject):
    """Rational function coefficients (``numerator`` and ``denominator``) for linear or rational scaling.

    .. XML Mapping:
       Complex type AR:COMPU-RATIONAL-COEFFS.
       Tag variants: 'COMPU-RATIONAL-COEFFS'
    """

    def __init__(self,
                 numerator: _Coefficients | None,
                 denominator: _Coefficients | None = None) -> None:
        super().__init__()
        if numerator is not None:
            if not isinstance(numerator, (tuple, list)):
                raise TypeError("Parameter for 'numerator' must be either a list or a tuple")
            self.numerator = tuple(numerator)
        else:
            self.numerator = None
        if denominator is not None:
            if not isinstance(denominator, (tuple, list)):
                raise TypeError("Parameter for 'denominator' must be either a list or a tuple")
            self.denominator = tuple(denominator)
        else:
            self.denominator = None


class CompuConst(ARObject):
    """Constant numeric or text value used inside a :class:`CompuScale` (handles numeric and text content
    dynamically).

    .. XML Mapping:
       Complex type AR:COMPU-CONST.
       Tag variants: 'COMPU-CONST' | 'COMPU-DEFAULT-VALUE' | 'COMPU-INVERSE-VALUE'
    """

    def __init__(self, value: int | float | str) -> None:
        super().__init__()
        self.value = value


class CompuScale(ARObject):
    """Single interval or enumerator entry inside a :class:`Computation`, pairing lower/upper bounds with a
    :class:`CompuConst` or :class:`CompuRational` conversion and optional bitfield ``mask``.

    .. XML Mapping:
       Complex type AR:COMPU-SCALE.
       Tag variants: 'BUFFER-COMPUTATION' | 'COMPU-SCALE'
    """

    def __init__(self,
                 content: CompuConst | CompuRational | None = None,
                 lower_limit: int | float | str | None = None,
                 upper_limit: int | float | str | None = None,
                 label: str | None = None,
                 symbol: str | None = None,
                 desc: MultiLanguageOverviewParagraph | None = None,
                 mask: int | None = None,
                 inverse_value: CompuConst | int | float | str | None = None,
                 lower_limit_type: ar_enum.IntervalType = ar_enum.IntervalType.CLOSED,
                 upper_limit_type: ar_enum.IntervalType = ar_enum.IntervalType.CLOSED,
                 a2l_display_text: str | None = None) -> None:
        super().__init__()
        # CHOICE(COMPU-SCALE-CONSTANT-CONTENTS, COMPU-SCALE-RATIONAL-FORMULA)
        self.content = content
        self.a2l_display_text: str | None = None    # .A-2-L-DISPLAY-TEXT
        self._assign_optional_strict("a2l_display_text", a2l_display_text, str)
        self.label = label                          # .SHORT-LABEL
        self.symbol = symbol                        # .SYMBOL
        self.desc = desc                            # .DESC
        self.mask = mask                            # .MASK
        self.lower_limit = lower_limit              # .LOWER-LIMIT
        self.upper_limit = upper_limit              # .UPPER-LIMIT
        self.inverse_value: CompuConst | None = None  # .COMPU-INVERSE-VALUE
        if inverse_value is not None:
            if isinstance(inverse_value, CompuConst):
                self.inverse_value = inverse_value
            elif isinstance(inverse_value, (int, float, str)):
                self.inverse_value = CompuConst(inverse_value)
            else:
                raise TypeError(f"Invalid type for 'inverse_value': {str(type(inverse_value))}")
        self.lower_limit_type = lower_limit_type    # .LOWER-LIMIT@INTERVAL-TYPE
        self.upper_limit_type = upper_limit_type    # .UPPER-LIMIT@INTERVAL-TYPE
        # .VARIATION-POINT not supported

    @property
    def content_type(self) -> ar_enum.CompuScaleContent:
        """Return what kind of content does this CompuScale have."""
        if isinstance(self.content, CompuConst):
            return ar_enum.CompuScaleContent.CONSTANT
        elif isinstance(self.content, CompuRational):
            return ar_enum.CompuScaleContent.RATIONAL
        else:
            return ar_enum.CompuScaleContent.NONE


class Computation(ARObject):
    """Direction-specific conversion table holding :class:`CompuScale` entries and an optional default value.

    .. XML Mapping:
       Complex type AR:COMPU.
       Tag variants: 'COMPU-INTERNAL-TO-PHYS' | 'COMPU-PHYS-TO-INTERNAL'
    """

    def __init__(self,
                 compu_scales: list[CompuScale] | None = None,
                 default_value: CompuConst | int | float | str | None = None) -> None:
        super().__init__()
        self.compu_scales = compu_scales
        self.default_value: CompuConst | None = None  # .COMPU-DEFAULT-VALUE
        if isinstance(default_value, CompuConst):
            self.default_value = default_value
        elif isinstance(default_value, (int, float, str)):
            self.default_value = CompuConst(default_value)
        elif default_value is not None:
            raise ar_except.ElementTypeError("default_value", (CompuConst, int, float, str), default_value)

    @convenience_function
    @classmethod
    def make_value_table(
        cls: type[Computation],
        elements: Iterable[
            str
            | tuple[int | float | str | None, int | float | str]
            | tuple[int | float | str | None, int | float | str | None, int | float | str]
        ],
        default_value: CompuConst | int | float | str | None = None,
        auto_label: bool = True,
    ) -> Computation:
        """Create a CompuConst-based computation from an iterable of entries.

        A string entry uses its zero-based position as both limits. A 2-tuple
        supplies a shared limit and a value; a 3-tuple supplies separate lower and
        upper limits followed by the value. Tuple values can be numbers or strings.

        If auto_label is enabled, string values also become short labels.
        """
        compu_scales = []
        for i, elem in enumerate(elements):
            label = None
            if isinstance(elem, str):
                lower_limit, upper_limit, value = i, i, elem
            elif isinstance(elem, tuple):
                if len(elem) == 2:
                    lower_limit, upper_limit, value = (elem[0], elem[0], elem[1])
                elif len(elem) == 3:
                    lower_limit, upper_limit, value = elem
                else:
                    raise ValueError(f"Invalid length of tuple: {len(elem)}")
            else:
                raise TypeError(f"Invalid type of element: {str(type(elem))}")
            if auto_label and isinstance(value, str):
                label = value
            compu_scales.append(CompuScale(CompuConst(value), lower_limit, upper_limit, label))
        return cls(compu_scales, default_value)

    @convenience_function
    @classmethod
    def make_rational(cls: type[Computation],
                      scaling_factor: int | float = 1,
                      offset: int | float = 0,
                      lower_limit: int | float | str | None = None,
                      upper_limit: int | float | str | None = None,
                      default_value: CompuConst | int | float | str | None = None,
                      lower_limit_type: ar_enum.IntervalType = ar_enum.IntervalType.CLOSED,
                      upper_limit_type: ar_enum.IntervalType = ar_enum.IntervalType.CLOSED) -> Computation:
        """Create a new Computation instance with one COMPU-SCALE containing numerator and denominator."""
        numerator = [offset, float(scaling_factor)]
        denominator = [1]
        compu_scales = [CompuScale(CompuRational(numerator, denominator),
                                   lower_limit,
                                   upper_limit,
                                   lower_limit_type=lower_limit_type,
                                   upper_limit_type=upper_limit_type)]
        return cls(compu_scales, default_value)


class CompuMethod(ARElement):
    """Computation method defining internal-to-physical and physical-to-internal conversions (e.g.
    ``TEXTTABLE``, ``BITFIELD_TEXTTABLE``, ``LINEAR``, ``RAT_FUNC``, ``IDENTICAL``).

    .. XML Mapping:
       Complex type AR:COMPU-METHOD.
       Tag variants: 'COMPU-METHOD'
    """

    def __init__(self, name: str,
                 int_to_phys: Computation | None = None,
                 phys_to_int: Computation | None = None,
                 unit_ref: UnitRef | None = None,
                 display_format: str | None = None,
                 **kwargs: Unpack[_IdentifiableKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.int_to_phys = int_to_phys        # .COMPU-INTERNAL-TO-PHYS
        self.phys_to_int = phys_to_int        # .COMPU-PHYS-TO-INTERNAL
        self.unit_ref = unit_ref              # .UNIT-REF
        self.display_format = display_format  # .DISPLAY-FORMAT

    def ref(self) -> CompuMethodRef | None:
        """Return reference to this element or None if not yet part of a package."""
        ref_str = self._calc_ref_string()
        return None if ref_str is None else CompuMethodRef(ref_str)


__all__ = [
    "CompuRational",
    "CompuConst",
    "CompuScale",
    "Computation",
    "CompuMethod",
]
