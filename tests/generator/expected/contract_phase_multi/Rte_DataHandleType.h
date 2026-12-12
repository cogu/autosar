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

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_DATA_HANDLE_TYPE_H
