/*
 * Example SWC implementation for VehicleMonitor.
 *
 * Demonstrates everyday AUTOSAR RTE APIs:
 * - Mode read (Rte_Mode_*)
 * - Explicit Sender/Receiver read and write (Rte_Read_*, Rte_Write_*)
 * - Synchronous Client/Server calls (Rte_Call_*)
 * - Calibration parameter port read (Rte_Prm_*)
 */

#include "Rte_VehicleMonitor.h"

#define WARNING_HOLD_TICKS 100u

static uint32 lastOverSpeedTick = 0u;
static boolean warningLatched = FALSE;

void VehicleMonitor_Init(void)
{
    lastOverSpeedTick = 0u;
    warningLatched = FALSE;
}

void VehicleMonitor_Run(void)
{
    EngineSpeed_T engineSpeed = Rte_InitValue_EngineSpeed_EngineSpeed;
    VehicleSpeed_T vehicleSpeed = Rte_InitValue_VehicleSpeed_VehicleSpeed;
    VehicleSpeed_T threshold;
    InactiveActive_T warningState = InactiveActive_Inactive;
    VehicleStatus_T status;
    uint32 now = 0u;
    boolean holdElapsed = FALSE;
    boolean engineValid;
    boolean vehicleValid;
    Std_ReturnType engineStatus;
    Std_ReturnType vehicleStatus;

    if (Rte_Mode_EcuM_CurrentMode_currentMode() != RTE_MODE_EcuM_Mode_RUN)
    {
        return;
    }

    engineStatus = Rte_Read_EngineSpeed_EngineSpeed(&engineSpeed);
    vehicleStatus = Rte_Read_VehicleSpeed_VehicleSpeed(&vehicleSpeed);
    threshold = Rte_Prm_MonitorConfig_OverSpeedThreshold();

    if (Rte_Call_FreeRunningTimer_GetTime(&now) != RTE_E_OK)
    {
        now = 0u;
    }

    engineValid = (engineStatus == RTE_E_OK) && (engineSpeed != InvalidValue_EngineSpeed_T);
    vehicleValid = (vehicleStatus == RTE_E_OK) && (vehicleSpeed != InvalidValue_VehicleSpeed_T);

    if (engineValid && vehicleValid && (vehicleSpeed > threshold))
    {
        warningLatched = TRUE;
        lastOverSpeedTick = now;
    }
    else if (warningLatched != FALSE)
    {
        if (Rte_Call_FreeRunningTimer_IsTimerElapsed(lastOverSpeedTick, WARNING_HOLD_TICKS, &holdElapsed) == RTE_E_OK)
        {
            if (holdElapsed != FALSE)
            {
                warningLatched = FALSE;
            }
        }
    }

    warningState = (warningLatched != FALSE) ? InactiveActive_Active : InactiveActive_Inactive;

    status.engineSpeed = engineSpeed;
    status.vehicleSpeed = vehicleSpeed;
    status.warningState = warningState;
    status.timestamp = now;

    (void)Rte_Write_OverSpeedWarning_WarningState(warningState);
    (void)Rte_Write_VehicleStatus_Status(&status);
}
