#ifndef RTE_MyAppSwc_TYPE_H
#define RTE_MyAppSwc_TYPE_H

#include "Rte_Type.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef VendorByte_T
#define VendorByte_T Acme_VendorByte_T
#endif

#ifndef GEAR_PARK
#define GEAR_PARK (0U)
#endif
#ifndef GEAR_REVERSE
#define GEAR_REVERSE (1U)
#endif
#ifndef GEAR_NEUTRAL
#define GEAR_NEUTRAL (2U)
#endif
#ifndef GEAR_DRIVE
#define GEAR_DRIVE (3U)
#endif
#ifndef ST_DIAG_OK
#define ST_DIAG_OK (0U)
#endif
#ifndef ST_DIAG_WARN
#define ST_DIAG_WARN (4U)
#endif
#ifndef ST_SPARSE_ACTIVE
#define ST_SPARSE_ACTIVE (5U)
#endif

#ifndef ST_DiagState_BflMask
#define ST_DiagState_BflMask (12U)
#endif
#ifndef ST_DiagState_BflPn
#define ST_DiagState_BflPn (2U)
#endif
#ifndef ST_DiagState_BflLn
#define ST_DiagState_BflLn (2U)
#endif
#ifndef ST_SparseMask_BflMask
#define ST_SparseMask_BflMask (5U)
#endif

#define CoolantTemp_T_LowerLimit (0U)
#define CoolantTemp_T_UpperLimit (250U)
#define TrimOffset_T_LowerLimit (-999L)
#define TrimOffset_T_UpperLimit (1000L)

#define InvalidValue_GearState_T (255U)
#define InvalidValue_CoolantTemp_T (255U)

#ifndef RTE_MODETYPE_EcuMode
#define RTE_MODETYPE_EcuMode
typedef uint8 Rte_ModeType_EcuMode;
#endif
#ifndef RTE_TRANSITION_EcuMode
#define RTE_TRANSITION_EcuMode (3U)
#endif
#ifndef RTE_MODE_EcuMode_POST_RUN
#define RTE_MODE_EcuMode_POST_RUN (0U)
#endif
#ifndef RTE_MODE_EcuMode_RUN
#define RTE_MODE_EcuMode_RUN (1U)
#endif
#ifndef RTE_MODE_EcuMode_STARTUP
#define RTE_MODE_EcuMode_STARTUP (2U)
#endif

#ifndef RTE_MODETYPE_DS_DiagSession
#define RTE_MODETYPE_DS_DiagSession
typedef uint8 Rte_ModeType_DS_DiagSession;
#endif
#ifndef RTE_TRANSITION_DS_DiagSession
#define RTE_TRANSITION_DS_DiagSession (255U)
#endif
#ifndef RTE_MODE_DS_DiagSession_DEFAULT
#define RTE_MODE_DS_DiagSession_DEFAULT (1U)
#endif
#ifndef RTE_MODE_DS_DiagSession_EXTENDED
#define RTE_MODE_DS_DiagSession_EXTENDED (3U)
#endif

#define Rte_IsAvailable_SensorFrame_T_temperature(data) (((data)->availabilityBitfield[0] & (1U << 0U)) != 0U)
#define Rte_SetAvailable_SensorFrame_T_temperature(data, available) \
    ((data)->availabilityBitfield[0] = ((available) ? \
        (uint8)((data)->availabilityBitfield[0] | (uint8)(1U << 0U)) : \
        (uint8)((data)->availabilityBitfield[0] & (uint8)(~(1U << 0U)))))
#define Rte_IsAvailable_SensorFrame_T_pressure(data) (((data)->availabilityBitfield[0] & (1U << 1U)) != 0U)
#define Rte_SetAvailable_SensorFrame_T_pressure(data, available) \
    ((data)->availabilityBitfield[0] = ((available) ? \
        (uint8)((data)->availabilityBitfield[0] | (uint8)(1U << 1U)) : \
        (uint8)((data)->availabilityBitfield[0] & (uint8)(~(1U << 1U)))))

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_MyAppSwc_TYPE_H
