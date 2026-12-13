"""
Reusable port and signal templates for the demo_system model.
"""
# pylint: disable=C0103

import autosar.xml.template as ar_template
from . import constants, portinterface

EcuM_CurrentMode = ar_template.PortTemplate(
    "EcuM_CurrentMode",
    portinterface.EcuM_CurrentMode_I,
    require_com_spec={"enhanced_mode_api": False, "supports_async": False},
)

FreeRunningTimer = ar_template.PortTemplate(
    "FreeRunningTimer",
    portinterface.FreeRunningTimer_I,
    provide_com_spec={
        "GetTime": {"queue_length": 1},
        "IsTimerElapsed": {"queue_length": 1},
    },
)

MonitorConfig = ar_template.PortTemplate(
    "MonitorConfig",
    portinterface.MonitorConfig_I,
)

EngineSpeed = ar_template.SignalTemplate(
    "EngineSpeed",
    portinterface.EngineSpeed_I,
    constants.EngineSpeed_IV,
    alive_timeout=0,
    enable_update=False,
    uses_end_to_end_protection=False,
    handle_never_received=False,
)

VehicleSpeed = ar_template.SignalTemplate(
    "VehicleSpeed",
    portinterface.VehicleSpeed_I,
    constants.VehicleSpeed_IV,
    alive_timeout=0,
    enable_update=False,
    uses_end_to_end_protection=False,
    handle_never_received=False,
)

OverSpeedWarning = ar_template.SignalTemplate(
    "OverSpeedWarning",
    portinterface.OverSpeedWarning_I,
    constants.InactiveActive_IV,
)

VehicleStatus = ar_template.SignalTemplate(
    "VehicleStatus",
    portinterface.VehicleStatus_I,
    constants.VehicleStatus_IV,
)
