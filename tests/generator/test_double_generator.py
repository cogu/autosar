"""Unit tests and real ISO C99 compile-and-execute tests for TestDoubleGenerator and resolved RTE events."""

# pylint: disable=missing-class-docstring, missing-function-docstring, too-many-locals
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, os.path.join(REPO_ROOT, "src"))

import cfile  # noqa E402
import autosar.generator as ar_gen  # noqa E402
from autosar.generator._c_initializer import build_c_initializer  # noqa E402
from autosar.model import (  # noqa E402
    ComponentModel,
    ImplementationModel,
    ResolvedDataReceivedEvent,
    ResolvedExternalTriggerEvent,
    ResolvedInitEvent,
    ResolvedModeSwitchEvent,
    ResolvedOperationInvokedEvent,
    ResolvedTimingEvent,
)
from autosar.xml import Workspace  # noqa E402
import autosar.xml.element as ar_element  # noqa E402
import autosar.xml.enumeration as ar_enum  # noqa E402


def _find_c_compiler() -> str | None:
    for candidate in ("cc", "gcc", "clang"):
        found = shutil.which(candidate)
        if found:
            return found
    return None


def _compile_and_run_c99(
    work_dir: Path,
    sources: list[Path],
    include_dirs: list[Path],
) -> subprocess.CompletedProcess[str]:
    cc = _find_c_compiler()
    assert cc is not None
    exe_path = work_dir / "test_runner"
    cmd = [
        cc,
        "-std=c99",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-pedantic",
        *[f"-I{inc}" for inc in include_dirs],
        *[str(src) for src in sources],
        "-o",
        str(exe_path),
    ]
    comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if comp.returncode != 0:
        raise AssertionError(
            f"C99 compile/link failed:\nCMD: {' '.join(cmd)}\nSTDOUT:\n{comp.stdout}\nSTDERR:\n{comp.stderr}"
        )
    run = subprocess.run([str(exe_path)], capture_output=True, text=True, check=False)
    if run.returncode != 0:
        raise AssertionError(
            f"Compiled C99 test binary failed (rc={run.returncode}):\nSTDOUT:\n{run.stdout}\nSTDERR:\n{run.stderr}"
        )
    return run


def _make_platform_workspace() -> tuple[
    Workspace,
    dict[str, ar_element.Package],
    dict[str, ar_element.ImplementationDataType],
]:
    ws = Workspace()
    pkgs = {
        "bt": ws.make_packages("DataTypes/BaseTypes"),
        "idt": ws.make_packages("DataTypes/ImplementationDataTypes"),
        "cm": ws.make_packages("DataTypes/CompuMethods"),
        "const": ws.make_packages("Constants"),
        "modes": ws.make_packages("ModeDeclarationGroups"),
        "iface": ws.make_packages("PortInterfaces"),
        "swc": ws.make_packages("ComponentTypes"),
    }
    platform: dict[str, ar_element.ImplementationDataType] = {}
    for name, bits, enc, native in [
        ("boolean", 8, ar_enum.BaseTypeEncoding.BOOLEAN, "boolean"),
        ("uint8", 8, ar_enum.BaseTypeEncoding.NONE, "uint8"),
        ("uint16", 16, ar_enum.BaseTypeEncoding.NONE, "uint16"),
        ("uint32", 32, ar_enum.BaseTypeEncoding.NONE, "uint32"),
        ("sint16", 16, ar_enum.BaseTypeEncoding.TWOS_COMPLEMENT, "sint16"),
        ("float32", 32, ar_enum.BaseTypeEncoding.IEEE754, "float32"),
        ("char", 8, ar_enum.BaseTypeEncoding.ISO_8859_1, "char"),
    ]:
        bt = ar_element.SwBaseType(name, size=bits, encoding=enc, native_declaration=native)
        pkgs["bt"].append(bt)
        idt = ar_element.ImplementationDataType(
            name,
            category="VALUE",
            sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=bt.ref()),
            type_emitter="Platform_Types.h" if name != "char" else "COMPILER",
        )
        pkgs["idt"].append(idt)
        platform[name] = idt
    return ws, pkgs, platform


class TestCInitializerFormatting(unittest.TestCase):

    def test_scalar_string_array_record_initializers(self):
        model = ImplementationModel.standalone(base_types="autosar")
        bool_t = model.create_scalar_type("MyBool_T", "boolean")
        u16_t = model.create_scalar_type("MyU16_T", "uint16")
        f32_t = model.create_scalar_type("MyF32_T", "float32")
        char_bt = model.create_base_type("char", size=8, encoding=ar_enum.BaseTypeEncoding.ISO_8859_1,
                                         native_declaration="char")
        char_t = model.create_scalar_type("Char_T", char_bt)
        str_t = model.create_array_type("Tag_T", char_t, 8)
        mat_t = model.create_array_type("Mat_T", u16_t, [2, 2])
        rec_t = model.create_record_type("Cfg_T", [("Enabled", bool_t), ("Count", u16_t), ("Tag", str_t)])

        writer = cfile.Writer(cfile.StyleOptions())
        cf = cfile.CFactory()

        def _render(value: object, impl_type: object) -> str:
            init = build_c_initializer(value, impl_type)  # type: ignore[arg-type]
            if isinstance(init, str):
                return init
            rendered = writer.write_str(cf.declaration_statement(cf.variable("x", "T"), init))
            return rendered.split(" = ", 1)[1].rstrip(";")

        self.assertEqual(_render(True, bool_t), "TRUE")
        self.assertEqual(_render(False, bool_t), "FALSE")
        self.assertEqual(_render(42, u16_t), "42U")
        self.assertEqual(_render(1.5, f32_t), "1.5F")
        self.assertEqual(_render('Main\n"A"', str_t), '"Main\\n\\"A\\""')
        self.assertEqual(_render([], mat_t), "{0}")
        self.assertEqual(_render([[1, 2], [3, 4]], mat_t), "{{1U, 2U}, {3U, 4U}}")
        self.assertEqual(
            _render({"Enabled": True, "Count": 7, "Tag": "OK"}, rec_t),
            '{TRUE, 7U, "OK"}',
        )


class TestResolvedEventsAndModes(unittest.TestCase):

    def test_component_model_resolves_events_and_mode_transitions(self):
        ws, pkgs, platform = _make_platform_workspace()

        # ModeDeclarationGroup: STARTUP (initial), RUN, SHUTDOWN
        mdg = ar_element.ModeDeclarationGroup(
            "AppMode",
            mode_declarations=["STARTUP", "RUN", "SHUTDOWN"],
            initial_mode_ref="STARTUP",
        )
        pkgs["modes"].append(mdg)
        mode_if = ar_element.ModeSwitchInterface(
            "AppMode_I", mode_group=ar_element.ModeDeclarationGroupPrototype("mode", mdg.ref())
        )
        pkgs["iface"].append(mode_if)

        sr_if = ar_element.SenderReceiverInterface("Signal_I")
        de_val = sr_if.create_data_element("Val", type_ref=platform["uint8"].ref())
        pkgs["iface"].append(sr_if)

        trig = ar_element.Trigger("Pulse")
        trig_if = ar_element.TriggerInterface("Trig_I", triggers=trig)
        pkgs["iface"].append(trig_if)

        cs_if = ar_element.ClientServerInterface("Srv_I")
        op = cs_if.create_operation("Ping")
        pkgs["iface"].append(cs_if)

        swc = ar_element.ApplicationSoftwareComponentType("ModeDemo")
        r_mode = swc.create_require_port("AppMode", mode_if)
        r_sig = swc.create_require_port("Sig", sr_if)
        r_trig = swc.create_require_port("ExtTrig", trig_if)
        p_srv = swc.create_provide_port("Srv", cs_if)
        pkgs["swc"].append(swc)

        ib = swc.create_internal_behavior()
        r_init = ib.create_runnable("Init")
        r_step = ib.create_runnable("Step")
        r_rx = ib.create_runnable("OnRx")
        r_enter = ib.create_runnable("OnEnterRun")
        r_exit = ib.create_runnable("OnExitRun")
        r_trans = ib.create_runnable("OnStartupToRun")
        r_ping = ib.create_runnable("Ping")
        r_trig_rn = ib.create_runnable("OnPulse")

        md_startup = mdg.find("STARTUP")
        md_run = mdg.find("RUN")
        md_shutdown = mdg.find("SHUTDOWN")
        assert isinstance(md_startup, ar_element.ModeDeclaration)
        assert isinstance(md_run, ar_element.ModeDeclaration)
        assert isinstance(md_shutdown, ar_element.ModeDeclaration)
        assert mode_if.mode_group is not None

        ib.event.append(ar_element.InitEvent("EvInit", start_on_event_ref=r_init.ref()))
        ib.event.append(
            ar_element.TimingEvent(
                "EvStep",
                start_on_event_ref=r_step.ref(),
                period=0.01,
                offset=0.002,
                disabled_modes=ar_element.RModeInAtomicSwcInstanceRef(
                    r_mode.ref(), mode_if.mode_group.ref(), md_shutdown.ref()
                ),
            )
        )
        ib.event.append(
            ar_element.DataReceivedEvent.make(
                "EvRx", start_on_event=r_rx.ref(), context_port=r_sig.ref(), target_data_element=de_val.ref()
            )
        )
        ib.event.append(
            ar_element.SwcModeSwitchEvent.make(
                "EvEnterRun",
                start_on_event=r_enter.ref(),
                activation=ar_enum.ModeActivationKind.ON_ENTRY,
                context_port=r_mode.ref(),
                context_mode_declaration_group_prototype=mode_if.mode_group.ref(),
                target_mode_declaration=md_run.ref(),
            )
        )
        ib.event.append(
            ar_element.SwcModeSwitchEvent.make(
                "EvExitRun",
                start_on_event=r_exit.ref(),
                activation=ar_enum.ModeActivationKind.ON_EXIT,
                context_port=r_mode.ref(),
                context_mode_declaration_group_prototype=mode_if.mode_group.ref(),
                target_mode_declaration=md_run.ref(),
            )
        )
        ib.event.append(
            ar_element.SwcModeSwitchEvent(
                "EvTrans",
                start_on_event_ref=r_trans.ref(),
                activation=ar_enum.ModeActivationKind.ON_TRANSITION,
                mode=(
                    ar_element.RModeInAtomicSwcInstanceRef(r_mode.ref(), mode_if.mode_group.ref(), md_startup.ref()),
                    ar_element.RModeInAtomicSwcInstanceRef(r_mode.ref(), mode_if.mode_group.ref(), md_run.ref()),
                ),
            )
        )
        ib.event.append(
            ar_element.OperationInvokedEvent(
                "EvPing",
                start_on_event_ref=r_ping.ref(),
                operation=ar_element.POperationInAtomicSwcInstanceRef(p_srv.ref(), op.ref()),
            )
        )
        ib.event.append(
            ar_element.ExternalTriggerOccurredEvent.make(
                "EvTrig", start_on_event=r_trig_rn.ref(), context_port=r_trig.ref(), target_trigger=trig.ref()
            )
        )

        comp = ComponentModel.from_xml(ws, swc)
        self.assertEqual(len(comp.events), 8)
        self.assertEqual(len(comp.mode_switch_events), 3)
        self.assertIsInstance(comp.events[0], ResolvedInitEvent)
        self.assertIsInstance(comp.events[1], ResolvedTimingEvent)
        timing_ev = comp.events[1]
        assert isinstance(timing_ev, ResolvedTimingEvent)
        self.assertAlmostEqual(timing_ev.period, 0.01)
        self.assertAlmostEqual(timing_ev.offset, 0.002)
        self.assertEqual(len(timing_ev.disabled_modes), 1)
        self.assertEqual(timing_ev.disabled_modes[0].mode_name, "SHUTDOWN")
        self.assertIsInstance(comp.events[2], ResolvedDataReceivedEvent)
        self.assertIsInstance(comp.events[6], ResolvedOperationInvokedEvent)
        self.assertIsInstance(comp.events[7], ResolvedExternalTriggerEvent)

        trans_ev = [e for e in comp.mode_switch_events if e.activation == ar_enum.ModeActivationKind.ON_TRANSITION][0]
        self.assertIsInstance(trans_ev, ResolvedModeSwitchEvent)
        self.assertEqual(trans_ev.mode_name, "STARTUP")
        self.assertEqual(trans_ev.target_mode_name, "RUN")


class TestDoubleGeneratorC99Execution(unittest.TestCase):

    @unittest.skipIf(_find_c_compiler() is None, "No C99 compiler (cc/gcc/clang) found in PATH")
    def test_demo_system_vehicle_monitor_unmodified_c99_unit_test(self):
        """Compile and run unmodified VehicleMonitor.c with generated Rte_VehicleMonitor_Test.h/.c."""
        demo_dir = os.path.join(REPO_ROOT, "examples", "demo_system")
        saved_path = list(sys.path)
        saved_model_mods = {k: v for k, v in sys.modules.items() if k == "model" or k.startswith("model.")}
        try:
            for k in list(saved_model_mods):
                sys.modules.pop(k, None)
            sys.path.insert(0, demo_dir)
            from model import component as demo_component  # noqa E402
            from model import workspace as demo_workspace  # noqa E402

            ws = demo_workspace.build_workspace()
            vm_swc = ws.apply(demo_component.VehicleMonitor)
        finally:
            sys.path[:] = saved_path
            for k in [k for k in sys.modules if k == "model" or k.startswith("model.")]:
                sys.modules.pop(k, None)
            sys.modules.update(saved_model_mods)
        assert isinstance(vm_swc, ar_element.AtomicSoftwareComponentType)

        with tempfile.TemporaryDirectory() as tmp:
            work_dir = Path(tmp)
            inc_dir = work_dir / "include"
            config = ar_gen.GeneratorConfig.standalone(
                emit_impl_type_limits=True,
                generate_test_doubles=True,
            )
            written = ar_gen.ContractPhaseGenerator(ws, vm_swc, config=config).generate(str(inc_dir))
            self.assertTrue(any(p.endswith("Rte_VehicleMonitor_Test.h") for p in written))
            self.assertTrue(any(p.endswith("Rte_VehicleMonitor_Test.c") for p in written))
            header_text = (inc_dir / "Rte_VehicleMonitor_Test.h").read_text(encoding="utf-8")
            source_text = (inc_dir / "Rte_VehicleMonitor_Test.c").read_text(encoding="utf-8")
            self.assertIn("#ifndef RTE_VEHICLE_MONITOR_TEST_H", header_text)
            self.assertNotIn("(&Rte_Test_VehicleMonitor)->", source_text)
            self.assertNotIn("RTE_TRANSITION_EcuM_Mode", source_text)

            test_c = work_dir / "test_vehicle_monitor.c"
            test_c.write_text(
                r"""
#include <assert.h>
#include "Rte_VehicleMonitor.h"
#include "Rte_VehicleMonitor_Test.h"

static Std_ReturnType fake_is_elapsed(uint32 startTime, uint32 duration, boolean* result)
{
    assert(startTime == 500UL);
    assert(duration == 100UL);
    *result = TRUE;
    return RTE_E_OK;
}

int main(void)
{
    /* 1. Reset loads ARXML initValues and STARTUP initial mode */
    Rte_Test_VehicleMonitor_Reset();
    VehicleMonitor_Init();
    assert(Rte_Test_VehicleMonitor_GetMode_EcuM_CurrentMode_currentMode() == RTE_MODE_EcuM_Mode_STARTUP);

    /* While in STARTUP mode, VehicleMonitor_Run exits early without writing */
    VehicleMonitor_Run();
    assert(Rte_Test_VehicleMonitor_GetWriteCount_OverSpeedWarning_WarningState() == 0UL);
    assert(Rte_Test_VehicleMonitor_GetWriteCount_VehicleStatus_Status() == 0UL);

    /* 2. Switch to RUN mode and inject overspeed inputs + timer value */
    Rte_Test_VehicleMonitor_SetMode_EcuM_CurrentMode_currentMode(RTE_MODE_EcuM_Mode_RUN);
    Rte_Test_VehicleMonitor_Set_EngineSpeed_EngineSpeed(3200U);
    Rte_Test_VehicleMonitor_Set_VehicleSpeed_VehicleSpeed(200U);
    Rte_Test_VehicleMonitor_SetPrm_MonitorConfig_OverSpeedThreshold(120U);
    Rte_Test_VehicleMonitor_SetOut_FreeRunningTimer_GetTime_value(500UL);

    VehicleMonitor_Run();

    assert(Rte_Test_VehicleMonitor_GetWriteCount_OverSpeedWarning_WarningState() == 1UL);
    assert(Rte_Test_VehicleMonitor_Get_OverSpeedWarning_WarningState() == InactiveActive_Active);
    assert(Rte_Test_VehicleMonitor_GetWriteCount_VehicleStatus_Status() == 1UL);
    assert(Rte_Test_VehicleMonitor_Get_VehicleStatus_Status()->vehicleSpeed == 200U);
    assert(Rte_Test_VehicleMonitor_Get_VehicleStatus_Status()->engineSpeed == 3200U);
    assert(Rte_Test_VehicleMonitor_Get_VehicleStatus_Status()->warningState == InactiveActive_Active);
    assert(Rte_Test_VehicleMonitor_Get_VehicleStatus_Status()->timestamp == 500UL);
    assert(Rte_Test_VehicleMonitor_GetCallCount_FreeRunningTimer_GetTime() == 1UL);

    /* 3. Fault injection on speed + C/S callback clears latched warning */
    Rte_Test_VehicleMonitor_SetStatus_VehicleSpeed_VehicleSpeed(RTE_E_INVALID);
    Rte_Test_VehicleMonitor_SetCallback_FreeRunningTimer_IsTimerElapsed(fake_is_elapsed);
    VehicleMonitor_Run();

    assert(Rte_Test_VehicleMonitor_GetCallCount_FreeRunningTimer_IsTimerElapsed() == 1UL);
    assert(Rte_Test_VehicleMonitor_GetIn_FreeRunningTimer_IsTimerElapsed_startTime() == 500UL);
    assert(Rte_Test_VehicleMonitor_GetIn_FreeRunningTimer_IsTimerElapsed_duration() == 100UL);
    assert(Rte_Test_VehicleMonitor_Get_OverSpeedWarning_WarningState() == InactiveActive_Inactive);
    assert(Rte_Test_VehicleMonitor_GetWriteCount_OverSpeedWarning_WarningState() == 2UL);

    return 0;
}
""",
                encoding="utf-8",
            )

            vm_c = Path(REPO_ROOT) / "examples" / "demo_system" / "contract_phase" / "src" / "VehicleMonitor.c"
            _compile_and_run_c99(
                work_dir,
                sources=[vm_c, inc_dir / "Rte_VehicleMonitor_Test.c", test_c],
                include_dirs=[inc_dir],
            )

    @unittest.skipIf(_find_c_compiler() is None, "No C99 compiler (cc/gcc/clang) found in PATH")
    def test_composite_inits_queued_modes_transitions_and_exclusive_areas_c99(self):
        """Full C99 compile+run test for composite initValues, queued FIFOs, mode transitions, PIM/IRV/CData/EA."""
        ws, pkgs, platform = _make_platform_workspace()

        # Composite types: Tag_T (char[8]), Vec_T (uint16[3]), NodeCfg_T (struct)
        idt_tag = ar_element.ImplementationDataType(
            "Tag_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Ch",
                    category="TYPE_REFERENCE",
                    array_size=8,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["char"].ref()),
                )
            ],
        )
        idt_vec = ar_element.ImplementationDataType(
            "Vec_T",
            category="ARRAY",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Elem",
                    category="TYPE_REFERENCE",
                    array_size=3,
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
                )
            ],
        )
        pkgs["idt"].append(idt_tag)
        pkgs["idt"].append(idt_vec)

        idt_cfg = ar_element.ImplementationDataType(
            "NodeCfg_T",
            category="STRUCTURE",
            sub_elements=[
                ar_element.ImplementationDataTypeElement(
                    "Enabled",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(
                        impl_data_type_ref=platform["boolean"].ref()
                    ),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Gain",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=platform["uint16"].ref()),
                ),
                ar_element.ImplementationDataTypeElement(
                    "Tag",
                    category="TYPE_REFERENCE",
                    sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_data_type_ref=idt_tag.ref()),
                ),
            ],
        )
        pkgs["idt"].append(idt_cfg)

        # ConstantSpecifications for composite init values
        cs_cfg = ar_element.ConstantSpecification(
            "C_CfgInit",
            ar_element.RecordValueSpecification(
                fields=[
                    ar_element.NumericalValueSpecification(value=1),
                    ar_element.NumericalValueSpecification(value=250),
                    ar_element.TextValueSpecification(value="NODE1"),
                ]
            ),
        )
        cs_vec = ar_element.ConstantSpecification(
            "C_VecInit",
            ar_element.ArrayValueSpecification(
                elements=[
                    ar_element.NumericalValueSpecification(value=10),
                    ar_element.NumericalValueSpecification(value=20),
                    ar_element.NumericalValueSpecification(value=30),
                ]
            ),
        )
        pkgs["const"].append(cs_cfg)
        pkgs["const"].append(cs_vec)

        # Interfaces
        sr_in = ar_element.SenderReceiverInterface("CtrlIn_I")
        de_cfg = sr_in.create_data_element("Cfg", type_ref=idt_cfg.ref())
        de_vec = sr_in.create_data_element("Vec", type_ref=idt_vec.ref())
        de_rxq = sr_in.create_data_element(
            "Cmd",
            type_ref=platform["uint16"].ref(),
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_policy=ar_enum.SwImplPolicy.QUEUED),
        )
        pkgs["iface"].append(sr_in)

        sr_out = ar_element.SenderReceiverInterface("CtrlOut_I")
        de_out = sr_out.create_data_element("Sum", type_ref=platform["uint16"].ref())
        de_txq = sr_out.create_data_element(
            "Evt",
            type_ref=platform["uint16"].ref(),
            sw_data_def_props=ar_element.SwDataDefPropsConditional(impl_policy=ar_enum.SwImplPolicy.QUEUED),
        )
        pkgs["iface"].append(sr_out)
        de_out_ref = de_out.ref()
        assert de_out_ref is not None
        sr_out.create_invalidation_policy(de_out_ref, ar_enum.HandleInvalid.KEEP)

        mdg = ar_element.ModeDeclarationGroup(
            "CtrlMode",
            mode_declarations=["INIT", "ACTIVE", "SLEEP"],
            initial_mode_ref="INIT",
        )
        pkgs["modes"].append(mdg)
        mode_if = ar_element.ModeSwitchInterface(
            "CtrlMode_I", mode_group=ar_element.ModeDeclarationGroupPrototype("mode", mdg.ref())
        )
        pkgs["iface"].append(mode_if)

        cs_if = ar_element.ClientServerInterface("Calc_I")
        op_adjust = cs_if.create_operation("Adjust")
        op_adjust.create_in_argument("factor", type_ref=platform["uint16"].ref())
        op_adjust.create_inout_argument("value", type_ref=platform["uint16"].ref())
        op_adjust.create_out_argument("clamped", type_ref=platform["boolean"].ref())
        pkgs["iface"].append(cs_if)

        # SWC
        swc = ar_element.ApplicationSoftwareComponentType("Controller")
        r_in = swc.create_require_port(
            "In",
            sr_in,
            com_spec=[
                ar_element.NonqueuedReceiverComSpec(
                    data_element_ref=de_cfg.ref(),
                    init_value=ar_element.ConstantReference(cs_cfg.ref()),
                    enable_update=True,
                ),
                ar_element.NonqueuedReceiverComSpec(
                    data_element_ref=de_vec.ref(),
                    init_value=ar_element.ConstantReference(cs_vec.ref()),
                ),
                ar_element.QueuedReceiverComSpec(data_element_ref=de_rxq.ref(), queue_length=2),
            ],
        )
        p_out = swc.create_provide_port(
            "Out",
            sr_out,
            com_spec=[
                ar_element.NonqueuedSenderComSpec(
                    data_element_ref=de_out.ref(),
                    init_value=ar_element.NumericalValueSpecification(value=99),
                ),
                ar_element.QueuedSenderComSpec(data_element_ref=de_txq.ref()),
            ],
        )
        r_mode = swc.create_require_port("ModeReq", mode_if)
        p_mode = swc.create_provide_port("ModeMgr", mode_if)
        r_calc = swc.create_require_port("Calc", cs_if)
        pkgs["swc"].append(swc)

        ib = swc.create_internal_behavior()
        ea = ib.create_exclusive_area("Lock")
        pim = ar_element.VariableDataPrototype("Counter", type_ref=platform["uint32"].ref())
        pim.parent = ib
        ib.ar_typed_per_instance_memory.append(pim)
        irv = ar_element.VariableDataPrototype(
            "Accum",
            type_ref=platform["uint16"].ref(),
            init_value=ar_element.NumericalValueSpecification(value=5),
        )
        irv.parent = ib
        ib.explicit_inter_runnable_variable.append(irv)
        cdata = ar_element.ParameterDataPrototype(
            "Scale",
            type_ref=platform["uint16"].ref(),
            init_value=ar_element.NumericalValueSpecification(value=2),
        )
        cdata.parent = ib
        ib.shared_parameter.append(cdata)

        rn_step = ib.create_runnable(
            "Step",
            data_receive_point_by_argument=[
                ar_element.VariableAccess(
                    "va_cfg",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(r_in.ref(), de_cfg.ref())
                    ),
                ),
                ar_element.VariableAccess(
                    "va_vec",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(r_in.ref(), de_vec.ref())
                    ),
                ),
                ar_element.VariableAccess(
                    "va_cmd",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(r_in.ref(), de_rxq.ref())
                    ),
                ),
            ],
            data_send_point=[
                ar_element.VariableAccess(
                    "va_sum",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(p_out.ref(), de_out.ref())
                    ),
                ),
                ar_element.VariableAccess(
                    "va_evt",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(p_out.ref(), de_txq.ref())
                    ),
                ),
            ],
            mode_access_point=[
                ar_element.ModeAccessPoint(
                    mode_group=ar_element.RModeGroupInAtomicSwcInstanceRef(
                        r_mode.ref(), mode_if.mode_group.ref()  # type: ignore[union-attr]
                    )
                )
            ],
            mode_switch_point=[
                ar_element.ModeSwitchPoint(
                    "msp",
                    mode_group=ar_element.PModeGroupInAtomicSwcInstanceRef(
                        p_mode.ref(), mode_if.mode_group.ref()  # type: ignore[union-attr]
                    ),
                )
            ],
            parameter_access=[
                ar_element.ParameterAccess(
                    "pa_scale",
                    ar_element.AutosarParameterRef(
                        local_parameter_ref=ar_element.DataPrototypeRef(
                            str(cdata.ref()), ar_enum.IdentifiableSubTypes.PARAMETER_DATA_PROTOTYPE
                        )
                    ),
                )
            ],
            read_local_variable=[
                ar_element.VariableAccess("irv_r", ar_element.AutosarVariableRef(local_variable_ref=irv.ref()))
            ],
            write_local_variable=[
                ar_element.VariableAccess("irv_w", ar_element.AutosarVariableRef(local_variable_ref=irv.ref()))
            ],
            server_call_point=[
                ar_element.SynchronousServerCallPoint(
                    "scp_adjust",
                    operation=ar_element.ROperationInAtomicSwcInstanceRef(r_calc.ref(), op_adjust.ref()),
                )
            ],
            can_enter_leave=[ar_element.ExclusiveAreaRefConditional(ea.ref())],
        )
        rn_exit = ib.create_runnable("OnExitInit")
        rn_trans = ib.create_runnable("OnInitToActive")
        rn_entry = ib.create_runnable("OnEnterActive")

        md_init = mdg.find("INIT")
        md_active = mdg.find("ACTIVE")
        assert isinstance(md_init, ar_element.ModeDeclaration)
        assert isinstance(md_active, ar_element.ModeDeclaration)
        assert mode_if.mode_group is not None
        ib.event.append(
            ar_element.SwcModeSwitchEvent.make(
                "EvExitInit",
                start_on_event=rn_exit.ref(),
                activation=ar_enum.ModeActivationKind.ON_EXIT,
                context_port=r_mode.ref(),
                context_mode_declaration_group_prototype=mode_if.mode_group.ref(),
                target_mode_declaration=md_init.ref(),
            )
        )
        ib.event.append(
            ar_element.SwcModeSwitchEvent(
                "EvTransInitActive",
                start_on_event_ref=rn_trans.ref(),
                activation=ar_enum.ModeActivationKind.ON_TRANSITION,
                mode=(
                    ar_element.RModeInAtomicSwcInstanceRef(r_mode.ref(), mode_if.mode_group.ref(), md_init.ref()),
                    ar_element.RModeInAtomicSwcInstanceRef(r_mode.ref(), mode_if.mode_group.ref(), md_active.ref()),
                ),
            )
        )
        ib.event.append(
            ar_element.SwcModeSwitchEvent.make(
                "EvEnterActive",
                start_on_event=rn_entry.ref(),
                activation=ar_enum.ModeActivationKind.ON_ENTRY,
                context_port=r_mode.ref(),
                context_mode_declaration_group_prototype=mode_if.mode_group.ref(),
                target_mode_declaration=md_active.ref(),
            )
        )
        assert rn_step is not None

        with tempfile.TemporaryDirectory() as tmp:
            work_dir = Path(tmp)
            inc_dir = work_dir / "include"
            config = ar_gen.GeneratorConfig.standalone(generate_test_doubles=True)
            ar_gen.ContractPhaseGenerator(ws, swc, config=config).generate(str(inc_dir))

            swc_c = work_dir / "Controller.c"
            swc_c.write_text(
                r"""
#include <string.h>
#include "Rte_Controller.h"

uint32 g_trace[4];
uint32 g_trace_len = 0UL;

void OnExitInit(void)
{
    g_trace[g_trace_len++] = 1UL;
}

void OnInitToActive(void)
{
    /* During ON_TRANSITION, current mode must be RTE_TRANSITION_CtrlMode */
    g_trace[g_trace_len++] = (Rte_Mode_ModeReq_mode() == RTE_TRANSITION_CtrlMode) ? 2UL : 99UL;
}

void OnEnterActive(void)
{
    g_trace[g_trace_len++] = (Rte_Mode_ModeReq_mode() == RTE_MODE_CtrlMode_ACTIVE) ? 3UL : 99UL;
}

void Step(void)
{
    NodeCfg_T cfg;
    Vec_T vec;
    uint16 cmd = 0U;
    uint16 total;
    boolean clamped = FALSE;

    Rte_Enter_Lock();
    (*Rte_Pim_Counter())++;

    (void)Rte_Read_In_Cfg(&cfg);
    (void)Rte_Read_In_Vec(vec);
    total = (uint16)(vec[0] + vec[1] + vec[2]);
    if ((cfg.Enabled != FALSE) && (strcmp(cfg.Tag, "NODE1") == 0))
    {
        total = (uint16)(total + cfg.Gain + Rte_IrvRead_Step_Accum() * Rte_CData_Scale());
    }
    (void)Rte_Call_Calc_Adjust(3U, &total, &clamped);
    if (clamped != FALSE)
    {
        total = (uint16)(total + 1U);
    }
    Rte_IrvWrite_Step_Accum(total);
    (void)Rte_Write_Out_Sum(total);

    while (Rte_Receive_In_Cmd(&cmd) == RTE_E_OK)
    {
        (void)Rte_Send_Out_Evt((uint16)(cmd + 1U));
    }

    (void)Rte_Switch_ModeMgr_mode(RTE_MODE_CtrlMode_ACTIVE);
    Rte_Exit_Lock();
}
""",
                encoding="utf-8",
            )

            test_c = work_dir / "test_controller.c"
            test_c.write_text(
                r"""
#include <assert.h>
#include <string.h>
#include "Rte_Controller.h"
#include "Rte_Controller_Test.h"

extern uint32 g_trace[4];
extern uint32 g_trace_len;

static uint16 g_last_cb_sum = 0U;
static void on_sum_written(uint16 val)
{
    g_last_cb_sum = val;
}

int main(void)
{
    uint16 evt = 0U;

    /* 1. Reset loads composite struct, array, string, scalar, IRV, CData, and mode init values */
    Rte_Test_Controller_Reset();
    assert(Rte_Test_Controller.In_Cfg.value.Enabled == TRUE);
    assert(Rte_Test_Controller.In_Cfg.value.Gain == 250U);
    assert(strcmp(Rte_Test_Controller.In_Cfg.value.Tag, "NODE1") == 0);
    assert(Rte_Test_Controller.In_Vec.value[0] == 10U);
    assert(Rte_Test_Controller.In_Vec.value[1] == 20U);
    assert(Rte_Test_Controller.In_Vec.value[2] == 30U);
    assert(Rte_Test_Controller_Get_Out_Sum() == 99U);
    assert(Rte_Test_Controller_GetIrv_Accum() == 5U);
    assert(Rte_Test_Controller_GetCData_Scale() == 2U);
    assert(Rte_Test_Controller_GetMode_ModeReq_mode() == RTE_MODE_CtrlMode_INIT);

    /* 2. Mode transition executes ON_EXIT -> RTE_TRANSITION -> ON_TRANSITION -> ON_ENTRY */
    g_trace_len = 0UL;
    Rte_Test_Controller_TransitionMode_ModeReq_mode(RTE_MODE_CtrlMode_ACTIVE);
    assert(g_trace_len == 3UL);
    assert(g_trace[0] == 1UL);
    assert(g_trace[1] == 2UL);
    assert(g_trace[2] == 3UL);
    assert(Rte_Test_Controller_GetMode_ModeReq_mode() == RTE_MODE_CtrlMode_ACTIVE);
    assert(Rte_Test_Controller_GetPreviousMode_ModeReq_mode() == RTE_MODE_CtrlMode_INIT);

    /* 3. Queued FIFO push/pop, callback spy, C/S IN/INOUT/OUT, PIM, IRV, Mode switch, EA balance */
    assert(Rte_Test_Controller_Push_In_Cmd(100U) == TRUE);
    assert(Rte_Test_Controller_Push_In_Cmd(200U) == TRUE);
    assert(Rte_Test_Controller_QueueCount_In_Cmd() == 2UL);
    Rte_Test_Controller_SetOnWriteCallback_Out_Sum(on_sum_written);
    Rte_Test_Controller_SetOut_Calc_Adjust_value(500U);
    Rte_Test_Controller_SetOut_Calc_Adjust_clamped(TRUE);

    Step();

    /* Incoming value passed into Calc_Adjust was (10+20+30) + 250 + (5 * 2) = 320 */
    assert(Rte_Test_Controller_GetCallCount_Calc_Adjust() == 1UL);
    assert(Rte_Test_Controller_GetIn_Calc_Adjust_factor() == 3U);
    assert(Rte_Test_Controller_GetIn_Calc_Adjust_value() == 320U);
    /* Stubbed INOUT value=500 + clamped=TRUE (+1) => total = 501 */
    assert(Rte_Test_Controller_Get_Out_Sum() == 501U);
    assert(g_last_cb_sum == 501U);
    assert(Rte_Test_Controller_GetWriteCount_Out_Sum() == 1UL);
    assert(Rte_Test_Controller_GetIrv_Accum() == 501U);
    assert(*Rte_Test_Controller_GetPim_Counter() == 1UL);
    assert(Rte_Test_Controller_GetSwitchCount_ModeMgr_mode() == 1UL);
    assert(Rte_Test_Controller_GetMode_ModeMgr_mode() == RTE_MODE_CtrlMode_ACTIVE);
    assert(Rte_Test_Controller_AreExclusiveAreasBalanced() == TRUE);

    /* Verify queued outputs */
    assert(Rte_Test_Controller_QueueCount_Out_Evt() == 2UL);
    assert(Rte_Test_Controller_Pop_Out_Evt(&evt) == TRUE && evt == 101U);
    assert(Rte_Test_Controller_Pop_Out_Evt(&evt) == TRUE && evt == 201U);
    assert(Rte_Test_Controller_Pop_Out_Evt(&evt) == FALSE);

    return 0;
}
""",
                encoding="utf-8",
            )

            _compile_and_run_c99(
                work_dir,
                sources=[swc_c, inc_dir / "Rte_Controller_Test.c", test_c],
                include_dirs=[inc_dir],
            )

    @unittest.skipIf(_find_c_compiler() is None, "No C99 compiler (cc/gcc/clang) found in PATH")
    def test_multi_instantiation_and_indirect_api_c99(self):
        """Compile and run a multi-instantiation SWC with two independent TestDouble contexts + indirect port."""
        ws, pkgs, platform = _make_platform_workspace()

        sr_if = ar_element.SenderReceiverInterface("Sensor_I")
        de_val = sr_if.create_data_element("Val", type_ref=platform["uint16"].ref())
        pkgs["iface"].append(sr_if)

        swc = ar_element.ApplicationSoftwareComponentType("FilterSwc")
        swc.create_require_port(
            "Ch0",
            sr_if,
            com_spec=ar_element.NonqueuedReceiverComSpec(
                data_element_ref=de_val.ref(), init_value=ar_element.NumericalValueSpecification(value=7)
            ),
        )
        p_out = swc.create_provide_port("Out", sr_if)
        pkgs["swc"].append(swc)

        ib = swc.create_internal_behavior(supports_multiple_instantiation=True)
        ib.create_port_api_options("Ch0", indirect_api=True)
        pim = ar_element.VariableDataPrototype("Offset", type_ref=platform["uint16"].ref())
        pim.parent = ib
        ib.ar_typed_per_instance_memory.append(pim)
        ib.create_runnable(
            "Run",
            data_send_point=[
                ar_element.VariableAccess(
                    "va_out",
                    ar_element.AutosarVariableRef(
                        ar_variable_iref=ar_element.VariableInAtomicSWCTypeInstanceRef(p_out.ref(), de_val.ref())
                    ),
                )
            ],
        )

        with tempfile.TemporaryDirectory() as tmp:
            work_dir = Path(tmp)
            inc_dir = work_dir / "include"
            config = ar_gen.GeneratorConfig.standalone(generate_test_doubles=True)
            ar_gen.ContractPhaseGenerator(ws, swc, config=config).generate(str(inc_dir))

            swc_c = work_dir / "FilterSwc.c"
            swc_c.write_text(
                r"""
#include "Rte_FilterSwc.h"

void Run(Rte_Instance self)
{
    uint16 raw = 0U;
    Rte_PortHandle_Sensor_I_R h = Rte_Port_Ch0(self);
    (void)h->Read_Val(&raw);
    (void)Rte_Write_Out_Val(self, (uint16)(raw + (*Rte_Pim_Offset(self))));
}
""",
                encoding="utf-8",
            )

            test_c = work_dir / "test_filter.c"
            test_c.write_text(
                r"""
#include <assert.h>
#include "Rte_FilterSwc.h"
#include "Rte_FilterSwc_Test.h"

int main(void)
{
    Rte_Test_FilterSwc_Context ctx_a;
    Rte_Test_FilterSwc_Context ctx_b;
    Rte_Instance inst_a = Rte_Test_FilterSwc_Init(&ctx_a);
    Rte_Instance inst_b = Rte_Test_FilterSwc_Init(&ctx_b);

    /* Both contexts initialized with ARXML initValue 7 */
    assert(ctx_a.state.Ch0_Val.value == 7U);
    assert(ctx_b.state.Ch0_Val.value == 7U);

    /* Configure independent inputs & PIM offsets */
    Rte_Test_FilterSwc_Set_Ch0_Val(&ctx_a, 10U);
    *Rte_Test_FilterSwc_GetPim_Offset(&ctx_a) = 5U;

    Rte_Test_FilterSwc_Set_Ch0_Val(&ctx_b, 100U);
    *Rte_Test_FilterSwc_GetPim_Offset(&ctx_b) = 20U;

    /* Run instance A */
    Rte_Test_FilterSwc_Select(&ctx_a);
    Run(inst_a);
    assert(Rte_Test_FilterSwc_Get_Out_Val(&ctx_a) == 15U);
    assert(Rte_Test_FilterSwc_GetWriteCount_Out_Val(&ctx_a) == 1UL);
    assert(Rte_Test_FilterSwc_GetWriteCount_Out_Val(&ctx_b) == 0UL);

    /* Run instance B */
    Rte_Test_FilterSwc_Select(&ctx_b);
    Run(inst_b);
    assert(Rte_Test_FilterSwc_Get_Out_Val(&ctx_b) == 120U);
    assert(Rte_Test_FilterSwc_Get_Out_Val(&ctx_a) == 15U);

    return 0;
}
""",
                encoding="utf-8",
            )

            _compile_and_run_c99(
                work_dir,
                sources=[swc_c, inc_dir / "Rte_FilterSwc_Test.c", test_c],
                include_dirs=[inc_dir],
            )


if __name__ == "__main__":
    unittest.main()
