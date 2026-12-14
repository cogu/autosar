Templates (``autosar.xml.template``)
====================================

Core Template Classes & Decorators
----------------------------------

.. autoclass:: autosar.xml.template.TemplateBase
   :members:

.. autoclass:: autosar.xml.template.GenericTemplate
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.template.ElementTemplate
   :members:
   :show-inheritance:

.. autofunction:: autosar.xml.template.element_template

Component Templates
-------------------

.. autoclass:: autosar.xml.template.SwComponentTemplate
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.template.ApplicationSwcTemplate
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.template.CompositionSwcTemplate
   :members:
   :show-inheritance:

.. autofunction:: autosar.xml.template.swc_template

.. autofunction:: autosar.xml.template.composition_swc_template

Port & Signal Templates
-----------------------

.. autoclass:: autosar.xml.template.PortApiOptions
   :members:

.. autoclass:: autosar.xml.template.PortEndpoint
   :members:

.. autoclass:: autosar.xml.template.ProvidePortEndpoint
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.template.RequirePortEndpoint
   :members:
   :show-inheritance:

.. autoclass:: autosar.xml.template.PortTemplate
   :members:

.. autoclass:: autosar.xml.template.SignalTemplate
   :members:
   :show-inheritance:

.. autofunction:: autosar.xml.template.apply_ports
