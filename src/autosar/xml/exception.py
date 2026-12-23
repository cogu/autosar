"""Custom exception classes raised by ``autosar.xml``."""

from typing import Any


class ParseError(RuntimeError):
    """Raised when an ARXML document or element cannot be parsed."""


class DuplicateElement(ValueError):
    """Raised when appending an element whose short name already exists in the parent container."""


class VersionError(ValueError):
    """Raised when an XML feature or enumeration value is unsupported in the target schema version."""


class ConversionError(ValueError):
    """Raised when a value cannot be converted to the expected attribute type or enumeration.

    Args:
        name: Name of the attribute or parameter being converted.
        target_type: Target type or type name string.
        value: Offending value that failed conversion.
    """

    def __init__(self,
                 name: str,
                 target_type: str | type,
                 value: Any) -> None:
        target = target_type.__name__ if isinstance(target_type, type) else str(target_type)
        msg = f"{name}: Cannot convert '{value}' to {target}"
        super().__init__(msg)


class AssignmentTypeError(TypeError):
    """Raised when assigning a value of an incompatible type to an AUTOSAR element attribute.

    Args:
        name: Name of the attribute being assigned.
        expected_types: Expected type, type name, or collection of allowed types.
        value: Offending value passed for assignment.
    """

    def __init__(self,
                 name: str,
                 expected_types: str | type | list[str | type] | tuple[str | type, ...] | set[str | type],
                 value: Any) -> None:
        if isinstance(expected_types, str):
            expected = expected_types
        elif isinstance(expected_types, type):
            expected = expected_types.__name__
        elif isinstance(expected_types, (list, tuple, set)):
            expected = ", ".join(t.__name__ if isinstance(t, type) else str(t) for t in expected_types)
        else:
            expected = str(expected_types)
        msg = f"{name}: Invalid type. Expected one of ({expected}), got '{str(type(value))}'"
        super().__init__(msg)


class ElementTypeError(TypeError):
    """Raised when an element or constructor argument has an unexpected type.

    Args:
        name: Name of the parameter or element role.
        expected_types: Expected type, type name, or collection of allowed types.
        value: Offending value received.
    """

    def __init__(self,
                 name: str,
                 expected_types: str | type | list[str | type] | tuple[str | type, ...] | set[str | type],
                 value: Any) -> None:
        if isinstance(expected_types, str):
            expected = expected_types
        elif isinstance(expected_types, type):
            expected = expected_types.__name__
        elif isinstance(expected_types, (list, tuple, set)):
            expected = ", ".join(t.__name__ if isinstance(t, type) else str(t) for t in expected_types)
        else:
            expected = str(expected_types)
        msg = f"'{name}': Invalid type. Expected one of ({expected}), got '{str(type(value))}'"
        super().__init__(msg)


class InvalidReferenceError(ValueError):
    """Raised when an AUTOSAR reference path cannot be resolved or has an invalid target."""
