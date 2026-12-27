Type Generator (``TypeGenerator``)
==================================

:class:`~autosar.generator.TypeGenerator` generates ISO C99 ``typedef`` headers (``Rte_Type.h``)
from an :class:`~autosar.model.ImplementationModel`, automatically resolving topological dependency
order, forward-declared recursive structs, multi-dimensional arrays, qualified pointers, and
external ``typeEmitter`` ``#include`` directives.

Unlike ``ContractPhaseGenerator``, ``TypeGenerator`` does not require an SWC or internal behavior—it
can be used standalone either from an ARXML ``Workspace`` or completely XML-free.

Generating Types from an ARXML ``Workspace``
--------------------------------------------

Populate an ``ImplementationModel`` from one or more ``ImplementationDataType`` elements in a
``Workspace``, then call ``write_type_header(dest_dir)`` or ``write_type_header_str()``:

.. code-block:: python

    import autosar.generator as ar_gen
    from autosar.model import ImplementationModel

    impl_model = ImplementationModel(workspace)
    impl_model.create_from_ref("/DataTypes/ImplementationDataTypes/VehicleStatus_T")

    gen = ar_gen.TypeGenerator(impl_model)
    header_text = gen.write_type_header_str()
    gen.write_type_header("out/include")  # writes out/include/Rte_Type.h

See ``examples/generator/data_types/`` (``gen_type_defs_scalar.py``, ``gen_type_defs_array.py``,
and ``gen_type_defs_record.py``) for complete runnable examples.

XML-Free Standalone C99 Type Generation
---------------------------------------

Downstream tools (such as ``py-apx`` or custom C code generators) can use ``TypeGenerator`` without
creating an ``autosar.xml.Workspace`` at all by building types directly on
``ImplementationModel.standalone(...)``:

.. code-block:: python

    import cfile
    import autosar.generator as ar_gen
    from autosar.model import ImplementationModel

    # Pre-register C99 <stdint.h> / <stdbool.h> / char base types
    # (or pass base_types="autosar" for Platform_Types.h base types)
    impl = ImplementationModel.standalone(base_types="c99")

    impl.create_scalar_type("VehicleSpeed_t", "uint16_t")
    coord_t = impl.create_record_type("Coord2D_t", [("X", "int16_t"), ("Y", "int16_t")])
    impl.create_record_type("VehiclePosition_t", [("Coord", coord_t), ("Heading", "uint16_t")])
    impl.create_array_type("VinPrefix_t", "char", 8, size_symbols="VIN_PREFIX_LEN + 1u")

    style = cfile.StyleOptions(break_before_braces=cfile.BreakBeforeBraces.ALLMAN)
    gen = ar_gen.TypeGenerator(impl, style=style)
    print(gen.write_type_header_str())

Key Features
------------

* **Topological dependency ordering:** Nested structs, arrays, pointers, and ``TYPE_REFERENCE``
  chains are emitted in valid C declaration order automatically.
* **Symbolic array bounds:** ``size_symbols`` on ``ArrayType`` elements emit symbolic C expressions
  (such as ``char VinPrefix_t[VIN_PREFIX_LEN + 1u];``) instead of hardcoded integer literals.
* **External ``typeEmitter`` headers:** Types whose ``typeEmitter`` ends with ``.h`` (such as
  ``Platform_Types.h``) emit ``#include "<header>"`` and suppress duplicate local ``typedef``
  declarations per ``[SWS_Rte_03894]`` and ``[SWS_Rte_04632]``.
* **Custom C formatting:** Pass a ``cfile.StyleOptions`` instance directly (or via
  ``GeneratorConfig(style=...)``) to control indentation, brace placement, and pointer alignment.

Pairing with ``BaseHeaderGenerator``
------------------------------------

If you need standalone AUTOSAR base headers (``Platform_Types.h``, ``Std_Types.h``,
``ComStack_Types.h``, ``Rte.h``) alongside ``Rte_Type.h``, pair ``TypeGenerator`` with
:class:`~autosar.generator.BaseHeaderGenerator`:

.. code-block:: python

    import autosar.generator as ar_gen

    config = ar_gen.GeneratorConfig.standalone()
    ar_gen.BaseHeaderGenerator(config).generate("out/include")
    ar_gen.TypeGenerator(impl_model, config=config).write_type_header("out/include")
