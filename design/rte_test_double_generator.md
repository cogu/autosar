# Design Specification: Pure-C99 RTE Test Double Generator (`TestDoubleGenerator`)

**Status:** Approved Design  
**Target:** `v0.5.16` (`autosar.generator`)

---

## 1. Motivation & Goals

The AUTOSAR Classic RTE contract phase (`Rte_<SWC>.h`, `Rte_<SWC>_Type.h`, `Rte_Type.h`, `Rte_DataHandleType.h`) is designed to **compile** a Software Component (SWC) in isolation, not to **link and execute** it in a unit test:

1. **No RTE implementation:** All `Rte_Read_*`, `Rte_Write_*`, `Rte_Call_*`, `Rte_Prm_*`, etc. symbols are declared as `extern` prototypes (or function pointers in `Rte_CDS_<SWC>`), leaving the linker with unresolved references.
2. **Missing composite `initValue`s:** Per `[SWS_Rte_05078]`, contract-phase headers only emit `#define Rte_InitValue_<Port>_<DE>` for *primitive* (scalar) data elements. Initial values for structs, arrays, and strings are completely absent from the contract headers.
3. **Heavyweight enterprise workarounds:** Teams often end up maintaining slow, platform-locked toolchains or buying expensive commercial test-environment licenses just to compile and run fast SWC unit tests.

### Design Goals

- **Zero modification to SWC code:** The SWC `.c` file compiles verbatim against the standard contract-phase `Rte_<SWC>.h`.
- **Pure, portable C99 (and C++ compatible):** Generates standard C99 `.h`/`.c` files via `cfile` with `extern "C"` guards—compiles in milliseconds with `gcc`, `clang`, or `msvc` on Linux, macOS, and Windows.
- **Test-framework agnostic:** Zero dependency on any test runner. Works equally well with **Unity**, **CppUTest**, **CMocka**, **GoogleTest**, **Catch2**, **CuTest**, or plain `<assert.h>`.
- **ARXML-accurate defaults:** Uses `autosar.model.ComponentModel` and `autosar.model.evaluate_value()` so every scalar, boolean, enum, string, array, and nested struct port starts with its exact ARXML `initValue`.
- **Full observability & fault injection:** Lets tests inspect everything an SWC wrote, called, triggered, or switched—and inject arbitrary inputs, error return codes (`RTE_E_INVALID`, `RTE_E_LIMIT`, `RTE_E_TIMEOUT`, application errors), or dynamic callbacks.

---

## 2. Test Double Taxonomy (James W. Grenning / Gerard Meszaros)

In *Test-Driven Development for Embedded C*, James W. Grenning adopts Gerard Meszaros's **five** test double categories:

| Test Double | Purpose | Role in an AUTOSAR RTE Test Environment |
|---|---|---|
| **Dummy** | Satisfies a compiler/signature requirement; never actively used. | Empty `MemMap.h` stubs, unused `Rte_Instance` arguments, placeholder structs. |
| **Stub** | Supplies canned indirect *inputs* to the Code Under Test (CUT). | Configures what `Rte_Read`, `Rte_DRead`, `Rte_Prm`, `Rte_CData`, `Rte_Mode`, and `Rte_Call` return—including fault injection (`RTE_E_INVALID`, `RTE_E_MAX_AGE_EXCEEDED`, server error codes). |
| **Spy** | Records indirect *outputs* and call history from the CUT for later assertions. | Captures values written via `Rte_Write` / `Rte_Send`, call counts, arguments passed to `Rte_Call`, mode switches, triggers, and `Rte_Enter`/`Rte_Exit` lock balance. |
| **Fake** | Lightweight working implementation with real stateful behavior. | Ring-buffer FIFOs for queued `Rte_Send`/`Rte_Receive` (`queueLength`, `RTE_E_LIMIT`, `RTE_E_NO_DATA`), real RAM storage for `Rte_Pim` and `Rte_Irv*`, `Rte_IsUpdated` flags, and real ARXML initial values on `Reset()`. |
| **Mock** | Verifies strict expectations (exact call order/arguments), often failing immediately on mismatch. | Supported via **callback hooks** (e.g., forwarding `Rte_Call_*` or `Rte_Write_*` into CMocka `check_expected()` or a C++ GoogleMock object) without coupling the generator to a specific mocking framework. |

`TestDoubleGenerator` therefore produces a **Configurable Fake + Spy + Stub** with **optional callback hooks** for strict Mocking.

---

## 3. Architecture & Generated Files

`TestDoubleGenerator` generates two companion files per SWC alongside the existing contract-phase headers:

```text
generated/
├── Platform_Types.h          (existing - BaseHeaderGenerator)
├── Std_Types.h               (existing - BaseHeaderGenerator)
├── Rte.h                     (existing - BaseHeaderGenerator)
├── Rte_Type.h                (existing - TypeGenerator)
├── Rte_DataHandleType.h      (existing - DataHandleGenerator)
├── Rte_<SWC>_Type.h          (existing - AppTypeGenerator)
├── Rte_<SWC>.h               (existing - AppHeaderGenerator)
├── Rte_<SWC>_Test.h          (NEW - Test Double control/spy/stub API)
└── Rte_<SWC>_Test.c          (NEW - Concrete RTE implementations + ARXML init values)
```

### Compile & Link Seam

```text
               ┌────────────────────────┐
               │      Rte_<SWC>.h       │  (Standard AUTOSAR contract header)
               └──────────┬─────────────┘
                          │ #include
            ┌─────────────┴──────────────┐
            ▼                            ▼
  ┌───────────────────┐       ┌─────────────────────┐
  │    <SWC>.c        │       │   Rte_<SWC>_Test.c  │  (#define RTE_CORE)
  │ (Unmodified CUT)  │       │ Implements Rte_*(), │
  │ calls Rte_Read/   │       │ Rte_Inst_<SWC>,     │
  │ Rte_Write/etc.    │       │ ARXML init values   │
  └─────────┬─────────┘       └──────────┬──────────┘
            │                            │
            │        ┌───────────────────┘
            │        │ #include "Rte_<SWC>_Test.h"
            ▼        ▼
  ┌─────────────────────────────────────────┐
  │         test_<SWC>.c / .cpp             │
  │  (Unity / CppUTest / CMocka / GTest)    │
  │  1. Reset() -> loads ARXML init values  │
  │  2. Stub inputs / fault injection       │
  │  3. Call runnable(s)                    │
  │  4. Assert via Spy getters / counts     │
  └─────────────────────────────────────────┘
```

Because `Rte_<SWC>.h` already declares:
- **Single-instantiation SWCs:** Concrete function prototypes (`Rte_Read_<SWC>_<Port>_<DE>`, etc., plus `Rte_<API>_<Port>_<DE>` when `enable_take_address=True`) and `extern const Rte_Instance Rte_Inst_<SWC>;`.
- **Multi-instantiation SWCs:** `Rte_CDS_<SWC>` (holding function pointers, `Rte_DE_*` handles, and `Pim_*` pointers) and `Rte_Instance`.

`Rte_<SWC>_Test.c` defines `#define RTE_CORE` before `#include "Rte_<SWC>.h"` and provides the exact matching C definitions—zero preprocessor tricks or `#define` overrides required in the SWC.

---

## 4. C API Design (`Rte_<SWC>_Test.h`)

To illustrate the generated API, consider an example SWC `VehicleMonitor` with:
- Require port `VehicleSpeed` (data element `Value`: `uint16`, `initValue = 0`)
- Require port `NodeConfig` (data element `Config`: `NodeConfig_T` struct `{ boolean Enabled; Mode_T Mode; Name_T Name; }`, composite `initValue = { TRUE, RUN, "MainNode" }`)
- Provide port `WarningLamp` (data element `State`: `uint8`, `initValue = 0`)
- Provide port `DiagEvents` (data element `Event`: `uint16`, queued `queueLength = 4`)
- Client/Server require port `NvmBlock` (operation `WriteBlock(const uint8 *src, uint8 *status)`)
- ModeSwitch require port `EcuMode` (mode group `Mode`, `initialMode = STARTUP`)
- ExclusiveArea `StateLock`

### 4.1 Lifecycle & Reset

Every unit test starts cleanly in `setUp()` by calling:

```c
/* Single-instantiation SWC */
void Rte_Test_VehicleMonitor_Reset(void);
```

`Reset()` deterministically:
1. Initializes every port data element (both scalar **and** composite structs/arrays/strings) to its evaluated ARXML `initValue` (or all-zeros if no `initValue` is specified).
2. Resets every port's return status to `RTE_E_OK`.
3. Clears all call counters, queued FIFOs, `updated` / `invalidated` flags, and callback pointers.
4. Resets `ModeDeclarationGroup` ports to their ARXML `initialMode`, `CData`/`Prm` to their ARXML parameter defaults, `PIM`/`IRV` storage to their defaults (or zero), and ExclusiveArea lock depths to `0`.

For **multi-instantiation SWCs**, all state lives inside a per-instance context struct instead of globals:

```c
typedef struct Rte_Test_VehicleMonitor_Context_Tag Rte_Test_VehicleMonitor_Context;

Rte_Instance Rte_Test_VehicleMonitor_Init(Rte_Test_VehicleMonitor_Context *ctx);
void Rte_Test_VehicleMonitor_Reset(Rte_Test_VehicleMonitor_Context *ctx);
```

This allows a single test case to instantiate multiple independent SWC instances (`ctx_left`, `ctx_right`) side by side and verify there is no hidden shared state.

### 4.2 Hybrid State + Helper API

The generated header uses a **hybrid design**: a public `Rte_Test_<SWC>_State` struct (for direct inspection/debugging and tweaking nested struct fields) paired with ergonomic `Rte_Test_<SWC>_*` helper functions (which safely handle `memcpy` for arrays/structs, `updated` flag side-effects, and FIFO queue operations):

```c
/* --- Direct inspection / debugger-friendly state --- */
typedef struct {
    struct {
        uint16 value;
        Std_ReturnType status;
        uint32 read_count;
        boolean updated;
    } VehicleSpeed_Value;

    struct {
        NodeConfig_T value;
        Std_ReturnType status;
        uint32 read_count;
        boolean updated;
    } NodeConfig_Config;

    struct {
        uint8 value;
        Std_ReturnType status;
        uint32 write_count;
        uint32 invalidate_count;
        boolean invalidated;
    } WarningLamp_State;

    /* ... queues, C/S spies, modes, PIMs, IRVs, exclusive areas ... */
} Rte_Test_VehicleMonitor_State;

extern Rte_Test_VehicleMonitor_State Rte_Test_VehicleMonitor;

/* --- Ergonomic Stub / Spy helper functions --- */
void Rte_Test_VehicleMonitor_Reset(void);

/* Require port (Stub inputs + Read Spy) */
void Rte_Test_VehicleMonitor_Set_VehicleSpeed_Value(uint16 value);
void Rte_Test_VehicleMonitor_SetStatus_VehicleSpeed_Value(Std_ReturnType status);
uint32 Rte_Test_VehicleMonitor_GetReadCount_VehicleSpeed_Value(void);

void Rte_Test_VehicleMonitor_Set_NodeConfig_Config(const NodeConfig_T *value);

/* Provide port (Write Spy + Fault injection) */
uint8 Rte_Test_VehicleMonitor_Get_WarningLamp_State(void);
uint32 Rte_Test_VehicleMonitor_GetWriteCount_WarningLamp_State(void);
boolean Rte_Test_VehicleMonitor_IsInvalidated_WarningLamp_State(void);
void Rte_Test_VehicleMonitor_SetStatus_WarningLamp_State(Std_ReturnType status);
```

### 4.3 Per-Feature Behavior Specification

#### 1. Non-Queued Sender/Receiver (`Rte_Read`, `Rte_DRead`, `Rte_Write`, `Rte_Invalidate`, `Rte_IsUpdated`, `Rte_Feedback`)

Non-queued ports follow automotive **"last is best"** signal semantics—only the latest value is stored alongside call counters and status flags:

| RTE API | Generated Behavior in `Rte_<SWC>_Test.c` |
|---|---|
| `Rte_Read_<P>_<DE>(data)` | Increments `read_count`; clears `updated = FALSE`; copies stored value into `*data` (or `memcpy` for arrays/structs); returns configured `status` (default `RTE_E_OK`). |
| `Rte_DRead_<P>_<DE>()` | Increments `read_count`; clears `updated = FALSE`; returns stored scalar value. |
| `Rte_Write_<P>_<DE>(data)` | Increments `write_count`; clears `invalidated = FALSE`; overwrites stored `value` with `data` ("last is best"); invokes optional `on_write` callback; returns configured `status`. |
| `Rte_Invalidate_<P>_<DE>()` | Increments `invalidate_count`; sets `invalidated = TRUE`; returns configured `status`. |
| `Rte_IsUpdated_<P>_<DE>()` | Returns `updated` (`TRUE` after test calls `Set_*`, cleared on `Rte_Read`/`Rte_DRead`). |
| `Rte_Feedback_<P>_<DE>()` | Returns configurable `feedback_status` (default `RTE_E_TRANSMIT_ACK`). |

> **Composite Init Values:** For structs and arrays, `Rte_<SWC>_Test.c` emits a `static const <Type> Rte_Test_Init_<P>_<DE> = { ... };` generated from `evaluate_value()` (handling nested structs, multi-dimensional arrays, C strings for char arrays, booleans as `TRUE`/`FALSE`, and AUTOSAR literal suffixes). `Reset()` copies it into the active port state via `memcpy`.

#### 2. Implicit Sender/Receiver (`Rte_IRead`, `Rte_IWrite`, `Rte_IWriteRef`, `Rte_IInvalidate`, `Rte_IStatus`)

- `Rte_<SWC>_Test.c` allocates real `Rte_DE_<T>` / `Rte_DES_<T>` structs initialized to ARXML `initValue` and binds their pointers inside `Rte_CDS_<SWC>` (and `Rte_Inst_<SWC>`).
- `Set_<P>_<DE>(val)` updates the backing `Rte_DE` buffer(s) automatically so tests use the same API regardless of whether a runnable uses explicit `Rte_Read` or implicit `Rte_IRead`.
- For `Rte_IWrite` / `Rte_IWriteRef`, the SWC writes directly to the `Rte_DE` buffer; `Get_<P>_<DE>()` reads it seamlessly, and `Rte_IWrite` increments `write_count`.

#### 3. Queued Sender/Receiver (`Rte_Send`, `Rte_Receive`) — *Fake FIFO*

- Backed by a fixed-size ring buffer sized from ARXML `queueLength` (defaulting to a configurable size such as `8` if unspecified).
- **Require port (`Rte_Receive`):**
  - Test pushes inputs with `Rte_Test_<SWC>_Push_<P>_<DE>(val)`.
  - `Rte_Receive` pops FIFO in order; returns `RTE_E_NO_DATA` if empty, `RTE_E_LOST_DATA` once if an overflow occurred, or `RTE_E_OK`.
- **Provide port (`Rte_Send`):**
  - `Rte_Send` pushes into the FIFO; returns `RTE_E_LIMIT` when full (matching AUTOSAR semantics).
  - Test inspects with `QueueCount_<P>_<DE>()` and `Pop_<P>_<DE>(&out)` (or `Peek_<P>_<DE>(index)`).

#### 4. Client/Server Operations (`Rte_Call`, `Rte_Result`) — *Stub + Spy + Mock Hook*

For each required C/S operation (e.g., `NvmBlock_WriteBlock(const uint8 *src, uint8 *status)`):

```c
/* Callback typedef matching the exact RTE signature (for dynamic fakes or C++/CMocka mocks) */
typedef Std_ReturnType (*Rte_Test_VehicleMonitor_NvmBlock_WriteBlock_Cb)(
    const uint8 *src, uint8 *status);

/* Spy + Stub controls */
void Rte_Test_VehicleMonitor_SetStatus_NvmBlock_WriteBlock(Std_ReturnType status);
void Rte_Test_VehicleMonitor_SetOut_NvmBlock_WriteBlock(uint8 status_out);
void Rte_Test_VehicleMonitor_SetCallback_NvmBlock_WriteBlock(
    Rte_Test_VehicleMonitor_NvmBlock_WriteBlock_Cb cb);
uint32 Rte_Test_VehicleMonitor_GetCallCount_NvmBlock_WriteBlock(void);
const uint8 *Rte_Test_VehicleMonitor_GetLastArg_NvmBlock_WriteBlock_src(void);
```

Execution order inside generated `Rte_Call_VehicleMonitor_NvmBlock_WriteBlock(...)`:
1. Increment `call_count`.
2. Snapshot `IN` / `INOUT` arguments into the spy struct:
   - Scalars and known fixed-size AUTOSAR types (`RecordType`, `ArrayType`) are copied by value / `memcpy` (guarded against `NULL` pointers).
   - Opaque `PointerType` parameters (e.g., `const uint8 *`) store the raw pointer value to avoid out-of-bounds reads; tests requiring deep inspection of variable-length pointer payloads can register a callback hook.
3. If a custom callback is registered, invoke and return `callback(...)`.
4. Otherwise, write stubbed `OUT` / `INOUT` values to output pointers (when non-`NULL`) and return the stubbed `status` (default `RTE_E_OK`).

For **asynchronous** calls (`Rte_Call` + `Rte_Result`), `Rte_Call` records `IN`/`INOUT` arguments and marks a call pending; `Rte_Result` writes the stubbed `OUT`/`INOUT` values and returns the stubbed result (or `RTE_E_NO_DATA` when configured).

#### 5. Mode Switch (`Rte_Mode`, `Rte_Switch`, `Rte_SwitchAck`)

- Initialized to `RTE_MODE_<Group>_<initialMode>` on `Reset()`.
- Require port: `SetMode_<P>_<MG>(mode)` (supports setting `RTE_TRANSITION_<Group>` to test transition handling).
- Provide port: `Rte_Switch` updates `current_mode` and `last_requested_mode`, increments `switch_count`, and returns configurable `status`. `GetMode_<P>_<MG>()` and `GetSwitchCount_<P>_<MG>()` let tests assert mode transitions.

#### 6. Parameters (`Rte_Prm`, `Rte_CData`), PIMs (`Rte_Pim`), IRVs (`Rte_Irv*`), Triggers (`Rte_Trigger`), Exclusive Areas (`Rte_Enter`/`Rte_Exit`)

- **`Rte_Prm` / `Rte_CData`:** Initialized from ARXML `initValue` (scalar or composite); tests can override per test case with `SetPrm_*` / `SetCData_*`.
- **`Rte_Pim`:** Real RAM storage allocated in test state, returned by `Rte_Pim_*()`, zeroed on `Reset()`, directly inspectable via `GetPim_*()` or the public state struct.
- **`Rte_IrvRead` / `Rte_IrvWrite`:** Real RAM storage initialized from ARXML `initValue`, inspectable/settable via `GetIrv_*` / `SetIrv_*` so runnables can be tested individually *or* in sequence.
- **`Rte_Trigger`:** Increments `trigger_count` and invokes optional callback.
- **`Rte_Enter_<EA>` / `Rte_Exit_<EA>`:** Tracks `enter_count`, `exit_count`, `depth`, and `underflow` (exiting when `depth == 0`). Provides `Rte_Test_<SWC>_AreExclusiveAreasBalanced(void)` so a test's `tearDown()` automatically catches leaked critical sections.

---

## 5. Example Unit Test (Unity / Pure C99)

```c
#include "unity.h"
#include "Rte_VehicleMonitor.h"       /* Standard contract header (runnable prototypes + Rte_InitValue_*) */
#include "Rte_VehicleMonitor_Test.h"  /* Generated test double */

void setUp(void)
{
    /* Loads all scalar AND composite ARXML initValues, clears all counters & queues */
    Rte_Test_VehicleMonitor_Reset();
}

void tearDown(void)
{
    /* Catch any leaked Rte_Enter / Rte_Exit critical section automatically */
    TEST_ASSERT_TRUE(Rte_Test_VehicleMonitor_AreExclusiveAreasBalanced());
}

void test_overspeed_activates_warning_lamp_and_logs_event(void)
{
    /* Arrange: override only the input under test (NodeConfig already has ARXML composite initValue) */
    Rte_Test_VehicleMonitor_Set_VehicleSpeed_Value(140U * 64U);

    /* Act: execute the unmodified SWC runnable */
    VehicleMonitor_MainFunction();

    /* Assert: spy on provide port and queued FIFO */
    TEST_ASSERT_EQUAL_UINT32(1U, Rte_Test_VehicleMonitor_GetWriteCount_WarningLamp_State());
    TEST_ASSERT_EQUAL_UINT8(1U, Rte_Test_VehicleMonitor_Get_WarningLamp_State());

    TEST_ASSERT_EQUAL_UINT32(1U, Rte_Test_VehicleMonitor_QueueCount_DiagEvents_Event());
    uint16 event_id = 0U;
    TEST_ASSERT_TRUE(Rte_Test_VehicleMonitor_Pop_DiagEvents_Event(&event_id));
    TEST_ASSERT_EQUAL_UINT16(0x0101U, event_id);
}

void test_invalid_speed_signal_triggers_fallback(void)
{
    /* Arrange: fault injection via Stub status */
    Rte_Test_VehicleMonitor_SetStatus_VehicleSpeed_Value(RTE_E_INVALID);

    /* Act */
    VehicleMonitor_MainFunction();

    /* Assert */
    TEST_ASSERT_TRUE(Rte_Test_VehicleMonitor_IsInvalidated_WarningLamp_State());
}
```

Compile & run on Linux, macOS, or Windows in under a second:

```bash
cc -std=c99 -Wall -Wextra -Igenerated -Iunity \
    src/VehicleMonitor.c generated/Rte_VehicleMonitor_Test.c \
    tests/test_VehicleMonitor.c unity/unity.c -o test_VehicleMonitor \
    && ./test_VehicleMonitor
```

---

## 6. Python API

```python
from autosar.generator import ContractPhaseGenerator, GeneratorConfig, TestDoubleGenerator

# Option 1: Standalone companion generator
ContractPhaseGenerator(workspace, swc, config=config).generate("out/include")
TestDoubleGenerator(workspace, swc, config=config).generate("out/test_double")

# Option 2: Convenience flag on GeneratorConfig / ContractPhaseGenerator
config = GeneratorConfig(
    generate_base_headers=True,
    generate_memmap_stubs=True,
    generate_test_doubles=True,   # also emits Rte_<SWC>_Test.h + Rte_<SWC>_Test.c
)
ContractPhaseGenerator(workspace, swc, config=config).generate("out")
```

All C formatting reuses `cfile`, `autosar.model.ComponentModel`, and `autosar.model.evaluate_value()`, so there is zero duplicated ARXML parsing logic.

---

## 7. Phased Implementation Plan (`v0.5.16`)

| Phase | Scope |
|---|---|
| **Phase 1 — Core S/R & Lifecycle** | `TestDoubleGenerator` emitting `Rte_<SWC>_Test.h/.c` for single-instantiation SWCs: hybrid `Rte_Test_<SWC>_State` + helper functions, `Reset()` with scalar + composite ARXML `initValue`s (`evaluate_value()`), non-queued S/R (`Read`, `DRead`, `Write`, `Invalidate`, `IsUpdated`, `Feedback`), `enable_take_address` functions, and CMake C99 compile+execute tests. |
| **Phase 2 — Queued, Implicit, C/S, Modes, Behavior** | Queued FIFO (`Send`/`Receive`), implicit `Rte_DE_*` buffers (`IRead`/`IWrite`/`IWriteRef`), C/S (`Call`/`Result`, fixed-size deep copy / opaque pointer capture + callbacks), ModeSwitch, `Prm`/`CData`, `Pim`, `Irv`, `Trigger`, and `Enter`/`Exit` balance checks. |
| **Phase 3 — Multi-Instantiation & Indirect Ports** | `Rte_Test_<SWC>_Context` per-instance wiring of `Rte_CDS_<SWC>` function pointers, `Rte_PDS_*` indirect port handles, and multi-instance C99 unit tests. |
| **Phase 4 — Documentation & Examples** | End-to-end runnable C99 unit-test example under `examples/demo_system/` and user guide section in `docs/guide/`. |
