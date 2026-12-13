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

typedef uint16 EngineSpeed_T;
typedef uint8 InactiveActive_T;
typedef uint16 VehicleSpeed_T;
struct Rte_struct_VehicleStatus_T
{
    EngineSpeed_T engineSpeed;
    VehicleSpeed_T vehicleSpeed;
    InactiveActive_T warningState;
    uint32 timestamp;
};
typedef struct Rte_struct_VehicleStatus_T VehicleStatus_T;

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_TYPE_H_
