"""
Software Component Type templates for the demo_system model.
"""
# pylint: disable=C0103

import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.xml.workspace as ar_workspace
from . import constants, factory, portinterface

NAMESPACE = "Default"


def create_TimerComponent(
    package: ar_element.Package,
    workspace: ar_workspace.Workspace,
    deps: dict[str, ar_element.ARElement] | None,
    **_kwargs,
) -> ar_element.ApplicationSoftwareComponentType:
    """
    Create TimerComponent.

    Demonstrates:
    - Client/Server provide port (FreeRunningTimer) with ApplicationError
    - InitEvent, TimingEvent (10 ms), and OperationInvokedEvents
    """
    assert deps is not None
    timer_interface = deps[portinterface.FreeRunningTimer_I.ref(workspace)]
    assert isinstance(timer_interface, ar_element.ClientServerInterface)

    swc = ar_element.ApplicationSoftwareComponentType("TimerComponent")
    package.append(swc)
    swc.create_provide_port(
        "FreeRunningTimer",
        timer_interface,
        com_spec={
            "GetTime": {"queue_length": 1},
            "IsTimerElapsed": {"queue_length": 1},
        },
    )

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
    return swc


def create_VehicleMonitor(
    package: ar_element.Package,
    workspace: ar_workspace.Workspace,
    deps: dict[str, ar_element.ARElement] | None,
    **_kwargs,
) -> ar_element.ApplicationSoftwareComponentType:
    """
    Create VehicleMonitor.

    Demonstrates:
    - ModeSwitch require port (EcuM_CurrentMode) with ON_ENTRY mode-switch event & mode read
    - Explicit S/R receive (EngineSpeed, VehicleSpeed)
    - Explicit S/R send for enum (OverSpeedWarning) and struct (VehicleStatus)
    - Synchronous Client/Server calls (FreeRunningTimer/GetTime, IsTimerElapsed)
    - Calibration parameter port (MonitorConfig/OverSpeedThreshold)
    """
    assert deps is not None
    ecu_mode_if = deps[portinterface.EcuM_CurrentMode_I.ref(workspace)]
    engine_speed_if = deps[portinterface.EngineSpeed_I.ref(workspace)]
    vehicle_speed_if = deps[portinterface.VehicleSpeed_I.ref(workspace)]
    warning_if = deps[portinterface.OverSpeedWarning_I.ref(workspace)]
    status_if = deps[portinterface.VehicleStatus_I.ref(workspace)]
    timer_if = deps[portinterface.FreeRunningTimer_I.ref(workspace)]
    config_if = deps[portinterface.MonitorConfig_I.ref(workspace)]
    assert isinstance(ecu_mode_if, ar_element.ModeSwitchInterface)
    assert isinstance(engine_speed_if, ar_element.SenderReceiverInterface)
    assert isinstance(vehicle_speed_if, ar_element.SenderReceiverInterface)
    assert isinstance(warning_if, ar_element.SenderReceiverInterface)
    assert isinstance(status_if, ar_element.SenderReceiverInterface)
    assert isinstance(timer_if, ar_element.ClientServerInterface)
    assert isinstance(config_if, ar_element.ParameterInterface)

    engine_speed_init = deps[constants.EngineSpeed_IV.ref(workspace)]
    vehicle_speed_init = deps[constants.VehicleSpeed_IV.ref(workspace)]
    warning_init = deps[constants.InactiveActive_IV.ref(workspace)]
    status_init = deps[constants.VehicleStatus_IV.ref(workspace)]
    assert isinstance(engine_speed_init, ar_element.ConstantSpecification)
    assert isinstance(vehicle_speed_init, ar_element.ConstantSpecification)
    assert isinstance(warning_init, ar_element.ConstantSpecification)
    assert isinstance(status_init, ar_element.ConstantSpecification)

    swc_name = "VehicleMonitor"
    swc = ar_element.ApplicationSoftwareComponentType(swc_name)
    package.append(swc)

    swc.create_require_port(
        "EcuM_CurrentMode",
        ecu_mode_if,
        com_spec={"enhanced_mode_api": False, "supports_async": False},
    )
    swc.create_require_port(
        "EngineSpeed",
        engine_speed_if,
        com_spec={
            "init_value": engine_speed_init.ref(),
            "alive_timeout": 0,
            "enable_update": False,
            "uses_end_to_end_protection": False,
            "handle_never_received": False,
        },
    )
    swc.create_require_port(
        "VehicleSpeed",
        vehicle_speed_if,
        com_spec={
            "init_value": vehicle_speed_init.ref(),
            "alive_timeout": 0,
            "enable_update": False,
            "uses_end_to_end_protection": False,
            "handle_never_received": False,
        },
    )
    swc.create_require_port("FreeRunningTimer", timer_if)
    swc.create_require_port("MonitorConfig", config_if)
    swc.create_provide_port(
        "OverSpeedWarning",
        warning_if,
        com_spec={"init_value": warning_init.ref()},
    )
    swc.create_provide_port(
        "VehicleStatus",
        status_if,
        com_spec={"init_value": status_init.ref()},
    )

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

    init_name = swc_name + "_Init"
    run_name = swc_name + "_Run"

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
    return swc


def create_composition_component(
    package: ar_element.Package,
    workspace: ar_workspace.Workspace,
    deps: dict[str, ar_element.ARElement] | None,
    **_kwargs,
) -> ar_element.CompositionSwComponentType:
    """
    Create CompositionComponent wiring TimerComponent and VehicleMonitor together.
    """
    assert deps is not None
    engine_speed_if = deps[portinterface.EngineSpeed_I.ref(workspace)]
    vehicle_speed_if = deps[portinterface.VehicleSpeed_I.ref(workspace)]
    warning_if = deps[portinterface.OverSpeedWarning_I.ref(workspace)]
    status_if = deps[portinterface.VehicleStatus_I.ref(workspace)]
    config_if = deps[portinterface.MonitorConfig_I.ref(workspace)]
    assert isinstance(engine_speed_if, ar_element.SenderReceiverInterface)
    assert isinstance(vehicle_speed_if, ar_element.SenderReceiverInterface)
    assert isinstance(warning_if, ar_element.SenderReceiverInterface)
    assert isinstance(status_if, ar_element.SenderReceiverInterface)
    assert isinstance(config_if, ar_element.ParameterInterface)

    engine_speed_init = deps[constants.EngineSpeed_IV.ref(workspace)]
    vehicle_speed_init = deps[constants.VehicleSpeed_IV.ref(workspace)]
    warning_init = deps[constants.InactiveActive_IV.ref(workspace)]
    status_init = deps[constants.VehicleStatus_IV.ref(workspace)]
    assert isinstance(engine_speed_init, ar_element.ConstantSpecification)
    assert isinstance(vehicle_speed_init, ar_element.ConstantSpecification)
    assert isinstance(warning_init, ar_element.ConstantSpecification)
    assert isinstance(status_init, ar_element.ConstantSpecification)

    vehicle_monitor = workspace.find(VehicleMonitor.ref(workspace))
    timer_component = workspace.find(TimerComponent.ref(workspace))
    assert isinstance(vehicle_monitor, ar_element.ApplicationSoftwareComponentType)
    assert isinstance(timer_component, ar_element.ApplicationSoftwareComponentType)

    swc = ar_element.CompositionSwComponentType("CompositionComponent")
    package.append(swc)
    swc.create_require_port(
        "EngineSpeed",
        engine_speed_if,
        com_spec={"init_value": engine_speed_init.ref(), "uses_end_to_end_protection": False},
    )
    swc.create_require_port(
        "VehicleSpeed",
        vehicle_speed_if,
        com_spec={"init_value": vehicle_speed_init.ref(), "uses_end_to_end_protection": False},
    )
    swc.create_require_port("MonitorConfig", config_if)
    swc.create_provide_port(
        "OverSpeedWarning",
        warning_if,
        com_spec={"init_value": warning_init.ref()},
    )
    swc.create_provide_port(
        "VehicleStatus",
        status_if,
        com_spec={"init_value": status_init.ref()},
    )

    swc.create_component_prototype(vehicle_monitor)
    swc.create_component_prototype(timer_component)

    swc.create_connector(
        "TimerComponent/FreeRunningTimer", "VehicleMonitor/FreeRunningTimer", workspace
    )
    swc.create_connector("EngineSpeed", "VehicleMonitor/EngineSpeed", workspace)
    swc.create_connector("VehicleSpeed", "VehicleMonitor/VehicleSpeed", workspace)
    swc.create_connector("MonitorConfig", "VehicleMonitor/MonitorConfig", workspace)
    swc.create_connector("VehicleMonitor/OverSpeedWarning", "OverSpeedWarning", workspace)
    swc.create_connector("VehicleMonitor/VehicleStatus", "VehicleStatus", workspace)
    return swc


TimerComponent = factory.GenericComponentTypeTemplate(
    "TimerComponent",
    NAMESPACE,
    create_TimerComponent,
    depends=[portinterface.FreeRunningTimer_I],
)
TimerComponent_Implementation = factory.SwcImplementationTemplate(
    "TimerComponent_Implementation",
    NAMESPACE,
    component_type=TimerComponent,
)

VehicleMonitor = factory.GenericComponentTypeTemplate(
    "VehicleMonitor",
    NAMESPACE,
    create_VehicleMonitor,
    depends=[
        portinterface.EcuM_CurrentMode_I,
        portinterface.EngineSpeed_I,
        portinterface.VehicleSpeed_I,
        portinterface.OverSpeedWarning_I,
        portinterface.VehicleStatus_I,
        portinterface.FreeRunningTimer_I,
        portinterface.MonitorConfig_I,
        constants.EngineSpeed_IV,
        constants.VehicleSpeed_IV,
        constants.InactiveActive_IV,
        constants.VehicleStatus_IV,
    ],
)
VehicleMonitor_Implementation = factory.SwcImplementationTemplate(
    "VehicleMonitor_Implementation",
    NAMESPACE,
    component_type=VehicleMonitor,
)

CompositionComponent = factory.GenericComponentTypeTemplate(
    "CompositionComponent",
    NAMESPACE,
    create_composition_component,
    depends=[
        portinterface.EngineSpeed_I,
        portinterface.VehicleSpeed_I,
        portinterface.OverSpeedWarning_I,
        portinterface.VehicleStatus_I,
        portinterface.MonitorConfig_I,
        constants.EngineSpeed_IV,
        constants.VehicleSpeed_IV,
        constants.InactiveActive_IV,
        constants.VehicleStatus_IV,
        VehicleMonitor_Implementation,
        TimerComponent_Implementation,
    ],
)
