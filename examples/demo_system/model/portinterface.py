"""
PortInterface templates for the demo_system model.
"""
# pylint: disable=C0103

import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.xml.template as ar_template
import autosar.xml.workspace as ar_workspace
from . import datatype, factory, mode, platform


@ar_template.element_template(ar_enum.PackageRole.PORT_INTERFACE)
def FreeRunningTimer_I(workspace: ar_workspace.Workspace) -> ar_element.ClientServerInterface:
    """Create ClientServerInterface FreeRunningTimer_I."""
    uint32_impl_type = workspace.apply(platform.ImplementationTypes.uint32)
    boolean_impl_type = workspace.apply(platform.ImplementationTypes.boolean)

    port_interface = ar_element.ClientServerInterface("FreeRunningTimer_I")
    err_not_init = port_interface.create_possible_error("E_NOT_INITIALIZED", 1)
    err_ref = ar_element.ApplicationErrorRef(
        f"{FreeRunningTimer_I.ref(workspace)}/{err_not_init.name}"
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
    mode.EcuM_Mode,
    "currentMode",
    is_service=True,
)

EngineSpeed_I = factory.SenderReceiverInterfaceTemplate(
    "EngineSpeed_I", datatype.EngineSpeed_T
)
VehicleSpeed_I = factory.SenderReceiverInterfaceTemplate(
    "VehicleSpeed_I", datatype.VehicleSpeed_T
)
OverSpeedWarning_I = factory.SenderReceiverInterfaceTemplate(
    "OverSpeedWarning_I",
    datatype.InactiveActive_T,
    data_element_name="WarningState",
)
VehicleStatus_I = factory.SenderReceiverInterfaceTemplate(
    "VehicleStatus_I",
    datatype.VehicleStatus_T,
    data_element_name="Status",
)
MonitorConfig_I = factory.ParameterInterfaceTemplate(
    "MonitorConfig_I",
    datatype.VehicleSpeed_T,
    parameter_name="OverSpeedThreshold",
    init_value=120,
)
