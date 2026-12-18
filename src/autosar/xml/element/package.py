"""AUTOSAR packages, package collections, and behavior-builder settings"""

from __future__ import annotations

from collections.abc import Callable, Iterator
import re
from typing import Literal, TypeVar, Unpack, overload

from autosar.base import Searchable
from autosar.xml.base import BaseRef
from autosar.xml.element._base import ARElement, CollectableElement, Identifiable, _IdentifiableKwargs
from autosar.xml.element.port_interface import PortInterface
import autosar.xml.exception as ar_except
from autosar.xml.reference import PackageRef

_ElementT = TypeVar("_ElementT", bound=ARElement)
DuplicatePolicy = Literal["raise", "skip", "replace"]
_VALID_DUPLICATE_POLICIES = ("raise", "skip", "replace")


class Package(CollectableElement):
    """Hierarchical AUTOSAR package container holding elements and sub-packages.

    .. XML Mapping:
       Complex type AR:AR-PACKAGE
       Tag variants: 'AR-PACKAGE'
    """

    def __init__(self, name: str, **kwargs: Unpack[_IdentifiableKwargs]) -> None:
        super().__init__(name, **kwargs)
        self.elements: list[ARElement] = []
        self.packages: list[Package] = []
        self._collection_map: dict[str, Package | ARElement] = {}

    def append(self, item: CollectableElement) -> None:
        """
        Append element or sub-package
        """
        if isinstance(item, Package):
            package: Package = item
            if package.name in self._collection_map:
                raise ar_except.DuplicateElement(
                    f"Package with SHORT-NAME '{package.name}' already exists in package '{self.name}")
            package.parent = self
            self.packages.append(package)
            self._collection_map[package.name] = package
        elif isinstance(item, ARElement):
            elem: ARElement = item
            if elem.name in self._collection_map:
                raise ar_except.DuplicateElement(
                    f"Element with SHORT-NAME '{elem.name}' already exists in package '{self.name}'")
            elem.parent = self
            self.elements.append(elem)
            self._collection_map[elem.name] = elem
        else:
            raise TypeError(f"Invalid type {str(type(item))}")

    def remove(self, item: CollectableElement) -> None:
        """Remove a previously appended element or sub-package."""
        if item.name not in self._collection_map or self._collection_map[item.name] is not item:
            raise ValueError(f"Item '{item.name}' not found in package '{self.name}'")
        if isinstance(item, Package):
            self.packages.remove(item)
        elif isinstance(item, ARElement):
            self.elements.remove(item)
        else:
            raise TypeError(f"Invalid type {str(type(item))}")
        del self._collection_map[item.name]
        item.parent = None

    def make_packages(self, ref: str) -> "Package":
        """
        Recursively creates sub-packages
        """
        if ref.startswith('/'):
            raise ValueError("Reference string can't start with '/'")
        parts = ref.partition('/')
        package = self._collection_map.get(parts[0], None)
        if package is None:
            package = self.create_package(parts[0])
        elif not isinstance(package, Package):
            raise KeyError(f"Item with name '{parts[0]}' already exists but isn't a package")
        if len(parts[2]) > 0:
            return package.make_packages(parts[2])
        else:
            return package

    def create_package(self, name: str, **kwargs: Unpack[_IdentifiableKwargs]) -> "Package":
        """
        Creates new sub-package
        """
        if name in self._collection_map:
            raise ValueError(f"Package with name '{name}' already exists")
        package = Package(name, **kwargs)
        self._collection_map[name] = package
        self.packages.append(package)
        package.parent = self
        return package

    def find(self, ref: str) -> Identifiable | None:
        """Return the package, element, or nested object matching the reference, if found."""
        if ref.startswith('/'):
            ref = ref[1:]
        parts = ref.partition('/')
        item = self._collection_map.get(parts[0], None)
        if item is not None and parts[2]:
            find_child: Callable[[str], Identifiable | None] = getattr(item, "find")
            return find_child(parts[2])
        return item

    def filter(self, *names: str) -> Iterator[ARElement]:
        """
        Yields all elements whose short-name matches any of the names in
        argument list
        """
        for elem in self.elements:
            if elem.name in names:
                yield elem

    def filter_regex(self, pattern: str | re.Pattern[str]) -> Iterator[ARElement]:
        """
        Yields all elements whose short-name matches the given regex pattern
        """
        regex: re.Pattern[str] | None = None
        if isinstance(pattern, str):
            regex = re.compile(pattern)
        elif isinstance(pattern, re.Pattern):
            regex = pattern
        else:
            raise TypeError(f"pattern: Invalid type '{str(type(pattern))}'")
        for elem in self.elements:
            if regex.match(elem.name):
                yield elem

    def ref(self) -> PackageRef | None:
        """
        Returns a reference to this package or
        None if the package is not a sub-package or a root package
        in a document/workspace
        """
        ref_str = self._calc_ref_string()
        return None if ref_str is None else PackageRef(ref_str)

    def iter_packages(self, *, include_self: bool = False) -> Iterator[Package]:
        """Recursively yield nested sub-packages in depth-first pre-order.

        Args:
            include_self: If ``True``, yield this package before its sub-packages.

        Yields:
            Each :class:`Package` in the subtree.
        """
        if include_self:
            yield self
        for sub_package in self.packages:
            yield sub_package
            yield from sub_package.iter_packages()

    @overload
    def iter_elements(self, element_type: None = None) -> Iterator[ARElement]:
        ...

    @overload
    def iter_elements(self, element_type: type[_ElementT]) -> Iterator[_ElementT]:
        ...

    @overload
    def iter_elements(self, element_type: tuple[type[ARElement], ...]) -> Iterator[ARElement]:
        ...

    def iter_elements(
        self,
        element_type: type[ARElement] | tuple[type[ARElement], ...] | None = None,
    ) -> Iterator[ARElement]:
        """Recursively yield elements in this package and all nested sub-packages.

        Args:
            element_type: Optional :class:`ARElement` subclass or tuple of subclasses
                to filter yielded elements via ``isinstance``.

        Yields:
            Matching :class:`ARElement` instances in depth-first order.
        """
        for elem in self.elements:
            if element_type is None or isinstance(elem, element_type):
                yield elem
        for sub_package in self.packages:
            yield from sub_package.iter_elements(element_type)

    def check_merge_conflicts(self, other: Package) -> None:
        """Recursively verify that merging ``other`` into this package has no duplicate conflicts.

        Raises:
            DuplicateElement: If an element or conflicting package/element with the same
                ``SHORT-NAME`` already exists in the target hierarchy.
        """
        for elem in other.elements:
            if elem.name in self._collection_map:
                raise ar_except.DuplicateElement(
                    f"Element with SHORT-NAME '{elem.name}' already exists in package '{self.name}'"
                )
        for sub_pkg in other.packages:
            existing = self._collection_map.get(sub_pkg.name)
            if existing is None:
                continue
            if isinstance(existing, Package):
                existing.check_merge_conflicts(sub_pkg)
            else:
                raise ar_except.DuplicateElement(
                    f"Cannot merge package '{sub_pkg.name}' into package '{self.name}': "
                    f"an element with that SHORT-NAME already exists"
                )

    def merge(self, other: Package, *, on_duplicate: DuplicatePolicy = "raise") -> None:
        """Recursively merge elements and sub-packages from ``other`` into this package.

        Moved elements and sub-packages are detached from ``other`` and re-parented
        under this package. When ``on_duplicate="raise"``, conflicts are validated
        before mutating either package.

        Args:
            other: Source :class:`Package` whose contents will be merged into ``self``.
            on_duplicate: Conflict policy when an element with the same ``SHORT-NAME``
                already exists in the target package:
                ``"raise"`` (default, raises :class:`~autosar.xml.exception.DuplicateElement`),
                ``"skip"`` (keep existing item), or ``"replace"`` (replace existing item).

        Raises:
            TypeError: If ``other`` is not a :class:`Package`.
            ValueError: If ``on_duplicate`` is invalid or ``other`` is an ancestor of this package.
            DuplicateElement: If ``on_duplicate="raise"`` and a conflicting item exists.
        """
        if not isinstance(other, Package):
            raise TypeError(f"other: Expected Package, got {str(type(other))}")
        if on_duplicate not in _VALID_DUPLICATE_POLICIES:
            raise ValueError(f"Invalid on_duplicate policy: '{on_duplicate}'")
        if other is self:
            return
        parent = self.parent
        while isinstance(parent, Package):
            if parent is other:
                raise ValueError(f"Cannot merge ancestor package '{other.name}' into '{self.name}'")
            parent = parent.parent
        if on_duplicate == "raise":
            self.check_merge_conflicts(other)

        for elem in list(other.elements):
            existing = self._collection_map.get(elem.name)
            if existing is None:
                other.remove(elem)
                self.append(elem)
            elif on_duplicate == "replace":
                self.remove(existing)
                other.remove(elem)
                self.append(elem)

        for sub_pkg in list(other.packages):
            existing = self._collection_map.get(sub_pkg.name)
            if existing is None:
                other.remove(sub_pkg)
                self.append(sub_pkg)
            elif isinstance(existing, Package):
                existing.merge(sub_pkg, on_duplicate=on_duplicate)
            elif on_duplicate == "replace":
                self.remove(existing)
                other.remove(sub_pkg)
                self.append(sub_pkg)


class BehaviorSettings:
    """Configuration object customizing auto-generated naming prefixes for events and access points in
    :class:`~autosar.xml.element.SwcInternalBehavior`.
    """

    def __init__(self) -> None:

        # Events
        self.background_event_prefix: str | None = None  # BackgroundEvent name prefix
        self.data_receive_error_event_prefix: str | None = None  # DataReceiveErrorEvent name prefix
        self.data_receive_event_prefix: str | None = None  # DataReceivedEvent name prefix
        self.data_send_completed_event_prefix: str | None = None
        self.data_write_completed_event_prefix: str | None = None
        self.init_event_prefix: str | None = None  # InitEvent name prefix
        self.operation_invoked_event_prefix: str | None = None  # OperationInvokedEvent name prefix
        self.os_task_execution_event_prefix: str | None = None  # OsTaskExecutionEvent name prefix
        self.swc_mode_manager_error_event_prefix: str | None = None  # SwcModeManagerErrorEvent name prefix
        self.swc_mode_switch_event_prefix: str | None = None  # SwcModeSwitchEvent name prefix
        self.timing_event_prefix: str | None = None  # TimingEvent name prefix
        self.external_trigger_event_prefix: str | None = None  # ExternalTriggerOccurredEvent name prefix
        self.internal_trigger_event_prefix: str | None = None  # InternalTriggerOccurredEvent name prefix
        # Runnables
        self.data_read_access_prefix: str | None = None  # DATA-READ-ACCESS name prefix
        # (DATA-RECEIVE-POINT-BY-ARGUMENT and DATA-RECEIVE-POINT-BY-VALUE) name prefix
        self.data_receive_point_prefix: str | None = None
        self.data_send_point_prefix: str | None = None  # DATA-SEND-POINT name prefix
        self.data_write_access_prefix: str | None = None  # DATA-WRITE-ACCESSS name prefix
        self.external_triggering_point_prefix: str | None = None  # EXTERNAL-TRIGGERING-POINT name prefix
        self.internal_triggering_point_prefix: str | None = None  # INTERNAL-TRIGGERING-POINT name prefix
        self.mode_access_point_prefix: str | None = None  # MODE-ACCESS-POINT name prefix
        self.mode_switch_point_prefix: str | None = None  # MODE-SWITCH-POINT name prefix
        self.parameter_access_prefix: str | None = None  # PARAMETER-ACCESS name prefix
        self.read_local_variable_prefix: str | None = None  # READ-LOCAL-VARIABLE name prefix
        self.server_call_point_prefix: str | None = None  # SERVER-CALL-POINT name prefix
        self.wait_point_prefix: str | None = None  # WAIT_POINT name prefix
        self.write_local_variable_prefix: str | None = None  # WRITTEN-LOCAL-VARIABLE name prefix

    def set_value(self, name: str, value: str) -> None:
        """
        Updates a single value with error check
        """
        if hasattr(self, name):
            if not isinstance(value, str):
                raise TypeError(f"value: Expected string type. Got {str(type(value))}")
            setattr(self, name, value)
        else:
            raise KeyError(f"name: Invalid name '{name}'")

    def update(self, value_map: dict[str, str]) -> None:
        """
        Updates multiple values using keys in value_map, with error-check
        """
        for name, value in value_map.items():
            self.set_value(name, value)

    def set_default(self) -> None:
        """
        Set default values (Not yet implemented)
        """

    def get_value(self, name: str) -> str:
        """
        Returns named value only if it's not None
        """
        value = getattr(self, name)
        if value is None:
            raise ValueError(f"{name} is not set in behavior settings")
        return value


class PackageCollection(Searchable):
    """Base collection managing a hierarchy of root :class:`Package` objects and reference lookups."""

    def __init__(self, packages: list[Package] | None = None,
                 behavior_settings: BehaviorSettings | None = None) -> None:
        self.parent: None = None
        self.behavior_settings = behavior_settings
        self.packages: list[Package] = []  # .PACKAGES
        self._package_dict: dict[str, Package] = {}
        if packages is not None:
            for package in packages:
                self.append(package)

    def append(self, package: Package) -> None:
        """
        Appends package to this document and
        appropriately updates reference links
        """
        if isinstance(package, Package):
            if package.name in self._package_dict:
                raise ValueError(
                    f"Package with SHORT-NAME '{package.name}' already exists")
            package.parent = self
            self.packages.append(package)
            self._package_dict[package.name] = package

    def remove(self, package: Package) -> None:
        """Remove a previously appended root :class:`Package` from this collection."""
        if package.name not in self._package_dict or self._package_dict[package.name] is not package:
            raise ValueError(f"Package '{package.name}' not found in collection")
        self.packages.remove(package)
        del self._package_dict[package.name]
        package.parent = None

    def iter_packages(self) -> Iterator[Package]:
        """Recursively yield all packages in this collection in depth-first pre-order.

        Yields:
            Every root :class:`Package` and nested sub-package.
        """
        for package in self.packages:
            yield package
            yield from package.iter_packages()

    @overload
    def iter_elements(self, element_type: None = None) -> Iterator[ARElement]:
        ...

    @overload
    def iter_elements(self, element_type: type[_ElementT]) -> Iterator[_ElementT]:
        ...

    @overload
    def iter_elements(self, element_type: tuple[type[ARElement], ...]) -> Iterator[ARElement]:
        ...

    def iter_elements(
        self,
        element_type: type[ARElement] | tuple[type[ARElement], ...] | None = None,
    ) -> Iterator[ARElement]:
        """Recursively yield all elements across all packages in this collection.

        Args:
            element_type: Optional :class:`ARElement` subclass or tuple of subclasses
                to filter yielded elements via ``isinstance``.

        Yields:
            Matching :class:`ARElement` instances in depth-first order.
        """
        for package in self.packages:
            yield from package.iter_elements(element_type)

    def find(self, ref: str | BaseRef) -> Identifiable | None:
        """Return the package, element, or nested object matching the reference, if found."""
        if isinstance(ref, BaseRef):
            ref = str(ref)
        if not isinstance(ref, str):
            raise TypeError("ref: Must be either a string or a valid reference class."
                            f"Got '{str(type(ref))}'")
        if ref.startswith('/'):
            ref = ref[1:]
        parts = ref.partition('/')
        package = self._package_dict.get(parts[0], None)
        if (package is not None) and (len(parts[2]) > 0):
            return package.find(parts[2])
        return package

    def update_ref_parts(self, ref_parts: list[str | None]) -> None:
        """
        Utility method used generating XML references
        """
        ref_parts.append('')

    def create_package(self, name: str, **kwargs: Unpack[_IdentifiableKwargs]) -> Package:
        """
        Creates new package in collection
        """
        if name in self._package_dict:
            raise ValueError(f"Package with name '{name}' already exists")
        package = Package(name, **kwargs)
        self.append(package)
        return package

    @overload
    def make_packages(self, ref: str, /) -> Package:
        ...

    @overload
    def make_packages(self, /) -> list[Package]:
        ...

    @overload
    def make_packages(self, ref1: str, ref2: str, /, *refs: str) -> list[Package]:
        ...

    @overload
    def make_packages(self, *refs: str) -> Package | list[Package]:
        ...

    def make_packages(self, *refs: str) -> Package | list[Package]:
        """
        Recursively creates packages from reference(s)
        Returns a list of created packages.
        If only one argument is given it will return that package (not a list).
        """
        result = []
        for ref in refs:
            if ref.startswith('/'):
                ref = ref[1:]
            parts = ref.partition('/')
            package = self._package_dict.get(parts[0], None)
            if package is None:
                package = self.create_package(parts[0])
            if len(parts[2]) > 0:
                package = package.make_packages(parts[2])
            result.append(package)
        return result[0] if len(result) == 1 else result

    def get_valid_behavior_settings(self) -> BehaviorSettings:
        """
        Verifies that behavior_settings is a proper object before returning it
        """
        if not isinstance(self.behavior_settings, BehaviorSettings):
            raise ValueError("Object doesn't seem to be a proper workspace")
        return self.behavior_settings

    def get_port_interface(self, ref: str | BaseRef) -> PortInterface:
        """Find a port interface or raise InvalidReferenceError if the reference does not identify one."""
        port_interface = self.find(ref)
        if not isinstance(port_interface, PortInterface):
            raise ar_except.InvalidReferenceError(f"Invalid port interface reference: '{ref}'")
        return port_interface


__all__ = [
    "DuplicatePolicy",
    "Package",
    "BehaviorSettings",
    "PackageCollection",
]
