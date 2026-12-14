#ifndef RTE_EngineCtrl_H
#define RTE_EngineCtrl_H

#ifndef RTE_CORE
#ifdef RTE_APPLICATION_HEADER_FILE
#error Multiple application header files included.
#endif
#define RTE_APPLICATION_HEADER_FILE
#ifndef RTE_PTR2ARRAYBASETYPE_PASSING
#define RTE_PTR2ARRAYBASETYPE_PASSING
#endif
#endif

#include "Rte_EngineCtrl_Type.h"
#include "Rte_DataHandleType.h"

#ifdef __cplusplus
extern "C"
{
#endif

#define Rte_InitValue_R_In_PedalPos (5U)
#define Rte_InitValue_P_Out_TorqueCmd (-10)

#ifndef RTE_E_CS_Hal_E_BUSY
#define RTE_E_CS_Hal_E_BUSY (1U)
#endif
#ifndef RTE_E_CS_Control_E_RANGE
#define RTE_E_CS_Control_E_RANGE (2U)
#endif

typedef Rte_PimType_EngineCtrl_Counter_T Counter_T;

typedef struct
{
    uint8 _dummy;
} Rte_CDS_EngineCtrl;
typedef const Rte_CDS_EngineCtrl* Rte_Instance;
extern const Rte_Instance Rte_Inst_EngineCtrl;

EngineState_T* Rte_Pim_EngineCtrl_FilterState(void);
Counter_T* Rte_Pim_EngineCtrl_RawCounter(void);
uint16 Rte_CData_EngineCtrl_KpGain(void);
uint16 Rte_DRead_EngineCtrl_R_In_PedalPos(void);
boolean Rte_IsUpdated_EngineCtrl_R_In_PedalPos(void);
void Rte_IrvWrite_EngineCtrl_EngineCtrl_Init_TargetRpm(uint16 data);
void Rte_IrvWrite_EngineCtrl_EngineCtrl_Init_LastState(const EngineState_T* data);
void Rte_IrvIWrite_EngineCtrl_EngineCtrl_Init_SmoothPedal(uint16 data);
uint16* Rte_IrvIWriteRef_EngineCtrl_EngineCtrl_Init_SmoothPedal(void);
Std_ReturnType Rte_Read_EngineCtrl_R_In_PedalPos(uint16* data);
Std_ReturnType Rte_Read_EngineCtrl_R_In_RawSamples(uint8* data);
Std_ReturnType Rte_Receive_EngineCtrl_R_In_FaultCode(uint8* data);
Std_ReturnType Rte_Write_EngineCtrl_P_Out_TorqueCmd(sint16 data);
Std_ReturnType Rte_Invalidate_EngineCtrl_P_Out_TorqueCmd(void);
Std_ReturnType Rte_Feedback_EngineCtrl_P_Out_TorqueCmd(void);
Std_ReturnType Rte_Send_EngineCtrl_P_Out_DiagEvent(uint8 data);
uint16 Rte_IRead_EngineCtrl_EngineCtrl_Step_R_In_PedalPos(void);
const uint16* Rte_IReadRef_EngineCtrl_EngineCtrl_Step_R_In_PedalPos(void);
Std_ReturnType Rte_IStatus_EngineCtrl_EngineCtrl_Step_R_In_PedalPos(void);
void Rte_IWrite_EngineCtrl_EngineCtrl_Step_P_Out_State(const EngineState_T* data);
EngineState_T* Rte_IWriteRef_EngineCtrl_EngineCtrl_Step_P_Out_State(void);
void Rte_IWrite_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd(sint16 data);
sint16* Rte_IWriteRef_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd(void);
void Rte_IInvalidate_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd(void);
Std_ReturnType Rte_Call_EngineCtrl_R_Hal_ReadAdc(uint8 channel, uint16* value);
Std_ReturnType Rte_Call_EngineCtrl_R_Hal_WriteNvm(const EngineState_T* block);
Std_ReturnType Rte_Result_EngineCtrl_R_Hal_WriteNvm(uint8* written);
uint8 Rte_Mode_EngineCtrl_R_Mode_currentMode(void);
Std_ReturnType Rte_Switch_EngineCtrl_P_Mode_currentMode(uint8 nextMode);
Std_ReturnType Rte_SwitchAck_EngineCtrl_P_Mode_currentMode(void);
Std_ReturnType Rte_Trigger_EngineCtrl_P_Trig_FuelPulse(void);
uint16 Rte_Prm_EngineCtrl_R_Cal_MaxTorque(void);
uint16 Rte_IrvRead_EngineCtrl_EngineCtrl_Step_TargetRpm(void);
void Rte_IrvRead_EngineCtrl_EngineCtrl_Step_LastState(EngineState_T* data);
uint16 Rte_IrvIRead_EngineCtrl_EngineCtrl_Step_SmoothPedal(void);
void Rte_Enter_EngineCtrl_StateLock(void);
void Rte_Exit_EngineCtrl_StateLock(void);

#ifndef RTE_CORE
#if defined(RTE_RUNNABLEAPI_EngineCtrl_Init) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step) || defined(RTE_RUNNABLEAPI_EngineCtrl_SetLimit)
#define RTE_RUNNABLEAPI
#endif

#define Rte_Pim_FilterState() Rte_Pim_EngineCtrl_FilterState()
#define Rte_Pim_RawCounter() Rte_Pim_EngineCtrl_RawCounter()
#define Rte_CData_KpGain() Rte_CData_EngineCtrl_KpGain()
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init)
#define Rte_DRead_R_In_PedalPos() Rte_DRead_EngineCtrl_R_In_PedalPos()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IsUpdated_R_In_PedalPos() Rte_IsUpdated_EngineCtrl_R_In_PedalPos()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init)
#define Rte_IrvWrite_EngineCtrl_Init_TargetRpm(data) Rte_IrvWrite_EngineCtrl_EngineCtrl_Init_TargetRpm(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init)
#define Rte_IrvWrite_EngineCtrl_Init_LastState(data) Rte_IrvWrite_EngineCtrl_EngineCtrl_Init_LastState(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init)
#define Rte_IrvIWrite_EngineCtrl_Init_SmoothPedal(data) Rte_IrvIWrite_EngineCtrl_EngineCtrl_Init_SmoothPedal(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Init)
#define Rte_IrvIWriteRef_EngineCtrl_Init_SmoothPedal() Rte_IrvIWriteRef_EngineCtrl_EngineCtrl_Init_SmoothPedal()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Read_R_In_PedalPos(data) Rte_Read_EngineCtrl_R_In_PedalPos(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Read_R_In_RawSamples(data) Rte_Read_EngineCtrl_R_In_RawSamples(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Receive_R_In_FaultCode(data) Rte_Receive_EngineCtrl_R_In_FaultCode(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Write_P_Out_TorqueCmd(data) Rte_Write_EngineCtrl_P_Out_TorqueCmd(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Invalidate_P_Out_TorqueCmd() Rte_Invalidate_EngineCtrl_P_Out_TorqueCmd()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Feedback_P_Out_TorqueCmd() Rte_Feedback_EngineCtrl_P_Out_TorqueCmd()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Send_P_Out_DiagEvent(data) Rte_Send_EngineCtrl_P_Out_DiagEvent(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IRead_EngineCtrl_Step_R_In_PedalPos() Rte_IRead_EngineCtrl_EngineCtrl_Step_R_In_PedalPos()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IReadRef_EngineCtrl_Step_R_In_PedalPos() Rte_IReadRef_EngineCtrl_EngineCtrl_Step_R_In_PedalPos()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IStatus_EngineCtrl_Step_R_In_PedalPos() Rte_IStatus_EngineCtrl_EngineCtrl_Step_R_In_PedalPos()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IWrite_EngineCtrl_Step_P_Out_State(data) Rte_IWrite_EngineCtrl_EngineCtrl_Step_P_Out_State(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IWriteRef_EngineCtrl_Step_P_Out_State() Rte_IWriteRef_EngineCtrl_EngineCtrl_Step_P_Out_State()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IWrite_EngineCtrl_Step_P_Out_TorqueCmd(data) Rte_IWrite_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IWriteRef_EngineCtrl_Step_P_Out_TorqueCmd() Rte_IWriteRef_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IInvalidate_EngineCtrl_Step_P_Out_TorqueCmd() Rte_IInvalidate_EngineCtrl_EngineCtrl_Step_P_Out_TorqueCmd()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Call_R_Hal_ReadAdc(channel, value) Rte_Call_EngineCtrl_R_Hal_ReadAdc(channel, value)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Call_R_Hal_WriteNvm(block) Rte_Call_EngineCtrl_R_Hal_WriteNvm(block)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Result_R_Hal_WriteNvm(written) Rte_Result_EngineCtrl_R_Hal_WriteNvm(written)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Mode_R_Mode_currentMode() Rte_Mode_EngineCtrl_R_Mode_currentMode()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Switch_P_Mode_currentMode(nextMode) Rte_Switch_EngineCtrl_P_Mode_currentMode(nextMode)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_SwitchAck_P_Mode_currentMode() Rte_SwitchAck_EngineCtrl_P_Mode_currentMode()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Trigger_P_Trig_FuelPulse() Rte_Trigger_EngineCtrl_P_Trig_FuelPulse()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Prm_R_Cal_MaxTorque() Rte_Prm_EngineCtrl_R_Cal_MaxTorque()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IrvRead_EngineCtrl_Step_TargetRpm() Rte_IrvRead_EngineCtrl_EngineCtrl_Step_TargetRpm()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IrvRead_EngineCtrl_Step_LastState(data) Rte_IrvRead_EngineCtrl_EngineCtrl_Step_LastState(data)
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_IrvIRead_EngineCtrl_Step_SmoothPedal() Rte_IrvIRead_EngineCtrl_EngineCtrl_Step_SmoothPedal()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Enter_StateLock() Rte_Enter_EngineCtrl_StateLock()
#endif
#if !defined(RTE_RUNNABLEAPI) || defined(RTE_RUNNABLEAPI_EngineCtrl_Step)
#define Rte_Exit_StateLock() Rte_Exit_EngineCtrl_StateLock()
#endif
#endif

#define RTE_RUNNABLE_EngineCtrl_Init EngineCtrl_Init
void EngineCtrl_Init(void);
#define RTE_RUNNABLE_EngineCtrl_Step EngineCtrl_Step
void EngineCtrl_Step(void);
#define RTE_RUNNABLE_EngineCtrl_SetLimit EngineCtrl_SetLimit_Impl
Std_ReturnType EngineCtrl_SetLimit_Impl(uint16 maxRpm, uint16* prevRpm);

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_EngineCtrl_H
