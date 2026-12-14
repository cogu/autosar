#ifndef RTE_EngineCtrl_TYPE_H
#define RTE_EngineCtrl_TYPE_H

#include "Rte_Type.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef RTE_MODETYPE_EngineMode
#define RTE_MODETYPE_EngineMode
typedef uint8 Rte_ModeType_EngineMode;
#endif
#ifndef RTE_TRANSITION_EngineMode
#define RTE_TRANSITION_EngineMode (2U)
#endif
#ifndef RTE_MODE_EngineMode_IDLE
#define RTE_MODE_EngineMode_IDLE (0U)
#endif
#ifndef RTE_MODE_EngineMode_RUNNING
#define RTE_MODE_EngineMode_RUNNING (1U)
#endif

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_EngineCtrl_TYPE_H
