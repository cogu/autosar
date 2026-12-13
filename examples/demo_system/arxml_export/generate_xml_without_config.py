"""
Use Case 1b: Generate ARXML files from the demo_system template model programmatically
(without a config.toml file).
"""

import os
import sys
import autosar.xml.element as ar_element
import autosar.xml.workspace as ar_workspace


def create_documents(workspace: ar_workspace.Workspace) -> None:
    """Define output ARXML document splits programmatically."""
    workspace.create_document("AUTOSAR_Platform.arxml", packages="/AUTOSAR_Platform")
    workspace.create_document("DataTypes.arxml", packages="/DataTypes")
    workspace.create_document("Constants.arxml", packages="/Constants")
    workspace.create_document("PortInterfaces.arxml", packages=["/ModeDclrGroups", "/PortInterfaces"])
    workspace.create_document_mapping(
        package_ref="/ComponentTypes",
        element_types=ar_element.SwComponentType,
        suffix_filters=["_Implementation"],
    )


def main() -> None:
    """Build the demo_system model and write ARXML documents without config.toml."""
    demo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if demo_root not in sys.path:
        sys.path.insert(0, demo_root)
    from model import workspace as model_workspace

    document_root = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(document_root, exist_ok=True)
    workspace = model_workspace.build_workspace(document_root=document_root)
    create_documents(workspace)
    workspace.write_documents()


if __name__ == "__main__":
    main()
