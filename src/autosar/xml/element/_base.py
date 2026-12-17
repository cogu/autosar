"""Foundational base classes and AdminData elements."""

from __future__ import annotations

import datetime
import re
from collections.abc import Iterable
from typing import TYPE_CHECKING, NamedTuple, TypedDict, Union, Unpack

from autosar.xml.base import ARObject
from autosar.xml.element.documentation import (
    Annotation,
    Date,
    DocumentationBlock,
    LanguagePlainText,
    MultiLanguageOverviewParagraph,
    MultiLanguagePlainText,
    MultilanguageLongName,
    RevisionLabelString,
    SingleLanguageText,
)
import autosar.xml.enumeration as ar_enum
import autosar.xml.exception as ar_except

if TYPE_CHECKING:
    # package.py depends on this module, see Referrable.root_collection()
    from autosar.xml.element.package import PackageCollection


# Helper classes


class NumericalValue:
    """Numeric value paired with an optional :class:`~autosar.xml.enumeration.ValueFormat` controlling XML
    serialization (decimal, hexadecimal, binary, or scientific).
    """

    def __init__(self,
                 value: int | float | str,
                 value_format: ar_enum.ValueFormat = ar_enum.ValueFormat.DEFAULT
                 ) -> None:
        self._value = self._validate_value(value)
        if isinstance(value, str):
            if value.startswith("0x"):
                value_format = ar_enum.ValueFormat.HEXADECIMAL
            elif value.startswith("0b"):
                value_format = ar_enum.ValueFormat.BINARY
        self.value_format = value_format

    @property
    def value(self) -> int | float:
        """Value property."""
        return self._value

    @value.setter
    def value(self, value: int | float | str) -> None:
        self._value = self._validate_value(value)

    def _validate_value(self, value: int | float | str) -> int | float:
        if isinstance(value, (int, float)):
            return value
        elif isinstance(value, str):
            try:
                return int(value, 0)
            except ValueError:
                return float(value)
        else:
            raise TypeError(f"Unexpected type for value {str(type(value))}")


class PositiveIntegerValue:
    """Non-negative integer value paired with an optional :class:`~autosar.xml.enumeration.ValueFormat` for XML
    serialization.
    """

    def __init__(self,
                 value: int | str,
                 value_format: ar_enum.ValueFormat = ar_enum.ValueFormat.DEFAULT
                 ) -> None:
        self._value = self._validate_value(value)
        self.value_format = value_format

    @property
    def value(self) -> int:
        """Value property."""
        return self._value

    @value.setter
    def value(self, value: int | str) -> None:
        self._value = self._validate_value(value)

    def _validate_value(self, value: int | str) -> int:
        if isinstance(value, str):
            try:
                value = int(value, 0)
            except ValueError as err:
                raise TypeError("Unable to convert to integer") from err
        if isinstance(value, int):
            if value < 0:
                raise ValueError("Value must be a positive integer")
            return value
        else:
            raise TypeError(f"Unexpected type for value {str(type(value))}")


# Base classes


class Referrable(ARObject):
    """Base class for named AUTOSAR elements that can be referenced by short name.

    A parent can be another named element or a root :class:`~autosar.xml.element.PackageCollection`.

    .. XML Mapping:
       Group AR:REFERRABLE.
    """

    def __init__(self, name: str) -> None:
        super().__init__()
        self.name: str = name  # .SHORT-NAME
        self.parent: Union[Referrable, PackageCollection, None] = None

    @property
    def short_name(self) -> str:
        """Alias for "name"."""
        return self.name

    def root_collection(self) -> Union[PackageCollection, None]:
        """Return root package collection object or None if it can't be found.

        A package collection can be either a Workspace or a Document object depending
        on how the packages/elements was created initially.
        """
        elem = self
        while elem.parent is not None:
            elem = elem.parent
        from autosar.xml.element.package import PackageCollection  # pylint: disable=import-outside-toplevel
        if isinstance(elem, PackageCollection):
            return elem
        return None

    def update_ref_parts(self, ref_parts: list[str | None]) -> None:
        """Utility method used for generating reference strings."""
        ref_parts.append(self.name)
        if self.parent is None:
            ref_parts.append(None)
        else:
            self.parent.update_ref_parts(ref_parts)

    def _calc_ref_string(self) -> str | None:
        """Calculate a reference string, returning None if a parent is missing."""
        if self.parent is None:
            return None
        ref_parts: list[str | None] = [self.name]
        self.parent.update_ref_parts(ref_parts)
        parts: list[str] = []
        for part in reversed(ref_parts):
            if part is None:
                return None
            parts.append(part)
        return '/'.join(parts)


class MultiLanguageReferrable(Referrable):
    """Base class for referrable elements supporting an optional multilingual ``long_name``.

    .. XML Mapping:
       Group AR:MULTILANGUAGE-REFERRABLE.
    """

    def __init__(self,
                 name: str,
                 long_name: Union[MultilanguageLongName, None] = None) -> None:
        super().__init__(name)
        self.long_name: MultilanguageLongName | None = None
        if long_name is not None:
            if isinstance(long_name, MultilanguageLongName):
                self.long_name = long_name
            else:
                raise TypeError(
                    f'long_name: Expected type "MultilanguageLongName", got "{str(type(long_name))}"')


class _MultiLanguageReferrableKwargs(TypedDict, total=False):
    long_name: MultilanguageLongName | None


class _IdentifiableKwargs(_MultiLanguageReferrableKwargs, total=False):
    """Inherited keywords accepted by Identifiable constructors that forward kwargs."""

    desc: MultiLanguageOverviewParagraph | tuple[ar_enum.Language, str] | str | None
    category: str | None
    uuid: str | None
    admin_data: AdminData | SpecialDataGroup | list[SpecialDataGroup] | None
    introduction: DocumentationBlock | None
    annotations: list[Annotation] | None


class Identifiable(MultiLanguageReferrable):
    """Base class for identifiable AUTOSAR elements carrying common metadata such as ``desc``, ``category``,
    ``uuid``, ``admin_data``, ``introduction``, and ``annotations``.

    .. XML Mapping:
       Group AR:IDENTIFIABLE.
    """

    def __init__(self,
                 name: str,
                 desc: Union[MultiLanguageOverviewParagraph, tuple[ar_enum.Language, str], str, None] = None,
                 category: str | None = None,
                 uuid: str | None = None,
                 admin_data: AdminData | SpecialDataGroup | list[SpecialDataGroup] | None = None,
                 *,
                 introduction: DocumentationBlock | None = None,
                 annotations: list[Annotation] | None = None,
                 **kwargs: Unpack[_MultiLanguageReferrableKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.desc: MultiLanguageOverviewParagraph | None = None
        self.category: str | None = None
        self.introduction: DocumentationBlock | None = None
        self.annotations: list[Annotation] | None = None
        self.uuid: str | None = None
        self.admin_data: AdminData | None = None
        if desc is not None:
            if isinstance(desc, MultiLanguageOverviewParagraph):
                self.desc = desc
            elif isinstance(desc, str):
                self.desc = MultiLanguageOverviewParagraph.make(ar_enum.Language.FOR_ALL, desc)
            elif isinstance(desc, tuple) and len(desc) == 2:
                self.desc = MultiLanguageOverviewParagraph.make(*desc)
            else:
                raise TypeError(f"Invalid type for argument 'desc': {str(type(desc))}")
        self._assign_optional('category', category, str)
        self._assign_optional('uuid', uuid, str)
        self._assign_optional_strict('introduction', introduction, DocumentationBlock)
        if annotations is not None:
            if not isinstance(annotations, list):
                raise ar_except.AssignmentTypeError("annotations", "list[Annotation]", annotations)
            for annotation in annotations:
                if not isinstance(annotation, Annotation):
                    raise ar_except.ElementTypeError("annotations", Annotation, annotation)
            self.annotations = annotations.copy()
        if admin_data is not None:
            if isinstance(admin_data, AdminData):
                self.admin_data = admin_data
            elif isinstance(admin_data, (SpecialDataGroup, Iterable)):
                self.admin_data = AdminData(admin_data)
            else:
                expected_type = "AdminData"
                actual_type = str(type(admin_data))
                raise TypeError(f"admin_data: Expected type {expected_type}. Got {actual_type}")


class CollectableElement(Identifiable):
    """Base class for elements that can be appended directly to a :class:`~autosar.xml.element.Package` (either
    sub-packages or :class:`ARElement` instances).

    .. XML Mapping:
       Group AR:COLLECTABLE-ELEMENT.
       AR:PACKAGE or AR-ELEMENT.
    """


class ARElement(CollectableElement):
    """Base class for standalone AUTOSAR package elements (``AR-ELEMENT``).

    .. XML Mapping:
       Group AR:AR-ELEMENT.
    """


# Utility functions


def make_unique_name_in_list(elements: Iterable[Referrable], base_name: str) -> str:
    """Attempt to find a unique name among the supplied elements.

    This function can modify the names of the supplied elements.
    If an element with the name base_name already exists in the list it will
    append "_0" to the existing element and any newly added element will have
    its suffix automatically increased by 1.
    Returns a new name which is guaranteed to be unique in the given list.
    """
    has_index = False
    highest_index = 0
    unpatched_elem: Referrable | None = None
    expr = re.compile(base_name + r'_(\d+)')
    for element in elements:
        result = expr.match(element.name)
        if result is not None:
            has_index = True
            index = int(result.group(1))
            highest_index = max(highest_index, index)
        elif element.name == base_name:
            unpatched_elem = element
    if unpatched_elem is not None:
        unpatched_elem.name = '_'.join([unpatched_elem.name, '0'])
    if has_index or unpatched_elem is not None:
        return '_'.join([base_name, str(highest_index + 1)])
    else:
        return base_name


# --- Admin data elements


class SpecialDataElement(NamedTuple):
    """Text entry (``SD``) inside a :class:`SpecialDataGroup` with optional ``gid`` identifier.

    .. XML Mapping:
       Complex type AR:SD.
       Tag variants: 'SD'
    """

    text: str
    gid: str | None = None


class SpecialDataValue(NamedTuple):
    """Numerical entry (``SDF``) inside a :class:`SpecialDataGroup` with optional ``gid`` identifier.

    .. XML Mapping:
       Complex type AR:SDF.
       Tag variants: 'SDF'
    """

    value: int | float
    gid: str | None = None


SpecialDataGroupContent = Union[str,
                                int,
                                float,
                                tuple[str, str],
                                tuple[str, int | float],
                                SpecialDataElement,
                                "SpecialDataGroup",
                                dict]


class SpecialDataGroup(ARObject):
    """Vendor- or tool-specific special data group (``SDG``) inside :class:`AdminData`.

    ``content`` may be any of:

    1. ``str``: Plain text ``<SD>`` element without ``GID``.
    2. ``int`` or ``float``: Numerical ``<SDF>`` element without ``GID``.
    3. ``tuple[str, str]``: ``(gid, text)`` pair for ``<SD GID="...">text</SD>``.
    4. ``tuple[str, int | float]``: ``(gid, value)`` pair for ``<SDF GID="...">value</SDF>``.
    5. A :class:`SpecialDataElement` or :class:`SpecialDataValue` instance.
    6. A ``dict`` representing a nested :class:`SpecialDataGroup`.
    7. A ``list`` combining any of the forms above.

    .. XML Mapping:
       Complex type AR:SDG.
       Tag variants: 'SDG'
    """

    def __init__(self,
                 gid: str | None = None,
                 content: list[SpecialDataGroupContent] | SpecialDataGroupContent | None = None,
                 caption: str | None = None,) -> None:
        super().__init__()
        # GID attribute
        self.gid: str | None = None
        # .SDG-CAPTION
        self.caption: str | None = None
        # SDG-CONTENTS
        self.content: list[SpecialDataElement | SpecialDataGroup | SpecialDataValue] = []
        self._assign_optional("gid", gid, str)
        self._assign_optional("caption", caption, str)
        if content is not None:
            if isinstance(content, list):
                for elem in content:
                    self.append_content(elem)
            else:
                self.append_content(content)

    def append_content(self, content: SpecialDataGroupContent) -> None:
        """Add new content to internal content list.

        When adding nested content (SpecialDataGroup inside SpecialDataGroup) use the dict type.
        Valid dictionary keys are:
        - gid: str
        - caption: str
        - content: str | tuple[str, str] | SpecialDataElement | list | dict
        """
        if isinstance(content, dict):
            child_gid = content.get("gid")
            child_content = content.get("content")
            child_caption = content.get("caption")
            nested = SpecialDataGroup(child_gid, child_content, child_caption)
            self.content.append(nested)
        elif isinstance(content, (SpecialDataElement, SpecialDataGroup)):
            self.content.append(content)
        elif isinstance(content, str):
            self.content.append(SpecialDataElement(content))
        elif isinstance(content, (int, float)):
            self.content.append(SpecialDataValue(content))
        elif isinstance(content, tuple):
            if len(content) != 2:
                raise ValueError("content: Length of tuple must be exactly 2")
            if not isinstance(content[0], str):
                expected_type = "string"
                actual_type = str(type(content[0]))
                raise TypeError(f"content: First tuple element must be of type {expected_type}. Got {actual_type}")
            if isinstance(content[1], str):
                self.content.append(SpecialDataElement(content[1], gid=content[0]))
            elif isinstance(content[1], (int, float)):
                self.content.append(SpecialDataValue(content[1], gid=content[0]))
            else:
                expected_type = "string, int or float"
                actual_type = str(type(content[1]))
                raise TypeError(f"content: Second tuple element must be of type {expected_type}. Got {actual_type}")
        else:
            raise TypeError(f"content: Unsupported type '{str(type(content))}'")


class Modification(ARObject):
    """Single change entry (``change`` and optional ``reason``) within a :class:`DocRevision`.

    .. XML Mapping:
       Complex type AR:MODIFICATION.
       Tag variants: 'MODIFICATION'
    """

    def __init__(self,
                 change: MultiLanguageOverviewParagraph | tuple[ar_enum.Language, str] | None = None,
                 reason: MultiLanguageOverviewParagraph | tuple[ar_enum.Language, str] | None = None) -> None:
        super().__init__()
        # .CHANGE
        self.change: MultiLanguageOverviewParagraph | None = None
        # .REASON
        self.reason: MultiLanguageOverviewParagraph | None = None
        expected_type = "MultiLanguageOverviewParagraph or tuple[enum Language, str]"
        if change is not None:
            if isinstance(change, MultiLanguageOverviewParagraph):
                self.change = change
            elif isinstance(change, tuple):
                self.change = MultiLanguageOverviewParagraph(change)
            else:
                actual_change_type = str(type(change))
                raise TypeError(f"change: Expected type {expected_type}, got {actual_change_type}")
        if reason is not None:
            if isinstance(reason, MultiLanguageOverviewParagraph):
                self.reason = reason
            elif isinstance(reason, tuple):
                self.reason = MultiLanguageOverviewParagraph(reason)
            else:
                actual_reason_type = str(type(reason))
                raise TypeError(f"reason: Expected type {expected_type}, got {actual_reason_type}")


ModificationsArgumentType = Union[tuple[ar_enum.Language, str],
                                  list[tuple[ar_enum.Language, str]],
                                  Modification,
                                  list[Modification],
                                  list[tuple[ar_enum.Language, str] | Modification]]


class DocRevision(ARObject):
    """Revision history entry inside :class:`AdminData`, tracking revision label, author, date, state, and
    :class:`Modification` items.

    .. XML Mapping:
       Complex type AR:DOC-REVISION.
       Tag variants: 'DOC-REVISION'
    """

    def __init__(self,
                 revision_label: str | RevisionLabelString | None = None,
                 revision_label_p1: str | RevisionLabelString | None = None,
                 revision_label_p2: str | RevisionLabelString | None = None,
                 state: str | None = None,
                 issued_by: str | None = None,
                 date: str | Date | datetime.date | datetime.datetime | None = None,
                 modifications: ModificationsArgumentType | None = None
                 ) -> None:
        super().__init__()
        # .REVISION-LABEL
        self.revision_label: RevisionLabelString | None = None
        # .REVISION-LABEL-P-1
        self.revision_label_p1: RevisionLabelString | None = None
        # .REVISION-LABEL-P-2
        self.revision_label_p2: RevisionLabelString | None = None
        # .STATE
        self.state: str | None = None
        # .ISSUED-BY
        self.issued_by: str | None = None
        # .DATE
        self.date: Date | None = None
        # .MODIFICATIONS
        self.modifications: list[Modification] = []
        revision_error = "{0}: Expected str or RevisionLabelString. Got {1}"
        if revision_label is not None:
            if isinstance(revision_label, RevisionLabelString):
                self.revision_label = revision_label
            elif isinstance(revision_label, str):
                self.revision_label = RevisionLabelString(revision_label)
            else:
                raise TypeError(revision_error.format("revision_label", str(type(revision_label))))
        if revision_label_p1 is not None:
            if isinstance(revision_label_p1, RevisionLabelString):
                self.revision_label_p1 = revision_label_p1
            elif isinstance(revision_label_p1, str):
                self.revision_label_p1 = RevisionLabelString(revision_label_p1)
            else:
                raise TypeError(revision_error.format("revision_label_p1", str(type(revision_label_p1))))
        if revision_label_p2 is not None:
            if isinstance(revision_label_p2, RevisionLabelString):
                self.revision_label_p2 = revision_label_p2
            elif isinstance(revision_label_p2, str):
                self.revision_label_p2 = RevisionLabelString(revision_label_p2)
            else:
                raise TypeError(revision_error.format("revision_label_p2", str(type(revision_label_p2))))
        self._assign_optional_strict("state", state, str)
        self._assign_optional_strict("issued_by", issued_by, str)
        if date is not None:
            if isinstance(date, Date):
                self.date = date
            elif isinstance(date, (str, datetime.date, datetime.datetime)):
                self.date = Date(date)
            else:
                raise TypeError(f"date: Expected type str, Date, date or datetime. Got {str(type(date))}")
        if modifications is not None:
            if isinstance(modifications, (tuple, Modification)):
                self.append_modification(modifications)
            elif isinstance(modifications, Iterable):
                for modification in modifications:
                    self.append_modification(modification)
            else:
                raise TypeError(f"modifications: Expected tuple, Modification or list. Got {str(type(modifications))}")

    def append_modification(self, modification: tuple[ar_enum.Language, str] | Modification) -> None:
        """Append modification to internal list of modifications."""
        if isinstance(modification, Modification):
            self.modifications.append(modification)
        elif isinstance(modification, tuple) and len(modification) == 2:
            self.modifications.append(Modification(change=MultiLanguageOverviewParagraph(modification)))
        else:
            expected_type = "tuple[enum 'Language', str] or Modification"
            actual_type = str(type(modification))
            raise TypeError(f"modification: Expected {expected_type}. Got {actual_type}")


UsedLanguageArgtype = Union[MultiLanguagePlainText,
                            SingleLanguageText,
                            LanguagePlainText,
                            list[SingleLanguageText],
                            list[LanguagePlainText],
                            ar_enum.Language,
                            list[ar_enum.Language]]


class AdminData(ARObject):
    """Administrative metadata container holding document language, revision history, and
    :class:`SpecialDataGroup` entries.

    .. XML Mapping:
       Complex type AR:ADMIN-DATA.
       Tag variants: 'ADMIN-DATA'
    """

    def __init__(self,
                 sdgs: SpecialDataGroup | list[SpecialDataGroup] | None = None,
                 language: ar_enum.Language | None = None,
                 used_languages: UsedLanguageArgtype | None = None,
                 doc_revisions: DocRevision | list[DocRevision] | None = None,
                 gid: str | None = None,
                 content: list[SpecialDataGroupContent] | SpecialDataGroupContent | None = None,
                 ) -> None:
        """Initialize AdminData.

        You can use the `sdgs` parameter for full support of special data groups.
        Alternatively, use the `gid` and `content` parameters to conveniently
        create AdminData with a single special data group.
        """
        super().__init__()
        # .SDGS
        self.sdgs: list[SpecialDataGroup] = []
        # .LANGUAGE
        self.language: ar_enum.Language | None = None
        # .USED-LANGUAGES
        self.used_languages: MultiLanguagePlainText | None = None
        # .DOC-REVISIONS
        self.doc_revisions: list[DocRevision] = []

        self._assign_optional("language", language, ar_enum.Language)
        if used_languages is not None:
            if isinstance(used_languages, MultiLanguagePlainText):
                self.used_languages = used_languages
            elif isinstance(used_languages, (tuple, LanguagePlainText)):
                self.used_languages = MultiLanguagePlainText(used_languages)
            elif isinstance(used_languages, ar_enum.Language):
                self.used_languages = MultiLanguagePlainText(LanguagePlainText(used_languages))
            elif isinstance(used_languages, Iterable):
                elements: list[LanguagePlainText] = []
                for element in used_languages:
                    if isinstance(element, LanguagePlainText):
                        elements.append(element)
                    elif isinstance(element, tuple):
                        elements.append(LanguagePlainText(*element))
                    elif isinstance(element, ar_enum.Language):
                        elements.append(LanguagePlainText(element))
                    else:
                        raise TypeError(f"used_languages: Failed to add part from type {str(type(element))}")
                self.used_languages = MultiLanguagePlainText(elements)
            else:
                raise TypeError(f"used_languages: Unsupported type {str(type(used_languages))}")

        if doc_revisions is not None:
            if isinstance(doc_revisions, Iterable):
                for revision in doc_revisions:
                    self.append_doc_revision(revision)
            else:
                self.append_doc_revision(doc_revisions)

        if sdgs is None:
            if gid is not None or content is not None:
                self.append_special_data_group(SpecialDataGroup(gid, content))
        else:
            if isinstance(sdgs, Iterable):
                for sdg in sdgs:
                    self.append_special_data_group(sdg)
            else:
                self.append_special_data_group(sdgs)

    def append_doc_revision(self, revision: DocRevision) -> None:
        """Append a DocRevision to this AdminData object."""
        if isinstance(revision, DocRevision):
            self.doc_revisions.append(revision)
        else:
            raise TypeError(f"revision: Expected type DocRevision. Got {str(type(revision))}")

    def append_special_data_group(self, sdg: SpecialDataGroup) -> None:
        """Append a special data grouup to this AdminData object."""
        if isinstance(sdg, SpecialDataGroup):
            self.sdgs.append(sdg)
        else:
            raise TypeError(f"sdg: Expected type SpecialDataGroup. Got {str(type(sdg))}")


class FileInfoComment(ARObject):
    """Structured file-level comment (``<FILE-INFO-COMMENT>``) holding :class:`SpecialDataGroup` items.

    .. XML Mapping:
       Complex type AR:FILE-INFO-COMMENT
       Tag variants: 'FILE-INFO-COMMENT'
    """

    def __init__(self, sdgs: SpecialDataGroup | Iterable[SpecialDataGroup] | None = None) -> None:
        super().__init__()
        self.sdgs: list[SpecialDataGroup] = []
        if sdgs is not None:
            if isinstance(sdgs, SpecialDataGroup):
                self.append_special_data_group(sdg=sdgs)
            elif isinstance(sdgs, Iterable):
                for sdg in sdgs:
                    self.append_special_data_group(sdg)
            else:
                raise TypeError(f"sdgs: Expected SpecialDataGroup or Iterable. Got {str(type(sdgs))}")

    @property
    def is_empty(self) -> bool:
        """True if this file-info comment contains no :class:`SpecialDataGroup` items."""
        return len(self.sdgs) == 0

    def append_special_data_group(self, sdg: SpecialDataGroup) -> None:
        """Append a :class:`SpecialDataGroup` to this file-info comment."""
        if isinstance(sdg, SpecialDataGroup):
            self.sdgs.append(sdg)
        else:
            raise TypeError(f"sdg: Expected type SpecialDataGroup. Got {str(type(sdg))}")


class _DescribableKwargs(TypedDict, total=False):
    desc: MultiLanguageOverviewParagraph | SingleLanguageText | str | None
    category: str | None
    introduction: DocumentationBlock | None
    admin_data: AdminData | None


class Describable(ARObject):
    """Base class for non-named elements supporting ``desc``, ``category``, ``introduction``, and
    ``admin_data``.

    .. XML Mapping:
       Group AR:DESCRIBABLE
    """

    def __init__(self,
                 desc: MultiLanguageOverviewParagraph | SingleLanguageText | str | None = None,
                 category: str | None = None,
                 introduction: DocumentationBlock | None = None,
                 admin_data: AdminData | None = None
                 ) -> None:
        super().__init__()
        self.desc: MultiLanguageOverviewParagraph | None = None  # .DESC
        self.category: str | None = None  # .CATEGORY
        self.introduction: DocumentationBlock | None = None  # .INTRODUCTION
        self.admin_data: AdminData | None = None  # .ADMIN-DATA
        if desc is not None:
            if isinstance(desc, MultiLanguageOverviewParagraph):
                self.desc = desc
            elif isinstance(desc, str):
                self.desc = MultiLanguageOverviewParagraph.make(ar_enum.Language.FOR_ALL, desc)
            elif isinstance(desc, tuple) and len(desc) == 2:
                self.desc = MultiLanguageOverviewParagraph.make(*desc)
            else:
                raise TypeError(f"Invalid type for argument 'desc': {str(type(desc))}")
        self._assign_optional('category', category, str)
        self._assign_optional_strict('introduction', introduction, DocumentationBlock)
        self._assign_optional_strict('admin_data', admin_data, AdminData)


__all__ = [
    "NumericalValue",
    "PositiveIntegerValue",
    "Referrable",
    "MultiLanguageReferrable",
    "Identifiable",
    "CollectableElement",
    "ARElement",
    "make_unique_name_in_list",
    "SpecialDataElement",
    "SpecialDataValue",
    "SpecialDataGroupContent",
    "SpecialDataGroup",
    "Modification",
    "ModificationsArgumentType",
    "DocRevision",
    "UsedLanguageArgtype",
    "AdminData",
    "FileInfoComment",
    "Describable",
]
