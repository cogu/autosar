Templates and Namespaces
========================

For larger AUTOSAR projects with shared data types, port interfaces, constants, and multiple
software components, the **Template & Namespace API** (``autosar.xml.template``) lets you express
model elements as reusable, composable Python recipes instead of hard-coding package paths and
manually tracking creation order.

A complete working example of everything in this guide lives under ``examples/demo_system/``.

Why Namespaces and Templates?
-----------------------------

* **No hard-coded package paths**: Templates declare *what role* an element belongs to (for
  example ``PackageRole.IMPLEMENTATION_DATA_TYPE`` or ``PackageRole.PORT_INTERFACE``). Each
  ``Workspace`` maps roles to concrete ARXML paths via a ``Namespace``.
* **Idempotent dependency resolution**: Calling ``workspace.apply(tpl)`` creates the element (and
  any packages/dependencies it needs) once, and returns the existing element on every subsequent
  call. Applying a top-level composition automatically pulls in only the types, constants, mode
  groups, interfaces, and child SWCs it actually uses.
* **Full static type safety**: ``ElementTemplate[T]`` is parameterized by the ``ARElement``
  subclass it produces, so ``workspace.apply(tpl)`` has static return type ``T``.

Configuring Namespaces
----------------------

Every ``ElementTemplate`` defaults to ``namespace_name="Default"``
(``ar_template.DEFAULT_NAMESPACE``). Register namespaces either programmatically or from a TOML
configuration file.

Programmatic Setup
^^^^^^^^^^^^^^^^^^

.. code-block:: python

    import autosar.xml.workspace as ar_workspace

    workspace = ar_workspace.Workspace()
    workspace.create_namespace(
        "AUTOSAR_Platform",
        package_map={
            "BaseType": "BaseTypes",
            "ImplementationDataType": "ImplementationDataTypes",
            "CompuMethod": "CompuMethods",
            "DataConstraint": "DataConstrs",
        },
    )
    workspace.create_namespace(
        "Default",
        package_map={
            "BaseType": "/DataTypes/BaseTypes",
            "ImplementationDataType": "/DataTypes/ImplementationDataTypes",
            "CompuMethod": "/DataTypes/CompuMethods",
            "DataConstraint": "/DataTypes/DataConstrs",
            "ModeDeclaration": "/ModeDclrGroups",
            "PortInterface": "/PortInterfaces",
            "Constant": "/Constants",
            "ComponentType": "/ComponentTypes",
        },
        base_ref="/",
    )

TOML Configuration (``config.toml``)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

You can also store namespace mappings, ARXML document splits, and behavior naming prefixes in a
TOML file and pass it directly to ``Workspace(config_file_path)``:

.. literalinclude:: ../../examples/demo_system/arxml_export/config.toml
   :language: toml

Writing ``ElementTemplate[T]`` Factories
----------------------------------------

Subclass ``ar_template.ElementTemplate[T]``, pass ``(element_name, package_role)`` to
``super().__init__(...)``, and implement the single-argument ``create(self, workspace) -> T``
method. Resolve any dependencies on demand by calling ``workspace.apply(...)`` directly inside
``create()``:

.. code-block:: python

    import autosar.xml.element as ar_element
    import autosar.xml.enumeration as ar_enum
    import autosar.xml.template as ar_template
    import autosar.xml.workspace as ar_workspace


    class ConstantTemplate(ar_template.ElementTemplate[ar_element.ConstantSpecification]):
        def __init__(
            self,
            element_name: str,
            value: object,
            *,
            namespace_name: str = ar_template.DEFAULT_NAMESPACE,
        ) -> None:
            super().__init__(
                element_name,
                ar_enum.PackageRole.CONSTANT,
                namespace_name=namespace_name,
            )
            self.value = value

        def create(self, workspace: ar_workspace.Workspace) -> ar_element.ConstantSpecification:
            return ar_element.ConstantSpecification.make_constant(self.element_name, self.value)


    class SenderReceiverInterfaceTemplate(
        ar_template.ElementTemplate[ar_element.SenderReceiverInterface]
    ):
        def __init__(
            self,
            element_name: str,
            data_type: ar_template.ElementTemplate[ar_element.ImplementationDataType],
            *,
            data_element_name: str | None = None,
        ) -> None:
            super().__init__(element_name, ar_enum.PackageRole.PORT_INTERFACE)
            self.data_type = data_type
            self.data_element_name = data_element_name

        def create(
            self, workspace: ar_workspace.Workspace
        ) -> ar_element.SenderReceiverInterface:
            # Resolve dependency on demand — returns ImplementationDataType directly
            impl_type = workspace.apply(self.data_type)
            port_if = ar_element.SenderReceiverInterface(self.element_name)
            elem_name = self.data_element_name or self.element_name.removesuffix("_I")
            port_if.create_data_element(elem_name, type_ref=impl_type.ref())
            return port_if

Useful helpers on every ``ElementTemplate``:

* ``tpl.ref(workspace)``: Returns the full AUTOSAR reference string the element will have (even
  before it is created).
* ``tpl.package(workspace)``: Returns (creating if needed) the target ``Package`` object.
* ``depends=[...]``: Optional keyword argument on ``__init__`` for side-effect templates that must
  exist in the workspace even if ``create()`` does not reference them directly (for example
  ``SwcImplementation`` templates when applying a composition).

Reusable Port and Signal Templates
----------------------------------

In real multi-SWC systems, the same signal or service port is used across several components and
compositions. ``PortTemplate`` and ``SignalTemplate`` bundle the port name, port interface
template, optional init-value constant template, and default ``com_spec`` options into a single
definition:

.. literalinclude:: ../../examples/demo_system/model/ports.py
   :language: python
   :start-at: import autosar.xml.template

Each ``PortTemplate`` provides:

* **Imperative methods**: ``port.provide(swc)`` and ``port.require(swc)`` (plus ``signal.send(swc)``
  and ``signal.receive(swc)`` on ``SignalTemplate``). When ``swc`` is already attached to a
  ``Workspace``, you do not even need to pass ``workspace`` explicitly.
* **Declarative endpoints**: ``port.Provide`` / ``port.Require`` (and ``signal.Send`` /
  ``signal.Receive``) for use in ``ports=[...]`` lists on component templates or with
  ``ar_template.apply_ports(swc, [...])``.
* **Per-SWC overrides via ``.with_options(...)``**:

  * Override port name (``name="SpeedOut"``) or ``allow_unconnected=True``.
  * Merge or replace ``com_spec`` options (``com_spec={"alive_timeout": 30}``, omit an inherited
    key with ``None``, or pass ``replace_com_spec=True``).
  * Attach per-port ``PortApiOption`` flags directly on the endpoint (for example
    ``enable_take_address=True`` or ``indirect_api=True``), which ``SwComponentTemplate``
    automatically writes to ``swc.internal_behavior``.

Software Component Templates and Decorators
-------------------------------------------

When building a software component, AUTOSAR XML builders such as ``swc.create_internal_behavior()``
and ``swc.create_connector(...)`` require the SWC to be **already appended to its package** before
you populate its ports, behavior, or connectors.

``SwComponentTemplate`` (and its convenience subclasses ``ApplicationSwcTemplate`` and
``CompositionSwcTemplate``) handles that lifecycle automatically:

.. literalinclude:: ../../examples/demo_system/model/component.py
   :language: python
   :start-at: @ar_template.swc_template(ports=[ports.FreeRunningTimer.Provide])
   :end-before: TimerComponent_Implementation =

How the Template Decorators Work Under the Hood
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Writing ``@ar_template.swc_template(...)`` on a ``def`` statement and then passing that name to
``workspace.apply(TimerComponent)`` relies purely on standard Python decorator syntax — no
metaclasses or AST rewriting are involved.

In Python, a decorator on a function:

.. code-block:: python

    @ar_template.swc_template(ports=[ports.FreeRunningTimer.Provide])
    def TimerComponent(swc, workspace):
        ...

is 100% identical to writing:

.. code-block:: python

    def _populate_timer(swc, workspace):
        ...

    TimerComponent = ar_template.swc_template(
        ports=[ports.FreeRunningTimer.Provide]
    )(_populate_timer)

Here is everything that happens, step by step:

1. **At module import time**:
   ``swc_template(...)`` constructs a normal ``SwComponentTemplate`` instance (specifically
   ``_FunctionSwComponentTemplate``), storing:

   * ``element_name = "TimerComponent"`` (taken from ``func.__name__``, or overridden via
     ``name="..."``),
   * ``component_class = ApplicationSoftwareComponentType`` (or ``CompositionSwComponentType`` for
     ``@composition_swc_template``, or any custom ``SwComponentType`` subclass via
     ``component_class=...``),
   * ``ports = (ports.FreeRunningTimer.Provide,)``, and
   * a reference to your function as ``self._populate_func``.

   Python then **rebinds** the module-level name ``TimerComponent`` to that template object instead
   of the raw function. That is why ``TimerComponent`` has ``.ref(workspace)``, ``.package(workspace)``,
   and can be passed to ``workspace.apply(TimerComponent)`` or ``SwcImplementationTemplate(..., TimerComponent)``.

2. **When ``workspace.apply(TimerComponent)`` runs**:

   * ``Workspace.apply`` runs any optional ``depends`` templates first.
   * It resolves the target package from ``(namespace_name, PackageRole.COMPONENT_TYPE)`` and checks
     if ``"TimerComponent"`` already exists. If it does, it returns the existing SWC immediately.
   * Otherwise, ``SwComponentTemplate.apply_to_package()`` runs the lifecycle:

     1. Constructs ``swc = ApplicationSoftwareComponentType("TimerComponent")``.
     2. Immediately calls ``package.append(swc)`` so ``swc.ref()`` and ``swc.root_collection()``
        work right away.
     3. Applies each endpoint in ``ports=[...]`` (auto-applying each port's interface and init
        constant templates on demand).
     4. Calls your decorated function ``populate(swc, workspace)``.
     5. Applies any ``PortApiOptions`` declared on endpoints (such as ``enable_take_address=True``)
        onto ``swc.internal_behavior``.
     6. If any exception is raised during steps 3–5, rolls back ``package.remove(swc)`` so the
        workspace is never left with a half-built component.

The same pattern powers ``@ar_template.element_template(package_role)``, which wraps a
``(workspace) -> ARElement`` function in an ``ElementTemplate[T]`` instance whose ``create()``
method simply calls your function:

.. literalinclude:: ../../examples/demo_system/model/portinterface.py
   :language: python
   :start-at: @ar_template.element_template
   :end-before: EcuM_CurrentMode_I =

When to Subclass Instead of Decorating
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Decorators are ideal for **singleton** definitions (one specific SWC or port interface in your
system). When you want a **parameterized** component recipe instantiated multiple times with
different names or settings, subclass ``ApplicationSwcTemplate`` or ``CompositionSwcTemplate``
directly:

.. code-block:: python

    class SensorChannelSwc(ar_template.ApplicationSwcTemplate):
        def __init__(self, channel_name: str, signal: ar_template.SignalTemplate) -> None:
            super().__init__(channel_name, ports=[signal.Send])
            self.signal = signal

        def populate(
            self,
            swc: ar_element.ApplicationSoftwareComponentType,
            workspace: ar_workspace.Workspace,
        ) -> None:
            behavior = swc.create_internal_behavior()
            behavior.create_runnable(f"{swc.name}_Run")
            behavior.create_timing_event(f"{swc.name}_Run", 0.010)

Exporting Split ARXML Documents
-------------------------------

Once your model is populated in a ``Workspace``, use ``create_document()`` and
``create_document_mapping()`` (or the ``[document.*]`` and ``[document_mapping.*]`` sections in
``config.toml``) to split packages into clean ARXML files ready for commercial toolchains:

.. literalinclude:: ../../examples/demo_system/arxml_export/generate_xml_using_config.py
   :language: python
   :start-at: def main()
   :end-before: if __name__
