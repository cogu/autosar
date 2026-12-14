#ifndef RTE_MotorDriver_H
#define RTE_MotorDriver_H

#ifndef RTE_CORE
#ifdef RTE_APPLICATION_HEADER_FILE
#error Multiple application header files included.
#endif
#define RTE_APPLICATION_HEADER_FILE
#ifndef RTE_PTR2ARRAYBASETYPE_PASSING
#define RTE_PTR2ARRAYBASETYPE_PASSING
#endif
#endif

#include "Rte_MotorDriver_Type.h"
#include "Rte_DataHandleType.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef RTE_E_CS_Motor_E_FAULT
#define RTE_E_CS_Motor_E_FAULT (5U)
#endif

typedef Rte_PimType_MotorDriver_RegWord_T RegWord_T;

struct Rte_PDS_MotorDriver_SR_Channel_P
{
    Std_ReturnType (*Write_Duty)(uint8 data);
};
typedef const struct Rte_PDS_MotorDriver_SR_Channel_P* Rte_PortHandle_SR_Channel_P;

typedef struct
{
    struct Rte_PDS_MotorDriver_SR_Channel_P P_Ch1;
    struct Rte_PDS_MotorDriver_SR_Channel_P P_Ch2;
    Rte_DES_uint16* MotorDriver_Cyclic_R_Speed_Speed;
    uint8* Pim_LastDuty;
    RegWord_T* Pim_HwReg;
    uint8 (*CData_Scale)(void);
    void (*Write_P_TxErr_Duty)(uint8 data, Std_TransformerError* transformerError);
    uint8 (*IrvRead_MotorDriver_Cyclic_TargetDuty)(void);
    void (*IrvWrite_MotorDriver_Cyclic_TargetDuty)(uint8 data);
    void (*Enter_HwLock)(void);
    void (*Exit_HwLock)(void);
} Rte_CDS_MotorDriver;
typedef const Rte_CDS_MotorDriver* Rte_Instance;

Std_ReturnType Rte_Read_R_Addr_Speed(Rte_Instance self, uint16* data);

#ifndef RTE_CORE
#if defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic) || defined(RTE_RUNNABLEAPI_MotorDriver_SetSetpoint)
#define RTE_RUNNABLEAPI
#endif

#define Rte_Pim_LastDuty(self) ((self)->Pim_LastDuty)
#define Rte_Pim_HwReg(self) ((self)->Pim_HwReg)
#define Rte_CData_Scale(self) ((self)->CData_Scale())
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_Write_P_TxErr_Duty(self, data, transformerError) ((self)->Write_P_TxErr_Duty(data, transformerError))
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_IRead_MotorDriver_Cyclic_R_Speed_Speed(self) ((self)->MotorDriver_Cyclic_R_Speed_Speed->value)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_IReadRef_MotorDriver_Cyclic_R_Speed_Speed(self) (&((self)->MotorDriver_Cyclic_R_Speed_Speed->value))
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_IStatus_MotorDriver_Cyclic_R_Speed_Speed(self) ((self)->MotorDriver_Cyclic_R_Speed_Speed->status)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_IrvRead_MotorDriver_Cyclic_TargetDuty(self) ((self)->IrvRead_MotorDriver_Cyclic_TargetDuty())
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_IrvWrite_MotorDriver_Cyclic_TargetDuty(self, data) ((self)->IrvWrite_MotorDriver_Cyclic_TargetDuty(data))
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_Enter_HwLock(self) ((self)->Enter_HwLock())
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_MotorDriver_Cyclic)
#define Rte_Exit_HwLock(self) ((self)->Exit_HwLock())
#endif

#define Rte_Port_P_Ch1(self) (&((self)->P_Ch1))
#define Rte_Port_P_Ch2(self) (&((self)->P_Ch2))
#define Rte_Ports_SR_Channel_P(self) (&((self)->P_Ch1))
#define Rte_NPorts_SR_Channel_P(self) 2U
#endif

#define MotorDriver_START_SEC_FAST_CODE
#include "MotorDriver_MemMap.h"
#define RTE_RUNNABLE_MotorDriver_Cyclic MotorDriver_Cyclic
void MotorDriver_Cyclic(Rte_Instance self);
#define MotorDriver_STOP_SEC_FAST_CODE
#include "MotorDriver_MemMap.h"
#define MotorDriver_START_SEC_CODE
#include "MotorDriver_MemMap.h"
#define RTE_RUNNABLE_MotorDriver_SetSetpoint MotorDriver_SetSetpoint
Std_ReturnType MotorDriver_SetSetpoint(Rte_Instance self, uint8 portArg0, uint16 setpoint, uint16* actual);
#define MotorDriver_STOP_SEC_CODE
#include "MotorDriver_MemMap.h"

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_MotorDriver_H
