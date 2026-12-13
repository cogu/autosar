# Use Case 2: Direct RTE Contract Phase & CMake Build

Generates AUTOSAR RTE contract-phase C headers **directly** from the Python template [model/](../model/)—without generating or reading any `.arxml` files—and compiles real SWC implementations in [src/](src/) against those headers using CMake.

## Contents

* **[generate_headers.py](generate_headers.py)**: Builds the model workspace in memory and invokes `ContractPhaseGenerator` with `GeneratorConfig.standalone()` to generate all headers into [include/](include/).
* **[include/](include/)**: Checked-in generated headers (`Platform_Types.h`, `Std_Types.h`, `ComStack_Types.h`, `Rte.h`, `Rte_Type.h`, `Rte_DataHandleType.h`, `Rte_TimerComponent_Type.h`, `Rte_TimerComponent.h`, `Rte_VehicleMonitor_Type.h`, `Rte_VehicleMonitor.h`).
* **[src/](src/)**: Hand-written ISO C99 SWC implementations ([TimerComponent.c](src/TimerComponent.c) and [VehicleMonitor.c](src/VehicleMonitor.c)).
* **[CMakeLists.txt](CMakeLists.txt)**: Compiles the SWC translation units into the `demo_system_swcs` static library with strict C99 flags (`-Wall -Wextra -Werror -pedantic`).

## Why No `int main()`?

In the AUTOSAR RTE **contract phase**, SWCs are developed and compiled against their generated `Rte_<SWC>.h` headers before ECU integration (`Rte.c` and BSW modules do not exist yet). Building the SWCs as a CMake `STATIC` library (`libdemo_system_swcs.a`) compiles and type-checks every translation unit without requiring a `main()` entry point or dummy `Rte.c` stubs.

## Regenerating Headers & Building

From the repository root:

```bash
# 1. Regenerate contract-phase headers directly from the Python model
python examples/demo_system/contract_phase/generate_headers.py

# 2. Configure and build the SWC static library with CMake
cmake -S examples/demo_system/contract_phase -B examples/demo_system/contract_phase/build
cmake --build examples/demo_system/contract_phase/build
```
