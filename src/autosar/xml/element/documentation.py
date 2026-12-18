"""Documentation elements"""

from __future__ import annotations

from collections.abc import Iterable
import datetime
import re
from typing import Self, TypeGuard, TypedDict, Unpack

from autosar.xml.base import ARObject, convenience_function
import autosar.xml.enumeration as ar_enum
import autosar.xml.exception as ar_except

SingleLanguageText = tuple[ar_enum.Language, str]
_SINGLE_LANGUAGE_TEXT_TYPE = "tuple[Language, str]"

date_re = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|([+\-][0-9]{2}:[0-9]{2})))?")

revision_label_string_re = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+([\._;].*)?")


def _is_single_language_text(value: object) -> TypeGuard[SingleLanguageText]:
    return (isinstance(value, tuple) and len(value) == 2
            and isinstance(value[0], ar_enum.Language) and isinstance(value[1], str))


class Break(ARObject):
    """Explicit line break (``<BR/>``) within formatted documentation paragraphs.

    .. XML Mapping:
       Complex type AR:BR
       Tag variants: 'BR'
    """


class Date(ARObject):
    """ISO 8601 date or timestamp wrapper (for example ``"2009-07-23"``, ``"2009-07-23T14:38:00+01:00"``, or
    ``"2009-07-23T13:38:00Z"``).

    .. XML Mapping:
       Complex type AR:DATE
       Tag variants: 'DATE'
    """

    def __init__(self, value: str | datetime.datetime | datetime.date) -> None:
        self.value: datetime.date | datetime.datetime
        if isinstance(value, str):
            self.value = self._create_from_string(value)
        elif isinstance(value, (datetime.date, datetime.datetime)):
            self.value = value
        else:
            raise TypeError(f"value: Expected string or datetime object. Got {str(type(value))}")

    def _create_from_string(self, value: str) -> datetime.date | datetime.datetime:
        match = date_re.match(value)
        if match is None or len(match.group(0)) != len(value):
            raise ValueError(f"Date string '{value}' doesn't pass regular expression check")
        if match.lastindex == 1:
            return datetime.date.fromisoformat(value)
        text = value
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        return datetime.datetime.fromisoformat(text)

    def __str__(self) -> str:
        """Convert to ISO format date/time string."""
        text = self.value.isoformat()
        if text.endswith("+00:00"):
            text = text[:-6] + "Z"
        return text


class RevisionLabelString(ARObject):
    """Structured version or revision label string (e.g. AUTOSAR release or SW version).

    .. XML Mapping:
       Complex type AR:REVISION-LABEL-STRING
       Tag variants: 'AR-RELEASE-VERSION' | 'ECU-EXTRACT-VERSION' | 'ECUC-DEF-EDITION' |
       'PRODUCT-RELEASE' | 'REVISION-LABEL' | 'REVISION-LABEL-P-1' |
       'REVISION-LABEL-P-2' | 'SW-VERSION' | 'SYSTEM-VERSION'
    """

    def __init__(self, value: str) -> None:
        match = revision_label_string_re.match(value)
        if match is None or len(match.group(0)) != len(value):
            raise ValueError(f"RevisionLabelString string '{value}' doesn't pass regular expression check")
        self.value = value

    def __str__(self) -> str:
        """Convert to string representation."""
        return self.value


class EmphasisText(ARObject):
    """Inline emphasized text with optional subscript, superscript, and technical-term markup.

    The ``elements`` list stores text and inline elements in document order.

    .. XML Mapping:
       Complex type AR:EMPHASIS-TEXT
       Tag variants: 'E'
    """

    def __init__(self,
                 elements: str | None = None,
                 color: str | None = None,
                 font: ar_enum.EmphasisFont | None = None,
                 type: ar_enum.EmphasisType | None = None) -> None:  # pylint: disable=redefined-builtin
        self.elements: list[str | Subscript | Superscript | TechnicalTerm] = []
        self.color = color  # Attribute @COLOR
        self.font = font  # Attribute @FONT
        self.type = type  # Attribute @TYPE
        if elements is not None:
            if isinstance(elements, str):
                self.elements.append(elements)
            else:
                raise ar_except.ElementTypeError("elements", str, elements)


class IndexEntry(ARObject):
    """Inline documentation index entry (plain text only).

    .. XML Mapping:
       Complex type AR:INDEX-ENTRY
       Tag variants: 'IE'
    """

    def __init__(self, text: str) -> None:
        self.text = text  # Text content


class TechnicalTerm(ARObject):
    """Inline technical term markup with optional ``tex_render`` and ``type`` attributes.

    .. XML Mapping:
       Complex type AR:TT
       Tag variants: 'TT'
    """

    def __init__(self,
                 text: str,
                 tex_render: str | None = None,
                 type: str | None = None) -> None:  # pylint: disable=redefined-builtin
        self.tex_render = tex_render  # attribute @TEX-RENDER
        self.type = type  # attribute @TYPE
        self.text = text  # Text content


class Subscript(ARObject):
    """Inline subscript text span inside formatted documentation.

    .. XML Mapping:
       Complex type AR:SUPSCRIPT
       Tag variants: 'SUB'
    """

    def __init__(self, text: str) -> None:
        self.text = text  # Simple content


class Superscript(ARObject):
    """Inline superscript text span inside formatted documentation.

    .. XML Mapping:
       Complex type AR:SUPSCRIPT
       Tag variants: 'SUP'
    """

    def __init__(self, text: str) -> None:
        self.text = text  # Simple content

    def __str__(self) -> str:
        """
        Convert to basic string
        """
        return "^" + self.text


class LanguageSpecific(ARObject):
    """Base class for documentation elements tagged with an ISO :class:`~autosar.xml.enumeration.Language`.

    .. XML Mapping:
       Group AR:LANGUAGE-SPECIFIC
    """

    def __init__(self, language: ar_enum.Language) -> None:
        assert isinstance(language, ar_enum.Language)
        self.language = language  # Attribute @L


_LongNamePart = str | TechnicalTerm | EmphasisText | IndexEntry | Subscript | Superscript
_ParagraphPart = _LongNamePart | Break


class MixedContentForLongName(LanguageSpecific):
    """Base mixin for mixed-content long names combining plain strings and inline markup elements.

    .. XML Mapping:
       Group AR:MIXED-CONTENT-FOR-LONG-NAME
    """

    def __init__(self, language: ar_enum.Language) -> None:
        super().__init__(language)
        self.parts: list[_LongNamePart] = []

    def append(self, part: _LongNamePart) -> None:
        """
        Checks type validity before adding element to elements
        """
        if isinstance(part, _LongNamePart):
            self.parts.append(part)
        else:
            raise TypeError('Unsupported element type: ' + str(type(part)))


class MixedContentForOverviewParagraph(LanguageSpecific):
    """Base mixin for mixed-content overview paragraphs combining strings, breaks, and inline markup.

    .. XML Mapping:
       Group AR:MIXED-CONTENT-FOR-OVERVIEW-PARAGRAPH
    """

    def __init__(self, language: ar_enum.Language) -> None:
        super().__init__(language)
        self.parts: list[_ParagraphPart] = []
        # Unsupported elements:
        # FT : AR:SL-OVERVIEW-PARAGRAPH
        # TRACE-REF: Complex type
        # XREF: AR:-XREF-TARGET

    def append(self, part: _ParagraphPart) -> None:
        """
        Checks type validity before adding element to elements
        """
        if isinstance(part, _ParagraphPart):
            self.parts.append(part)
        else:
            raise TypeError('Unsupported element type: ' + str(type(part)))


class LanguageLongName(MixedContentForLongName):
    """Language-specific long name accepting a string or iterable of strings, :class:`TechnicalTerm`,
    :class:`EmphasisText`, :class:`IndexEntry`, :class:`Subscript`, and :class:`Superscript`.

    .. XML Mapping:
       Complex type AR:L-LONG-NAME
       Tag variants: 'L-4'
    """

    def __init__(self, language: ar_enum.Language, parts: str | Iterable[_LongNamePart] | None = None) -> None:
        super().__init__(language)
        if parts is not None:
            if isinstance(parts, str):
                self.append(parts)
            else:
                for part in parts:
                    self.append(part)


class MultilanguageLongName(ARObject):
    """Multilingual container of :class:`LanguageLongName` entries (used for ``LONG-NAME`` and ``LABEL``).

    .. XML Mapping:
       Complex type AR:MULTILANGUAGE-LONG-NAME
       Tag variants: 'LABEL' | 'LONG-NAME'
    """

    def __init__(self,
                 long_name: SingleLanguageText | LanguageLongName | None = None) -> None:
        self.elements: list[LanguageLongName] = []
        if long_name is not None:
            if isinstance(long_name, LanguageLongName):
                self.append(long_name)
            elif _is_single_language_text(long_name):
                self.append(LanguageLongName(*long_name))
            else:
                raise ar_except.ElementTypeError("long_name", (_SINGLE_LANGUAGE_TEXT_TYPE, LanguageLongName), long_name)

    def append(self, long_name: LanguageLongName) -> None:
        """
        Adds long_name to its inner list with type-check
        """
        assert isinstance(long_name, LanguageLongName)
        self.elements.append(long_name)


class LanguageOverviewParagraph(MixedContentForOverviewParagraph):
    """Language-specific overview paragraph accepting a string or iterable of strings, :class:`Break`,
    :class:`TechnicalTerm`, :class:`EmphasisText`, :class:`IndexEntry`, :class:`Subscript`, and
    :class:`Superscript`.

    .. XML Mapping:
       Complex type AR:L-OVERVIEW-PARAGRAPH
       Tag variants: 'L-2'
    """

    def __init__(self, language: ar_enum.Language, parts: str | Iterable[_ParagraphPart] | None = None) -> None:
        super().__init__(language)
        if parts is not None:
            if isinstance(parts, str):
                self.append(parts)
            else:
                for part in parts:
                    self.append(part)


class MultiLanguageOverviewParagraph(ARObject):
    """Multilingual container of :class:`LanguageOverviewParagraph` entries (used for ``DESC``, ``CHANGE``,
    ``REASON``, and ``ITEM-LABEL``).

    .. XML Mapping:
       Complex type AR:MULTI-LANGUAGE-OVERVIEW-PARAGRAPH
       Tag variants: 'CHANGE' | 'DESC' | 'ITEM-LABEL' | 'REASON'
    """

    def __init__(self,
                 paragraph: SingleLanguageText | LanguageOverviewParagraph | None = None) -> None:
        self.elements: list[LanguageOverviewParagraph] = []
        if paragraph is not None:
            if isinstance(paragraph, LanguageOverviewParagraph):
                self.append(paragraph)
            elif _is_single_language_text(paragraph):
                self.append(LanguageOverviewParagraph(*paragraph))
            else:
                raise ar_except.ElementTypeError("paragraph",
                                                 (_SINGLE_LANGUAGE_TEXT_TYPE, LanguageOverviewParagraph),
                                                 paragraph)

    def append(self, paragraph: LanguageOverviewParagraph) -> None:
        """
        Adds long_name to its inner list with type-check
        """
        assert isinstance(paragraph, LanguageOverviewParagraph)
        self.elements.append(paragraph)

    @convenience_function
    @classmethod
    def make(cls, language: ar_enum.Language, paragraph: str) -> Self:
        """

        Simplified creation method that uses a simple string as paragraph text
        """
        return cls(LanguageOverviewParagraph(language, paragraph))


class DocumentViewSelectable(ARObject):
    """Base mixin supporting documentation view filtering attributes.

    .. XML Mapping:
       Group AR:DOCUMENT-VIEW-SELECTABLE
    """

    def __init__(self,
                 semantic_information: None | str = None,
                 view: None | str = None) -> None:
        self.semantic_information = semantic_information  # Attribute 'SI'
        self.view = view  # Attribute 'VIEW'
        if semantic_information is not None and (not isinstance(semantic_information, str)):
            raise TypeError(
                f"semantic_information: Expected type 'str', got '{str(type(semantic_information))}'")
        if view is not None and (not isinstance(view, str)):
            raise TypeError(
                f"view: Expected type 'str', got '{str(type(view))}'")


class _DocumentViewKwargs(TypedDict, total=False):
    semantic_information: str | None
    view: str | None


class _PaginateableKwargs(_DocumentViewKwargs, total=False):
    page_break: ar_enum.PageBreak | None
    keep_with_previous: ar_enum.KeepWithPrevious | None


class Paginateable(DocumentViewSelectable):
    """Base mixin supporting ``keep_with_previous`` pagination hints.

    .. XML Mapping:
       Group AR:PAGINATEABLE
    """

    def __init__(self,
                 page_break: None | ar_enum.PageBreak = None,
                 keep_with_previous: None | ar_enum.KeepWithPrevious = None,
                 **kwargs: Unpack[_DocumentViewKwargs]) -> None:
        super().__init__(**kwargs)
        self.page_break = page_break  # Attribute 'BREAK'
        self.keep_with_previous = keep_with_previous  # Attribute 'KEEP-WITH-PREVIOUS'
        if (page_break is not None) and (not isinstance(page_break, ar_enum.PageBreak)):
            raise TypeError(
                f"page_break: Expected type 'PageBreak', got '{str(type(page_break))}'")
        if (keep_with_previous is not None) and (not isinstance(keep_with_previous, ar_enum.KeepWithPrevious)):
            raise TypeError(
                f"page_break: Expected type 'PageBreak', got '{str(type(keep_with_previous))}'")


class MixedContentForParagraph(LanguageSpecific):
    """Base mixin for mixed-content documentation paragraphs.

    .. XML Mapping:
       Group AR:MIXED-CONTENT-FOR-PARAGRAPH
    """

    def __init__(self, language: ar_enum.Language) -> None:
        super().__init__(language)
        self.parts: list[_ParagraphPart] = []
        # Unsupported elements:
        # FT : AR:SL-OVERVIEW-PARAGRAPH
        # STD: AR:STD
        # TRACE-REF : Specialization of AR:REF
        # XDOC: AR:XDOC
        # XFILE: AR:XFILE
        # XREF: AR:XREF
        # XREF-TARGET: AR:-XREF-TARGET

    def append(self, part: _ParagraphPart) -> None:
        """
        Checks type validity before adding element to elements
        """
        if isinstance(part, _ParagraphPart):
            self.parts.append(part)
        else:
            raise TypeError('Unsupported element type: ' + str(type(part)))


class LanguageParagraph(MixedContentForParagraph):
    """Language-specific documentation paragraph accepting a string or iterable of strings, :class:`Break`,
    :class:`EmphasisText`, :class:`IndexEntry`, :class:`TechnicalTerm`, :class:`Subscript`, and
    :class:`Superscript`.

    .. XML Mapping:
       Complex type AR:L-PARAGRAPH
       Tag variants: 'L-1'
    """

    def __init__(self, language: ar_enum.Language, parts: str | Iterable[_ParagraphPart] | None = None) -> None:
        super().__init__(language)
        if parts is not None:
            if isinstance(parts, str):
                self.append(parts)
            else:
                for part in parts:
                    self.append(part)


class MultiLanguageParagraph(Paginateable):
    """Multilingual container of :class:`LanguageParagraph` entries.

    .. XML Mapping:
       Complex type AR:MULTI-LANGUAGE-PARAGRAPH
       Tag variants: 'P'
    """

    def __init__(self,
                 paragraph: SingleLanguageText | LanguageParagraph | None = None,
                 help_entry: None | str = None,
                 **kwargs: Unpack[_PaginateableKwargs]) -> None:
        super().__init__(**kwargs)
        self.help_entry = help_entry  # Attribute 'HELP-ENTRY'
        self.elements: list[LanguageParagraph] = []
        if paragraph is not None:
            if isinstance(paragraph, LanguageParagraph):
                self.append(paragraph)
            elif _is_single_language_text(paragraph):
                self.append(LanguageParagraph(*paragraph))
            else:
                raise ar_except.ElementTypeError("paragraph", (_SINGLE_LANGUAGE_TEXT_TYPE, LanguageParagraph),
                                                 paragraph)

    def append(self, paragraph: LanguageParagraph) -> None:
        """
        Adds long_name to its inner list with type-check
        """
        assert isinstance(paragraph, LanguageParagraph)
        self.elements.append(paragraph)


_VerbatimPart = str | Break | EmphasisText | TechnicalTerm


class MixedContentForVerbatim(LanguageSpecific):
    """Base mixin for preformatted verbatim text (whitespace is preserved during XML round trips).

    .. XML Mapping:
       Group AR:MIXED-CONTENT-FOR-VERBATIM
    """

    def __init__(self, language: ar_enum.Language) -> None:
        super().__init__(language)
        self.parts: list[_VerbatimPart] = []
        # Unsupported elements:
        # XREF: AR:XREF

    def append(self, part: _VerbatimPart) -> None:
        """
        Checks type validity before adding element to elements
        """
        if isinstance(part, (str, Break, EmphasisText, TechnicalTerm)):
            self.parts.append(part)
        else:
            raise TypeError('Unsupported element type: ' + str(type(part)))


class LanguageVerbatim(MixedContentForVerbatim):
    """Language-specific preformatted verbatim text block.

    .. XML Mapping:
       Complex type AR:L-VERBATIM
       Tag variants: 'L-5'
    """

    def __init__(self, language: ar_enum.Language, parts: str | Iterable[_VerbatimPart] | None = None) -> None:
        super().__init__(language)
        if parts is not None:
            if isinstance(parts, str):
                self.append(parts)
            else:
                for part in parts:
                    self.append(part)


class MultiLanguageVerbatim(Paginateable):
    """Multilingual container of :class:`LanguageVerbatim` blocks.

    .. XML Mapping:
       Complex type AR:MULTI-LANGUAGE-VERBATIM
       Tag variants: 'VERBATIM'
    """

    def __init__(self,
                 element: SingleLanguageText | LanguageVerbatim | None = None,
                 allow_break: None | str = None,
                 float: None | ar_enum.Float = None,  # pylint: disable=redefined-builtin
                 page_wide: None | ar_enum.PageWide = None,
                 help_entry: None | str = None,
                 **kwargs: Unpack[_PaginateableKwargs]) -> None:
        super().__init__(**kwargs)
        self.allow_break = allow_break  # Attribute 'ALLOW-BREAK'
        self.float = float  # Attribte 'FLOAT'
        self.page_wide = page_wide  # Attribute 'PGWIDE'
        self.help_entry = help_entry  # Attribute 'HELP-ENTRY'
        self.elements: list[LanguageVerbatim] = []
        if element is not None:
            if isinstance(element, LanguageVerbatim):
                self.append(element)
            elif _is_single_language_text(element):
                self.append(LanguageVerbatim(*element))
            else:
                raise ar_except.ElementTypeError("element", (_SINGLE_LANGUAGE_TEXT_TYPE, LanguageVerbatim), element)

    def append(self, paragraph: LanguageVerbatim) -> None:
        """
        Adds long_name to its inner list with type-check
        """
        assert isinstance(paragraph, LanguageVerbatim)
        self.elements.append(paragraph)


_UnitNamePart = str | Subscript | Superscript


class MixedContentForUnitNames(ARObject):
    """Base mixin for mixed-content unit display names.

    .. XML Mapping:
       Group AR:MIXED-CONTENT-FOR-UNIT-NAMES
    """

    def __init__(self) -> None:
        self.parts: list[_UnitNamePart] = []

    def append(self, part: _UnitNamePart) -> None:
        """
        Checks type validity before adding element to elements
        """
        if isinstance(part, _UnitNamePart):
            self.parts.append(part)
        else:
            raise TypeError('Unsupported element type: ' + str(type(part)))


class SingleLanguageUnitNames(MixedContentForUnitNames):
    """Formatted display name for a physical :class:`Unit`.

    .. XML Mapping:
       Complex type AR:SINGLE-LANGUAGE-UNIT-NAMES
       Tag variants: 'DISPLAY-NAME' | 'PRM-UNIT' | 'UNIT-DISPLAY-NAME'
    """

    def __init__(self, parts: _UnitNamePart | Iterable[_UnitNamePart] | None = None) -> None:
        super().__init__()
        if parts is not None:
            if isinstance(parts, str):
                if parts:
                    self.append(parts)
            elif isinstance(parts, Iterable):
                for part in parts:
                    self.append(part)
            else:
                self.append(parts)

    def __str__(self) -> str:
        """
        Convert to string if the unit name has simple
        type (at most one part of type str).
        """
        result = []
        for part in self.parts:
            if isinstance(part, str):
                result.append(part)
            elif isinstance(part, Superscript):
                result.append(str(part))
            else:
                raise ValueError("Unable to convert to string from multiple parts")
        return "".join(result)


_DocumentationBlockElement = MultiLanguageParagraph | MultiLanguageVerbatim


class DocumentationBlock(ARObject):
    """Rich documentation container holding paragraphs and verbatim blocks.

    .. XML Mapping:
       Complex type AR:DOCUMENTATION-BLOCK
       Tag variants: 'ANNOTATION-TEXT' | 'BLUEPRINT-CONDITION' | 'BLUEPRINT-DERIVATION-GUIDE' |
       'BLUEPRINT-MAPPING-GUIDE' | 'COND' | 'CONFLICTS' | 'DEF' | 'DEPENDENCIES' |
       'DESCRIPTION' | 'INTRODUCTION' | 'MSR-QUERY-RESULT-P-2' | 'RATIONALE' |
       'REMARK' | 'SUPPORTING-MATERIAL' | 'SW-GENERIC-AXIS-DESC' | 'USE-CASE' |
       'VALUE'
    """

    def __init__(self,
                 element: _DocumentationBlockElement | Iterable[_DocumentationBlockElement] | None = None) -> None:
        self.elements: list[_DocumentationBlockElement] = []
        if element is not None:
            if isinstance(element, Iterable):
                for elem in element:
                    self.append(elem)
            else:
                self.append(element)

    def append(self, element: _DocumentationBlockElement) -> None:
        """
        Appends new element with type check
        """
        assert isinstance(element,
                          (MultiLanguageParagraph,
                           MultiLanguageVerbatim))
        self.elements.append(element)


class GeneralAnnotation(ARObject):
    """Base class for structured annotations carrying a label, origin, and documentation text.

    .. XML Mapping:
       Group AR:GENERAL-ANNOTATION
    """

    def __init__(self,
                 label: MultilanguageLongName | None = None,
                 origin: str | None = None,
                 text: DocumentationBlock | None = None) -> None:
        super().__init__()
        self.label = label  # .LABEL
        self.origin = origin  # .ANNOTATION-ORIGIN
        self.text = text  # .ANNOTATION-TEXT


class Annotation(GeneralAnnotation):
    """Concrete documentation annotation attached to an :class:`Identifiable` element.

    .. XML Mapping:
       Complex type AR:ANNOTATION
       Tag variants: 'ANNOTATION'
    """

    def __init__(self,  # pylint: disable=useless-parent-delegation
                 label: MultilanguageLongName | None = None,
                 origin: str | None = None,
                 text: DocumentationBlock | None = None) -> None:
        super().__init__(label, origin, text)


class LanguagePlainText(LanguageSpecific):
    """Language-specific plain-text entry.

    .. XML Mapping:
       Complex type AR:L-PLAIN-TEXT
       Tag variants: 'L-10'
    """

    def __init__(self, language: ar_enum.Language, text: str = "") -> None:
        super().__init__(language)
        self.text = text


LanguagePlainTextArgType = SingleLanguageText | LanguagePlainText | list[SingleLanguageText] | list[LanguagePlainText]


class MultiLanguagePlainText(ARObject):
    """Multilingual container of :class:`LanguagePlainText` entries.

    .. XML Mapping:
       Complex type AR:MULTI-LANGUAGE-PLAIN-TEXT
       Tag variants: 'GENERIC-MATH' | 'TEX-MATH' | 'USED-LANGUAGES'
    """

    def __init__(self,
                 elements: LanguagePlainTextArgType | None = None) -> None:
        super().__init__()
        self.elements: list[LanguagePlainText] = []
        if elements is not None:
            if isinstance(elements, (tuple, LanguagePlainText)):
                self.append(elements)
            elif isinstance(elements, Iterable):
                for part in elements:
                    self.append(part)
            else:
                expected_type = "tuple[enum Language, str], LanguagePlainText or list"
                actual_type = str(type(elements))
                raise TypeError(f"elements: Expected {expected_type}. Got {actual_type}")

    def append(self, element: SingleLanguageText | LanguagePlainText) -> None:
        """
        Append element to internal list of elements
        """
        if _is_single_language_text(element):
            self.elements.append(LanguagePlainText(*element))
        elif isinstance(element, LanguagePlainText):
            self.elements.append(element)
        else:
            raise ar_except.ElementTypeError("element", (_SINGLE_LANGUAGE_TEXT_TYPE, LanguagePlainText), element)


__all__ = [
    "SingleLanguageText",
    "date_re",
    "revision_label_string_re",
    "Break",
    "Date",
    "RevisionLabelString",
    "EmphasisText",
    "IndexEntry",
    "TechnicalTerm",
    "Subscript",
    "Superscript",
    "LanguageSpecific",
    "MixedContentForLongName",
    "MixedContentForOverviewParagraph",
    "LanguageLongName",
    "MultilanguageLongName",
    "LanguageOverviewParagraph",
    "MultiLanguageOverviewParagraph",
    "DocumentViewSelectable",
    "Paginateable",
    "MixedContentForParagraph",
    "LanguageParagraph",
    "MultiLanguageParagraph",
    "MixedContentForVerbatim",
    "LanguageVerbatim",
    "MultiLanguageVerbatim",
    "MixedContentForUnitNames",
    "SingleLanguageUnitNames",
    "DocumentationBlock",
    "GeneralAnnotation",
    "Annotation",
    "LanguagePlainText",
    "MultiLanguagePlainText",
    "LanguagePlainTextArgType",
]
