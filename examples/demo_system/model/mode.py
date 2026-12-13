"""
ModeDeclarationGroup templates for the demo_system model.
"""
# pylint: disable=C0103

from . import factory

NAMESPACE = "Default"

EcuM_Mode = factory.ModeDeclarationGroupTemplate(
    "EcuM_Mode",
    NAMESPACE,
    ["STARTUP", "RUN", "POST_RUN", "SLEEP", "WAKEUP", "SHUTDOWN"],
    "STARTUP",
)
