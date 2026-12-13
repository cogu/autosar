"""
ConstantSpecification templates for the demo_system model.
"""
# pylint: disable=C0103

from . import factory

NAMESPACE = "Default"

EngineSpeed_IV = factory.ConstantTemplate("EngineSpeed_IV", NAMESPACE, 65535)
VehicleSpeed_IV = factory.ConstantTemplate("VehicleSpeed_IV", NAMESPACE, 65535)
InactiveActive_IV = factory.ConstantTemplate("InactiveActive_IV", NAMESPACE, 0)
VehicleStatus_IV = factory.ConstantTemplate(
    "VehicleStatus_IV",
    NAMESPACE,
    [
        "RECORD",
        ("engineSpeed", 65535),
        ("vehicleSpeed", 65535),
        ("warningState", 0),
        ("timestamp", 0),
    ],
)
