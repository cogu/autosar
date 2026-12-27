XML Element Convenience Methods
===============================

Why Convenience Methods Exist
-----------------------------

Because ``autosar.xml`` mirrors the AUTOSAR XSD schema 1:1, constructing deeply nested XML trees
by hand can get verbose. For example, building a four-entry ``TEXTTABLE`` computation using raw
constructors requires wrapping every literal in a ``CompuConst`` inside a ``CompuScale``:

.. code-block:: python

    # Raw XML constructors (exact 1:1 schema representation)
    computation = ar_element.Computation(
        compu_scales=[
            ar_element.CompuScale(ar_element.CompuConst("Inactive"), 0, 0, label="Inactive"),
            ar_element.CompuScale(ar_element.CompuConst("Active"), 1, 1, label="Active"),
            ar_element.CompuScale(ar_element.CompuConst("Error"), 2, 2, label="Error"),
            ar_element.CompuScale(ar_element.CompuConst("NotAvailable"), 3, 3, label="NotAvailable"),
        ]
    )

    # Equivalent convenience method
    computation = ar_element.Computation.make_value_table(
        ["Inactive", "Active", "Error", "NotAvailable"]
    )

Both snippets produce the exact same ``autosar.xml`` objects and identical ARXML output. The
convenience methods simply hide repetitive wrapper elements (such as ``CompuScale``/``CompuConst``,
``VariableAccess``/``AutosarVariableRef``, ``NonqueuedSenderComSpec``, and ``MultilanguageLongName``)
while leaving the full low-level constructors available whenever you need fine-grained control.

Naming Conventions
------------------

Convenience methods work identically whether you organize your model with the **Simple API**
(:doc:`creating_arxml`) or the **Template & Namespace API**
(:doc:`../concepts/templates_and_namespaces`):

* **``make`` / ``make_*`` classmethods:** Build a standalone XML object (and its nested wrapper
  elements) from concise Python values—for example ``Computation.make_value_table()``,
  ``ConstantSpecification.make_constant()``, or ``ValueSpecification.make_value()``.
* **``create_*`` instance methods:** Construct a child element and attach it directly to its parent
  in one step—for example ``sr_interface.create_data_element()``, ``swc.create_provide_port()``, or
  ``internal_behavior.create_runnable()``.

.. note::

   When a helper needs a reference to another element, attach the target element to the workspace
   first so that ``.ref()`` returns its path.

Walkthrough
-----------

The following pages build a single speed-signal model step by step using convenience methods. To
run the snippets interactively, start with Values and Constants and continue in order in the same
Python session.

.. toctree::
   :maxdepth: 1

   convenience_methods/values_and_constants
   convenience_methods/port_interfaces
   convenience_methods/software_components
   convenience_methods/internal_behavior
