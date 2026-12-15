Port Interfaces
===============

These examples use the workspace and speed type from :doc:`values_and_constants`.
For complete API signatures, see :doc:`../../api/elements_ports_and_modes`.

Data elements and parameters
----------------------------

:class:`~autosar.xml.element.port_interface.SenderReceiverInterface` and
:class:`~autosar.xml.element.port_interface.NvDataInterface` both provide a
``create_data_element`` method. Invalidation policies belong to the sender/receiver
interface and reference one of its data elements.
:meth:`~autosar.xml.element.port_interface.ParameterInterface.create_parameter`
attaches a parameter instead of a variable.

.. code-block:: python

   speed_interface = ar.SenderReceiverInterface("SpeedInterface")
   interfaces.append(speed_interface)
   speed = speed_interface.create_data_element("Speed", type_ref=speed_type_ref)
   speed_interface.create_invalidation_policy(speed.ref(), enum.HandleInvalid.KEEP)

   nv_interface = ar.NvDataInterface("StoredData")
   interfaces.append(nv_interface)
   nv_interface.create_data_element("LastSpeed", type_ref=speed_type_ref)

   parameter_interface = ar.ParameterInterface("Calibration")
   interfaces.append(parameter_interface)
   parameter_interface.create_parameter("SpeedLimit", type_ref=speed_type_ref)

Client/server operations
------------------------

Add operations and possible errors to a
:class:`~autosar.xml.element.port_interface.ClientServerInterface`.
:class:`~autosar.xml.element.port_interface.ClientServerOperation` provides shortcuts
for each argument direction, plus ``create_argument`` if the direction is already
stored in a variable. Reference a possible error by its full path.

.. code-block:: python

   service = ar.ClientServerInterface("SpeedService")
   interfaces.append(service)
   operation = service.create_operation("CalculateSpeed")
   error = service.create_possible_error("SensorFault", error_code=1)
   operation.create_possible_error_ref(str(error.ref()))
   operation.create_argument("SensorId", enum.ArgumentDirection.IN, type_ref=speed_type_ref)
   operation.create_in_argument("RawSpeed", type_ref=speed_type_ref)
   operation.create_inout_argument("FilteredSpeed", type_ref=speed_type_ref)
   operation.create_out_argument("Result", type_ref=speed_type_ref)

Mode groups
-----------

Create the mode declarations in a :class:`~autosar.xml.element.mode_declaration.ModeDeclarationGroup`,
then use :meth:`~autosar.xml.element.port_interface.ModeSwitchInterface.create_mode_group`
to add a prototype referencing that group to the interface.

.. code-block:: python

   driving_modes = ar.ModeDeclarationGroup("DrivingModes")
   modes.append(driving_modes)
   parked = driving_modes.create_mode_declaration("Parked", value=0)
   driving = driving_modes.create_mode_declaration("Driving", value=1)
   driving_modes.initial_mode_ref = parked.ref()

   mode_interface = ar.ModeSwitchInterface("DrivingMode")
   interfaces.append(mode_interface)
   mode_group = mode_interface.create_mode_group("CurrentMode", type_ref=driving_modes.ref())
