"""
Use Case 2: Generate AUTOSAR RTE contract-phase C headers directly from
the Python template model — no ARXML files are written to disk.

Generates standalone headers (Platform_Types.h, Std_Types.h, ComStack_Types.h,
Rte.h, Rte_Type.h, Rte_DataHandleType.h, Rte_<SWC>_Type.h, Rte_<SWC>.h) into
include/ so the hand-written SWC implementations in src/ compile directly with
CMake and any standard C99 compiler.
"""

import os
import sys
import autosar.generator as ar_gen
import autosar.xml.element as ar_element


def main() -> None:
    """Build the demo_system model in memory and generate RTE contract-phase C headers."""
    demo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if demo_root not in sys.path:
        sys.path.insert(0, demo_root)
    from model import component
    from model import workspace as model_workspace

    workspace = model_workspace.build_workspace()

    timer_swc = workspace.find(component.TimerComponent.ref(workspace))
    monitor_swc = workspace.find(component.VehicleMonitor.ref(workspace))
    assert isinstance(timer_swc, ar_element.AtomicSoftwareComponentType)
    assert isinstance(monitor_swc, ar_element.AtomicSoftwareComponentType)

    include_dir = os.path.join(os.path.dirname(__file__), "include")
    config = ar_gen.GeneratorConfig.standalone()
    generator = ar_gen.ContractPhaseGenerator(
        workspace,
        [timer_swc, monitor_swc],
        config=config,
    )
    generator.generate(include_dir)


if __name__ == "__main__":
    main()
