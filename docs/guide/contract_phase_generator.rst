Contract-Phase RTE Generator
============================

``autosar.generator`` generates standard ISO C99 AUTOSAR SWC RTE contract-phase header files
directly from an in-memory ``autosar.xml.Workspace`` — no intermediate ARXML files are required.

This lets you develop, unit-test, and compile your SWC C sources with GCC, Clang, or MSVC using
CMake right alongside your Python AUTOSAR model.

Quick Start with ``ContractPhaseGenerator``
-------------------------------------------

``ContractPhaseGenerator`` is the high-level facade that orchestrates all headers for one or more
``AtomicSoftwareComponentType`` objects:

.. literalinclude:: ../../examples/demo_system/contract_phase/generate_headers.py
   :language: python
   :start-at: def main()
   :end-before: if __name__

Standalone vs. Vendor BSW Mode (``GeneratorConfig``)
----------------------------------------------------

``GeneratorConfig`` controls which headers are generated and how C code is formatted:

* **Standalone mode** (``GeneratorConfig.standalone()``): Generates self-contained
  ``Platform_Types.h``, ``Std_Types.h``, ``ComStack_Types.h``, and ``Rte.h`` alongside the
  contract-phase headers so your SWCs compile out of the box with any C99 compiler.
* **Vendor BSW mode** (``GeneratorConfig.vendor_bsw()``): Skips all base headers so your build
  picks up vendor-provided ``Platform_Types.h`` / ``Std_Types.h`` / ``Rte.h`` headers instead.

Key ``GeneratorConfig`` options:

.. list-table::
   :header-rows: 1
   :widths: 30 15 55

   * - Option
     - Default
     - Description
   * - ``style``
     - ``cfile.StyleOptions()``
     - C formatting style passed to ``cfile.Writer`` (braces, indentation, pointer alignment).
   * - ``platform``
     - ``PlatformProfile()``
     - Target ``CpuType``, ``CpuBitOrder``, and ``CpuByteOrder`` emitted in ``Platform_Types.h``.
   * - ``generate_platform_types``
     - ``False``
     - Emit ``Platform_Types.h`` (``True`` in ``standalone()``).
   * - ``generate_std_types``
     - ``False``
     - Emit ``Std_Types.h`` (``True`` in ``standalone()``).
   * - ``generate_comstack_types``
     - ``False``
     - Emit ``ComStack_Types.h`` (``True`` in ``standalone()``).
   * - ``generate_rte_header``
     - ``True``
     - Emit ``Rte.h`` (``False`` in ``vendor_bsw()``).
   * - ``use_memmap``
     - ``False``
     - Wrap generated declarations in ``<SWC>_MemMap.h`` / ``Rte_MemMap.h`` section guards.
   * - ``generate_memmap_stubs``
     - ``False``
     - Emit empty stub ``Rte_MemMap.h`` and ``<SWC>_MemMap.h`` files for standalone compilation.
   * - ``emit_impl_type_limits``
     - ``False``
     - Opt-in convenience flag: emit ``<Type>_LowerLimit`` / ``<Type>_UpperLimit`` macros in
       ``Rte_<SWC>_Type.h`` for non-platform ``ImplementationDataType``s with a ``DataConstraint``
       (strict AUTOSAR ``[SWS_Rte_05051]`` / ``[SWS_Rte_05052]`` emits them only for
       ``ApplicationPrimitiveDataType``).

Customizing ``PlatformProfile``:

.. code-block:: python

    import autosar.generator as ar_gen

    profile = ar_gen.PlatformProfile(
        cpu_type=ar_gen.CpuType.CPU_TYPE_32,
        cpu_bit_order=ar_gen.CpuBitOrder.LSB_FIRST,
        cpu_byte_order=ar_gen.CpuByteOrder.LOW_BYTE_FIRST,
    )
    config = ar_gen.GeneratorConfig.standalone(
        platform=profile,
        emit_impl_type_limits=True,
    )

Generated Header Bundle
-----------------------

``ContractPhaseGenerator.generate(dest_dir)`` produces:

1. **Optional Base Headers** (``BaseHeaderGenerator``):

   * ``Platform_Types.h`` (backed by C99 ``<stdint.h>`` and ``<stdbool.h>``)
   * ``Std_Types.h`` (``Std_ReturnType``, ``Std_VersionInfoType``, ``E_OK`` / ``E_NOT_OK``)
   * ``ComStack_Types.h``
   * ``Rte.h`` (``RTE_E_OK``, ``RTE_E_INVALID``, ``RTE_E_LIMIT``, ``RTE_E_TIMEOUT``, etc.)

2. **``Rte_Type.h``** (``TypeGenerator``):
   Shared C ``typedef`` definitions in topological dependency order (scalar ``VALUE``/``TYPE_REFERENCE``,
   multi-dimensional arrays, structs, unions, qualified pointers, forward-declared recursive
   structs, ``typeEmitter`` ``#include`` directives, and ``Rte_Cs_TransactionHandleType``).
3. **``Rte_DataHandleType.h``** (``DataHandleGenerator``):
   Data-handle struct definitions for implicit Sender/Receiver accesses (``Rte_DE_*``).
4. **``Rte_<SWC>_Type.h``** (``AppTypeGenerator``):
   Per-SWC ``SymbolProps`` remaps, ``TEXTTABLE`` enum literals, ``BITFIELD_TEXTTABLE`` masks,
   range ``_LowerLimit`` / ``_UpperLimit`` macros, ``InvalidValue_*`` macros, ``RTE_MODE_*`` /
   ``RTE_TRANSITION_*`` macros, and optional-member ``Rte_IsAvailable_*`` / ``Rte_SetAvailable_*``
   helpers.
5. **``Rte_<SWC>.h``** (``AppHeaderGenerator``):
   Per-SWC application header with multiple-inclusion guard (``[SWS_Rte_01006]``),
   ``Rte_InitValue_*`` and ``RTE_E_*`` macros, ``Rte_CDS_<SWC>`` and ``Rte_Instance``,
   single- and multi-instantiation RTE API prototypes and ``RTE_RUNNABLEAPI_<rn>``-scoped
   macros, ``PortAPIOption`` support (``enableTakeAddress``, ``indirectAPI``, ``portArgValues``,
   ``transformerErrorHandling``), and runnable declarations.
6. **Optional MemMap Stubs** (``MemMapGenerator``):
   ``Rte_MemMap.h`` and ``<SWC>_MemMap.h`` when ``generate_memmap_stubs=True``.

Compiling SWCs with CMake
-------------------------

See ``examples/demo_system/contract_phase/`` for a complete buildable C99 library pairing
generated headers in ``include/`` with hand-written SWC implementations in ``src/``:

.. literalinclude:: ../../examples/demo_system/contract_phase/CMakeLists.txt
   :language: cmake

Build with CMake from the repository root:

.. code-block:: bash

    cmake -S examples/demo_system/contract_phase -B build/demo_system
    cmake --build build/demo_system
