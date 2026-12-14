#ifndef RTE_VehicleMonitor_TYPE_H
#define RTE_VehicleMonitor_TYPE_H

#include "Rte_Type.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef InactiveActive_Inactive
#define InactiveActive_Inactive (0U)
#endif
#ifndef InactiveActive_Active
#define InactiveActive_Active (1U)
#endif

#define EngineSpeed_T_LowerLimit (0U)
#define EngineSpeed_T_UpperLimit (10000U)
#define VehicleSpeed_T_LowerLimit (0U)
#define VehicleSpeed_T_UpperLimit (300U)
#define InactiveActive_T_LowerLimit (0U)
#define InactiveActive_T_UpperLimit (1U)

#define InvalidValue_EngineSpeed_T (65535U)
#define InvalidValue_VehicleSpeed_T (65535U)

#ifndef RTE_MODETYPE_EcuM_Mode
#define RTE_MODETYPE_EcuM_Mode
typedef uint8 Rte_ModeType_EcuM_Mode;
#endif
#ifndef RTE_TRANSITION_EcuM_Mode
#define RTE_TRANSITION_EcuM_Mode (6U)
#endif
#ifndef RTE_MODE_EcuM_Mode_POST_RUN
#define RTE_MODE_EcuM_Mode_POST_RUN (0U)
#endif
#ifndef RTE_MODE_EcuM_Mode_RUN
#define RTE_MODE_EcuM_Mode_RUN (1U)
#endif
#ifndef RTE_MODE_EcuM_Mode_SHUTDOWN
#define RTE_MODE_EcuM_Mode_SHUTDOWN (2U)
#endif
#ifndef RTE_MODE_EcuM_Mode_SLEEP
#define RTE_MODE_EcuM_Mode_SLEEP (3U)
#endif
#ifndef RTE_MODE_EcuM_Mode_STARTUP
#define RTE_MODE_EcuM_Mode_STARTUP (4U)
#endif
#ifndef RTE_MODE_EcuM_Mode_WAKEUP
#define RTE_MODE_EcuM_Mode_WAKEUP (5U)
#endif

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_VehicleMonitor_TYPE_H
