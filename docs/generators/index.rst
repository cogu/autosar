Code Generators
===============

The ``autosar.generator`` package generates portable ISO C99 header files from resolved
:doc:`../concepts/semantic_model` objects using `cfile <https://github.com/cogu/cfile>`_. Because
the generators operate on ``autosar.model`` rather than raw ARXML files on disk, you can generate
headers directly from an in-memory :class:`~autosar.xml.Workspace`—or even **without any XML at
all** using standalone ``ImplementationModel`` builders.

Architecture Overview
---------------------

.. code-block:: text

    autosar.xml.Workspace   (optional — or programmatic standalone ImplementationModel)
            │
            ▼
    autosar.model
      ├── ImplementationModel   (resolved data types & dependency graph)
      └── ComponentModel        (resolved SWC ports, runnables, constants, APIs)
            │
            ▼
    autosar.generator  (powered by cfile)
      ├── ContractPhaseGenerator  ──► Full SWC contract-phase header bundle
      ├── TestDoubleGenerator     ──► Pure-C99 RTE unit-test double (Rte_<SWC>_Test.h/.c)
      ├── TypeGenerator           ──► Standalone Rte_Type.h / C99 type headers
      └── BaseHeaderGenerator     ──► Standalone Platform_Types.h, Std_Types.h, Rte.h

User-Facing vs. Internal Generators
-----------------------------------

Most projects interact with one of the three **user-facing** entry points below. The remaining
single-file generators are orchestrated automatically by ``ContractPhaseGenerator`` (and remain
exported in ``autosar.generator`` for advanced custom pipelines):

.. list-table::
   :header-rows: 1
   :widths: 28 18 54

   * - Generator Class
     - Audience
     - Purpose & Output
   * - :class:`~autosar.generator.ContractPhaseGenerator`
     - **User-facing**
     - High-level facade generating a complete AUTOSAR RTE contract-phase header bundle for one or
       more SWCs (:doc:`contract_phase`).
   * - :class:`~autosar.generator.TestDoubleGenerator`
     - **User-facing**
     - Generates portable, framework-agnostic ISO C99 RTE test doubles (``Rte_<SWC>_Test.h`` and
       ``Rte_<SWC>_Test.c``) with ARXML scalar/composite init values, spies, stubs, queued FIFOs,
       and mode transitions (:doc:`test_double`).
   * - :class:`~autosar.generator.TypeGenerator`
     - **User-facing (standalone)**
     - Generates ``Rte_Type.h`` (or any C99 typedef header) directly from an
       ``ImplementationModel``—works with an ARXML ``Workspace`` **or** XML-free standalone mode
       (:doc:`type_generator`).
   * - :class:`~autosar.generator.BaseHeaderGenerator`
     - **User-facing (standalone)**
     - Generates standard AUTOSAR base headers (``Platform_Types.h``, ``Std_Types.h``,
       ``ComStack_Types.h``, ``Rte.h``) configured via ``GeneratorConfig`` and ``PlatformProfile``.
   * - :class:`~autosar.generator.AppTypeGenerator`
     - Specialized
     - Emits per-SWC ``Rte_<SWC>_Type.h`` (enum literals, bitfield masks, limits, invalid values,
       mode constants, optional-member macros).
   * - :class:`~autosar.generator.AppHeaderGenerator`
     - Specialized
     - Emits per-SWC ``Rte_<SWC>.h`` (``Rte_InitValue_*``, ``RTE_E_*``, ``Rte_CDS_<SWC>``,
       contract-phase API prototypes & macros, runnable prototypes).
   * - :class:`~autosar.generator.DataHandleGenerator`
     - Specialized
     - Emits ``Rte_DataHandleType.h`` (``Rte_DE_*`` / ``Rte_DES_*`` implicit data handle structs).
   * - :class:`~autosar.generator.MemMapGenerator`
     - Specialized
     - Emits empty stub ``Rte_MemMap.h`` and ``<SWC>_MemMap.h`` headers for standalone builds.

.. toctree::
   :maxdepth: 2

   type_generator
   contract_phase
   test_double
