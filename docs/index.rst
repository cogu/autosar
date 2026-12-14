Python AUTOSAR
==============

Welcome to the documentation for **Python AUTOSAR** (``autosar``), a Python 3.11+ library for
creating, reading, validating, and generating code from Classic AUTOSAR XML (ARXML) models.

Features
--------

* **ARXML Modeling & I/O** (``autosar.xml``): Create, read, and write Classic AUTOSAR 4.x XML
  models using fast ``lxml``-backed :class:`~autosar.xml.Reader` and :class:`~autosar.xml.Writer`
  classes (:doc:`guide/getting_started`, :doc:`guide/reading_arxml`).
* **Templates & Namespaces** (``autosar.xml.template``): Scale multi-component systems with
  reusable templates, decorators, and TOML-configured package layouts
  (:doc:`guide/templates_and_namespaces`).
* **Semantic Model** (``autosar.model``): Resolve type chains, port interfaces, runnables, and
  constants into a validated in-memory model for generators and downstream tools
  (:doc:`guide/semantic_model`).
* **RTE Contract-Phase Generator** (``autosar.generator``): Generate compilable C99 SWC contract
  headers directly from a ``Workspace`` (:doc:`guide/contract_phase_generator`).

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
