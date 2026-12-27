Semantic Model (``autosar.model``)
==================================

Why Two Models? (``autosar.xml`` vs. ``autosar.model``)
-------------------------------------------------------

**Python AUTOSAR** intentionally separates its data representation into two distinct layers:

.. list-table::
   :header-rows: 1
   :widths: 22 39 39

   * - Aspect
     - ``autosar.xml`` (XML / Serialization Model)
     - ``autosar.model`` (Resolved Semantic Model)
   * - **Primary goal**
     - Faithful 1:1 representation of the AUTOSAR XSD schema for lossless ARXML reading and writing.
     - Validated, resolved in-memory object graph tailored for C code generators and downstream tools.
   * - **References**
     - Raw path strings / ``BaseRef`` objects that must be looked up in a ``Workspace``.
     - Direct Python object links (``TYPE_REFERENCE`` chains followed, ``DataTypeMappingSet`` decoded).
   * - **Values & Formulas**
     - Raw XML ``ValueSpecification``, ``CompuMethod``, ``Unit``, and ``DataConstraint`` elements.
     - Evaluated native Python values, exact rational scaling factors, value tables, and closed limits.
   * - **XML Dependency**
     - Tied to ARXML structure and schema revisions (``48``–``52``).
     - Can be populated from a ``Workspace`` **or** built programmatically without XML (standalone mode).

Consuming raw ``autosar.xml`` elements directly from a code generator or downstream converter
(such as ``py-apx``) requires repeatedly following references, resolving ``TYPE_REFERENCE`` chains,
decoding ``DataTypeMappingSet`` tables, evaluating ``CompuMethod`` formulas, and checking
structural invariants.

``autosar.model`` sits between ``autosar.xml`` and code generators to perform all of that
resolution and validation once.

Architecture Overview
---------------------

.. code-block:: text

    autosar.xml.Workspace  (raw ARXML packages & elements)
            │
            ▼
    autosar.model
      ├── ImplementationModel   (resolved data types & dependency graph)
      ├── ComponentModel        (resolved SWC ports, runnables, constants, APIs)
      └── value_evaluator       (C suffixes, CompuMethod conversion, DataConstr limits)
            │
            ├──► autosar.generator  (RTE contract-phase C99 headers)
            └──► Downstream tools   (e.g. py-apx AUTOSAR-to-APX conversion)

Resolving Data Types with ``ImplementationModel``
-------------------------------------------------

``ImplementationModel`` takes a ``Workspace`` and resolves ``ImplementationDataType`` elements
into a typed object graph cached by XML reference:

* ``BaseType``: Resolved ``SwBaseType`` carrying ``size``, ``encoding``
  (``BaseTypeEncoding``), ``native_declaration``, ``alignment``, and ``byte_order``.
* ``ScalarType``: Primitive ``VALUE`` ``ImplementationDataType`` backed by a ``BaseType``.
* ``RefType``: ``TYPE_REFERENCE`` alias with ``.target`` and ``.resolve()`` to follow reference
  chains to the underlying concrete ``ImplementationType``.
* ``ArrayType``: Fixed- or variable-size arrays, including multi-dimensional arrays,
  ``size_semantics``, ``size_handling``, ``impl_policy``, and ``element_type``.
* ``RecordType`` & ``UnionType``: Structured/union types with ordered ``RecordElement`` members
  (supporting ``is_optional`` and ``is_struct_with_optional_element``).
* ``PointerType``: ``DATA_REFERENCE`` pointer types with ``target_type``, ``const``, and
  ``additional_native_type_qualifier``.
* ``PimType``: C-typed Per-Instance Memory definitions.

.. code-block:: python

    from autosar.model import ImplementationModel
    import autosar.model.element as model_elem

    impl_model = ImplementationModel(workspace)
    vehicle_status = impl_model.find_or_create("/DataTypes/ImplementationDataTypes/VehicleStatus_T")

    assert isinstance(vehicle_status, model_elem.RecordType)
    for member in vehicle_status.sub_elements:
        concrete = member.data_type.resolve()
        print(f"{member.name}: {member.data_type.name} -> {concrete.name}")

When the XML model contains missing references, unsupported constructs, or invalid type cycles,
``ImplementationModel`` raises ``autosar.model.ModelValidationError`` (a subclass of
``ModelError``) with a descriptive message.

Building Types Programmatically (Standalone / XML-Free Mode)
------------------------------------------------------------

Downstream code generators (such as ``py-apx``) can also populate ``ImplementationModel``
directly without constructing an ``autosar.xml.Workspace`` or temporary ARXML elements. Use
``ImplementationModel.standalone(base_types=...)`` to create a workspace-free model with an
optional case-insensitive base-type preset:

* ``ImplementationModel.standalone()`` *(default ``base_types=None``)* — empty model.
* ``ImplementationModel.standalone(base_types="c99")`` *(or ``"C99"``, alias
  ``ImplementationModel.c99()``)* — pre-registers standard C99 ``<stdint.h>``, ``<stdbool.h>``,
  ``char``, and IEEE-754 base types via ``register_c99_base_types()``.
* ``ImplementationModel.standalone(base_types="autosar")`` *(or ``"AUTOSAR"``)* — pre-registers
  standard AUTOSAR ``Platform_Types.h`` base types (``boolean``, ``sint8``–``uint64``,
  ``*_least``, ``float32``, ``float64``) via ``register_autosar_base_types()``.

.. code-block:: python

    from autosar.model import ImplementationModel, MemberSpec

    model = ImplementationModel.standalone(base_types="c99")  # or ImplementationModel.c99()
    model.create_scalar_type("VehicleSpeed_t", "uint16_t")
    coord_t = model.create_record_type("Coord2D_t", [("X", "int16_t"), ("Y", "int16_t")])
    model.create_record_type("VehiclePosition_t", [("Coord", coord_t), ("Heading", "uint16_t")])
    model.create_array_type("VinPrefix_t", "char", 8, size_symbols="VIN_PREFIX_LEN + 1u")

    for dt in model.get_ordered_implementation_types():
        print(dt.name)

Resolving Software Components with ``ComponentModel``
-----------------------------------------------------

``ComponentModel.from_xml(workspace, swc, impl_model=..., data_type_mapping_refs=...)`` resolves
an ``AtomicSoftwareComponentType`` into everything an RTE contract-phase generator or downstream
tool needs. When an SWC uses ``ApplicationDataType`` port elements without attaching a
``DataTypeMappingSet`` on an ``SwcInternalBehavior``, pass one or more mapping set references (or
``DataTypeMappingSet`` objects) via ``data_type_mapping_refs``:

.. code-block:: python

    from autosar.model import ComponentModel, ImplementationModel

    impl_model = ImplementationModel(workspace)
    comp = ComponentModel.from_xml(
        workspace,
        vehicle_monitor_swc,
        impl_model=impl_model,
        data_type_mapping_refs=["/DataTypeMappings/VehicleMappings"],
    )

    print("SWC symbol:", comp.symbol_name)
    print("Ports:", [(p.name, p.direction, p.interface_kind) for p in comp.ports])
    print("Runnables:", [r.symbol_name for r in comp.runnables])
    print("Invalid values:", [(c.macro_name, c.value) for c in comp.invalid_value_constants])

For downstream consumers (such as ``py-apx``), ``ComponentModel`` also exposes direct metadata and
value-evaluation helpers on resolved port data elements and types:

* ``comp.evaluate_init_value(data_element)``: Recursively evaluates scalar or composite
  ``init_value`` trees (arrays, records, strings, enums, booleans, and nested
  ``ConstantReference`` elements) into native Python values.
* ``comp.get_type_compu_method(impl_type, app_type=None)``: Resolves the type's ``CompuMethod``
  (and optional ``Unit``) into a ``ResolvedCompuMethod`` containing ``rational_scales``
  (``RationalScalingInfo``) and ``value_table`` (``ValueTableEntry``).
* ``comp.get_type_limits(impl_type, app_type=None)``: Extracts closed internal
  ``(lower_limit, upper_limit)`` bounds from the type's ``DataConstraint``.
* ``comp.find_compu_method(...)`` and ``comp.find_data_constraint(...)``: Return the underlying
  XML ``CompuMethod`` or ``DataConstraint`` element, walking ``TYPE_REFERENCE`` chains.

Key resolved collections on ``ComponentModel``:

* **Ports & Interfaces** (``comp.ports``): Resolved ``ResolvedPort`` objects across all six
  AUTOSAR port interface kinds (Sender/Receiver, Client/Server, ModeSwitch, Parameter, NvData,
  Trigger), including ``enable_take_address``, ``indirect_api``, ``port_arg_values``, and
  ``transformer_error_handling`` from ``SwcInternalBehavior.port_api_option``.
* **Used-Type Closure** (``comp.used_impl_types``, ``comp.used_app_types``, ``comp.app_to_impl_map``):
  All data types reachable through ports, IRVs, PIMs, CData, and ``IncludedDataTypeSet``, with
  ``DataTypeMappingSet`` links resolved.
* **Constants & Macros**:

  * ``comp.symbol_remaps`` (``SymbolProps`` short-name remaps)
  * ``comp.enum_literals`` (``TEXTTABLE`` & ``BITFIELD_TEXTTABLE`` enumerators)
  * ``comp.bitfield_constants`` (``_BflMask``, ``_BflPn``, ``_BflLn``)
  * ``comp.range_constants`` (``ApplicationPrimitiveDataType`` range limits per ``[SWS_Rte_05052]``)
  * ``comp.impl_range_constants`` (non-platform ``ImplementationDataType`` range limits, emitted
    when ``GeneratorConfig.emit_impl_type_limits=True``)
  * ``comp.invalid_value_constants`` (``InvalidValue_*`` per ``[SWS_Rte_08403]``)
  * ``comp.mode_groups`` (``RTE_MODE_*`` and ``RTE_TRANSITION_*``)
  * ``comp.init_values`` (``Rte_InitValue_*`` per ``[SWS_Rte_05078]``)
  * ``comp.application_errors`` (``RTE_E_*`` per ``[SWS_Rte_02575]``)
  * ``comp.optional_member_macros`` (``Rte_IsAvailable_*`` / ``Rte_SetAvailable_*``)

* **Runnables, Events & Access Points** (``comp.runnables``, ``comp.events``,
  ``comp.mode_switch_events``): Explicit/implicit S/R accesses, synchronous and asynchronous C/S
  calls, mode reads/switches, parameter accesses, IRV accesses, external triggers, exclusive areas,
  and resolved RTE events (``InitEvent``, ``TimingEvent``, ``DataReceivedEvent``,
  ``SwcModeSwitchEvent`` with ``ON_ENTRY``/``ON_EXIT``/``ON_TRANSITION`` and ``disabled_modes``,
  ``OperationInvokedEvent``, and ``ExternalTriggerOccurredEvent``).

Value Evaluation Helpers (``autosar.model.value_evaluator``)
------------------------------------------------------------

``autosar.model.value_evaluator`` provides reusable AUTOSAR value conversion helpers:

* ``get_literal_suffix(impl_type)`` & ``format_c_literal(value, suffix)``: Standard C literal
  suffixes (``U``, ``UL``, ``ULL``, ``L``, ``LL``, ``F``) per ``[SWS_Rte_03619]``.
* ``phys_to_internal(value, compu_method)``: Physical-to-internal conversion for ``IDENTICAL``,
  ``LINEAR``, ``RAT_FUNC``, and ``SCALE_LINEAR`` / ``SCALE_RATIONAL`` methods per
  ``[SWS_Rte_07038]``.
* ``extract_closed_limits(constraint, compu_method, impl_type)``: Converts open/closed physical or
  internal ``DataConstraint`` bounds to closed internal intervals per ``[SWS_Rte_05052]``.
* ``extract_bitfield_metrics(mask)``: Computes ``(start_bit, bit_length)`` for contiguous bitfield
  masks per ``[SWS_Rte_07411]`` / ``[SWS_Rte_07412]``.
* ``extract_scalar_value(value_spec, workspace, compu_method, impl_type)``: Extracts numeric
  internal values from ``NumericalValueSpecification``, ``TextValueSpecification``, or
  ``ConstantReference``.
* ``evaluate_value(value_spec, workspace, compu_method=..., impl_type=..., app_type=...)``:
  Recursively evaluates scalar and composite ``ValueSpecification`` trees
  (``ArrayValueSpecification``, ``RecordValueSpecification``, string vs. ``TEXTTABLE``
  ``TextValueSpecification``, ``ApplicationValueSpecification``, ``NotAvailableValueSpecification``,
  and nested ``ConstantReference`` elements with cycle detection) into native Python
  ``int | float | bool | str | list | dict | None`` values.
* ``resolve_compu_method(compu_method, workspace)`` & ``rational_to_scaling(coeffs)`` &
  ``extract_unit_display_name(unit)``: Resolves AUTOSAR ``CompuMethod`` definitions (``LINEAR``,
  ``RAT_FUNC``, ``TEXTTABLE``, ``BITFIELD_TEXTTABLE``, ``SCALE_LINEAR_AND_TEXTTABLE``,
  ``SCALE_RATIONAL_AND_TEXTTABLE``, and ``IDENTICAL``) into exact integer rational scaling
  segments (``RationalScalingInfo``), value-table entries (``ValueTableEntry``), and unit display
  names.
