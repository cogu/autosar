"""
AUTOSAR XML Workspace
"""
from collections.abc import Iterable, Iterator
import posixpath
import os
import tomllib
from typing import Any, TypeVar, cast, overload
import autosar.base as ar_base
import autosar.xml.element as ar_element
from autosar.xml.element.package import DuplicatePolicy
import autosar.xml.enumeration as ar_enum
import autosar.xml.template as ar_template
import autosar.xml.document as ar_document
from autosar.xml.reader import Reader
from autosar.xml.writer import Writer

_ElementT = TypeVar("_ElementT", bound=ar_element.ARElement)
_ResultT = TypeVar("_ResultT")


def _iter_contributing_packages(
    source: ar_element.Package,
    target: ar_element.Package | None,
) -> Iterator[tuple[ar_element.Package, ar_element.Package | None]]:
    if target is None:
        yield from ((package, None) for package in source.iter_packages(include_self=True))
        return
    yield source, target
    for package in source.packages:
        existing = target.find(package.name)
        if existing is None or isinstance(existing, ar_element.Package):
            yield from _iter_contributing_packages(package, existing)


class DocumentConfig:
    """Configuration describing a single ARXML document to write from a workspace.

    Args:
        file_path: Output filename or relative path (joined with
            :attr:`Workspace.document_root` when set).
        package_refs: One or more AUTOSAR package references whose subtrees will be
            exported into this document.
    """

    def __init__(self, file_path: str, package_refs: list[str] | str | None = None) -> None:
        self.document = ar_document.Document()
        self.file_path = file_path
        self.package_refs: list[str] = []
        if isinstance(package_refs, str):
            self.package_refs.append(package_refs)
        elif package_refs is not None:
            for package_ref in package_refs:
                assert isinstance(package_ref, str)
                self.package_refs.append(package_ref)


class PackageToDocumentMapping:
    """Configuration for splitting a package into one ARXML document per matched element.

    Each matched element is written to ``<short_name>.arxml`` together with any
    companion elements in the same package whose names end with a configured suffix
    (for example ``_Implementation``).

    Args:
        package_ref: AUTOSAR reference path to the package to split.
        element_types: Element class or tuple of classes to split into individual documents.
        suffix_filters: Suffix or list of suffixes matching companion elements to co-locate
            in each element's document.
    """

    def __init__(self,
                 package_ref: str,
                 element_types: type | tuple[type, ...],
                 suffix_filters: str | list[str]):
        self.package_ref: str = package_ref
        self.element_types: type | tuple[type, ...] = element_types
        self.suffix_filters: list[str] = []
        if isinstance(suffix_filters, str):
            self.suffix_filters.append(suffix_filters)
        else:
            for suffix_filter in suffix_filters:
                assert isinstance(suffix_filter, str)
                self.suffix_filters.append(suffix_filter)


class Namespace:
    """Maps :class:`~autosar.xml.enumeration.PackageRole` values to ARXML package paths.

    Args:
        name: Namespace identifier (for example ``"Default"`` or ``"AUTOSAR_Platform"``).
        package_map: Mapping from role name strings (built-in ``PackageRole`` names or
            custom roles prefixed with ``"!"``) to package paths relative to ``base_ref``.
        base_ref: Root package prefix for relative paths. Defaults to ``"/" + name``.
    """

    def __init__(self, name: str, package_map: dict[str, str], base_ref: str | None = None) -> None:
        self.name = name
        self.base_ref = "/" + name if base_ref is None else base_ref
        self.package_map: dict[ar_enum.PackageRole | str, str] = {}

        for role_name, rel_path in package_map.items():
            if role_name.startswith("!"):
                package_role = role_name[1:]
            else:
                package_role = ar_enum.str_to_package_role(role_name)
            abs_path = posixpath.join(self.base_ref, rel_path)
            self.package_map[package_role] = abs_path


class Workspace(ar_element.PackageCollection):
    """Top-level container managing AUTOSAR packages, namespaces, templates, and ARXML output.

    Supports both the **Simple API** (:meth:`create_package_map`, :meth:`add_element`,
    :meth:`find_element`, :meth:`get_package`) and the **Template & Namespace API**
    (:meth:`create_namespace`, :meth:`apply`, :meth:`load_config`).

    Args:
        config_file_path: Optional path to a TOML workspace configuration file defining
            namespaces, documents, document mappings, and behavior settings.
        document_root: Optional root directory where :meth:`write_documents` writes ARXML files.
    """

    def __init__(self, config_file_path: str | None = None, document_root: str | None = None) -> None:
        behavior_settings = ar_element.BehaviorSettings()
        self._behavior_settings: ar_element.BehaviorSettings = behavior_settings
        super().__init__(behavior_settings=behavior_settings)
        self.namespaces: dict[str, Namespace] = {}
        self.documents: list[DocumentConfig] = []
        self.document_mappings: list[PackageToDocumentMapping] = []
        self.loaded_documents: list[ar_document.LoadedDocument] = []
        self.document_root = document_root
        self.package_map: dict[str, ar_element.Package] = {}  # Each key is user-defined
        if config_file_path is not None:
            self.load_config(config_file_path)

    @property
    def behavior_settings(self) -> ar_element.BehaviorSettings:
        """Behavior settings for this workspace."""
        return self._behavior_settings

    @property
    def observed_unsupported_elements(self) -> set[str]:
        """Union of unsupported XML tag names observed across all loaded documents."""
        result: set[str] = set()
        for loaded in self.loaded_documents:
            result.update(loaded.unsupported_elements)
        return result

    @behavior_settings.setter
    def behavior_settings(self, value: ar_element.BehaviorSettings | None) -> None:
        if value is None:
            raise ValueError("Workspace.behavior_settings cannot be None")
        self._behavior_settings = value

    def create_namespace(self, name: str, package_map: dict[str, str], base_ref: str | None = None) -> None:
        """Create and register a :class:`Namespace` in this workspace.

        Args:
            name: Unique namespace name (e.g. ``"Default"`` or ``"AUTOSAR_Platform"``).
            package_map: Mapping from role names to relative or absolute package paths.
            base_ref: Optional base package prefix (defaults to ``"/" + name``).
        """
        self.namespaces[name] = Namespace(name, package_map, base_ref)

    def get_namespace(self, name: str) -> Namespace:
        """Return a previously registered :class:`Namespace`.

        Args:
            name: Registered namespace name.

        Returns:
            The matching :class:`Namespace`.

        Raises:
            KeyError: If no namespace with ``name`` exists.
        """
        if name in self.namespaces:
            return self.namespaces[name]
        else:
            raise KeyError(f"No such namespace: {name}")

    def get_package_ref_by_role(self, namespace_name: str, role: ar_enum.PackageRole | str):
        """Resolve the normalized ARXML package path for ``role`` in ``namespace_name``.

        Args:
            namespace_name: Registered namespace name.
            role: Built-in :class:`~autosar.xml.enumeration.PackageRole` or custom role name.

        Returns:
            Normalized absolute AUTOSAR package reference string.

        Raises:
            TypeError: If ``role`` is neither a ``PackageRole`` nor a ``str``.
            KeyError: If ``namespace_name`` is not registered.
            ValueError: If ``role`` is not defined in the namespace.
        """
        if not isinstance(role, (ar_enum.PackageRole, str)):
            raise TypeError(f"role must be of type PackageRole or str. Got {str(type(role))}")
        namespace = self.get_namespace(namespace_name)
        base_ref = namespace.base_ref
        try:
            rel_path = namespace.package_map[role]
        except KeyError as ex:
            raise ValueError(f"Role '{str(role)}'not in namespace map") from ex
        return posixpath.normpath(posixpath.join(base_ref, rel_path))

    def create_package_map(self, mapping: dict[str, str]) -> None:
        """Create packages and bind them to user-defined lookup keys (Simple API).

        Clears any previous entries in :attr:`package_map`. Use together with
        :meth:`add_element`, :meth:`find_element`, and :meth:`get_package`.

        Args:
            mapping: Dictionary mapping short key names to ARXML package paths.
        """
        self.package_map.clear()
        for package_key, package_ref in mapping.items():
            self.package_map[package_key] = self.make_packages(package_ref)

    def update_package_map(self, mapping: dict[str, str]) -> None:
        """Add or update entries in :attr:`package_map` without clearing existing keys.

        Args:
            mapping: Dictionary mapping short key names to ARXML package paths.
        """
        for package_key, package_ref in mapping.items():
            self.package_map[package_key] = self.make_packages(package_ref)

    def add_element(self, package_key: str, element: ar_element.CollectableElement):
        """Append ``element`` to the package bound to ``package_key``.

        Args:
            package_key: Key previously registered via :meth:`create_package_map`.
            element: Collectable AUTOSAR element or sub-package to append.

        Raises:
            RuntimeError: If :meth:`create_package_map` has not been called.
        """
        if len(self.package_map) == 0:
            raise RuntimeError("Internal package map not initialized")
        self.package_map[package_key].append(element)

    def find_element(self, package_key: str, element_name: str) -> ar_element.Identifiable | None:
        """Look up an element by short name inside the package bound to ``package_key``.

        Args:
            package_key: Key previously registered via :meth:`create_package_map`.
            element_name: Element short name or relative path within the package.

        Returns:
            The matching element, or ``None`` if not found.

        Raises:
            RuntimeError: If :meth:`create_package_map` has not been called.
        """
        if len(self.package_map) == 0:
            raise RuntimeError("Internal package map not initialized")
        return self.package_map[package_key].find(element_name)

    def get_package(self, package_key: str) -> ar_element.Package:
        """Return the :class:`~autosar.xml.element.Package` bound to ``package_key``.

        Args:
            package_key: Key previously registered via :meth:`create_package_map`.

        Returns:
            The matching package object.

        Raises:
            RuntimeError: If :meth:`create_package_map` has not been called.
        """
        if len(self.package_map) == 0:
            raise RuntimeError("Internal package map not initialized")
        return self.package_map[package_key]

    @overload
    def apply(self, template: ar_template.ElementTemplate[_ElementT]) -> _ElementT:
        ...

    @overload
    def apply(self, template: ar_template.GenericTemplate[_ResultT], **kwargs: Any) -> _ResultT:
        ...

    @overload
    def apply(self, template: ar_template.TemplateBase, **kwargs: Any) -> Any:
        ...

    def apply(self, template: ar_template.TemplateBase, **kwargs: Any) -> Any:
        """Apply a template in this workspace and return its created or cached result.

        For :class:`~autosar.xml.template.ElementTemplate` instances, application is
        idempotent: if an element with ``template.element_name`` already exists in the
        target package, that existing element is returned without re-running ``create()``.

        Args:
            template: An :class:`~autosar.xml.template.ElementTemplate` or
                :class:`~autosar.xml.template.GenericTemplate` instance.
            **kwargs: Optional keyword arguments forwarded to
                :meth:`~autosar.xml.template.GenericTemplate.apply`. Not accepted by
                :class:`~autosar.xml.template.ElementTemplate`.

        Returns:
            The created or existing ``ARElement`` (for ``ElementTemplate[T]``) or the
            template's return value (for ``GenericTemplate[T]``).

        Raises:
            TypeError: If keyword arguments are passed for an ``ElementTemplate``.
            NotImplementedError: If ``template`` is not a recognized template subclass.
        """
        if isinstance(template, ar_template.ElementTemplate):
            if kwargs:
                raise TypeError(
                    f"ElementTemplate '{template.element_name}' does not accept keyword arguments: "
                    f"{', '.join(kwargs)}"
                )
            return self._apply_element_template(template)
        if isinstance(template, ar_template.GenericTemplate):
            return template.apply(self, **kwargs)
        raise NotImplementedError(f"Unknown template type: {str(type(template))}")

    def create_document(self, file_path: str, packages: str | list[str] | None = None) -> None:
        """Register an ARXML output document containing one or more packages.

        Call :meth:`write_documents` to serialize all registered documents to disk.

        Args:
            file_path: Output filename or path relative to :attr:`document_root`.
            packages: Package reference string or list of package references to include.
        """
        self.documents.append(DocumentConfig(file_path, packages))

    def create_document_mapping(self,
                                package_ref: str,
                                element_types: type | tuple[type, ...],
                                suffix_filters: str | list[str]):
        """Register a mapping that splits a package into one ARXML file per matched element.

        Args:
            package_ref: AUTOSAR reference path to the package to split.
            element_types: Element class or tuple of classes to export individually.
            suffix_filters: Companion element name suffix(es) (e.g. ``"_Implementation"``)
                to bundle into each generated document.
        """
        self.document_mappings.append(PackageToDocumentMapping(package_ref, element_types, suffix_filters))

    def set_document_root(self, directory: str) -> None:
        """Set the base output directory used by :meth:`write_documents`.

        Args:
            directory: Filesystem path where ARXML files will be written.
        """
        self.document_root = directory

    def write_documents(self, schema_version=ar_base.DEFAULT_SCHEMA_VERSION) -> None:
        """Serialize all configured documents and document mappings to ARXML files.

        Args:
            schema_version: AUTOSAR XML schema revision number (``48``–``51``; defaults
                to ``DEFAULT_SCHEMA_VERSION``).
        """
        writer = Writer()
        for document_config in self.documents:
            self._write_document_from_config(writer, schema_version, document_config)
        for package_document_mapping in self.document_mappings:
            self._gen_package_to_document_mapping(writer, schema_version, package_document_mapping)

    def merge_document(
        self,
        document: ar_document.Document,
        *,
        on_duplicate: DuplicatePolicy = "raise",
        file_path: str | None = None,
        unsupported_elements: set[str] | None = None,
    ) -> ar_document.LoadedDocument:
        """Merge a parsed :class:`~autosar.xml.document.Document` into this workspace.

        Recursively merges overlapping package hierarchies into the workspace while
        recording the document's metadata (``schema_version``, ``file_info_comment``,
        ``admin_data``, ``introduction``) and provenance in :attr:`loaded_documents`.

        Args:
            document: Document whose packages will be merged into this workspace.
            on_duplicate: Conflict policy when an element with the same ``SHORT-NAME``
                already exists in a merged package: ``"raise"`` (default), ``"skip"``,
                or ``"replace"``.
            file_path: Optional source file path override (defaults to
                ``document.file_path``).
            unsupported_elements: Optional set of unsupported XML tags observed while
                parsing ``document``.

        Returns:
            The created :class:`~autosar.xml.document.LoadedDocument` metadata record.

        Raises:
            TypeError: If ``document`` is not a :class:`~autosar.xml.document.Document`.
            ValueError: If ``on_duplicate`` is invalid.
            DuplicateElement: If ``on_duplicate="raise"`` and a conflicting element exists.
        """
        if not isinstance(document, ar_document.Document):
            raise TypeError(f"document: Expected Document, got {str(type(document))}")
        if on_duplicate not in ("raise", "skip", "replace"):
            raise ValueError(f"Invalid on_duplicate policy: '{on_duplicate}'")

        if on_duplicate == "raise":
            for root_pkg in document.packages:
                existing = self._package_dict.get(root_pkg.name)
                if existing is not None:
                    existing.check_merge_conflicts(root_pkg)

        package_refs: list[str] = []
        element_refs: list[str] = []
        for root_pkg in document.packages:
            target = self._package_dict.get(root_pkg.name) if on_duplicate == "skip" else None
            for pkg, existing in _iter_contributing_packages(root_pkg, target):
                pkg_ref = pkg.ref()
                if pkg_ref is not None:
                    pkg_ref_str = str(pkg_ref)
                    package_refs.append(pkg_ref_str)
                    element_refs.extend(
                        f"{pkg_ref_str}/{elem.name}" for elem in pkg.elements
                        if existing is None or existing.find(elem.name) is None
                    )

        for root_pkg in list(document.packages):
            existing = self._package_dict.get(root_pkg.name)
            if existing is not None:
                existing.merge(root_pkg, on_duplicate=on_duplicate)
            else:
                document.remove(root_pkg)
                self.append(root_pkg)

        loaded = ar_document.LoadedDocument(
            file_path=file_path if file_path is not None else document.file_path,
            schema_version=document.schema_version,
            file_info_comment=document.file_info_comment,
            admin_data=document.admin_data,
            introduction=document.introduction,
            package_refs=package_refs,
            element_refs=element_refs,
            unsupported_elements=unsupported_elements,
        )
        self.loaded_documents.append(loaded)
        return loaded

    def load_document(  # pylint: disable=too-many-arguments
        self,
        file_path: str | os.PathLike[str],
        *,
        on_duplicate: DuplicatePolicy = "raise",
        stop_on_error: bool = False,
        warn_on_unprocessed_element: bool = True,
        use_full_path_on_warning: bool = False,
        reader: Reader | None = None,
    ) -> ar_document.LoadedDocument:
        """Parse an ARXML file and merge its packages into this workspace.

        Preserves per-file document metadata and provenance in :attr:`loaded_documents`.

        Args:
            file_path: Path to the ``.arxml`` file to load.
            on_duplicate: Conflict policy when an element with the same ``SHORT-NAME``
                already exists in a merged package: ``"raise"`` (default), ``"skip"``,
                or ``"replace"``.
            stop_on_error: If ``True``, raise immediately on parse errors.
            warn_on_unprocessed_element: Passed to :class:`~autosar.xml.Reader` when
                ``reader`` is not provided.
            use_full_path_on_warning: Passed to :class:`~autosar.xml.Reader` when
                ``reader`` is not provided.
            reader: Optional pre-configured :class:`~autosar.xml.Reader` instance.

        Returns:
            The :class:`~autosar.xml.document.LoadedDocument` metadata record for the file.
        """
        path_str = os.fspath(file_path)
        active_reader = reader if reader is not None else Reader(
            warn_on_unprocessed_element=warn_on_unprocessed_element,
            use_full_path_on_warning=use_full_path_on_warning,
        )
        document = active_reader.read_file(path_str, stop_on_error=stop_on_error)
        return self.merge_document(
            document,
            on_duplicate=on_duplicate,
            file_path=path_str,
            unsupported_elements=active_reader.observed_unsupported_elements,
        )

    def load_documents(  # pylint: disable=too-many-arguments
        self,
        file_paths: Iterable[str | os.PathLike[str]],
        *,
        on_duplicate: DuplicatePolicy = "raise",
        stop_on_error: bool = False,
        warn_on_unprocessed_element: bool = True,
        use_full_path_on_warning: bool = False,
        reader: Reader | None = None,
    ) -> list[ar_document.LoadedDocument]:
        """Parse multiple ARXML files and merge their packages into this workspace.

        Args:
            file_paths: Iterable of ``.arxml`` file paths to load in order.
            on_duplicate: Conflict policy when an element with the same ``SHORT-NAME``
                already exists in a merged package: ``"raise"`` (default), ``"skip"``,
                or ``"replace"``.
            stop_on_error: If ``True``, raise immediately on parse errors.
            warn_on_unprocessed_element: Passed to :class:`~autosar.xml.Reader` when
                ``reader`` is not provided.
            use_full_path_on_warning: Passed to :class:`~autosar.xml.Reader` when
                ``reader`` is not provided.
            reader: Optional pre-configured :class:`~autosar.xml.Reader` instance reused
                across all files.

        Returns:
            List of :class:`~autosar.xml.document.LoadedDocument` records for the loaded files.
        """
        active_reader = reader if reader is not None else Reader(
            warn_on_unprocessed_element=warn_on_unprocessed_element,
            use_full_path_on_warning=use_full_path_on_warning,
        )
        return [
            self.load_document(
                path,
                on_duplicate=on_duplicate,
                stop_on_error=stop_on_error,
                reader=active_reader,
            )
            for path in file_paths
        ]

    def load_config(self, file_path: str) -> None:
        """Load namespaces, document definitions, mappings, and behavior settings from TOML.

        Args:
            file_path: Path to a ``.toml`` workspace configuration file.
        """
        with open(file_path, "rb") as fp:  # pylint: disable=C0103
            config = tomllib.load(fp)
            namespace = config.get("namespace", None)
            if namespace is not None:
                for name, ns_config in namespace.items():
                    self._create_namespace_from_config(name, ns_config)
            document = config.get("document", None)
            if document is not None:
                for name, doc_config in document.items():
                    self._create_document_from_config(name, doc_config)
            document_mapping = config.get("document_mapping", None)
            if document_mapping is not None:
                for mapping in document_mapping.values():
                    self._create_document_mapping_from_config(mapping)
            behavior_settings = config.get("behavior", None)
            if behavior_settings is not None:
                self.behavior_settings.update(behavior_settings)

    def _write_document_from_config(self,
                                    writer: Writer,
                                    schema_version: int,
                                    document_config: DocumentConfig) -> None:
        document = document_config.document
        file_path = document_config.file_path
        package_refs = document_config.package_refs
        document.schema_version = schema_version
        for package_ref in package_refs:
            package = self.find(package_ref)
            if package is not None:
                if not isinstance(package, ar_element.Package):
                    raise ValueError(f"'{package_ref}' does not reference a package element")
                document.append(package)
        if self.document_root is not None:
            file_path = os.path.join(self.document_root, file_path)
        writer.write_file(document, file_path)

    def _gen_package_to_document_mapping(self,
                                         writer: Writer,
                                         schema_version: int,
                                         mapping: PackageToDocumentMapping) -> None:
        package = self.find(mapping.package_ref)
        if package is not None:
            if not isinstance(package, ar_element.Package):
                raise ValueError(f"'{mapping.package_ref}' does not reference a package element")
            element_map = {}
            type_matched_elements = {}
            for element in package.elements:
                element_map[element.name] = element
                if isinstance(element, mapping.element_types):
                    type_matched_elements[element.name] = element
            for matched_element in type_matched_elements.values():
                document_name = matched_element.name + ".arxml"
                element_list = [matched_element]
                if mapping.suffix_filters:
                    for suffix in mapping.suffix_filters:
                        if len(suffix) > 0:
                            name = matched_element.name + suffix
                            extra_element = element_map.get(name, None)
                            if extra_element is not None:
                                element_list.append(extra_element)
                document = ar_document.Document(schema_version=schema_version)
                new_package = document.make_packages(str(package.ref()))
                for element in sorted(element_list, key=lambda x: x.name):
                    new_package.append(element)
                if self.document_root is not None:
                    file_path = os.path.join(self.document_root, document_name)
                else:
                    file_path = document_name
                writer.write_file(document, file_path)

    def _create_namespace_from_config(self, name: str, config: dict):
        base_ref = None
        package_map = {}
        for key, value in config.items():
            if key == "base_ref":
                base_ref = value
            else:
                package_map[key] = value
        self.create_namespace(name, package_map, base_ref)

    def _create_document_from_config(self, name: str, config: dict[str, Any]):
        file_name = f"{name}.arxml"
        self.create_document(file_name, config.get("packages", None))

    def _create_document_mapping_from_config(self, mapping: dict):
        """
        Creates a document object mapping object from config object
        """
        package_ref: str | None = mapping.get("package_ref", None)
        element_types: list[type] = []
        suffix_filters: list[str] = []
        elem_names: list[str] = []
        if package_ref is None:
            raise KeyError("A document mapping must define 'package_ref'")
        value = mapping.get("element_types")
        if value is None:
            raise KeyError("A document mapping must define 'element_types'")
        if isinstance(value, str):
            elem_names.append(value)
        elif isinstance(value, list):
            for item in value:
                assert isinstance(item, str)
                elem_names.append(item)
        else:
            raise ValueError(f"element_types: Invalid type '{str(type(value))}'")
        for elem_name in elem_names:
            try:
                element_types.append(getattr(ar_element, elem_name))
            except AttributeError as exc:
                raise ValueError(f"element_types: '{elem_name}' is not a valid element name") from exc
        if len(element_types) == 0:
            raise ValueError("element_types: At least one element type must be given")
        value = mapping.get("suffix_filters")
        if value is not None:
            if isinstance(value, str):
                suffix_filters.append(value)
            elif isinstance(value, list):
                for item in value:
                    assert isinstance(item, str)
                    suffix_filters.append(item)
            else:
                raise ValueError(f"suffix_filters: Invalid type '{str(type(value))}'")
        self.create_document_mapping(package_ref, tuple(element_types), suffix_filters)

    def _apply_element_template(
        self,
        template: ar_template.ElementTemplate[_ElementT],
    ) -> _ElementT:
        """
        Wrapper for element templates.

        Before creation:
        * Applies any optional ``template.depends`` templates
        * Ensures the target package for ``(namespace_name, package_role)`` exists
        * Returns the existing element if ``element_name`` is already in the package

        Otherwise delegates creation and package attachment to
        ``template.apply_to_package(package, self)``.
        """
        if template.depends is not None:
            for dependency in template.depends:
                self.apply(dependency)
        package_ref = self.get_package_ref_by_role(template.namespace_name, template.package_role)
        package: ar_element.Package = self.make_packages(package_ref)
        if isinstance(package, ar_element.Package):
            elem = package.find(template.element_name)
            if elem is None:
                return template.apply_to_package(package, self)
            if not isinstance(elem, ar_element.ARElement):
                raise TypeError(f"{str(type(elem))}: Class is not an ARElement")
            return cast(_ElementT, elem)
        raise TypeError(f"Expected Package, got {str(type(package))}")
