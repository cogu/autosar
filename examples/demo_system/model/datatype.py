"""
Application ImplementationDataType templates for the demo_system model.
"""
# pylint: disable=C0103

from . import factory, platform

NAMESPACE = "Default"

InactiveActive_T = factory.ImplementationEnumDataTypeTemplate(
    "InactiveActive_T",
    NAMESPACE,
    platform.ImplementationTypes.uint8,
    ["InactiveActive_Inactive", "InactiveActive_Active"],
)

EngineSpeed_T = factory.ImplementationTypeRefTemplate(
    "EngineSpeed_T",
    NAMESPACE,
    platform.ImplementationTypes.uint16,
    lower_limit=0,
    upper_limit=10000,
    invalid_value=65535,
)

VehicleSpeed_T = factory.ImplementationTypeRefTemplate(
    "VehicleSpeed_T",
    NAMESPACE,
    platform.ImplementationTypes.uint16,
    lower_limit=0,
    upper_limit=300,
    invalid_value=65535,
)

VehicleStatus_T = factory.ImplementationStructTypeTemplate(
    "VehicleStatus_T",
    NAMESPACE,
    [
        ("engineSpeed", EngineSpeed_T),
        ("vehicleSpeed", VehicleSpeed_T),
        ("warningState", InactiveActive_T),
        ("timestamp", platform.ImplementationTypes.uint32),
    ],
)
