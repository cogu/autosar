Getting Started
===============

This page shows how to install **autosar** and load your first AUTOSAR XML (ARXML) file in a few
lines of Python.

Requirements
------------

* Python **3.11** or later
* ``lxml``
* ``cfile`` ``>= 0.5.2`` (optional runtime dependency used by ``autosar.generator``)

Installation
------------

.. note::

   ``autosar v0.5.x`` is the active development track leading toward the stable ``v0.6.0`` release
   and is **not** published on PyPI yet (``pip install autosar`` installs the legacy ``v0.4.x``
   release). Both ``cfile v0.5.x`` and ``autosar v0.5.x`` must currently be installed from GitHub.

1. Create and activate a Python virtual environment:

   .. code-block:: bash

       python -m venv .venv
       # Linux / macOS:
       source .venv/bin/activate
       # Windows (PowerShell):
       # .venv\Scripts\Activate.ps1

2. Clone ``cfile`` at tag ``v0.5.3`` and install it:

   .. code-block:: bash

       git clone --branch v0.5.3 --depth 1 https://github.com/cogu/cfile.git
       cd cfile
       pip install .
       cd ..

3. Clone ``autosar`` and install it:

   .. code-block:: bash

       git clone https://github.com/cogu/autosar.git
       cd autosar
       pip install .
       cd ..

Loading Your First ARXML File
-----------------------------

Create a small file named ``sample.arxml`` with two top-level packages:

.. code-block:: xml

    <AUTOSAR>
      <AR-PACKAGES>
        <AR-PACKAGE>
          <SHORT-NAME>Package1</SHORT-NAME>
        </AR-PACKAGE>
        <AR-PACKAGE>
          <SHORT-NAME>Package2</SHORT-NAME>
        </AR-PACKAGE>
      </AR-PACKAGES>
    </AUTOSAR>

Load the file with :class:`~autosar.xml.Reader` and print the package names:

.. code-block:: python

    from autosar.xml import Reader

    reader = Reader()
    document = reader.read_file("sample.arxml")

    for package in document.packages:
        print(package.name)

Output:

.. code-block:: text

    Package1
    Package2

Next Steps
----------

* :doc:`reading_arxml`: Traverse nested packages and elements, load multiple ARXML files into a
  single ``Workspace``, and handle unsupported tags in third-party files.
* :doc:`creating_arxml`: Build AUTOSAR data types, computation methods, and ARXML documents from
  Python.
