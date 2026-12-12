#ifndef RTE_DATA_HANDLE_TYPE_H
#define RTE_DATA_HANDLE_TYPE_H

#include "Rte_Type.h"

#ifdef __cplusplus
extern "C"
{
#endif

typedef struct
{
    uint16 value;
    Std_ReturnType status;
} Rte_DES_uint16;
typedef struct
{
    EngineState_T value;
} Rte_DE_EngineState_T;
typedef struct
{
    sint16 value;
} Rte_DE_sint16;

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_DATA_HANDLE_TYPE_H
