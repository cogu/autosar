XML Element Convenience Methods
===============================

Use ``make`` and ``make_*`` methods to build objects without assembling every nested
element yourself. Use ``create_*`` methods on a parent to construct and attach a child
in one step. When a helper needs a reference, attach the target element to the workspace
first so that ``ref()`` can return its path.

The examples build a single speed-signal model. To run them, start with Values and
Constants and continue in order in the same Python session.

.. toctree::
   :maxdepth: 1

   convenience_methods/values_and_constants
   convenience_methods/port_interfaces
   convenience_methods/software_components
   convenience_methods/internal_behavior
