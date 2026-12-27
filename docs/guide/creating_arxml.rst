Creating ARXML Files
====================

This guide walks through creating AUTOSAR elements and exporting valid ARXML files from Python.

Two Creation APIs
-----------------

``autosar.xml`` supports two ways of organizing and creating elements inside a
:class:`~autosar.xml.Workspace`:

1. **Simple API** *(covered below)*: Maps short user-defined keys to package paths using
   ``create_package_map()``, ``add_element()``, ``find_element()``, and ``get_package()``. Ideal
   for small scripts, utilities, and prototypes.
2. **Template & Namespace API**: Uses TOML- or Python-configured namespaces, ``@ar_template`` /
   ``ElementTemplate`` factories, ``@swc_template`` decorators, and reusable ``PortTemplate`` /
   ``SignalTemplate`` objects that automatically resolve dependencies across large multi-component
   projects. See :doc:`../concepts/templates_and_namespaces` for the full architectural guide.

Creating a Workspace and Packages
---------------------------------

Every model starts with a :class:`~autosar.xml.Workspace`. Use ``create_package_map()`` to create
a hierarchy of ``AR-PACKAGES`` and bind each package to a short lookup key, then retrieve any
package later with ``get_package()``:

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

Next, create an :class:`~autosar.xml.element.SwBaseType` followed by an
:class:`~autosar.xml.element.ImplementationDataType` referencing it.

.. note::

   An element must be attached to a package (for example via ``workspace.add_element(...)``)
   **before** calling its ``.ref()`` method. Calling ``.ref()`` on an unattached element returns
   ``None`` because its full AUTOSAR package path is not yet known. See
   :doc:`../concepts/workspaces_and_references` for more on how references work.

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

By default, ``write_documents()`` writes Classic AUTOSAR R23-11 (``schema_version=52``). Pass
``schema_version=48`` through ``51`` to target an earlier release.

Adding a ``TEXTTABLE`` CompuMethod
----------------------------------

To define enumeration literals on an ``ImplementationDataType``, attach a ``TEXTTABLE``
:class:`~autosar.xml.element.CompuMethod` using the ``Computation.make_value_table()`` helper:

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

Next Steps
----------

* :doc:`convenience_methods`: Reduce boilerplate when building deeply nested XML structures
  (constants, port interfaces, software components, and internal behavior) in either the Simple API
  or the Template API.
* :doc:`../concepts/templates_and_namespaces`: Scale to multi-component systems using namespaces
  and reusable element templates (also see ``examples/demo_system/``).
* Explore ``examples/xml/`` for focused examples of ports, port interfaces, constants, units,
  calibration data, components, and compositions.
