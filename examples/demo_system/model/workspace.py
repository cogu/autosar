"""
Workspace configuration helpers shared across demo_system examples.
"""

import autosar.xml.workspace as ar_workspace
from . import component, platform


def create_namespaces(workspace: ar_workspace.Workspace) -> None:
    """Register AUTOSAR_Platform and Default namespaces in workspace."""
    workspace.create_namespace(
        "AUTOSAR_Platform",
        package_map={
            "BaseType": "BaseTypes",
            "ImplementationDataType": "ImplementationDataTypes",
            "CompuMethod": "CompuMethods",
            "DataConstraint": "DataConstrs",
        },
    )
    workspace.create_namespace(
        "Default",
        package_map={
            "BaseType": "/DataTypes/BaseTypes",
            "ImplementationDataType": "/DataTypes/ImplementationDataTypes",
            "CompuMethod": "/DataTypes/CompuMethods",
            "DataConstraint": "/DataTypes/DataConstrs",
            "ModeDeclaration": "/ModeDclrGroups",
            "PortInterface": "/PortInterfaces",
            "Constant": "/Constants",
            "ComponentType": "/ComponentTypes",
        },
        base_ref="/",
    )


def init_behavior_settings(workspace: ar_workspace.Workspace) -> None:
    """Configure standard event and access-point short-name prefixes."""
    workspace.behavior_settings.update(
        {
            "background_event_prefix": "BT",
            "data_receive_error_event_prefix": "DRET",
            "data_receive_event_prefix": "DRT",
            "init_event_prefix": "IT",
            "operation_invoked_event_prefix": "OIT",
            "swc_mode_manager_error_event_prefix": "MMET",
            "swc_mode_switch_event_prefix": "MST",
            "timing_event_prefix": "TMT",
            "data_read_access_prefix": "READ",
            "data_receive_point_prefix": "REC",
            "data_send_point_prefix": "SEND",
            "data_write_access_prefix": "WRITE",
            "mode_access_point_prefix": "MAP",
            "mode_switch_point_prefix": "MSP",
            "parameter_access_prefix": "PRM",
            "server_call_point_prefix": "SC",
        }
    )


def build_workspace(document_root: str | None = None) -> ar_workspace.Workspace:
    """Create and populate the complete demo_system workspace in memory."""
    workspace = ar_workspace.Workspace(document_root=document_root)
    create_namespaces(workspace)
    init_behavior_settings(workspace)
    platform.apply_all(workspace)
    workspace.apply(component.CompositionComponent)
    return workspace
