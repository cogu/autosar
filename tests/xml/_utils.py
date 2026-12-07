"""Shared helpers for AUTOSAR XML tests."""

from typing import TypeVar

from autosar.xml import Reader
from autosar.xml.base import ARObject


T = TypeVar("T", bound=ARObject)


def read_as(reader: Reader, xml: str, expected_type: type[T], *, type_name: str | None = None) -> T:
    """Read an XML element and assert that it has the expected type."""
    elem = reader.read_str_elem(xml, type_name=type_name)
    if not isinstance(elem, expected_type):
        raise AssertionError(f"Expected {expected_type.__name__}, got {type(elem).__name__}")
    return elem
