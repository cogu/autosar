RTE Test Double Generator (``TestDoubleGenerator``)
===================================================

:class:`~autosar.generator.TestDoubleGenerator` generates portable, test-framework-agnostic ISO C99
RTE test double files (``Rte_<SWC>_Test.h`` and ``Rte_<SWC>_Test.c``) that implement every
contract-phase RTE API declared in ``Rte_<SWC>.h``.

This lets you compile, link, and unit-test unmodified SWC C sources natively with GCC, Clang, or
MSVC in milliseconds—using **Unity**, **CppUTest**, **CMocka**, **GoogleTest**, **Catch2**, or
plain ``<assert.h>``—with full support for both scalar and composite ARXML ``initValue`` elements.

Quick Start
-----------

Enable ``generate_test_doubles=True`` on :class:`~autosar.generator.GeneratorConfig` (or invoke
:class:`~autosar.generator.TestDoubleGenerator` directly):

.. code-block:: python

    import autosar.generator as ar_gen

    config = ar_gen.GeneratorConfig.standalone(
        emit_impl_type_limits=True,
        generate_test_doubles=True,  # emits Rte_<SWC>_Test.h and Rte_<SWC>_Test.c
    )
    ar_gen.ContractPhaseGenerator(workspace, swc, config=config).generate("out/include")

Or standalone from an existing :class:`~autosar.model.ComponentModel`:

.. code-block:: python

    import autosar.generator as ar_gen
    from autosar.model import ComponentModel

    comp = ComponentModel.from_xml(workspace, swc)
    ar_gen.TestDoubleGenerator(comp, config=config).write_files("out/test_double")

Hybrid State + Helper API
-------------------------

``Rte_<SWC>_Test.h`` exposes both a public ``Rte_Test_<SWC>_State`` struct (convenient for
inspecting or mutating nested struct fields and debugger watches) and ergonomic
``Rte_Test_<SWC>_*`` stub/spy helper functions:

* **Lifecycle & ARXML Defaults:** ``Rte_Test_<SWC>_Reset()`` clears all counters, queues, flags,
  and callbacks, initializes every scalar and composite (struct/array/string) port, IRV, and
  parameter to its evaluated ARXML ``initValue``, and sets every mode port to its ARXML
  ``initialMode``.
* **Non-Queued Sender/Receiver ("last is best"):** ``Set_<Port>_<DE>()``, ``Get_<Port>_<DE>()``,
  ``GetReadCount_*()``, ``GetWriteCount_*()``, ``IsInvalidated_*()``, ``SetStatus_*()`` (fault
  injection such as ``RTE_E_INVALID``), ``SetFeedbackStatus_*()``, and ``SetOnWriteCallback_*()``.
* **Queued Sender/Receiver (Fake FIFO):** Ring buffer sized from ARXML ``queueLength`` with
  ``Push_<Port>_<DE>()``, ``Pop_<Port>_<DE>()``, ``QueueCount_*()``, ``RTE_E_NO_DATA``,
  ``RTE_E_LIMIT``, and ``RTE_E_LOST_DATA``.
* **Mode Switch Ports & Mode Transitions:** ``SetMode_<Port>_<MG>()`` (for directly setting a mode
  before calling runnables manually), ``GetMode_*()``, ``GetPreviousMode_*()``, ``GetSwitchCount_*()``,
  and ``TransitionMode_<Port>_<MG>(newMode)`` (generated when ``SwcModeSwitchEvent`` definitions
  exist on the port, executing ``ON_EXIT`` -> ``RTE_TRANSITION_*`` -> ``ON_TRANSITION`` ->
  ``ON_ENTRY``).
* **Client/Server Operations:** ``SetStatus_<Port>_<Op>()``, ``GetCallCount_*()``,
  ``GetIn_<Port>_<Op>_<arg>()`` (for ``IN`` and ``INOUT`` arguments), ``SetOut_<Port>_<Op>_<arg>()``
  (for ``OUT`` and ``INOUT`` arguments), and ``SetCallback_<Port>_<Op>(cb)`` for dynamic fakes or
  forwarding into CMocka / GoogleMock.
* **Parameters, PIMs, IRVs, Triggers, Exclusive Areas:** ``SetPrm_*`` / ``SetCData_*``,
  ``GetPim_*``, ``SetIrv_*`` / ``GetIrv_*``, ``GetTriggerCount_*`` / ``SetCallback_*``, and
  ``Rte_Test_<SWC>_AreExclusiveAreasBalanced()`` to catch leaked ``Rte_Enter`` / ``Rte_Exit`` locks.

Example C99 Unit Test
---------------------

.. code-block:: c

    #include <assert.h>
    #include "Rte_VehicleMonitor.h"
    #include "Rte_VehicleMonitor_Test.h"

    int main(void)
    {
        /* Loads ARXML initValues and STARTUP initial mode */
        Rte_Test_VehicleMonitor_Reset();
        VehicleMonitor_Init();

        /* Enter RUN mode and inject overspeed inputs */
        Rte_Test_VehicleMonitor_SetMode_EcuM_CurrentMode_currentMode(RTE_MODE_EcuM_Mode_RUN);
        Rte_Test_VehicleMonitor_Set_EngineSpeed_EngineSpeed(3200U);
        Rte_Test_VehicleMonitor_Set_VehicleSpeed_VehicleSpeed(200U);
        Rte_Test_VehicleMonitor_SetPrm_MonitorConfig_OverSpeedThreshold(120U);
        Rte_Test_VehicleMonitor_SetOut_FreeRunningTimer_GetTime_value(500UL);

        /* Execute unmodified SWC runnable */
        VehicleMonitor_Run();

        /* Assert via Spy getters */
        assert(Rte_Test_VehicleMonitor_GetWriteCount_OverSpeedWarning_WarningState() == 1UL);
        assert(Rte_Test_VehicleMonitor_Get_OverSpeedWarning_WarningState() == InactiveActive_Active);
        assert(Rte_Test_VehicleMonitor_Get_VehicleStatus_Status()->vehicleSpeed == 200U);
        return 0;
    }

Compile and run with any C99 compiler:

.. code-block:: bash

    cc -std=c99 -Wall -Wextra -Werror -pedantic -Iout/include \
        src/VehicleMonitor.c out/include/Rte_VehicleMonitor_Test.c \
        test_vehicle_monitor.c -o test_vehicle_monitor && ./test_vehicle_monitor

Multi-Instantiation SWCs
------------------------

For SWCs with ``supports_multiple_instantiation=True``, ``TestDoubleGenerator`` emits a
per-instance ``Rte_Test_<SWC>_Context`` struct (holding both ``Rte_CDS_<SWC>`` and
``Rte_Test_<SWC>_State``) along with ``Rte_Test_<SWC>_Init(&ctx)`` (returning an ``Rte_Instance``),
``Rte_Test_<SWC>_Select(&ctx)``, and ``Rte_Test_<SWC>_Reset(&ctx)`` so tests can exercise multiple
independent SWC instances side by side.
