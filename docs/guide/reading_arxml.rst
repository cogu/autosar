Reading and Traversing ARXML Files
==================================

Although many examples focus on generating ARXML from Python, **autosar** also includes a fast
``lxml``-backed :class:`~autosar.xml.Reader` for parsing existing Classic AUTOSAR 4.x ``.arxml``
files. This guide shows how to load one or more ARXML files, traverse their package hierarchy and
elements, look up and filter elements, inspect common AUTOSAR objects, and handle unsupported XML
tags gracefully.

Loading an ARXML File
---------------------

Use :meth:`autosar.xml.Reader.read_file` to parse a file on disk into an
:class:`~autosar.xml.Document` (or :meth:`~autosar.xml.Reader.read_str` to parse an XML string
already in memory):

.. code-block:: python

    import autosar.xml

    reader = autosar.xml.Reader()
    document = reader.read_file("examples/demo_system/arxml_export/output/DataTypes.arxml")

    print("Schema version:", document.schema_version)
    print("Schema file:", document.schema_file)
    print("Top-level packages:", [pkg.name for pkg in document.packages])

Output:

.. code-block:: text

    Schema version: 51
    Schema file: AUTOSAR_00051.xsd
    Top-level packages: ['DataTypes']

``Reader`` automatically detects the AUTOSAR schema version from the ``xsi:schemaLocation``
attribute on the ``<AUTOSAR>`` root element (falling back to the ``schema_version`` passed to
``Reader(...)`` if absent).

Understanding the Document Tree
-------------------------------

A parsed :class:`~autosar.xml.Document` mirrors the ``<AR-PACKAGES>`` hierarchy of the ARXML file:

.. code-block:: text

    Document  (PackageCollection)
      └── .packages: list[Package]
            ├── .name: str                 # <SHORT-NAME>
            ├── .ref() -> PackageRef       # e.g. "/DataTypes/ImplementationDataTypes"
            ├── .elements: list[ARElement] # elements directly inside this package
            └── .packages: list[Package]   # nested sub-packages (recursive)

Every parsed element inside ``package.elements`` inherits from
:class:`~autosar.xml.element.ARElement` (and :class:`~autosar.xml.element.Identifiable`), so you
can rely on common attributes across all element types:

* ``elem.name`` — the XML ``<SHORT-NAME>`` string.
* ``elem.ref()`` — the element's full AUTOSAR reference path (e.g.
  ``/DataTypes/ImplementationDataTypes/EngineSpeed_T``).
* ``elem.category`` — optional ``<CATEGORY>`` string (e.g. ``"VALUE"``, ``"STRUCTURE"``,
  ``"TYPE_REFERENCE"``, ``"TEXTTABLE"``).
* ``elem.desc`` — optional multi-language description (``<DESC>``).
* ``elem.uuid`` — optional XML ``UUID`` attribute.

Traversing All Packages and Elements
------------------------------------

Printing the Full Package Tree
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Because ARXML packages can be nested arbitrarily deep, a short recursive function is the easiest
way to inspect everything in a file:

.. code-block:: python

    import autosar.xml
    import autosar.xml.element as ar_element


    def print_package(package: ar_element.Package, indent: int = 0) -> None:
        prefix = "  " * indent
        print(f"{prefix}{package.name}/ ({package.ref()})")
        for elem in package.elements:
            print(f"{prefix}  - {elem.name} [{type(elem).__name__}]")
        for sub_pkg in package.packages:
            print_package(sub_pkg, indent + 1)


    reader = autosar.xml.Reader()
    document = reader.read_file("examples/demo_system/arxml_export/output/DataTypes.arxml")
    for root_pkg in document.packages:
        print_package(root_pkg)

Output:

.. code-block:: text

    DataTypes/ (/DataTypes)
      ImplementationDataTypes/ (/DataTypes/ImplementationDataTypes)
        - EngineSpeed_T [ImplementationDataType]
        - VehicleSpeed_T [ImplementationDataType]
        - InactiveActive_T [ImplementationDataType]
        - VehicleStatus_T [ImplementationDataType]
      DataConstrs/ (/DataTypes/DataConstrs)
        - EngineSpeed_T_DataConstr [DataConstraint]
        - VehicleSpeed_T_DataConstr [DataConstraint]
        - InactiveActive_T_DataConstr [DataConstraint]
      CompuMethods/ (/DataTypes/CompuMethods)
        - InactiveActive_T [CompuMethod]

Iterating Over Packages and Elements
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Both :class:`~autosar.xml.Document` and :class:`~autosar.xml.Workspace` (as well as individual
:class:`~autosar.xml.element.Package` objects) provide built-in recursive iterators:

* ``iter_packages()`` yields every package in depth-first order.
* ``iter_elements(element_type=None)`` yields every element across all packages, optionally
  filtered by an element class or tuple of classes:

.. code-block:: python

    import autosar.xml
    import autosar.xml.element as ar_element

    reader = autosar.xml.Reader()
    document = reader.read_file("examples/demo_system/arxml_export/output/DataTypes.arxml")

    # Iterate over all packages
    for pkg in document.iter_packages():
        print(f"Package: {pkg.ref()} ({len(pkg.elements)} elements)")

    # Filter elements by class across all nested packages
    for dt in document.iter_elements(ar_element.ImplementationDataType):
        print(f"{dt.ref()} (category={dt.category})")

Output:

.. code-block:: text

    Package: /DataTypes (0 elements)
    Package: /DataTypes/ImplementationDataTypes (4 elements)
    Package: /DataTypes/DataConstrs (3 elements)
    Package: /DataTypes/CompuMethods (1 elements)
    /DataTypes/ImplementationDataTypes/EngineSpeed_T (category=TYPE_REFERENCE)
    /DataTypes/ImplementationDataTypes/VehicleSpeed_T (category=TYPE_REFERENCE)
    /DataTypes/ImplementationDataTypes/InactiveActive_T (category=TYPE_REFERENCE)
    /DataTypes/ImplementationDataTypes/VehicleStatus_T (category=STRUCTURE)

Looking Up and Filtering Elements
---------------------------------

Direct Lookup with ``find()``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Both :class:`~autosar.xml.Document` and :class:`~autosar.xml.Workspace` inherit from
:class:`~autosar.xml.element.PackageCollection`, which provides ``find(ref)``. You can pass either
a path string (with or without a leading ``/``) or any typed reference object (subclass of
:class:`~autosar.xml.base.BaseRef`) read from another element:

.. code-block:: python

    # Lookup by absolute path string
    speed_t = document.find("/DataTypes/ImplementationDataTypes/EngineSpeed_T")

    # Lookup inside a specific package by relative path
    data_types_pkg = document.find("/DataTypes")
    if isinstance(data_types_pkg, ar_element.Package):
        constr = data_types_pkg.find("DataConstrs/EngineSpeed_T_DataConstr")

    # Lookup using a reference object directly (no str() conversion needed)
    if isinstance(speed_t, ar_element.ImplementationDataType) and speed_t.sw_data_def_props:
        constr_ref = speed_t.sw_data_def_props[0].data_constraint_ref
        if constr_ref is not None:
            resolved_constr = document.find(constr_ref)

``find()`` returns ``None`` if no matching package, element, or nested child exists.

Filtering Within a Package
~~~~~~~~~~~~~~~~~~~~~~~~~~

:class:`~autosar.xml.element.Package` provides two convenience helpers for selecting elements by
short name:

.. code-block:: python

    idt_pkg = document.find("/DataTypes/ImplementationDataTypes")
    if isinstance(idt_pkg, ar_element.Package):
        # Exact short-name match
        selected = list(idt_pkg.filter("EngineSpeed_T", "VehicleSpeed_T"))

        # Regular-expression match (uses re.match against elem.name)
        speed_types = list(idt_pkg.filter_regex(r".*Speed_T$"))

Inspecting Common Loaded Elements
---------------------------------

Passing an element class to ``iter_elements(...)`` yields instances of that type directly (when
looking up an element with ``find()``, narrow its type with ``isinstance(...)`` instead):

.. code-block:: python

    import autosar.xml
    import autosar.xml.element as ar_element

    reader = autosar.xml.Reader()
    document = reader.read_file("examples/demo_system/arxml_export/output/VehicleMonitor.arxml")

    for swc in document.iter_elements(ar_element.ApplicationSoftwareComponentType):
        print(f"SWC: {swc.name} ({swc.ref()})")
        for port in swc.provide_ports:
            print(f"  P-Port: {port.name} -> {port.port_interface_ref}")
        for port in swc.require_ports:
            print(f"  R-Port: {port.name} -> {port.port_interface_ref}")
        if swc.internal_behavior is not None:
            for runnable in swc.internal_behavior.runnable:
                print(f"  Runnable: {runnable.name} (symbol={runnable.symbol})")
            for event in swc.internal_behavior.event:
                print(f"  Event: {event.name} [{type(event).__name__}]")

Output:

.. code-block:: text

    SWC: VehicleMonitor (/ComponentTypes/VehicleMonitor)
      P-Port: OverSpeedWarning -> /PortInterfaces/OverSpeedWarning_I
      P-Port: VehicleStatus -> /PortInterfaces/VehicleStatus_I
      R-Port: EcuM_CurrentMode -> /PortInterfaces/EcuM_CurrentMode_I
      R-Port: EngineSpeed -> /PortInterfaces/EngineSpeed_I
      R-Port: VehicleSpeed -> /PortInterfaces/VehicleSpeed_I
      R-Port: FreeRunningTimer -> /PortInterfaces/FreeRunningTimer_I
      R-Port: MonitorConfig -> /PortInterfaces/MonitorConfig_I
      Runnable: VehicleMonitor_Init (symbol=VehicleMonitor_Init)
      Runnable: VehicleMonitor_Run (symbol=VehicleMonitor_Run)
      Event: MST_VehicleMonitor_Init [SwcModeSwitchEvent]
      Event: TMT_VehicleMonitor_Run [TimingEvent]

Common attributes on other frequently inspected element types:

* :class:`~autosar.xml.element.SenderReceiverInterface`: ``data_elements``, ``invalidation_policies``
* :class:`~autosar.xml.element.ClientServerInterface`: ``operations`` (each with ``arguments``,
  ``possible_error_refs``), ``possible_errors``
* :class:`~autosar.xml.element.ParameterInterface`: ``parameters``
* :class:`~autosar.xml.element.ModeSwitchInterface`: ``mode_group``
* :class:`~autosar.xml.element.ImplementationDataType`: ``category``, ``sw_data_def_props``,
  ``sub_elements``, ``symbol_props``, ``type_emitter``
* :class:`~autosar.xml.element.SwBaseType`: ``size`` (in bits), ``encoding``, ``byte_order``,
  ``native_declaration``
* :class:`~autosar.xml.element.CompuMethod`: ``category``, ``int_to_phys``, ``phys_to_int``,
  ``unit_ref``
* :class:`~autosar.xml.element.CompositionSoftwareComponentType`: ``components``, ``connectors``,
  ``provide_ports``, ``require_ports``

Reading Multiple ARXML Files into a Workspace
---------------------------------------------

Real AUTOSAR projects split their model across multiple ``.arxml`` files (for example, platform
types, data types, port interfaces, and one file per software component). A single ``Document``
only contains the packages from one file, so cross-file references (such as a port's
``port_interface_ref`` pointing to ``PortInterfaces.arxml``) cannot be resolved inside that
document alone.

Use :meth:`Workspace.load_document <autosar.xml.workspace.Workspace.load_document>` or
:meth:`Workspace.load_documents <autosar.xml.workspace.Workspace.load_documents>` to parse and
recursively merge one or more ARXML files directly into a unified :class:`~autosar.xml.Workspace`
(overlapping package hierarchies such as shared ``/DataTypes`` trees are merged automatically via
:meth:`Package.merge <autosar.xml.element.Package.merge>`):

.. code-block:: python

    import glob
    import os
    import autosar.xml
    import autosar.xml.element as ar_element

    workspace = autosar.xml.Workspace()
    arxml_files = sorted(glob.glob(os.path.join("examples/demo_system/arxml_export/output", "*.arxml")))
    loaded_docs = workspace.load_documents(arxml_files, on_duplicate="skip")

    # Resolve cross-file references through the unified Workspace
    swc = workspace.find("/ComponentTypes/VehicleMonitor")
    if isinstance(swc, ar_element.ApplicationSoftwareComponentType):
        for port in swc.require_ports:
            iface = workspace.find(port.port_interface_ref)
            if iface is not None:
                print(f"R-Port {port.name} -> {type(iface).__name__} '{iface.name}'")

Output:

.. code-block:: text

    R-Port EcuM_CurrentMode -> ModeSwitchInterface 'EcuM_CurrentMode_I'
    R-Port EngineSpeed -> SenderReceiverInterface 'EngineSpeed_I'
    R-Port VehicleSpeed -> SenderReceiverInterface 'VehicleSpeed_I'
    R-Port FreeRunningTimer -> ClientServerInterface 'FreeRunningTimer_I'
    R-Port MonitorConfig -> ParameterInterface 'MonitorConfig_I'

Duplicate-element conflicts across files can be controlled via ``on_duplicate``:

* ``"raise"`` *(default)* — raise :class:`~autosar.xml.exception.DuplicateElement` before mutating
  the workspace if an element with the same ``SHORT-NAME`` already exists in the same package.
* ``"skip"`` — keep the existing element and skip the incoming duplicate.
* ``"replace"`` — replace the existing element with the incoming one.

Preserved Document Metadata & Provenance
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Every document loaded via ``load_document()``, ``load_documents()``, or ``merge_document()`` is
recorded as a :class:`~autosar.xml.document.LoadedDocument` in ``workspace.loaded_documents``.
This preserves document-level XML metadata (``schema_version``, ``file_info_comment``,
``admin_data``, and ``introduction``) as well as the source ``file_path``, contributed
``package_refs`` / ``element_refs``, and any ``unsupported_elements``:

.. code-block:: python

    for doc_meta in workspace.loaded_documents:
        print(f"{os.path.basename(doc_meta.file_path or '<memory>')}: "
              f"schema={doc_meta.schema_version}, elements={len(doc_meta.element_refs)}")

``package_refs`` includes both newly added and merged packages. Skipped elements and skipped
package subtrees are not recorded as contributions. These references describe what was accepted
at load time, so later replacements do not change earlier records.

When a file has no schema declaration, it uses the reader's configured default schema revision,
not the revision of the preceding file.

Once loaded into a ``Workspace``, you can pass the model directly into the higher-level
:doc:`../concepts/semantic_model` (``ImplementationModel`` / ``ComponentModel``) or the
:doc:`../generators/contract_phase`:

.. code-block:: python

    from autosar.model import ComponentModel, ImplementationModel

    impl_model = ImplementationModel(workspace)
    comp = ComponentModel.from_xml(workspace, swc, impl_model=impl_model)
    print(f"Resolved {comp.symbol_name}: {len(comp.ports)} ports, {len(comp.runnables)} runnables")

Handling Unsupported Elements and Parse Errors
----------------------------------------------

ARXML files exported from commercial toolchains (such as Vector DaVinci, EB tresos, or
MATLAB/Simulink) frequently contain AUTOSAR domains that **autosar** does not model yet (for
example, ECU configuration ``<ECUC-MODULE-CONFIGURATION-VALUES>``, communication matrices, or
``<VARIATION-POINT>`` tags).

By default, :class:`~autosar.xml.Reader` is designed to be resilient:

* **Unsupported elements**: When an unimplemented XML tag is encountered, ``Reader`` skips it,
  records the tag name in ``reader.observed_unsupported_elements``, and prints a one-time warning
  per tag to ``stderr``:

  .. code-block:: text

      MyFile.arxml(42): Unprocessed element <ECUC-MODULE-CONFIGURATION-VALUES>

* **Parse errors and duplicate elements**: By default (``stop_on_error=False``), if an individual
  collectable element fails to parse or has a duplicate short name, ``Reader`` logs the error with
  its line number, skips that element, and continues parsing the rest of the file (see
  ``examples/xml/reader/print_errors.py``).

You can control both behaviors explicitly:

.. code-block:: python

    import autosar.xml

    # Quiet mode: suppress stderr warnings for unsupported tags, inspect them programmatically
    reader = autosar.xml.Reader(warn_on_unprocessed_element=False)
    document = reader.read_file("third_party_export.arxml")
    if reader.observed_unsupported_elements:
        print("Skipped unsupported tags:", sorted(reader.observed_unsupported_elements))

    # Strict mode: fail immediately on the first ParseError or DuplicateElement
    strict_reader = autosar.xml.Reader(use_full_path_on_warning=True)
    document = strict_reader.read_file("validated_model.arxml", stop_on_error=True)

.. note::

   ``reader.observed_unsupported_elements`` holds the unsupported tags from the most recent
   ``read_file()`` / ``read_str()`` call, while ``reader.cumulative_unsupported_elements``
   aggregates all unsupported tags seen across multiple calls (clear with
   ``reader.reset_diagnostics()``). When loading files via ``workspace.load_documents(...)``, you
   can inspect the combined set directly via ``workspace.observed_unsupported_elements``.

Supported Top-Level Elements
----------------------------

``Reader`` currently parses Classic AUTOSAR 4.x software architecture elements, including:

* **Packages**: ``AR-PACKAGE`` (arbitrarily nested)
* **Data Types & Mappings**: ``SW-BASE-TYPE``, ``SW-ADDR-METHOD``, ``IMPLEMENTATION-DATA-TYPE``,
  ``APPLICATION-PRIMITIVE-DATA-TYPE``, ``APPLICATION-ARRAY-DATA-TYPE``,
  ``APPLICATION-RECORD-DATA-TYPE``, ``DATA-TYPE-MAPPING-SET``
* **Computation, Units, Constraints & Constants**: ``COMPU-METHOD``, ``UNIT``, ``DATA-CONSTR``,
  ``CONSTANT-SPECIFICATION``, ``CONSTANT-SPECIFICATION-MAPPING-SET``
* **Port Interfaces & Modes**: ``SENDER-RECEIVER-INTERFACE``, ``CLIENT-SERVER-INTERFACE``,
  ``PARAMETER-INTERFACE``, ``NV-DATA-INTERFACE``, ``MODE-SWITCH-INTERFACE``,
  ``TRIGGER-INTERFACE``, ``MODE-DECLARATION-GROUP``
* **Software Components & Behavior**: ``APPLICATION-SW-COMPONENT-TYPE``,
  ``COMPOSITION-SW-COMPONENT-TYPE``, ``COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE``,
  ``ECU-ABSTRACTION-SW-COMPONENT-TYPE``, ``NV-BLOCK-SW-COMPONENT-TYPE``,
  ``SENSOR-ACTUATOR-SW-COMPONENT-TYPE``, ``SERVICE-SW-COMPONENT-TYPE``,
  ``SERVICE-PROXY-SW-COMPONENT-TYPE``, ``SWC-IMPLEMENTATION`` (along with ``SWC-INTERNAL-BEHAVIOR``,
  runnables, RTE events, access points, port API options, and service needs)
* **Common & System Elements**: ``E-2-E-PROFILE-COMPATIBILITY-PROPS``, ``DATA-FILTER``, ``CODE``,
  ``TRIGGER``, ``AUTOSAR-ENGINEERING-OBJECT``

For the full list of supported XML tags and their Python classes, see the :doc:`../xml_index`.
