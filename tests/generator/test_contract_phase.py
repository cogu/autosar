"""Unit, snapshot, and C99 compile tests for Phase 4 contract-phase generators."""

# pylint: disable=missing-class-docstring, missing-function-docstring, too-many-locals
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from autosar.xml import Workspace  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402
from autosar.model import ComponentModel, ImplementationModel  # noqa E402
import autosar.generator  # noqa E402
from test_support import GeneratorTestCase  # noqa E402


def _build_engine_ctrl_swc() -> tuple[Workspace, ar_element.ApplicationSoftwareComponentType]:
    """Build a realistic single-instantiation EngineCtrl SWC exercising all Phase 4 APIs."""
    ws = Workspace()
    (
        base_pkg,
        impl_pkg,
        mode_pkg,
        if_pkg,
        swc_pkg,
    ) = ws.make_packages(
        "DataTypes/BaseTypes",
        "DataTypes/ImplementationDataTypes",
        "ModeDeclarationGroups",
        "PortInterfaces",
        "ComponentTypes",
    )

    platform: dict[str, ar_element.ImplementationDataType] = {}
    for name, bits, encoding in [
        ("boolean", 8, "BOOLEAN"),
        ("uint8", 8, "NONE"),
        ("uint16", 16, "NONE"),
        ("uint32", 32, "NONE"),
        ("sint16", 16, "2C"),
    ]:
        bt = ar_element.SwBaseType(name, size=bits, encoding=encoding)
        base_pkg.append(bt)
        it = ar_element.ImplementationDataType(
            name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(it)
        platform[name] = it

    # Custom record and 1D array types for testing C passing rules
    state_rec = ar_element.ImplementationDataType(
        "EngineState_T",
        category="STRUCTURE",
        sub_elements=[
            ar_element.ImplementationDataTypeElement(
                "rpm",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
            ),
            ar_element.ImplementationDataTypeElement(
                "temp",
                category="TYPE_REFERENCE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["sint16"].ref()),
            ),
        ],
    )
    sample_arr = ar_element.ImplementationDataType(
        "SampleBuf_T",
        category="ARRAY",
        sub_elements=[
            ar_element.ImplementationDataTypeElement(
                "Elem",
                category="TYPE_REFERENCE",
                array_size=4,
                sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint8"].ref()),
            )
        ],
    )
    impl_pkg.append(state_rec)
    impl_pkg.append(sample_arr)

    # SenderReceiverInterfaces
    de_pedal = ar_element.VariableDataPrototype(
        "PedalPos",
        type_ref=platform["uint16"].ref(),
        init_value=ar_element.NumericalValueSpecification(value=0),
    )
    de_raw = ar_element.VariableDataPrototype("RawSamples", type_ref=sample_arr.ref())
    de_evt = ar_element.VariableDataPrototype(
        "FaultCode",
        type_ref=platform["uint8"].ref(),
        sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_policy=ar_enum.SwImplPolicy.QUEUED),
    )
    sr_in = ar_element.SenderReceiverInterface("SR_Inputs", data_elements=[de_pedal, de_raw, de_evt])
    if_pkg.append(sr_in)

    de_torque = ar_element.VariableDataPrototype(
        "TorqueCmd",
        type_ref=platform["sint16"].ref(),
        init_value=ar_element.NumericalValueSpecification(value=-10),
    )
    de_state = ar_element.VariableDataPrototype("State", type_ref=state_rec.ref())
    de_tx_evt = ar_element.VariableDataPrototype(
        "DiagEvent",
        type_ref=platform["uint8"].ref(),
        sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_policy=ar_enum.SwImplPolicy.QUEUED),
    )
    sr_out = ar_element.SenderReceiverInterface("SR_Outputs", data_elements=[de_torque, de_state, de_tx_evt])
    if_pkg.append(sr_out)
    de_torque_ref = de_torque.ref()
    assert de_torque_ref is not None
    sr_out.create_invalidation_policy(de_torque_ref, ar_enum.HandleInvalid.KEEP)

    # ClientServerInterfaces: required (sync + async) and provided (server runnable)
    err_busy = ar_element.ApplicationError("E_BUSY", error_code=1)
    op_sync = ar_element.ClientServerOperation(
        "ReadAdc",
        arguments=[
            ar_element.ArgumentDataPrototype(
                "channel", direction=ar_enum.ArgumentDirection.IN, type_ref=platform["uint8"].ref()
            ),
            ar_element.ArgumentDataPrototype(
                "value", direction=ar_enum.ArgumentDirection.OUT, type_ref=platform["uint16"].ref()
            ),
        ],
    )
    op_async = ar_element.ClientServerOperation(
        "WriteNvm",
        arguments=[
            ar_element.ArgumentDataPrototype(
                "block", direction=ar_enum.ArgumentDirection.IN, type_ref=state_rec.ref()
            ),
            ar_element.ArgumentDataPrototype(
                "written", direction=ar_enum.ArgumentDirection.OUT, type_ref=platform["uint8"].ref()
            ),
        ],
    )
    cs_req = ar_element.ClientServerInterface("CS_Hal", operations=[op_sync, op_async], possible_errors=[err_busy])
    if_pkg.append(cs_req)
    err_busy_ref = err_busy.ref()
    assert err_busy_ref is not None
    op_sync.possible_error_refs.append(err_busy_ref)
    op_async.possible_error_refs.append(err_busy_ref)

    err_range = ar_element.ApplicationError("E_RANGE", error_code=2)
    op_srv = ar_element.ClientServerOperation(
        "SetLimit",
        arguments=[
            ar_element.ArgumentDataPrototype(
                "maxRpm", direction=ar_enum.ArgumentDirection.IN, type_ref=platform["uint16"].ref()
            ),
            ar_element.ArgumentDataPrototype(
                "prevRpm", direction=ar_enum.ArgumentDirection.INOUT, type_ref=platform["uint16"].ref()
            ),
        ],
    )
    cs_srv = ar_element.ClientServerInterface("CS_Control", operations=[op_srv], possible_errors=[err_range])
    if_pkg.append(cs_srv)
    err_range_ref = err_range.ref()
    assert err_range_ref is not None
    op_srv.possible_error_refs.append(err_range_ref)

    # ParameterInterface
    prm_max = ar_element.ParameterDataPrototype("MaxTorque", type_ref=platform["uint16"].ref())
    prm_if = ar_element.ParameterInterface("PRM_Cal", parameters=[prm_max])
    if_pkg.append(prm_if)

    # ModeSwitchInterface
    mdg = ar_element.ModeDeclarationGroup(
        "EngineMode",
        mode_declarations=[
            ar_element.ModeDeclaration("IDLE"),
            ar_element.ModeDeclaration("RUNNING"),
        ],
    )
    mode_pkg.append(mdg)
    ms_if = ar_element.ModeSwitchInterface(
        "MS_EngineMode",
        mode_group=ar_element.ModeDeclarationGroupPrototype("currentMode", type_ref=mdg.ref()),
    )
    if_pkg.append(ms_if)

    # TriggerInterface
    trig_item = ar_element.Trigger("FuelPulse")
    trig_if = ar_element.TriggerInterface("TR_Pulse", triggers=[trig_item])
    if_pkg.append(trig_if)

    # Ports
    p_in = ar_element.RequirePortPrototype(
        "R_In",
        port_interface_ref=sr_in.ref(),
        com_spec=[
            ar_element.NonqueuedReceiverComSpec(
                data_element_ref=de_pedal.ref(),
                enable_update=True,
                handle_data_status=True,
                init_value=ar_element.NumericalValueSpecification(value=5),
            ),
            ar_element.QueuedReceiverComSpec(data_element_ref=de_evt.ref(), queue_length=4),
        ],
    )
    p_out = ar_element.ProvidePortPrototype(
        "P_Out",
        port_interface_ref=sr_out.ref(),
        com_spec=[
            ar_element.NonqueuedSenderComSpec(
                data_element_ref=de_torque.ref(),
                transmission_acknowledge=ar_element.TransmissionAcknowledgementRequest(timeout=0.1),
            ),
        ],
    )
    p_hal = ar_element.RequirePortPrototype("R_Hal", port_interface_ref=cs_req.ref())
    p_ctrl = ar_element.ProvidePortPrototype("P_Ctrl", port_interface_ref=cs_srv.ref())
    p_cal = ar_element.RequirePortPrototype("R_Cal", port_interface_ref=prm_if.ref())
    p_mode_r = ar_element.RequirePortPrototype("R_Mode", port_interface_ref=ms_if.ref())
    p_mode_p = ar_element.ProvidePortPrototype(
        "P_Mode",
        port_interface_ref=ms_if.ref(),
        com_spec=[
            ar_element.ModeSwitchSenderComSpec(
                mode_group_ref=ms_if.mode_group.ref() if ms_if.mode_group is not None else None,
                mode_switched_ack=ar_element.ModeSwitchedAckRequest(timeout=0.05),
            )
        ],
    )
    p_trig = ar_element.ProvidePortPrototype("P_Trig", port_interface_ref=trig_if.ref())

    # Internal Behavior: PIMs, IRVs, CData, ExclusiveArea, Runnables, Events
    ar_pim = ar_element.VariableDataPrototype("FilterState", type_ref=state_rec.ref())
    c_pim = ar_element.PerInstanceMemory("RawCounter", type="Counter_T", type_definition="unsigned long")
    irv_exp_scalar = ar_element.VariableDataPrototype("TargetRpm", type_ref=platform["uint16"].ref())
    irv_exp_rec = ar_element.VariableDataPrototype("LastState", type_ref=state_rec.ref())
    irv_imp = ar_element.VariableDataPrototype("SmoothPedal", type_ref=platform["uint16"].ref())
    cdata_gain = ar_element.ParameterDataPrototype("KpGain", type_ref=platform["uint16"].ref())

    swc = ar_element.ApplicationSoftwareComponentType(
        "EngineCtrl",
        ports=[p_in, p_out, p_hal, p_ctrl, p_cal, p_mode_r, p_mode_p, p_trig],
    )
    swc_pkg.append(swc)
    ib = swc.create_internal_behavior("EngineCtrl_IB")
    for item in (ar_pim, c_pim, irv_exp_scalar, irv_exp_rec, irv_imp, cdata_gain):
        item.parent = ib
    ib.ar_typed_per_instance_memory.append(ar_pim)
    ib.per_instance_memory.append(c_pim)
    ib.explicit_inter_runnable_variable.extend([irv_exp_scalar, irv_exp_rec])
    ib.implicit_inter_runnable_variable.append(irv_imp)
    ib.shared_parameter.append(cdata_gain)
    ea_lock = ib.create_exclusive_area("StateLock")

    # Now all refs are attached; wire runnable entities & events
    async_cp = ar_element.AsynchronousServerCallPoint(
        "ACP_WriteNvm",
        operation=ar_element.ROperationInAtomicSwcInstanceRef(p_hal.ref(), op_async.ref()),
    )
    run_init = ar_element.RunnableEntity(
        "EngineCtrl_Init",
        symbol="EngineCtrl_Init",
        data_receive_point_by_value=[
            ar_element.VariableAccess(
                "DR_Pedal",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_pedal.ref()
                    )
                ),
            )
        ],
        write_local_variable=[
            ar_element.VariableAccess(
                "W_Irv_Target", ar_element.AutosarVariableRef(local_variable_ref=irv_exp_scalar.ref())
            ),
            ar_element.VariableAccess(
                "W_Irv_State", ar_element.AutosarVariableRef(local_variable_ref=irv_exp_rec.ref())
            ),
            ar_element.VariableAccess(
                "W_Irv_Imp", ar_element.AutosarVariableRef(local_variable_ref=irv_imp.ref())
            ),
        ],
    )
    ea_ref = ea_lock.ref()
    assert ea_ref is not None
    run_step = ar_element.RunnableEntity(
        "EngineCtrl_Step",
        symbol="EngineCtrl_Step",
        can_enter_leave=[ar_element.ExclusiveAreaRefConditional(ea_ref)],
        data_receive_point_by_argument=[
            ar_element.VariableAccess(
                "R_Pedal",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_pedal.ref()
                    )
                ),
            ),
            ar_element.VariableAccess(
                "R_Raw",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_raw.ref()
                    )
                ),
            ),
            ar_element.VariableAccess(
                "RX_Fault",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_evt.ref()
                    )
                ),
            ),
        ],
        data_send_point=[
            ar_element.VariableAccess(
                "W_Torque",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_out.ref(), target_data_prototype_ref=de_torque.ref()
                    )
                ),
            ),
            ar_element.VariableAccess(
                "TX_Diag",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_out.ref(), target_data_prototype_ref=de_tx_evt.ref()
                    )
                ),
            ),
        ],
        data_read_access=[
            ar_element.VariableAccess(
                "IR_Pedal",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_pedal.ref()
                    )
                ),
            ),
        ],
        data_write_access=[
            ar_element.VariableAccess(
                "IW_State",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_out.ref(), target_data_prototype_ref=de_state.ref()
                    )
                ),
            ),
            ar_element.VariableAccess(
                "IW_Torque",
                ar_element.AutosarVariableRef(
                    ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                        port_prototype_ref=p_out.ref(), target_data_prototype_ref=de_torque.ref()
                    )
                ),
            ),
        ],
        server_call_point=[
            ar_element.SynchronousServerCallPoint(
                "SCP_ReadAdc",
                operation=ar_element.ROperationInAtomicSwcInstanceRef(p_hal.ref(), op_sync.ref()),
            ),
            async_cp,
        ],
        mode_access_point=[
            ar_element.ModeAccessPoint(
                mode_group=ar_element.RModeGroupInAtomicSwcInstanceRef(
                    p_mode_r.ref(), ms_if.mode_group.ref() if ms_if.mode_group is not None else None
                )
            )
        ],
        mode_switch_point=[
            ar_element.ModeSwitchPoint(
                "MSP_Engine",
                mode_group=ar_element.PModeGroupInAtomicSwcInstanceRef(
                    p_mode_p.ref(), ms_if.mode_group.ref() if ms_if.mode_group is not None else None
                ),
            )
        ],
        parameter_access=[
            ar_element.ParameterAccess(
                "PA_MaxTorque",
                ar_element.AutosarParameterRef(
                    autosar_parameter=ar_element.ParameterInAtomicSwcTypeInstanceRef(
                        port_prototype_ref=p_cal.ref(), target_data_prototype_ref=prm_max.ref()
                    )
                ),
            ),
        ],
        read_local_variable=[
            ar_element.VariableAccess(
                "R_Irv_Target", ar_element.AutosarVariableRef(local_variable_ref=irv_exp_scalar.ref())
            ),
            ar_element.VariableAccess(
                "R_Irv_State", ar_element.AutosarVariableRef(local_variable_ref=irv_exp_rec.ref())
            ),
            ar_element.VariableAccess(
                "R_Irv_Imp", ar_element.AutosarVariableRef(local_variable_ref=irv_imp.ref())
            ),
        ],
        external_triggering_point=[
            ar_element.ExternalTriggeringPoint(
                trigger=ar_element.PTriggerInAtomicSwcTypeInstanceRef(p_trig.ref(), trig_item.ref())
            )
        ],
    )
    run_srv = ar_element.RunnableEntity("EngineCtrl_SetLimit", symbol="EngineCtrl_SetLimit_Impl")

    ib.runnable.extend([run_init, run_step, run_srv])
    run_init.parent = ib
    run_step.parent = ib
    run_srv.parent = ib
    async_cp.parent = run_step
    async_cp_ref = async_cp.ref()
    assert async_cp_ref is not None
    run_step.async_server_call_result_point.append(
        ar_element.AsynchronousServerCallResultPoint("ASCRP_WriteNvm", async_server_call_point_ref=async_cp_ref)
    )
    ib.event.append(
        ar_element.OperationInvokedEvent(
            "OIE_SetLimit",
            start_on_event_ref=run_srv.ref(),
            operation=ar_element.POperationInAtomicSwcInstanceRef(p_ctrl.ref(), op_srv.ref()),
        )
    )
    return ws, swc


class TestContractPhaseGenerators(GeneratorTestCase):

    def test_data_handle_generator_empty_and_deduplicated(self):
        ws = Workspace()
        swc_pkg = ws.make_packages("ComponentTypes")
        swc = ar_element.ApplicationSoftwareComponentType("EmptySwc")
        swc_pkg.append(swc)
        comp = ComponentModel.from_xml(ws, swc)
        gen = autosar.generator.DataHandleGenerator(comp)
        content = gen.write_str()
        self.assertIn("#ifndef RTE_DATA_HANDLE_TYPE_H", content)
        self.assertIn("#define RTE_DATA_HANDLE_TYPE_H", content)
        self.assertIn('#include "Rte_Type.h"', content)
        self.assertIn("#endif // RTE_DATA_HANDLE_TYPE_H", content)

    def test_contract_phase_single_swc_snapshot_and_c99_compile(self):
        ws, swc = _build_engine_ctrl_swc()

        # 1. Verify exact 4-file contract snapshot bundle (vendor_bsw skips base headers)
        with tempfile.TemporaryDirectory() as snap_dir:
            written = autosar.generator.ContractPhaseGenerator(
                ws, swc, config=autosar.generator.GeneratorConfig.vendor_bsw()
            ).generate(snap_dir)
            self.assertEqual(
                sorted(os.path.basename(p) for p in written),
                [
                    "Rte_DataHandleType.h",
                    "Rte_EngineCtrl.h",
                    "Rte_EngineCtrl_Type.h",
                    "Rte_Type.h",
                ],
            )
            self.assert_generated_dir(snap_dir, "contract_phase_single")

        # 2. Generate standalone bundle and compile a realistic mock SWC C file under strict C99 & C++17
        with tempfile.TemporaryDirectory() as compile_dir:
            autosar.generator.ContractPhaseGenerator(
                ws, swc, config=autosar.generator.GeneratorConfig.standalone()
            ).generate(compile_dir)

            mock_swc_c = """
void EngineCtrl_Init(void)
{
    uint16 pedal = Rte_DRead_R_In_PedalPos();
    boolean updated = Rte_IsUpdated_R_In_PedalPos();
    EngineState_T init_state;
    init_state.rpm = Rte_InitValue_R_In_PedalPos;
    init_state.temp = Rte_InitValue_P_Out_TorqueCmd;
    Rte_IrvWrite_EngineCtrl_Init_TargetRpm(pedal);
    Rte_IrvWrite_EngineCtrl_Init_LastState(&init_state);
    Rte_IrvIWrite_EngineCtrl_Init_SmoothPedal(pedal);
    *Rte_IrvIWriteRef_EngineCtrl_Init_SmoothPedal() = pedal;
    (void)updated;
}

void EngineCtrl_Step(void)
{
    uint16 pedal = 0U;
    SampleBuf_T samples = { 0U, 0U, 0U, 0U };
    uint8 fault = 0U;
    uint16 adc = 0U;
    uint8 written_bytes = 0U;
    EngineState_T st = { 1000U, 80 };

    (void)Rte_Read_R_In_PedalPos(&pedal);
    (void)Rte_Read_R_In_RawSamples(samples);
    (void)Rte_Receive_R_In_FaultCode(&fault);

    uint16 imp_pedal = Rte_IRead_EngineCtrl_Step_R_In_PedalPos();
    const uint16* imp_pedal_ref = Rte_IReadRef_EngineCtrl_Step_R_In_PedalPos();
    Std_ReturnType imp_status = Rte_IStatus_EngineCtrl_Step_R_In_PedalPos();
    Rte_IWrite_EngineCtrl_Step_P_Out_State(&st);
    Rte_IWriteRef_EngineCtrl_Step_P_Out_State()->rpm = imp_pedal;
    Rte_IWrite_EngineCtrl_Step_P_Out_TorqueCmd(10);
    *Rte_IWriteRef_EngineCtrl_Step_P_Out_TorqueCmd() = 20;
    Rte_IInvalidate_EngineCtrl_Step_P_Out_TorqueCmd();

    (void)Rte_Write_P_Out_TorqueCmd(15);
    (void)Rte_Invalidate_P_Out_TorqueCmd();
    (void)Rte_Feedback_P_Out_TorqueCmd();
    (void)Rte_Send_P_Out_DiagEvent(1U);

    if (Rte_Call_R_Hal_ReadAdc(0U, &adc) == RTE_E_CS_Hal_E_BUSY) {
        (void)Rte_Call_R_Hal_WriteNvm(&st);
        (void)Rte_Result_R_Hal_WriteNvm(&written_bytes);
    }

    uint16 max_trq = Rte_Prm_R_Cal_MaxTorque();
    uint16 kp = Rte_CData_KpGain();
    EngineState_T* pim_st = Rte_Pim_FilterState();
    Counter_T* pim_cnt = Rte_Pim_RawCounter();
    (*pim_cnt)++;
    pim_st->rpm = max_trq + kp;

    uint16 target = Rte_IrvRead_EngineCtrl_Step_TargetRpm();
    EngineState_T prev_st;
    Rte_IrvRead_EngineCtrl_Step_LastState(&prev_st);
    uint16 smooth = Rte_IrvIRead_EngineCtrl_Step_SmoothPedal();

    Rte_Enter_StateLock();
    uint8 cur_mode = Rte_Mode_R_Mode_currentMode();
    if (cur_mode == RTE_MODE_EngineMode_IDLE) {
        (void)Rte_Switch_P_Mode_currentMode(RTE_MODE_EngineMode_RUNNING);
        (void)Rte_SwitchAck_P_Mode_currentMode();
    }
    Rte_Exit_StateLock();
    (void)Rte_Trigger_P_Trig_FuelPulse();

    (void)imp_pedal_ref; (void)imp_status; (void)target; (void)smooth; (void)prev_st;
}

Std_ReturnType EngineCtrl_SetLimit_Impl(uint16 maxRpm, uint16* prevRpm)
{
    if (maxRpm == 0U) {
        return RTE_E_CS_Control_E_RANGE;
    }
    *prevRpm = maxRpm;
    return RTE_E_OK;
}
"""
            self.assert_compiles_c_object(
                compile_dir,
                headers=["Rte_EngineCtrl.h"],
                c_body=mock_swc_c,
            )

    def test_runnable_api_scoping_sws_rte_02751(self):
        ws, swc = _build_engine_ctrl_swc()
        with tempfile.TemporaryDirectory() as compile_dir:
            autosar.generator.ContractPhaseGenerator(
                ws, swc, config=autosar.generator.GeneratorConfig.standalone()
            ).generate(compile_dir)

            scoping_check = """
#define RTE_RUNNABLEAPI_EngineCtrl_Init
#include "Rte_EngineCtrl.h"

#ifndef Rte_DRead_R_In_PedalPos
#error Expected Rte_DRead_R_In_PedalPos to be defined for EngineCtrl_Init
#endif
#ifndef Rte_Pim_FilterState
#error Expected component-wide Rte_Pim_FilterState to be defined
#endif
#ifdef Rte_Write_P_Out_TorqueCmd
#error Rte_Write_P_Out_TorqueCmd should NOT be defined for EngineCtrl_Init
#endif
int ok_symbol(void);
"""
            self.assert_compiles_c(compile_dir, headers=[], c_body=scoping_check)

    def test_multiple_application_header_inclusion_error_sws_rte_01006(self):
        compiler = shutil.which("gcc")
        if compiler is None:
            return
        ws, swc = _build_engine_ctrl_swc()
        with tempfile.TemporaryDirectory() as compile_dir:
            autosar.generator.ContractPhaseGenerator(
                ws, swc, config=autosar.generator.GeneratorConfig.standalone()
            ).generate(compile_dir)
            src = Path(compile_dir) / "dup.c"
            src.write_text('#define RTE_APPLICATION_HEADER_FILE\n#include "Rte_EngineCtrl.h"\n', encoding="utf-8")
            result = subprocess.run(
                [compiler, "-std=c99", "-fsyntax-only", f"-I{compile_dir}", str(src)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Multiple application header files included.", result.stderr)

    def test_single_instantiation_with_memmap_stubs_compiles(self):
        ws, swc = _build_engine_ctrl_swc()
        cfg = autosar.generator.GeneratorConfig.standalone()
        cfg.use_memmap = True
        cfg.generate_memmap_stubs = True
        with tempfile.TemporaryDirectory() as d:
            written = autosar.generator.ContractPhaseGenerator(ws, swc, config=cfg).generate(d)
            names = {os.path.basename(p) for p in written}
            self.assertIn("Rte_MemMap.h", names)
            self.assertIn("EngineCtrl_MemMap.h", names)
            self.assert_compiles_c_object(
                d,
                headers=["Rte_EngineCtrl.h"],
                c_body="void EngineCtrl_Init(void) { (void)Rte_DRead_R_In_PedalPos(); }",
            )

    def test_multi_instantiation_port_api_options_memmap_snapshot_and_object_compile(self):
        ws = Workspace()
        base_pkg, impl_pkg, sadm_pkg, if_pkg, swc_pkg = ws.make_packages(
            "DataTypes/BaseTypes",
            "DataTypes/ImplementationDataTypes",
            "SwAddrMethods",
            "PortInterfaces",
            "ComponentTypes",
        )
        platform: dict[str, ar_element.ImplementationDataType] = {}
        for name, bits, enc in [("boolean", 8, "BOOLEAN"), ("uint8", 8, "NONE"), ("uint16", 16, "NONE")]:
            bt = ar_element.SwBaseType(name, size=bits, encoding=enc)
            base_pkg.append(bt)
            it = ar_element.ImplementationDataType(
                name,
                category="VALUE",
                sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt.ref()),
                type_emitter="Platform_Types.h",
            )
            impl_pkg.append(it)
            platform[name] = it

        sadm_fast = ar_element.SwAddrMethod("FAST_CODE")
        sadm_pkg.append(sadm_fast)

        de_speed = ar_element.VariableDataPrototype("Speed", type_ref=platform["uint16"].ref())
        sr_speed = ar_element.SenderReceiverInterface("SR_Speed", data_elements=[de_speed])
        de_duty = ar_element.VariableDataPrototype("Duty", type_ref=platform["uint8"].ref())
        sr_ch = ar_element.SenderReceiverInterface("SR_Channel", data_elements=[de_duty])

        err_fault = ar_element.ApplicationError("E_FAULT", error_code=5)
        op_set = ar_element.ClientServerOperation(
            "SetSetpoint",
            arguments=[
                ar_element.ArgumentDataPrototype(
                    "setpoint", direction=ar_enum.ArgumentDirection.IN, type_ref=platform["uint16"].ref()
                ),
                ar_element.ArgumentDataPrototype(
                    "actual", direction=ar_enum.ArgumentDirection.OUT, type_ref=platform["uint16"].ref()
                ),
            ],
        )
        cs_ctrl = ar_element.ClientServerInterface("CS_Motor", operations=[op_set], possible_errors=[err_fault])
        for iface in (sr_speed, sr_ch, cs_ctrl):
            if_pkg.append(iface)
        err_fault_ref = err_fault.ref()
        assert err_fault_ref is not None
        op_set.possible_error_refs.append(err_fault_ref)

        p_in = ar_element.RequirePortPrototype(
            "R_Speed",
            port_interface_ref=sr_speed.ref(),
            com_spec=[
                ar_element.NonqueuedReceiverComSpec(data_element_ref=de_speed.ref(), handle_data_status=True),
            ],
        )
        p_addr = ar_element.RequirePortPrototype("R_Addr", port_interface_ref=sr_speed.ref())
        p_tx = ar_element.ProvidePortPrototype("P_TxErr", port_interface_ref=sr_ch.ref())
        p_ch1 = ar_element.ProvidePortPrototype("P_Ch1", port_interface_ref=sr_ch.ref())
        p_ch2 = ar_element.ProvidePortPrototype("P_Ch2", port_interface_ref=sr_ch.ref())
        p_srv = ar_element.ProvidePortPrototype("P_Motor", port_interface_ref=cs_ctrl.ref())

        ar_pim = ar_element.VariableDataPrototype("LastDuty", type_ref=platform["uint8"].ref())
        c_pim = ar_element.PerInstanceMemory("HwReg", type="RegWord_T", type_definition="unsigned short")
        irv_exp = ar_element.VariableDataPrototype("TargetDuty", type_ref=platform["uint8"].ref())
        cdata_scale = ar_element.ParameterDataPrototype("Scale", type_ref=platform["uint8"].ref())
        ea_hw = ar_element.ExclusiveArea("HwLock")

        ib = ar_element.SwcInternalBehavior(
            "MotorDriver_IB",
            supports_multiple_instantiation=True,
            ar_typed_per_instance_memory=[ar_pim],
            per_instance_memory=[c_pim],
            explicit_inter_runnable_variable=[irv_exp],
            shared_parameter=[cdata_scale],
            exclusive_area=[ea_hw],
        )
        swc = ar_element.ApplicationSoftwareComponentType(
            "MotorDriver",
            ports=[p_in, p_addr, p_tx, p_ch1, p_ch2, p_srv],
            internal_behavior=ib,
        )
        swc_pkg.append(swc)

        # PortApiOptions: enableTakeAddress, transformerErrorHandling, indirectAPI, portArgValues
        ib.append_port_api_option(ar_element.PortApiOption(port_ref=p_addr.ref(), enable_take_address=True))
        ib.append_port_api_option(
            ar_element.PortApiOption(
                port_ref=p_tx.ref(),
                error_handling=ar_enum.DataTransformationErrorHandling.TRANSFORMER_ERROR_HANDLING,
            )
        )
        ib.append_port_api_option(ar_element.PortApiOption(port_ref=p_ch1.ref(), indirect_api=True))
        ib.append_port_api_option(ar_element.PortApiOption(port_ref=p_ch2.ref(), indirect_api=True))
        ib.append_port_api_option(
            ar_element.PortApiOption(
                port_ref=p_srv.ref(),
                port_arg_values=[
                    ar_element.PortDefinedArgumentValue(
                        value=ar_element.NumericalValueSpecification(value=1),
                        value_type=platform["uint8"].ref(),
                    )
                ],
            )
        )

        ea_ref = ea_hw.ref()
        assert ea_ref is not None
        run_cyclic = ar_element.RunnableEntity(
            "MotorDriver_Cyclic",
            symbol="MotorDriver_Cyclic",
            sw_addr_method_ref=sadm_fast.ref(),
            can_enter_leave=[ar_element.ExclusiveAreaRefConditional(ea_ref)],
            data_read_access=[
                ar_element.VariableAccess(
                    "IR_Speed",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                            port_prototype_ref=p_in.ref(), target_data_prototype_ref=de_speed.ref()
                        )
                    ),
                )
            ],
            data_receive_point_by_argument=[
                ar_element.VariableAccess(
                    "R_Addr_Speed",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                            port_prototype_ref=p_addr.ref(), target_data_prototype_ref=de_speed.ref()
                        )
                    ),
                )
            ],
            data_send_point=[
                ar_element.VariableAccess(
                    "W_TxErr_Duty",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(
                            port_prototype_ref=p_tx.ref(), target_data_prototype_ref=de_duty.ref()
                        )
                    ),
                    return_value_provision=ar_enum.RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED,
                )
            ],
            read_local_variable=[
                ar_element.VariableAccess(
                    "R_Irv_Duty", ar_element.AutosarVariableRef(local_variable_ref=irv_exp.ref())
                )
            ],
            write_local_variable=[
                ar_element.VariableAccess(
                    "W_Irv_Duty", ar_element.AutosarVariableRef(local_variable_ref=irv_exp.ref())
                )
            ],
        )
        run_srv = ar_element.RunnableEntity("MotorDriver_SetSetpoint", symbol="MotorDriver_SetSetpoint")
        ib.append_runnable(run_cyclic)
        ib.append_runnable(run_srv)
        ib.append_event(
            ar_element.OperationInvokedEvent(
                "OIE_SetSetpoint",
                start_on_event_ref=run_srv.ref(),
                operation=ar_element.POperationInAtomicSwcInstanceRef(p_srv.ref(), op_set.ref()),
            )
        )

        # 1. Verify exact 5-file multi-instantiation snapshot bundle (vendor_bsw + use_memmap + memmap stubs)
        snap_cfg = autosar.generator.GeneratorConfig.vendor_bsw()
        snap_cfg.use_memmap = True
        snap_cfg.generate_memmap_stubs = True
        with tempfile.TemporaryDirectory() as snap_dir:
            written = autosar.generator.ContractPhaseGenerator(ws, swc, config=snap_cfg).generate(snap_dir)
            self.assertEqual(
                sorted(os.path.basename(p) for p in written),
                [
                    "MotorDriver_MemMap.h",
                    "Rte_DataHandleType.h",
                    "Rte_MotorDriver.h",
                    "Rte_MotorDriver_Type.h",
                    "Rte_Type.h",
                ],
            )
            self.assert_generated_dir(snap_dir, "contract_phase_multi")

        # 2. Generate standalone + MemMap bundle and compile mock multi-instantiated SWC to real .o object
        compile_cfg = autosar.generator.GeneratorConfig.standalone()
        compile_cfg.use_memmap = True
        compile_cfg.generate_memmap_stubs = True
        with tempfile.TemporaryDirectory() as compile_dir:
            autosar.generator.ContractPhaseGenerator(ws, swc, config=compile_cfg).generate(compile_dir)
            mock_multi_c = """
void MotorDriver_Cyclic(Rte_Instance self)
{
    uint16 speed = Rte_IRead_MotorDriver_Cyclic_R_Speed_Speed(self);
    const uint16* speed_ref = Rte_IReadRef_MotorDriver_Cyclic_R_Speed_Speed(self);
    Std_ReturnType speed_st = Rte_IStatus_MotorDriver_Cyclic_R_Speed_Speed(self);

    /* enableTakeAddress: take address of Rte_Read_R_Addr_Speed */
    Std_ReturnType (*read_fn)(Rte_Instance, uint16*) = &Rte_Read_R_Addr_Speed;
    uint16 addr_speed = 0U;
    (void)read_fn(self, &addr_speed);

    /* transformerErrorHandling + NO_RETURN_VALUE_PROVIDED (void return) */
    Std_TransformerError tx_err;
    tx_err.errorCode = 0U;
    tx_err.transformerClass = STD_TRANSFORMER_UNSPECIFIED;
    Rte_Write_P_TxErr_Duty(self, 50U, &tx_err);

    /* indirectAPI: Rte_Port, Rte_Ports, Rte_NPorts */
    Rte_PortHandle_SR_Channel_P p1 = Rte_Port_P_Ch1(self);
    (void)p1->Write_Duty(25U);
    Rte_PortHandle_SR_Channel_P ports = Rte_Ports_SR_Channel_P(self);
    uint8 idx;
    for (idx = 0U; idx < Rte_NPorts_SR_Channel_P(self); idx++) {
        (void)ports[idx].Write_Duty((uint8)(idx + 10U));
    }

    /* PIMs, CData, IRV, ExclusiveArea */
    uint8* pim_duty = Rte_Pim_LastDuty(self);
    RegWord_T* hw_reg = Rte_Pim_HwReg(self);
    uint8 scale = Rte_CData_Scale(self);
    uint8 cur_irv = Rte_IrvRead_MotorDriver_Cyclic_TargetDuty(self);
    Rte_Enter_HwLock(self);
    *pim_duty = (uint8)(cur_irv + scale);
    *hw_reg = (RegWord_T)speed;
    Rte_IrvWrite_MotorDriver_Cyclic_TargetDuty(self, *pim_duty);
    Rte_Exit_HwLock(self);

    (void)speed_ref; (void)speed_st;
}

Std_ReturnType MotorDriver_SetSetpoint(Rte_Instance self, uint8 portArg0, uint16 setpoint, uint16* actual)
{
#ifndef RTE_PTR2ARRAYBASETYPE_PASSING
#error Expected RTE_PTR2ARRAYBASETYPE_PASSING to be defined
#endif
    if (portArg0 == 0U) {
        return RTE_E_CS_Motor_E_FAULT;
    }
    *actual = (uint16)(setpoint + Rte_CData_Scale(self));
    return RTE_E_OK;
}
"""
            self.assert_compiles_c_object(
                compile_dir,
                headers=["Rte_MotorDriver.h"],
                c_body=mock_multi_c,
            )

    def test_boolean_init_values_use_true_and_false(self):
        ws = Workspace()
        base_pkg, impl_pkg, if_pkg, swc_pkg = ws.make_packages(
            "DataTypes/BaseTypes",
            "DataTypes/ImplementationDataTypes",
            "PortInterfaces",
            "ComponentTypes",
        )
        bt_bool = ar_element.SwBaseType("boolean", size=8, encoding="BOOLEAN")
        base_pkg.append(bt_bool)
        plat_bool = ar_element.ImplementationDataType(
            "boolean",
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt_bool.ref()),
            type_emitter="Platform_Types.h",
        )
        impl_pkg.append(plat_bool)
        sr_if = ar_element.SenderReceiverInterface(
            "SR_Switch",
            data_elements=[ar_element.VariableDataPrototype("State", type_ref=plat_bool.ref())],
        )
        if_pkg.append(sr_if)
        swc = ar_element.ApplicationSoftwareComponentType(
            "SwitchSwc",
            ports=[
                ar_element.RequirePortPrototype(
                    "R_Off",
                    port_interface_ref=sr_if.ref(),
                    com_spec=ar_element.NonqueuedReceiverComSpec(
                        data_element_ref=sr_if.data_elements[0].ref(),
                        init_value=ar_element.NumericalValueSpecification(value=0),
                    ),
                ),
                ar_element.ProvidePortPrototype(
                    "P_On",
                    port_interface_ref=sr_if.ref(),
                    com_spec=ar_element.NonqueuedSenderComSpec(
                        data_element_ref=sr_if.data_elements[0].ref(),
                        init_value=ar_element.NumericalValueSpecification(value=1),
                    ),
                ),
            ],
            internal_behavior=ar_element.SwcInternalBehavior("SwitchSwc_IB"),
        )
        swc_pkg.append(swc)

        config = autosar.generator.GeneratorConfig.standalone()
        with tempfile.TemporaryDirectory() as tmpdir:
            gen = autosar.generator.ContractPhaseGenerator(ws, [swc], config=config)
            gen.generate(tmpdir)
            header = (Path(tmpdir) / "Rte_SwitchSwc.h").read_text(encoding="utf-8")
            self.assertIn("#define Rte_InitValue_R_Off_State (FALSE)", header)
            self.assertIn("#define Rte_InitValue_P_On_State (TRUE)", header)
            self.assert_compiles_c(
                tmpdir,
                headers=["Rte_SwitchSwc.h"],
                c_body="""
boolean check_bool_inits(void)
{
    boolean off_val = Rte_InitValue_R_Off_State;
    boolean on_val = Rte_InitValue_P_On_State;
    return (!off_val && on_val) ? TRUE : FALSE;
}
""",
            )


if __name__ == '__main__':
    unittest.main()
