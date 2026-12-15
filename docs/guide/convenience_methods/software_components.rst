Software Components
===================

These examples use the speed interface from :doc:`port_interfaces` and the initial
value from :doc:`values_and_constants`. For complete API signatures, see
:doc:`../../api/elements_components`.

Communication specifications
----------------------------

:class:`~autosar.xml.element.software_component.ProvidePortComSpec` and
:class:`~autosar.xml.element.software_component.RequirePortComSpec` can derive a
communication specification from the interface and fill in member references automatically.
For a single data element, pass options such as ``init_value`` directly; for multiple data
elements, pass one options dictionary per member name. Use the non-queued factories when
you want to supply the data element reference yourself. These factories accept raw initial
values or existing value specifications.

.. code-block:: python

   sender_spec = ar.ProvidePortComSpec.make_from_port_interface(speed_interface, init_value=0)
   receiver_spec = ar.RequirePortComSpec.make_from_port_interface(speed_interface, init_value=0)
   explicit_sender_spec = ar.ProvidePortComSpec.make_non_queued_sender_com_spec(
       init_value=default_speed, data_element_ref=speed.ref(),
   )
   explicit_receiver_spec = ar.RequirePortComSpec.make_non_queued_receiver_com_spec(
       init_value=0, data_element_ref=speed.ref(),
   )

Ports
-----

On :class:`~autosar.xml.element.software_component.SwComponentType`,
``create_provide_port`` is an alias for ``create_p_port``, and ``create_require_port``
is an alias for ``create_r_port``. Use ``create_pr_port`` for a port with both roles.
The port builders also accept option dictionaries in place of communication specifications.

.. code-block:: python

   producer = ar.ApplicationSoftwareComponentType("SpeedProducer")
   consumer = ar.ApplicationSoftwareComponentType("SpeedConsumer")
   components.append(producer)
   components.append(consumer)

   producer.create_p_port("SpeedOut", speed_interface, com_spec=sender_spec)
   producer.create_provide_port("SpareSpeedOut", speed_interface, com_spec=explicit_sender_spec)
   speed_in = consumer.create_r_port("SpeedIn", speed_interface, com_spec=receiver_spec)
   consumer.create_require_port("SpareSpeedIn", speed_interface, com_spec=explicit_receiver_spec)
   consumer.create_pr_port("BidirectionalSpeed", speed_interface,
                           provided_com_spec={"init_value": 0}, required_com_spec={"init_value": 0})

Compositions and connectors
---------------------------

Use :meth:`~autosar.xml.element.software_component.CompositionSwComponentType.create_component_prototype`
to instantiate components inside a composition. The
:meth:`~autosar.xml.element.software_component.CompositionSwComponentType.create_connector`
helper uses ``"ComponentInstance/Port"`` for inner ports and ``"Port"`` for outer
ports. It selects the connector type from the two endpoints.

.. code-block:: python

   system = ar.CompositionSwComponentType("SpeedSystem")
   components.append(system)
   system.create_component_prototype(producer, "Producer")
   system.create_component_prototype(consumer, "Consumer")
   system.create_connector("Producer/SpeedOut", "Consumer/SpeedIn", workspace)
