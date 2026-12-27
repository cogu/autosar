Workspaces, Packages, and References
====================================

Every AUTOSAR model in ``autosar.xml`` is organized inside a hierarchical tree of packages and
elements held by a :class:`~autosar.xml.Workspace`. Understanding how workspaces, documents, and
references fit together is the foundation for both reading and writing ARXML files.

What Is a ``Workspace``?
------------------------

An AUTOSAR project is rarely a single monolithic ARXML file—it is typically split across many
files (platform types, data types, port interfaces, constants, software components, and
compositions) that reference elements defined in other files.

A :class:`~autosar.xml.Workspace` acts as the in-memory container and lookup root for an entire
AUTOSAR project:

* **Package hierarchy:** Holds top-level :class:`~autosar.xml.element.Package` objects and nested
  sub-packages (created via ``workspace.make_packages("DataTypes/ImplementationDataTypes")``).
* **Cross-file reference resolution:** Provides ``workspace.find("/Path/To/Element")`` so any
  element, semantic model, or generator can resolve references regardless of which ARXML file an
  element came from.
* **Multi-document I/O:** Loads multiple ARXML files directly into one unified package tree via
  ``workspace.load_document()`` / ``workspace.load_documents()`` (preserving document metadata) and
  exports packages back into one or more ARXML files via ``workspace.write_documents()``.

.. code-block:: text

    Workspace
    ├── DataTypes                        (Package)
    │   ├── BaseTypes                    (Sub-package)
    │   │   └── uint16                   (SwBaseType)
    │   └── ImplementationDataTypes      (Sub-package)
    │       └── VehicleSpeed_T           (ImplementationDataType)
    ├── PortInterfaces                   (Package)
    │   └── VehicleSpeed_I               (SenderReceiverInterface)
    │       └── Speed                    (VariableDataPrototype)
    └── ComponentTypes                   (Package)
        └── VehicleMonitor               (ApplicationSoftwareComponentType)

``Document`` vs. ``Workspace``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* A :class:`~autosar.xml.Document` represents a **single ARXML file** on disk, including its
  ``schema_version``, ``file_info_comment``, ``admin_data``, and ``introduction``.
* A :class:`~autosar.xml.Workspace` merges the packages of **one or more documents** into a single
  searchable model (while tracking per-file provenance in ``workspace.loaded_documents``).

When you only need to inspect or write a single file, ``Document`` + ``Reader``/``Writer`` is
enough. Whenever references cross file boundaries—or when you use templates, ``autosar.model``,
or ``autosar.generator``—use a ``Workspace``.

Why References Matter in ARXML
------------------------------

AUTOSAR XML relies heavily on **path references** rather than nesting definitions inline. For
example, a ``VariableDataPrototype`` on a ``SenderReceiverInterface`` does not embed a copy of its
data type—it stores a typed XML reference element carrying both the path and a ``DEST`` attribute:

.. code-block:: xml

    <TYPE-TREF DEST="IMPLEMENTATION-DATA-TYPE">/DataTypes/ImplementationDataTypes/VehicleSpeed_T</TYPE-TREF>

In ``autosar.xml``, references are represented by typed :class:`~autosar.xml.reference.BaseRef`
subclasses (such as ``ImplementationDataTypeRef``, ``CompuMethodRef``, ``PortInterfaceRef``, or
``ConstantRef``):

* **Attach before calling ``.ref()``:** An element only knows its full path once it belongs to a
  package hierarchy. Calling ``elem.ref()`` before attaching ``elem`` to a ``Package`` returns
  ``None``.
* **Typed ``DEST`` values:** Each ``*Ref`` class carries the exact ``DEST`` subtype required by the
  AUTOSAR XSD schema (e.g., ``DEST="SW-BASE-TYPE"`` or ``DEST="SENDER-RECEIVER-INTERFACE"``),
  catching mismatched reference types early.
* **Resolving references:** Pass a reference (or its string representation) to ``workspace.find()``
  to obtain the target Python object:

.. code-block:: python

    import autosar.xml as ar_xml
    import autosar.xml.element as ar_element

    ws = ar_xml.Workspace()
    bt_pkg, idt_pkg = ws.make_packages(
        "DataTypes/BaseTypes",
        "DataTypes/ImplementationDataTypes",
    )

    uint16_bt = ar_element.SwBaseType("uint16", size=16)
    bt_pkg.append(uint16_bt)  # Must be attached before .ref() is available

    speed_idt = ar_element.ImplementationDataType(
        "VehicleSpeed_T",
        category="VALUE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(
            base_type_ref=uint16_bt.ref(),
        ),
    )
    idt_pkg.append(speed_idt)

    # Later, resolve the reference back to the SwBaseType object
    ref = speed_idt.sw_data_def_props.variants[0].base_type_ref
    resolved = ws.find(str(ref))
    assert resolved is uint16_bt

Direct Workspace API vs. Templates & Namespaces
-----------------------------------------------

For small scripts, examples, or one-off ARXML inspection, working directly with ``Workspace``,
``Package.append()``, and ``elem.ref()`` is simple and explicit.

As a project grows to dozens of data types, port interfaces, and software components, calling
``make_packages()`` and manually ordering every dependency becomes repetitive. That is where
:doc:`templates_and_namespaces` come in:

* **Namespaces** decouple your Python definitions from concrete package paths (configured once in
  TOML or Python) and map elements cleanly into multiple output ARXML files.
* **Templates** (``@ar_template`` / ``ElementTemplate``) declare dependencies between elements so
  ``workspace.apply()`` automatically creates each element once in dependency order and wires up
  references for you.

See :doc:`templates_and_namespaces` to learn how to structure larger projects, or
:doc:`semantic_model` to see how ``autosar.model`` resolves references into a ready-to-use graph
for code generators.
