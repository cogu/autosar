#ifndef RTE_TYPE_H_
#define RTE_TYPE_H_

/***********************************
*             INCLUDES             *
************************************/
#include "Rte.h"
#include "Platform_Types.h"

#ifdef __cplusplus
extern "C"
{
#endif

/***********************************
*     CONSTANTS AND DATA TYPES     *
************************************/

struct Rte_struct_EngineState_T
{
    uint16 rpm;
    sint16 temp;
};
typedef struct Rte_struct_EngineState_T EngineState_T;
typedef uint8 SampleBuf_T[4];
typedef unsigned long Rte_PimType_EngineCtrl_Counter_T;

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_TYPE_H_
