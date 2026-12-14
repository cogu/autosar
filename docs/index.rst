Python AUTOSAR
==============

Welcome to the documentation for **Python AUTOSAR** (``autosar``), a Python 3.11+ library for
creating, reading, validating, and generating code from Classic AUTOSAR XML (ARXML) models.

Features
--------

* **AUTOSAR XML Modeling & I/O (``autosar.xml``)**: Build and round-trip Classic AUTOSAR R19-11
  through R22-11 (schema versions ``00048``–``00051``) packages, data types, computation methods,
  data constraints, constants, port interfaces, software components, internal behaviors, and
  compositions using fast ``lxml``-backed :class:`~autosar.xml.Reader` and
  :class:`~autosar.xml.Writer` classes.
* **Declarative Templates & Namespaces (``autosar.xml.template``)**: Scale large multi-team models
  with TOML-configurable namespaces, generic ``ElementTemplate[T]`` factories,
  ``@swc_template`` / ``@composition_swc_template`` decorators, and reusable ``PortTemplate`` /
  ``SignalTemplate`` definitions.
* **Semantic Model (``autosar.model``)**: Resolve ``TYPE_REFERENCE`` chains, ``DataTypeMappingSet``
  mappings, port interfaces, runnables, access points, constants, and value ranges into a clean
  in-memory representation for code generators and downstream tools such as ``py-apx``.
* **SWC RTE Contract-Phase Generator (``autosar.generator``)**: Generate ISO C99 contract-phase
  headers (``Rte_Type.h``, ``Rte_DataHandleType.h``, ``Rte_<SWC>_Type.h``, ``Rte_<SWC>.h``, plus
  optional standalone ``Platform_Types.h``, ``Std_Types.h``, ``ComStack_Types.h``, and ``Rte.h``)
  directly from an in-memory ``Workspace`` without writing intermediate ARXML files.

Supported AUTOSAR Releases
--------------------------

Generated ARXML documents target Classic AUTOSAR R22-11 by default and validate against:

* ``48`` — R19-11 (Classic AUTOSAR 4.5)
* ``49`` — R20-11 (Classic AUTOSAR 4.6)
* ``50`` — R21-11 (Classic AUTOSAR 4.7)
* ``51`` — R22-11 (Classic AUTOSAR 4.8, default)

Getting Started
---------------

Start with the :doc:`guide/index` for step-by-step tutorials, or jump straight to
:doc:`guide/getting_started`.

Project Links
-------------

* `Source code on GitHub <https://github.com/cogu/autosar>`_
* `Issue tracker <https://github.com/cogu/autosar/issues>`_
* `XML Element Index (GitHub Wiki) <https://github.com/cogu/autosar/wiki/XML-Index>`_

.. toctree::
   :hidden:
   :maxdepth: 2

   guide/index
   api/index
