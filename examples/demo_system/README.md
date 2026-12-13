# Demo System Example

Demonstrates the template-based AUTOSAR modeling methodology and two end-to-end workflows powered by the **same shared Python model**:

1. **Use Case 1 — ARXML Export (`arxml_export/`)**: Generate AUTOSAR `.arxml` files from templates to hand over to a commercial AUTOSAR toolchain (e.g., Vector DaVinci Developer / Configurator).
2. **Use Case 2 — Direct RTE Contract Phase (`contract_phase/`)**: Skip ARXML completely — go straight from the in-memory `autosar.xml.Workspace` through `autosar.model` and `ContractPhaseGenerator` into standard C99 RTE contract-phase headers, paired with hand-written compilable SWC C sources and a CMake build.

## Directory Layout

```text
examples/demo_system/
├── model/                 # Shared Python template model (single source of truth)
│   ├── factory.py         # Reusable ElementTemplate factory classes
│   ├── platform.py        # Complete AUTOSAR Platform_Types (Platform_Types.h)
│   ├── datatype.py        # Enums, range/invalid scalars, structs
│   ├── constants.py       # Init value ConstantSpecifications (scalar & record)
│   ├── mode.py            # EcuM_Mode ModeDeclarationGroup
│   ├── portinterface.py   # ModeSwitch, ClientServer, SenderReceiver, Parameter interfaces
│   ├── ports.py           # Reusable PortTemplate and SignalTemplate definitions
│   ├── component.py       # TimerComponent, VehicleMonitor, CompositionComponent
│   └── workspace.py       # Shared namespace & behavior-settings builder
├── arxml_export/          # Use Case 1: Template model -> ARXML files (output/)
└── contract_phase/        # Use Case 2: Template model -> C headers (include/) + SWC C sources (src/) + CMake
```

## Modeled System

The demo system consists of two atomic SWCs wired together inside `CompositionComponent`:

* **`TimerComponent`**: Provides a Client/Server `FreeRunningTimer` port (`GetTime`, `IsTimerElapsed` with application error `E_NOT_INITIALIZED`) backed by an `InitEvent`, a 10 ms `TimingEvent`, and `OperationInvokedEvent`s.
* **`VehicleMonitor`**: Reads `EngineSpeed` and `VehicleSpeed` via explicit S/R (`Rte_Read_*`) while in `EcuM_CurrentMode == RUN`, calls `FreeRunningTimer` synchronously (`Rte_Call_*`), reads the calibration parameter `MonitorConfig/OverSpeedThreshold` (`Rte_Prm_*`), and publishes `OverSpeedWarning` (enum) and `VehicleStatus` (struct) via explicit S/R (`Rte_Write_*`).

## Why Template Objects?

Template objects act like recipes for AUTOSAR elements without hard-coding package paths. Their dependency graph ensures `workspace.apply(component.CompositionComponent)` automatically creates every referenced data type, constant, mode group, port interface, and child SWC in dependency order—with zero duplicate or unused elements.

* **Platform types (`model/platform.py`)** are applied explicitly via `platform.apply_all(workspace)` so all standard AUTOSAR `Platform_Types.h` types are present in exported ARXML packages even if unreferenced.
* **User types (`model/datatype.py`)** use `category="TYPE_REFERENCE"` referencing `platform.ImplementationTypes.*` per `[SWS_Rte_06711]`, ensuring seamless compatibility with both commercial toolchains and `autosar.generator`.
