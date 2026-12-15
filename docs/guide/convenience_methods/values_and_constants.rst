Values and Constants
====================

These examples start the :doc:`../convenience_methods` walkthrough. For complete API
signatures, see :doc:`../../api/elements_math_and_constants` and
:doc:`../../api/elements_documentation`.

Descriptions, conversions, and limits
-------------------------------------

:meth:`~autosar.xml.element.documentation.MultiLanguageOverviewParagraph.make` wraps text
in an overview paragraph for a single language.
:class:`~autosar.xml.element.computation_method.Computation` has factories for discrete
text tables and linear conversions. :class:`~autosar.xml.element.constraint.DataConstraint`
has separate factories for physical limits and internal (encoded) limits.

.. code-block:: python

   import autosar.xml
   import autosar.xml.element as ar
   import autosar.xml.enumeration as enum

   description = ar.MultiLanguageOverviewParagraph.make(enum.Language.EN, "Measured speed")
   states = ar.Computation.make_value_table(["Stopped", "Moving"])
   conversion = ar.Computation.make_rational(scaling_factor=0.1, offset=0)
   physical_range = ar.DataConstraint.make_physical("SpeedPhysical", 0, 25.5)
   internal_range = ar.DataConstraint.make_internal("SpeedRaw", 0, 255)

Workspace setup
---------------

Create the packages and speed data type used throughout the walkthrough.

.. code-block:: python

   workspace = autosar.xml.Workspace()
   types = workspace.create_package("DataTypes")
   constants = workspace.create_package("Constants")
   interfaces = workspace.create_package("Interfaces")
   components = workspace.create_package("Components")
   modes = workspace.create_package("Modes")

   base_type = ar.SwBaseType("uint8", size=8, native_declaration="uint8")
   types.append(base_type)
   speed_type = ar.ImplementationDataType(
       "Speed", category="VALUE",
       sw_data_def_props=ar.SwDataDefPropsConditional(base_type_ref=base_type.ref()),
   )
   types.append(speed_type)
   speed_type_ref = speed_type.ref()

Value specifications and constants
----------------------------------

Use :meth:`~autosar.xml.element.constant.ValueSpecification.make_value` to turn Python
data into an AUTOSAR value specification. Use
:meth:`~autosar.xml.element.constant.ValueSpecification.make_value_with_check` when the
input could already be a value specification, a reference, or ``None``.
:meth:`~autosar.xml.element.constant.ConstantSpecification.make_constant` combines a
short name and a raw Python value into a packageable constant.

.. code-block:: python

   default_speed = ar.ValueSpecification.make_value(0)
   speed_constant = ar.ConstantSpecification.make_constant("DefaultSpeed", 0)
   constants.append(speed_constant)
   constant_value = ar.ValueSpecification.make_value_with_check(speed_constant.ref())
