"""Shared helpers for AUTOSAR XML tests."""

from typing import Protocol, TypeVar

from autosar.xml import Reader
from autosar.xml.base import ARObject


T = TypeVar("T", bound=ARObject)


class _HasFind(Protocol):
    """Protocol for containers supporting lookup via find()."""

    def find(self, ref: str, /) -> object:
        ...


def read_as(reader: Reader, xml: str, expected_type: type[T], *, type_name: str | None = None) -> T:
    """Read an XML element and assert that it has the expected type."""
    elem = reader.read_str_elem(xml, type_name=type_name)
    if not isinstance(elem, expected_type):
        raise AssertionError(f"Expected {expected_type.__name__}, got {type(elem).__name__}")
    return elem


def find_as(container: _HasFind, ref: str, expected_type: type[T]) -> T:
    """Find an element by reference and assert that it has the expected type."""
    elem = container.find(ref)
    if not isinstance(elem, expected_type):
        raise AssertionError(f"Expected {expected_type.__name__}, got {type(elem).__name__}")
    return elem
