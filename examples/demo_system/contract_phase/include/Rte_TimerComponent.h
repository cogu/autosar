#ifndef RTE_TimerComponent_H
#define RTE_TimerComponent_H

#ifndef RTE_CORE
#ifdef RTE_APPLICATION_HEADER_FILE
#error Multiple application header files included.
#endif
#define RTE_APPLICATION_HEADER_FILE
#ifndef RTE_PTR2ARRAYBASETYPE_PASSING
#define RTE_PTR2ARRAYBASETYPE_PASSING
#endif
#endif

#include "Rte_TimerComponent_Type.h"
#include "Rte_DataHandleType.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED
#define RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED (1U)
#endif

typedef struct
{
    uint8 _dummy;
} Rte_CDS_TimerComponent;
typedef const Rte_CDS_TimerComponent* Rte_Instance;
extern const Rte_Instance Rte_Inst_TimerComponent;

#define RTE_RUNNABLE_TimerComponent_Init TimerComponent_Init
void TimerComponent_Init(void);
#define RTE_RUNNABLE_TimerComponent_Tick TimerComponent_Tick
void TimerComponent_Tick(void);
#define RTE_RUNNABLE_TimerComponent_GetTime TimerComponent_GetTime
Std_ReturnType TimerComponent_GetTime(uint32* value);
#define RTE_RUNNABLE_TimerComponent_IsTimerElapsed TimerComponent_IsTimerElapsed
Std_ReturnType TimerComponent_IsTimerElapsed(uint32 startTime, uint32 duration, boolean* result);

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_TimerComponent_H
