"""
PortInterface templates for the demo_system model.
"""
# pylint: disable=C0103

import autosar.xml.element as ar_element
import autosar.xml.workspace as ar_workspace
from . import datatype, factory, mode, platform

NAMESPACE = "Default"


def create_free_running_timer_interface(
    package: ar_element.Package,
    workspace: ar_workspace.Workspace,
    deps: dict[str, ar_element.ARElement] | None,
    **_kwargs,
) -> ar_element.ClientServerInterface:
    """Create ClientServerInterface FreeRunningTimer_I."""
    assert deps is not None
    uint32_impl_type = deps[platform.ImplementationTypes.uint32.ref(workspace)]
    boolean_impl_type = deps[platform.ImplementationTypes.boolean.ref(workspace)]
    assert isinstance(uint32_impl_type, ar_element.ImplementationDataType)
    assert isinstance(boolean_impl_type, ar_element.ImplementationDataType)

    port_interface = ar_element.ClientServerInterface("FreeRunningTimer_I")
    err_not_init = port_interface.create_possible_error("E_NOT_INITIALIZED", 1)
    err_ref = ar_element.ApplicationErrorRef(
        f"{package.ref()}/{port_interface.name}/{err_not_init.name}"
    )

    op_get_time = port_interface.create_operation("GetTime", possible_error_refs=err_ref)
    op_get_time.create_out_argument("value", type_ref=uint32_impl_type.ref())

    op_elapsed = port_interface.create_operation("IsTimerElapsed", possible_error_refs=err_ref)
    op_elapsed.create_in_argument("startTime", type_ref=uint32_impl_type.ref())
    op_elapsed.create_in_argument("duration", type_ref=uint32_impl_type.ref())
    op_elapsed.create_out_argument("result", type_ref=boolean_impl_type.ref())
    return port_interface


EcuM_CurrentMode_I = factory.ModeSwitchInterfaceTemplate(
    "EcuM_CurrentMode_I",
    NAMESPACE,
    mode.EcuM_Mode,
    "currentMode",
    is_service=True,
)

FreeRunningTimer_I = factory.GenericPortInterfaceTemplate(
    "FreeRunningTimer_I",
    NAMESPACE,
    create_free_running_timer_interface,
    depends=[
        platform.ImplementationTypes.uint32,
        platform.ImplementationTypes.boolean,
    ],
)

EngineSpeed_I = factory.SenderReceiverInterfaceTemplate(
    "EngineSpeed_I", NAMESPACE, datatype.EngineSpeed_T
)
VehicleSpeed_I = factory.SenderReceiverInterfaceTemplate(
    "VehicleSpeed_I", NAMESPACE, datatype.VehicleSpeed_T
)
OverSpeedWarning_I = factory.SenderReceiverInterfaceTemplate(
    "OverSpeedWarning_I",
    NAMESPACE,
    datatype.InactiveActive_T,
    data_element_name="WarningState",
)
VehicleStatus_I = factory.SenderReceiverInterfaceTemplate(
    "VehicleStatus_I",
    NAMESPACE,
    datatype.VehicleStatus_T,
    data_element_name="Status",
)
MonitorConfig_I = factory.ParameterInterfaceTemplate(
    "MonitorConfig_I",
    NAMESPACE,
    datatype.VehicleSpeed_T,
    parameter_name="OverSpeedThreshold",
    init_value=120,
)
