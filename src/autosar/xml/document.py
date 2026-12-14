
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


class Document(ar_element.PackageCollection, DocumentMeta):
    """Root AUTOSAR XML document container (``<AUTOSAR>``).

    Holds top-level :class:`~autosar.xml.element.Package` objects along with the
    target schema version used when serializing to ARXML.

    Args:
        packages: Optional list of root packages to include in the document.
        schema_version: AUTOSAR XML schema revision number (defaults to
            ``DEFAULT_SCHEMA_VERSION``, currently ``51`` / R22-11).
    """

    def __init__(self, packages: list[ar_element.Package] | None = None, schema_version=DEFAULT_SCHEMA_VERSION) -> None:
        ar_element.PackageCollection.__init__(self, packages)
        DocumentMeta.__init__(self, schema_version)
        self.file_info_comment = None  # .FILE-INFO-COMMENT
        self.admin_data = None  # .ADMIN-DATA
        self.introduction = None  # .INTRODUCTION
