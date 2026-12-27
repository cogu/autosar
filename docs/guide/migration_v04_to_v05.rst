Migrating from v0.4.x to v0.5.x
===============================

Python AUTOSAR **v0.5.x** is a ground-up redesign and is **not** API-compatible with **v0.4.x**.
If you still need the legacy API or AUTOSAR 3.x support, stay on the ``maintenance/0.4`` branch
(``pip install "autosar<0.5"``, documented at
`autosar.readthedocs.io/en/v0.4.0 <https://autosar.readthedocs.io/en/v0.4.0/>`_).

This guide summarizes the architectural differences between v0.4.x and v0.5.x and shows
side-by-side equivalents for the most common modeling patterns.

High-Level Differences
----------------------

.. list-table::
   :header-rows: 1
   :widths: 24 38 38

   * - Area
     - v0.4.x
     - v0.5.x
   * - **Python & Typing**
     - Python 3.6+, untyped
     - Python 3.11+, full static type hints & ``StrEnum``
   * - **AUTOSAR Versions**
     - AUTOSAR 3.0 and 4.2
     - Classic AUTOSAR R19-11 through R23-11 (``schema_version=48..52``; AUTOSAR 3.x removed)
   * - **Naming Style**
     - ``camelCase`` (``createProvidePort``, ``saveXML``)
     - PEP 8 ``snake_case`` (``create_provide_port``, ``write_documents``)
   * - **Package Architecture**
     - Flat modules (``autosar.datatype``, ``autosar.component``, ``autosar.rte``)
     - Three explicit layers: ``autosar.xml``, ``autosar.model``, ``autosar.generator``
   * - **XML Engine**
     - Standard-library ``xml.etree.ElementTree``
     - ``lxml``-backed ``Reader`` / ``Writer`` closely mirroring the AUTOSAR XSD metamodel
   * - **References**
     - String attributes (``elem.ref``) and implicit short-name lookups
     - Typed ``BaseRef`` objects returned by ``elem.ref()`` (valid only once attached to a package)
   * - **TimingEvent ``period``**
     - Integer **milliseconds** (e.g. ``20`` for 20 ms)
     - Float **seconds** matching ARXML ``<PERIOD>`` (e.g. ``0.020`` for 20 ms)
   * - **Templates**
     - Class-based ``autosar.Template`` with ``@classmethod def apply(cls, ws)`` and manual
       idempotency checks
     - Generic ``ElementTemplate[T]`` instances, ``Namespace`` + TOML config,
       ``@swc_template`` / ``@element_template`` decorators, ``PortTemplate`` & ``SignalTemplate``
   * - **Code Generation**
     - ``autosar.rte`` backed by ``cfile v0.2.x``
     - ``autosar.model`` + ``autosar.generator`` (``ContractPhaseGenerator``) backed by
       ``cfile >= 0.5.2``

Workspace, Packages, and ARXML Export
-------------------------------------

In **v0.4.x**, ``autosar.workspace(version=...)`` bundled package creation with role strings
and wrote filtered ARXML files directly via ``ws.saveXML(...)``:

.. code-block:: python

    # v0.4.x
    import autosar

    ws = autosar.workspace(version="4.2.2")
    datatypes = ws.createPackage("DataTypes", role="DataType")
    datatypes.createSubPackage("BaseTypes", role="BaseType")
    datatypes.createSubPackage("ImplementationDataTypes", role="ImplementationDataType")

    ws.saveXML("DataTypes.arxml", filters=["/DataTypes"])

In **v0.5.x**, ``autosar.xml.Workspace`` offers two clean styles:

* **Simple API** (small scripts): ``create_package_map()``, ``add_element()``,
  ``find_element()``, ``get_package()``.
* **Namespace & Template API** (larger models): ``create_namespace()`` or ``load_config("config.toml")``
  with ``workspace.apply(...)``.

Document output is declared with ``create_document()`` / ``create_document_mapping()`` and
written in one call with ``write_documents(schema_version=51)``:

.. code-block:: python

    # v0.5.x (Simple API)
    import autosar.xml

    workspace = autosar.xml.Workspace()
    workspace.create_package_map(
        {
            "BaseTypes": "DataTypes/BaseTypes",
            "ImplementationDataTypes": "DataTypes/ImplementationDataTypes",
        }
    )

    workspace.create_document("DataTypes.arxml", packages="/DataTypes")
    workspace.write_documents(schema_version=51)

For reading ARXML files, ``ws.loadXML(path)`` is replaced by ``autosar.xml.Reader().read_file(path)``,
which returns a ``Document`` object.

Element Construction and References
-----------------------------------

In **v0.4.x**, elements were created through factory methods attached to ``Package`` objects, and
references could often be passed as bare short names (resolved implicitly by package role):

.. code-block:: python

    # v0.4.x
    base_pkg = ws.find("/DataTypes/BaseTypes")
    impl_pkg = ws.find("/DataTypes/ImplementationDataTypes")

    uint8_bt = base_pkg.createSwBaseType("uint8", 1, nativeDeclaration="uint8")
    speed_t = impl_pkg.createImplementationDataType(
        "EngineSpeed_T",
        valueTable=["Off", "On"],
        baseTypeRef=uint8_bt.ref,
    )

In **v0.5.x**, every AUTOSAR XML complex type is constructed directly from ``autosar.xml.element``
and attached to a package (or constructed via a reusable ``ElementTemplate[T]`` factory). References
are typed ``BaseRef`` objects returned by ``.ref()``:

.. code-block:: python

    # v0.5.x
    import autosar.xml.element as ar_element
    import autosar.xml.enumeration as ar_enum

    uint8_bt = ar_element.SwBaseType(
        "uint8",
        size=8,
        encoding=ar_enum.BaseTypeEncoding.UNSIGNED,
    )
    workspace.add_element("BaseTypes", uint8_bt)  # Must be attached before calling .ref()

    sw_props = ar_element.SwDataDefPropsConditional(base_type_ref=uint8_bt.ref())
    uint8_impl = ar_element.ImplementationDataType(
        "uint8",
        category="VALUE",
        sw_data_def_props=sw_props,
        type_emitter="Platform_Types.h",
    )
    workspace.add_element("ImplementationDataTypes", uint8_impl)

.. important::

   * **Bit size vs. byte size**: ``SwBaseType(..., size=8)`` takes **bits** (matching ARXML
     ``<BASE-TYPE-SIZE>``), whereas v0.4's ``createSwBaseType("uint8", 1)`` took bytes.
   * **Attach before ``.ref()``**: Calling ``elem.ref()`` before adding ``elem`` to a package
     returns ``None``.

Software Components, Ports, and Behavior
----------------------------------------

Key changes when defining atomic SWCs:

* **Explicit internal behavior**: In v0.4, ``swc.behavior`` was created implicitly. In v0.5,
  create it explicitly with ``behavior = swc.create_internal_behavior()`` *after* attaching ``swc``
  to its package (or let ``@swc_template`` / ``ApplicationSwcTemplate`` attach ``swc`` for you).
* **``BehaviorSettings`` prefixes**: Auto-generated event and access-point short-name prefixes
  (``TMT``, ``IT``, ``REC``, ``SEND``, etc.) are configured on ``workspace.behavior_settings`` (or
  the ``[behavior]`` section of ``config.toml``).
* **``TimingEvent`` period is in seconds**: Pass ``0.020`` for a 20 ms periodic runnable instead
  of v0.4's integer ``20``.
* **``PortApiOption`` stays off the XML ``PortPrototype``**: In v0.4.4+, options like
  ``options={"takeAddress": True}`` were attached directly onto the port object. In v0.5, the XML
  ``PortPrototype`` mirrors the XSD cleanly; set ``PortApiOption`` either on
  ``SwcInternalBehavior.create_port_api_options(...)`` or declaratively on a ``PortEndpoint`` via
  ``.with_options(enable_take_address=True)`` inside ``@swc_template(ports=[...])``.

.. code-block:: python

    # v0.4.x
    swc = comp_pkg.createApplicationSoftwareComponent("VehicleMonitor")
    swc.createRequirePort(
        "VehicleSpeed",
        "VehicleSpeed_I",
        initValueRef="VehicleSpeed_IV",
        options={"takeAddress": True},
    )
    swc.behavior.createRunnable("VehicleMonitor_Run", portAccess=["VehicleSpeed"])
    swc.behavior.createTimerEvent("VehicleMonitor_Run", 20)  # 20 ms

.. code-block:: python

    # v0.5.x (Template API)
    import autosar.xml.element as ar_element
    import autosar.xml.template as ar_template
    import autosar.xml.workspace as ar_workspace

    @ar_template.swc_template(
        ports=[
            ports.VehicleSpeed.Receive.with_options(enable_take_address=True),
        ]
    )
    def VehicleMonitor(
        swc: ar_element.ApplicationSoftwareComponentType,
        _workspace: ar_workspace.Workspace,
    ) -> None:
        behavior = swc.create_internal_behavior()
        runnable = behavior.create_runnable("VehicleMonitor_Run")
        runnable.create_port_access(["VehicleSpeed"])
        behavior.create_timing_event("VehicleMonitor_Run", 0.020)  # 20 ms (in seconds)

Templates
---------

In **v0.4.x**, templates were Python classes subclassing ``autosar.Template`` with ``@classmethod``
``ref()`` and ``apply()`` methods, hard-coded package paths, and manual ``if package.find(...) is None:``
boilerplate:

.. code-block:: python

    # v0.4.x
    class uint8(autosar.Template):
        @classmethod
        def ref(cls, ws):
            return "/AUTOSAR_Platform/BaseTypes/uint8"

        @classmethod
        def apply(cls, ws):
            ws.apply(AUTOSAR_Platform)
            package = ws.find("/AUTOSAR_Platform/BaseTypes")
            if package.find("uint8") is None:
                package.createSwBaseType("uint8", 1, nativeDeclaration="uint8")

In **v0.5.x**, templates are regular, generically typed Python **instances** (``ElementTemplate[T]``,
``SwComponentTemplate[T]``, ``PortTemplate``, ``SignalTemplate``). Package creation, namespace
mapping, and idempotency are handled centrally by ``Workspace.apply()``:

.. code-block:: python

    # v0.5.x
    import autosar.xml.element as ar_element
    import autosar.xml.enumeration as ar_enum
    import autosar.xml.template as ar_template
    import autosar.xml.workspace as ar_workspace

    class SwBaseTypeTemplate(ar_template.ElementTemplate[ar_element.SwBaseType]):
        def __init__(self, element_name: str, bit_size: int, *, namespace_name: str = "Default") -> None:
            super().__init__(
                element_name,
                ar_enum.PackageRole.BASE_TYPE,
                namespace_name=namespace_name,
            )
            self.bit_size = bit_size

        def create(self, workspace: ar_workspace.Workspace) -> ar_element.SwBaseType:
            return ar_element.SwBaseType(self.element_name, size=self.bit_size)

    uint8 = SwBaseTypeTemplate("uint8", 8, namespace_name="AUTOSAR_Platform")
    base_type = workspace.apply(uint8)  # Statically typed as SwBaseType; idempotent

See :doc:`../concepts/templates_and_namespaces` for the full template guide.

RTE Header Generation
---------------------

In **v0.4.x**, ``autosar.rte`` combined contract-phase headers and lightweight runtime/partition
code generation using ``cfile v0.2.x``.

In **v0.5.x**, semantic resolution and C header generation are cleanly separated into
``autosar.model`` and ``autosar.generator`` (backed by ``cfile >= 0.5.2``):

.. code-block:: python

    # v0.5.x
    import autosar.generator as ar_gen

    config = ar_gen.GeneratorConfig.standalone(emit_impl_type_limits=True)
    generator = ar_gen.ContractPhaseGenerator(workspace, [swc], config=config)
    generator.generate("include")

See :doc:`../concepts/semantic_model` and :doc:`../generators/contract_phase` for details.

Features Removed or Deferred to Later Milestones
------------------------------------------------

* **AUTOSAR 3.x support**: Removed permanently; v0.5+ targets Classic AUTOSAR 4.5+ (R19-11 onward).
* **Full RTE runtime / ``Partition`` C generation** (``autosar.rte.Partition``): Planned for
  **v0.7.0**; v0.5.x provides complete SWC RTE **contract-phase** header generation.
* **System description & BSW configuration** (``autosar.signal``, ``autosar.bsw``): Planned for
  **v0.9.0**.

Migration Checklist
-------------------

1. Upgrade to **Python 3.11+** and install ``lxml`` and ``cfile >= 0.5.2``.
2. Replace ``autosar.workspace(version=...)`` with ``autosar.xml.Workspace()`` (and optionally a
   ``config.toml`` defining namespaces, document splits, and ``[behavior]`` prefixes).
3. Replace ``Package.create*`` factory calls with ``autosar.xml.element.*`` constructors or
   reusable ``ElementTemplate[T]`` factories.
4. Update ``SwBaseType`` sizes from **bytes** to **bits** and ``TimingEvent`` periods from
   **milliseconds** to **seconds**.
5. Replace bare string references and ``elem.ref`` attributes with ``elem.ref()`` calls made
   *after* attaching elements to their packages (or use ``workspace.apply(dep).ref()`` inside
   templates).
6. Convert ``autosar.Template`` classes and custom port helpers into ``ElementTemplate[T]``,
   ``@swc_template`` / ``ApplicationSwcTemplate``, and ``PortTemplate`` / ``SignalTemplate``.
7. Validate all exported ARXML files with ``./validate_xml.sh`` against schemas ``00048``–``00052``.
