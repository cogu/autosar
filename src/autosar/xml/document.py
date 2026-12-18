
"""
AUTOSAR Document
"""
# pylint: disable=R0801
from autosar.base import DEFAULT_SCHEMA_VERSION
import autosar.xml.element as ar_element


class DocumentMeta:
    """Metadata holding the target AUTOSAR XML schema version for a document.

    Args:
        schema_version: AUTOSAR schema revision number (for example ``51`` for R22-11).
    """

    def __init__(self, schema_version: int) -> None:
        self.schema_version = schema_version

    @property
    def schema_file(self) -> str:
        """Expected AUTOSAR XSD filename derived from :attr:`schema_version`.

        Returns:
            Schema filename formatted as ``AUTOSAR_<version:05d>.xsd``.
        """
        return f'AUTOSAR_{self.schema_version:05d}.xsd'


class LoadedDocument(DocumentMeta):
    """Metadata and provenance record for an ARXML document loaded into a :class:`~autosar.xml.Workspace`.

    Preserves document-level XML metadata (``file_info_comment``, ``admin_data``,
    ``introduction``, and ``schema_version``) alongside the file path, contributed
    package/element references, and any unsupported XML tags observed during parsing.
    References reflect what the workspace accepted at load time, excluding skipped items;
    later replacements do not change earlier records.

    Args:
        file_path: Source ``.arxml`` file path, or ``None`` for an in-memory document.
        schema_version: AUTOSAR XML schema revision number.
        file_info_comment: Optional ``<FILE-INFO-COMMENT>`` parsed from ``<AUTOSAR>``.
        admin_data: Optional ``<ADMIN-DATA>`` parsed from ``<AUTOSAR>``.
        introduction: Optional ``<INTRODUCTION>`` parsed from ``<AUTOSAR>``.
        package_refs: Normalized AUTOSAR package paths contributed by this document.
        element_refs: Normalized AUTOSAR element paths contributed by this document.
        unsupported_elements: Unsupported XML tag names observed while reading this document.
    """

    def __init__(  # pylint: disable=too-many-arguments
        self,
        file_path: str | None = None,
        schema_version: int = DEFAULT_SCHEMA_VERSION,
        *,
        file_info_comment: ar_element.FileInfoComment | None = None,
        admin_data: ar_element.AdminData | None = None,
        introduction: ar_element.DocumentationBlock | None = None,
        package_refs: list[str] | None = None,
        element_refs: list[str] | None = None,
        unsupported_elements: set[str] | None = None,
    ) -> None:
        super().__init__(schema_version)
        self.file_path: str | None = file_path
        self.file_info_comment: ar_element.FileInfoComment | None = file_info_comment
        self.admin_data: ar_element.AdminData | None = admin_data
        self.introduction: ar_element.DocumentationBlock | None = introduction
        self.package_refs: list[str] = list(package_refs) if package_refs is not None else []
        self.element_refs: list[str] = list(element_refs) if element_refs is not None else []
        self.unsupported_elements: set[str] = set(unsupported_elements) if unsupported_elements is not None else set()


class Document(ar_element.PackageCollection, DocumentMeta):
    """Root AUTOSAR XML document container (``<AUTOSAR>``).

    Holds top-level :class:`~autosar.xml.element.Package` objects along with the
    target schema version and optional document-level metadata (``file_info_comment``,
    ``admin_data``, and ``introduction``).

    Args:
        packages: Optional list of root packages to include in the document.
        schema_version: AUTOSAR XML schema revision number (defaults to
            ``DEFAULT_SCHEMA_VERSION``, currently ``51`` / R22-11).
        file_info_comment: Optional :class:`~autosar.xml.element.FileInfoComment`
            (``<FILE-INFO-COMMENT>``).
        admin_data: Optional :class:`~autosar.xml.element.AdminData` (``<ADMIN-DATA>``).
        introduction: Optional :class:`~autosar.xml.element.DocumentationBlock`
            (``<INTRODUCTION>``).
        file_path: Optional source file path set when parsed via :meth:`~autosar.xml.Reader.read_file`.
    """

    def __init__(  # pylint: disable=too-many-arguments
        self,
        packages: list[ar_element.Package] | None = None,
        schema_version: int = DEFAULT_SCHEMA_VERSION,
        *,
        file_info_comment: ar_element.FileInfoComment | None = None,
        admin_data: ar_element.AdminData | None = None,
        introduction: ar_element.DocumentationBlock | None = None,
        file_path: str | None = None,
    ) -> None:
        ar_element.PackageCollection.__init__(self, packages)
        DocumentMeta.__init__(self, schema_version)
        self.file_info_comment: ar_element.FileInfoComment | None = file_info_comment  # .FILE-INFO-COMMENT
        self.admin_data: ar_element.AdminData | None = admin_data  # .ADMIN-DATA
        self.introduction: ar_element.DocumentationBlock | None = introduction  # .INTRODUCTION
        self.file_path: str | None = file_path
