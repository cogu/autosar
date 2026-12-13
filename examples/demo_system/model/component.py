"""
Software Component Type templates for the demo_system model.
"""
# pylint: disable=C0103

import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.xml.template as ar_template
import autosar.xml.workspace as ar_workspace
from . import factory, ports


@ar_template.swc_template(ports=[ports.FreeRunningTimer.Provide])
def TimerComponent(
    swc: ar_element.ApplicationSoftwareComponentType,
    _workspace: ar_workspace.Workspace,
) -> None:
    """
    Create TimerComponent.

    Demonstrates:
    - Client/Server provide port (FreeRunningTimer) with ApplicationError
    - InitEvent, TimingEvent (10 ms), and OperationInvokedEvents
    """
    behavior = swc.create_internal_behavior()
    behavior.create_port_api_options("*", enable_take_address=False, indirect_api=False)

    init_name = swc.name + "_Init"
    tick_name = swc.name + "_Tick"
    get_time_name = swc.name + "_GetTime"
    elapsed_name = swc.name + "_IsTimerElapsed"

    behavior.create_runnable(
        init_name, can_be_invoked_concurrently=False, minimum_start_interval=0
    )
    behavior.create_runnable(
        tick_name, can_be_invoked_concurrently=False, minimum_start_interval=0
    )
    behavior.create_runnable(
        get_time_name, can_be_invoked_concurrently=True, minimum_start_interval=0
    )
    behavior.create_runnable(
        elapsed_name, can_be_invoked_concurrently=True, minimum_start_interval=0
    )

    behavior.create_init_event(init_name)
    behavior.create_timing_event(tick_name, 0.010)
    behavior.create_operation_invoked_event(get_time_name, "FreeRunningTimer/GetTime")
    behavior.create_operation_invoked_event(elapsed_name, "FreeRunningTimer/IsTimerElapsed")


TimerComponent_Implementation = factory.SwcImplementationTemplate(
    "TimerComponent_Implementation",
    component_type=TimerComponent,
)


@ar_template.swc_template(
    ports=[
        ports.EcuM_CurrentMode.Require,
        ports.EngineSpeed.Receive,
        ports.VehicleSpeed.Receive,
        ports.FreeRunningTimer.Require,
        ports.MonitorConfig.Require,
        ports.OverSpeedWarning.Send,
        ports.VehicleStatus.Send,
    ]
)
def VehicleMonitor(
    swc: ar_element.ApplicationSoftwareComponentType,
    _workspace: ar_workspace.Workspace,
) -> None:
    """
    Create VehicleMonitor.

    Demonstrates:
    - ModeSwitch require port (EcuM_CurrentMode) with ON_ENTRY mode-switch event & mode read
    - Explicit S/R receive (EngineSpeed, VehicleSpeed)
    - Explicit S/R send for enum (OverSpeedWarning) and struct (VehicleStatus)
    - Synchronous Client/Server calls (FreeRunningTimer/GetTime, IsTimerElapsed)
    - Calibration parameter port (MonitorConfig/OverSpeedThreshold)
    """
    behavior = swc.create_internal_behavior()
    behavior.create_port_api_options(
        [
            "EngineSpeed",
            "VehicleSpeed",
            "FreeRunningTimer",
            "MonitorConfig",
            "OverSpeedWarning",
            "VehicleStatus",
        ],
        enable_take_address=False,
        indirect_api=False,
    )

    init_name = swc.name + "_Init"
    run_name = swc.name + "_Run"

    behavior.create_runnable(
        init_name, can_be_invoked_concurrently=False, minimum_start_interval=0
    )
    periodic_runnable = behavior.create_runnable(
        run_name, can_be_invoked_concurrently=False, minimum_start_interval=0
    )
    periodic_runnable.create_port_access(
        [
            "ACCESS:EcuM_CurrentMode",
            "EngineSpeed",
            "VehicleSpeed",
            "OverSpeedWarning",
            "VehicleStatus",
            "MonitorConfig",
            ("FreeRunningTimer/GetTime", {"timeout": 0}),
            ("FreeRunningTimer/IsTimerElapsed", {"timeout": 0}),
        ]
    )

    behavior.create_swc_mode_mode_switch_event(
        init_name,
        "EcuM_CurrentMode/RUN",
        ar_enum.ModeActivationKind.ON_ENTRY,
    )
    behavior.create_timing_event(run_name, 0.020)


VehicleMonitor_Implementation = factory.SwcImplementationTemplate(
    "VehicleMonitor_Implementation",
    component_type=VehicleMonitor,
)


@ar_template.composition_swc_template(
    depends=[VehicleMonitor_Implementation, TimerComponent_Implementation],
    ports=[
        ports.EngineSpeed.Receive.with_options(
            com_spec={"uses_end_to_end_protection": False},
            replace_com_spec=True,
        ),
        ports.VehicleSpeed.Receive.with_options(
            com_spec={"uses_end_to_end_protection": False},
            replace_com_spec=True,
        ),
        ports.MonitorConfig.Require,
        ports.OverSpeedWarning.Send,
        ports.VehicleStatus.Send,
    ],
)
def CompositionComponent(
    swc: ar_element.CompositionSwComponentType,
    workspace: ar_workspace.Workspace,
) -> None:
    """
    Create CompositionComponent wiring TimerComponent and VehicleMonitor together.
    """
    swc.create_component_prototype(workspace.apply(VehicleMonitor))
    swc.create_component_prototype(workspace.apply(TimerComponent))

    swc.create_connector(
        "TimerComponent/FreeRunningTimer", "VehicleMonitor/FreeRunningTimer", workspace
    )
    swc.create_connector("EngineSpeed", "VehicleMonitor/EngineSpeed", workspace)
    swc.create_connector("VehicleSpeed", "VehicleMonitor/VehicleSpeed", workspace)
    swc.create_connector("MonitorConfig", "VehicleMonitor/MonitorConfig", workspace)
    swc.create_connector("VehicleMonitor/OverSpeedWarning", "OverSpeedWarning", workspace)
    swc.create_connector("VehicleMonitor/VehicleStatus", "VehicleStatus", workspace)
