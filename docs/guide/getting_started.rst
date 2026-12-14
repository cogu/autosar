Getting Started
===============

This guide walks through installing **autosar** and creating, writing, and reading your first
AUTOSAR XML (ARXML) document using the **Simple API**.

Requirements
------------

* Python **3.11** or later
* ``lxml``
* ``cfile`` ``>= 0.5.2`` (required for ``autosar.generator``)

Two Modeling Styles
-------------------

``autosar.xml.Workspace`` supports two ways of organizing packages and elements:

1. **Simple API** *(covered below)*: Maps short user-defined keys to package paths using
   ``create_package_map()``, ``add_element()``, ``find_element()``, and ``get_package()``. Ideal
   for small scripts and prototypes.
2. **Template & Namespace API**: Uses namespaces, ``ElementTemplate[T]`` factories,
   ``@swc_template`` decorators, and reusable ``PortTemplate`` / ``SignalTemplate`` objects. Ideal
   for larger multi-component systems (see ``examples/demo_system/``).

Creating a Workspace
--------------------

Every model starts with a ``Workspace`` instance:

.. code-block:: python

    import autosar.xml

    workspace = autosar.xml.Workspace()

Creating Packages
-----------------

Use ``Workspace.create_package_map()`` to create a hierarchy of AR-PACKAGES and bind each package
to a convenient lookup key. Retrieve any created package later with ``Workspace.get_package()``:

.. code-block:: python

    import autosar.xml

    workspace = autosar.xml.Workspace()
    workspace.create_package_map(
        {
            "BaseTypes": "DataTypes/BaseTypes",
            "ImplementationDataTypes": "DataTypes/ImplementationDataTypes",
        }
    )
    print(workspace.get_package("BaseTypes").name)
    print(workspace.get_package("ImplementationDataTypes").name)

Output:

.. code-block:: text

    BaseTypes
    ImplementationDataTypes

Creating Data Types and Writing ARXML
-------------------------------------

Next, create a ``SwBaseType`` followed by an ``ImplementationDataType`` referencing it.

.. note::

   An element must be appended to a package (for example via ``workspace.add_element(...)``)
   **before** calling its ``.ref()`` method. Calling ``.ref()`` on an unattached element returns
   ``None`` because its full AUTOSAR package path is not yet known.

.. code-block:: python

    import os
    import autosar.xml
    import autosar.xml.element as ar_element
    import autosar.xml.enumeration as ar_enum

    workspace = autosar.xml.Workspace()
    workspace.create_package_map(
        {
            "BaseTypes": "DataTypes/BaseTypes",
            "ImplementationDataTypes": "DataTypes/ImplementationDataTypes",
        }
    )

    # Create uint8 base type
    uint8_base_type = ar_element.SwBaseType(
        "uint8",
        size=8,
        encoding=ar_enum.BaseTypeEncoding.UNSIGNED,
    )
    workspace.add_element("BaseTypes", uint8_base_type)

    # Create ImplementationDataType referencing the base type
    sw_data_def_props = ar_element.SwDataDefPropsConditional(
        base_type_ref=uint8_base_type.ref(),
    )
    inactive_active_t = ar_element.ImplementationDataType(
        "InactiveActive_T",
        category="VALUE",
        sw_data_def_props=sw_data_def_props,
    )
    workspace.add_element("ImplementationDataTypes", inactive_active_t)

    # Save the /DataTypes package and all its sub-packages to data/datatypes.arxml
    output_dir = os.path.abspath("data")
    os.makedirs(output_dir, exist_ok=True)
    workspace.set_document_root(output_dir)
    workspace.create_document("datatypes.arxml", packages="/DataTypes")
    workspace.write_documents()

By default, ``write_documents()`` writes Classic AUTOSAR R22-11 (``schema_version=51``). Pass
``schema_version=48`` through ``51`` to target an earlier release.

Adding a ``TEXTTABLE`` CompuMethod
----------------------------------

To define enumeration literals on an ``ImplementationDataType``, attach a ``TEXTTABLE``
``CompuMethod`` using the ``Computation.make_value_table()`` helper:

.. code-block:: python

    import os
    import autosar.xml
    import autosar.xml.element as ar_element
    import autosar.xml.enumeration as ar_enum

    workspace = autosar.xml.Workspace()
    workspace.create_package_map(
        {
            "BaseTypes": "DataTypes/BaseTypes",
            "ImplementationDataTypes": "DataTypes/ImplementationDataTypes",
            "CompuMethods": "DataTypes/CompuMethods",
        }
    )

    # Create SwBaseType
    uint8_base_type = ar_element.SwBaseType(
        "uint8",
        size=8,
        encoding=ar_enum.BaseTypeEncoding.UNSIGNED,
    )
    workspace.add_element("BaseTypes", uint8_base_type)

    # Create TEXTTABLE CompuMethod
    computation = ar_element.Computation.make_value_table(
        ["Inactive", "Active", "Error", "NotAvailable"]
    )
    compu_method = ar_element.CompuMethod(
        name="InactiveActive_T",
        int_to_phys=computation,
        category="TEXTTABLE",
    )
    workspace.add_element("CompuMethods", compu_method)

    # Create ImplementationDataType referencing SwBaseType and CompuMethod
    sw_data_def_props = ar_element.SwDataDefPropsConditional(
        base_type_ref=uint8_base_type.ref(),
        compu_method_ref=compu_method.ref(),
    )
    inactive_active_t = ar_element.ImplementationDataType(
        "InactiveActive_T",
        category="VALUE",
        sw_data_def_props=sw_data_def_props,
    )
    workspace.add_element("ImplementationDataTypes", inactive_active_t)

    # Write ARXML document
    output_dir = os.path.abspath("data")
    os.makedirs(output_dir, exist_ok=True)
    workspace.set_document_root(output_dir)
    workspace.create_document("datatypes.arxml", packages="/DataTypes")
    workspace.write_documents()

Reading ARXML Files
-------------------

Use ``autosar.xml.Reader`` to parse ARXML files or XML strings back into ``Document`` objects,
then look up any element by its full AUTOSAR reference path:

.. code-block:: python

    import os
    from autosar.xml import Reader

    file_path = os.path.join("data", "datatypes.arxml")
    reader = Reader()
    document = reader.read_file(file_path)

    data_type = document.find("/DataTypes/ImplementationDataTypes/InactiveActive_T")
    print(f"{data_type.name}: {type(data_type)}")

Output:

.. code-block:: text

    InactiveActive_T: <class 'autosar.xml.element.data_type.ImplementationDataType'>

For traversing entire package trees, loading multiple ARXML files into a single workspace, and
handling unsupported XML tags in third-party files, see :doc:`reading_arxml`.

Next Steps
----------

* Explore ``examples/xml/`` for focused examples of ports, port interfaces, constants, units,
  calibration data, components, and compositions.
* Explore ``examples/demo_system/`` for a complete multi-SWC system using namespaces, templates,
  ARXML export, and direct C99 RTE contract-phase header generation.
