Internal Behavior
=================

These examples build on the consumer component from :doc:`software_components`.
For complete API signatures, see :doc:`../../api/elements_behavior`.

Behavior, exclusive areas, and runnables
----------------------------------------

:meth:`~autosar.xml.element.software_component.AtomicSoftwareComponentType.create_internal_behavior`
attaches a behavior to the component. The
:class:`~autosar.xml.element.internal_behavior.InternalBehavior` helpers also work
on a :class:`~autosar.xml.element.internal_behavior.SwcInternalBehavior`: they attach
constant and static memory, create exclusive areas, and specify how those areas may nest.
Pass existing area names to ``create_runnable`` to declare the areas that runnable can
enter and leave. The runnable's C symbol defaults to its name.

.. code-block:: python

   behavior = consumer.create_internal_behavior()
   behavior.create_constant_memory("StartupSpeed", default_speed, type_ref=speed_type_ref)
   behavior.create_static_memory("LastSpeed", constant_value, type_ref=speed_type_ref)
   state_lock = behavior.create_exclusive_area("StateLock")
   buffer_lock = behavior.create_exclusive_area("BufferLock")
   behavior.create_exclusive_area_nesting_order(
       "StateThenBuffer", [state_lock.ref(), buffer_lock.ref()],
   )
   behavior.create_exclusive_area_policy(state_lock.ref(), enum.ApiPrinciple.COMMON)
   run = behavior.create_runnable("UpdateSpeed", can_enter_leave="StateLock")

Memory, variables, and parameters
---------------------------------

The SWC-specific helpers add typed or C-defined instance memory, explicit or implicit
inter-runnable variables, and instance or shared parameters. Set data definition
properties on a specific instance with ``create_instantiation_data_def_props``.

.. code-block:: python

   instance_speed = behavior.create_ar_typed_per_instance_memory("Speed", type_ref=speed_type_ref)
   behavior.create_per_instance_memory("Counter", type="uint8", init_value="0")
   behavior.create_explicit_inter_runnable_variable("NextSpeed", type_ref=speed_type_ref)
   behavior.create_implicit_inter_runnable_variable("PreviousSpeed", type_ref=speed_type_ref)
   behavior.create_per_instance_parameter("InstanceLimit", type_ref=speed_type_ref)
   behavior.create_shared_parameter("SharedLimit", type_ref=speed_type_ref)
   behavior.create_instantiation_data_def_props(
       variable_instance=ar.AutosarVariableRef(local_variable_ref=instance_speed.ref()),
       sw_data_def_props=ar.SwDataDefPropsConditional(
           calibration_access=enum.SwCalibrationAccess.READ_ONLY,
       ),
   )

Included types, service dependencies, and port API options
----------------------------------------------------------

The included type and mode group sets can prefix their generated literal names.
Use ``create_service_dependency`` to declare a service the component needs and
``create_port_api_options`` to set RTE API options for a named port.

.. code-block:: python

   behavior.create_included_data_type_set(speed_type_ref, literal_prefix="Speed_")
   behavior.create_included_mode_declaration_group_set(driving_modes.ref(), prefix="Drive_")
   behavior.create_service_dependency("ModeManagement", service_needs=ar.BswMgrNeeds("ModeManager"))
   behavior.create_port_api_options("SpeedIn", enable_take_address=True)

Runnable access points
----------------------

:meth:`~autosar.xml.element.internal_behavior.RunnableEntity.create_port_access` resolves
an access specification like ``"READ:SpeedIn/Speed"`` against the component's ports.
Set the naming prefix for the access kind first. To create a trigger local to the
component instead of a port access, use
:meth:`~autosar.xml.element.internal_behavior.RunnableEntity.create_internal_triggering_point`.
Both helpers attach the access point directly to the runnable.

.. code-block:: python

   workspace.behavior_settings.set_value("data_read_access_prefix", "Read")
   run.create_port_access("READ:SpeedIn/Speed")
   run.create_internal_triggering_point("RefreshRequested")

Construct a standalone :class:`~autosar.xml.element.internal_behavior.VariableAccess`
when you need to supply port and data references explicitly. Use the ``with_args``
variants below when the additional constructor options are already in a dictionary.

.. code-block:: python

   access = ar.VariableAccess.make_from_port("ReadSpeed", speed_in.ref(), speed.ref())
   access_with_options = ar.VariableAccess.make_from_port_with_args(
       "ReadSpeedWithOptions", speed_in.ref(), speed.ref(), {"desc": "Read the current speed"},
   )
   trigger_ident = ar.ExternalTriggeringPointIdent.make_with_args(
       "Notify", {"desc": "Notify other components"},
   )
   mode_ident = ar.ModeAccessPointIdent.make_with_args("ReadDrivingMode", None)

RTE events
----------

The event helpers on :class:`~autosar.xml.element.internal_behavior.SwcInternalBehavior`
attach events to an existing runnable by short name. Pass explicit event names, as
shown below, or configure the appropriate naming prefixes in the workspace.
Timing periods are in seconds. For events tied to a port, the path is relative to
the component, not an absolute workspace path.

.. code-block:: python

   service_port = consumer.create_p_port("SpeedService", service)
   mode_out = consumer.create_p_port("PublishedMode", mode_interface)
   mode_in = consumer.create_r_port("RequestedMode", mode_interface)
   notify = ar.Trigger("Notify")
   trigger_interface = ar.TriggerInterface("Notifications", triggers=notify)
   interfaces.append(trigger_interface)
   trigger_in = consumer.create_r_port("Notifications", trigger_interface)

   behavior.create_background_event("UpdateSpeed", event_name="BackgroundUpdate")
   behavior.create_init_event("UpdateSpeed", event_name="InitializeSpeed")
   behavior.create_timing_event("UpdateSpeed", period=0.01, event_name="PeriodicUpdate")
   behavior.create_os_task_execution_event("UpdateSpeed", event_name="TaskUpdate")
   behavior.create_data_receive_error_event("UpdateSpeed", "SpeedIn/Speed", event_name="SpeedError")
   behavior.create_data_received_event("UpdateSpeed", "SpeedIn/Speed", event_name="SpeedReceived")
   behavior.create_operation_invoked_event(
       "UpdateSpeed", "SpeedService/CalculateSpeed", event_name="CalculateRequested",
   )
   behavior.create_swc_mode_manager_error_event("UpdateSpeed", "PublishedMode", event_name="ModeError")
   behavior.create_swc_mode_mode_switch_event(
       "UpdateSpeed", "RequestedMode/Driving", enum.ModeActivationKind.ON_ENTRY,
       event_name="StartedDriving",
   )
   behavior.create_external_trigger_event("UpdateSpeed", "Notifications/Notify", event_name="Notified")
   behavior.create_internal_trigger_event("UpdateSpeed", "RefreshRequested", event_name="Refreshed")

Send and write completion events
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

:meth:`~autosar.xml.element.internal_behavior.SwcInternalBehavior.create_data_send_completed_event`
references an explicit ``SEND`` access.
:meth:`~autosar.xml.element.internal_behavior.SwcInternalBehavior.create_data_write_completed_event`
references an implicit ``WRITE`` access. Create the access on the named runnable first.
The helper looks for exactly one access of the required kind for ``PortName/DataElementName``.
You can omit the data element name if the interface has only one element.

.. code-block:: python

   producer_behavior = producer.create_internal_behavior()
   publish = producer_behavior.create_runnable("Publish")
   workspace.behavior_settings.set_value("data_send_point_prefix", "Send")
   workspace.behavior_settings.set_value("data_write_access_prefix", "Write")
   publish.create_port_access(["SEND:SpeedOut/Speed", "WRITE:SpareSpeedOut/Speed"])
   producer_behavior.create_data_send_completed_event(
       "Publish", "SpeedOut/Speed", event_name="SpeedSent",
   )
   producer_behavior.create_data_write_completed_event(
       "Publish", "SpareSpeedOut", event_name="SpareSpeedWritten",
   )

To omit ``event_name``, configure ``data_send_completed_event_prefix`` or
``data_write_completed_event_prefix`` in the workspace behavior settings.

Event factories with explicit references
----------------------------------------

The event classes below also offer ``make`` factories. These build the instance
references from ordinary element references but do not attach the resulting event.
Use ``append_event`` when you want to add one of these events to the behavior.
``SwcModeSwitchEvent.make`` handles single-mode entry and exit; use the behavior's
``create_swc_mode_mode_switch_event`` with a pair of mode paths for transitions.

.. code-block:: python

   runnable_ref = run.ref()
   receive_error = ar.DataReceiveErrorEvent.make(
       "ExplicitReceiveError", runnable_ref, speed_in.ref(), speed.ref(),
   )
   received = ar.DataReceivedEvent.make("ExplicitReceived", runnable_ref, speed_in.ref(), speed.ref())
   triggered = ar.ExternalTriggerOccurredEvent.make(
       "ExplicitTrigger", runnable_ref, trigger_in.ref(), notify.ref(),
   )
   invoked = ar.OperationInvokedEvent.make(
       "ExplicitInvocation", runnable_ref, service_port.ref(), operation.ref(),
   )
   mode_error = ar.SwcModeManagerErrorEvent.make(
       "ExplicitModeError", runnable_ref, mode_out.ref(), mode_group.ref(),
   )
   mode_switch = ar.SwcModeSwitchEvent.make(
       "ExplicitModeEntry", runnable_ref, enum.ModeActivationKind.ON_ENTRY,
       mode_in.ref(), mode_group.ref(), driving.ref(),
   )
   behavior.append_event(received)
