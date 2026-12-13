"""
Use Case 1a: Generate ARXML files from the demo_system template model using config.toml.

Hand the generated ARXML files in output/ over to a commercial AUTOSAR toolchain
(e.g., Vector DaVinci Developer / Configurator).
"""

import os
import sys
import autosar.xml.workspace as ar_workspace


def main() -> None:
    """Build the demo_system model and write ARXML documents configured via config.toml."""
    demo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if demo_root not in sys.path:
        sys.path.insert(0, demo_root)
    from model import component, platform

    config_file_path = os.path.join(os.path.dirname(__file__), "config.toml")
    document_root = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(document_root, exist_ok=True)
    workspace = ar_workspace.Workspace(config_file_path, document_root=document_root)
    platform.apply_all(workspace)
    workspace.apply(component.CompositionComponent)
    workspace.write_documents()


if __name__ == "__main__":
    main()
