"""Exceptions for autosar.model semantic resolution and validation."""


class ModelError(Exception):
    """Base exception for AUTOSAR model resolution and validation errors."""


class ModelValidationError(ModelError):
    """Raised when an AUTOSAR model violates an SWS or semantic constraint."""
