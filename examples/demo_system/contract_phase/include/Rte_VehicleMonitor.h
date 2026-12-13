#ifndef RTE_VehicleMonitor_H
#define RTE_VehicleMonitor_H

#ifndef RTE_CORE
#ifdef RTE_APPLICATION_HEADER_FILE
#error Multiple application header files included.
#endif
#define RTE_APPLICATION_HEADER_FILE
#endif

#include "Rte_VehicleMonitor_Type.h"
#include "Rte_DataHandleType.h"

#ifdef __cplusplus
extern "C"
{
#endif

#define Rte_InitValue_EngineSpeed_EngineSpeed 65535U
#define Rte_InitValue_VehicleSpeed_VehicleSpeed 65535U
#define Rte_InitValue_OverSpeedWarning_WarningState 0U

#ifndef RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED
#define RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED 1U
#endif

typedef struct
{
    uint8 _dummy;
} Rte_CDS_VehicleMonitor;
typedef const Rte_CDS_VehicleMonitor* Rte_Instance;
extern const Rte_Instance Rte_Inst_VehicleMonitor;

Std_ReturnType Rte_Read_VehicleMonitor_EngineSpeed_EngineSpeed(EngineSpeed_T* data);
Std_ReturnType Rte_Read_VehicleMonitor_VehicleSpeed_VehicleSpeed(VehicleSpeed_T* data);
Std_ReturnType Rte_Write_VehicleMonitor_OverSpeedWarning_WarningState(InactiveActive_T data);
Std_ReturnType Rte_Write_VehicleMonitor_VehicleStatus_Status(const VehicleStatus_T* data);
Std_ReturnType Rte_Call_VehicleMonitor_FreeRunningTimer_GetTime(uint32* value);
Std_ReturnType Rte_Call_VehicleMonitor_FreeRunningTimer_IsTimerElapsed(uint32 startTime, uint32 duration, boolean* result);
uint8 Rte_Mode_VehicleMonitor_EcuM_CurrentMode_currentMode(void);
VehicleSpeed_T Rte_Prm_VehicleMonitor_MonitorConfig_OverSpeedThreshold(void);

#ifndef RTE_CORE
#if defined(RTE_RUNNABLEAPI_VehicleMonitor_Init) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define RTE_RUNNABLEAPI
#endif

#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Read_EngineSpeed_EngineSpeed(data) Rte_Read_VehicleMonitor_EngineSpeed_EngineSpeed(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Read_VehicleSpeed_VehicleSpeed(data) Rte_Read_VehicleMonitor_VehicleSpeed_VehicleSpeed(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Write_OverSpeedWarning_WarningState(data) Rte_Write_VehicleMonitor_OverSpeedWarning_WarningState(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Write_VehicleStatus_Status(data) Rte_Write_VehicleMonitor_VehicleStatus_Status(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Call_FreeRunningTimer_GetTime(value) Rte_Call_VehicleMonitor_FreeRunningTimer_GetTime(value)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Call_FreeRunningTimer_IsTimerElapsed(startTime, duration, result) Rte_Call_VehicleMonitor_FreeRunningTimer_IsTimerElapsed(startTime, duration, result)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Mode_EcuM_CurrentMode_currentMode() Rte_Mode_VehicleMonitor_EcuM_CurrentMode_currentMode()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_VehicleMonitor_Run)
#define Rte_Prm_MonitorConfig_OverSpeedThreshold() Rte_Prm_VehicleMonitor_MonitorConfig_OverSpeedThreshold()
#endif
#endif

#define RTE_RUNNABLE_VehicleMonitor_Init VehicleMonitor_Init
void VehicleMonitor_Init(void);
#define RTE_RUNNABLE_VehicleMonitor_Run VehicleMonitor_Run
void VehicleMonitor_Run(void);

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_VehicleMonitor_H
