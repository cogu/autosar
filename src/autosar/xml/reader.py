"""
ARXML reader module
"""
import os
import re
import sys
# pylint: disable=duplicate-code
from typing import Iterable, Union, Any
import lxml.etree as ElementTree
import autosar.base as ar_base
import autosar.xml.document as ar_document
import autosar.xml.exception as ar_exception
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum

# Type aliases

MultiLanguageOverviewParagraph = ar_element.MultiLanguageOverviewParagraph
ProvidePortComSpecElement = Union[ar_element.SenderComSpec,
                                  ar_element.ModeSwitchSenderComSpec,
                                  ar_element.QueuedSenderComSpec,
                                  ar_element.NonqueuedSenderComSpec,
                                  ar_element.NvProvideComSpec,
                                  ar_element.ParameterProvideComSpec,
                                  ar_element.ServerComSpec]
RequirePortComSpecElement = Union[ar_element.QueuedReceiverComSpec,
                                  ar_element.NonqueuedReceiverComSpec,
                                  ar_element.NvRequireComSpec,
                                  ar_element.ParameterRequireComSpec,
                                  ar_element.ModeSwitchReceiverComSpec,
                                  ar_element.ClientComSpec]

RteEventElement = Union[ar_element.AsynchronousServerCallReturnsEvent,
                        ar_element.BackgroundEvent,
                        ar_element.DataReceivedEvent,
                        ar_element.DataReceiveErrorEvent,
                        ar_element.DataSendCompletedEvent,
                        ar_element.DataWriteCompletedEvent,
                        ar_element.ExternalTriggerOccurredEvent,
                        ar_element.InitEvent,
                        ar_element.InternalTriggerOccurredEvent,
                        ar_element.ModeSwitchedAckEvent,
                        ar_element.OperationInvokedEvent,
                        ar_element.OsTaskExecutionEvent,
                        ar_element.SwcModeManagerErrorEvent,
                        ar_element.SwcModeSwitchEvent,
                        ar_element.TimingEvent,
                        ar_element.TransformerHardErrorEvent]

# Helper classes


class WrappedElement:
    """
    Wrapped XML Element
    """

    def __init__(self, elem: ElementTree.Element) -> None:
        self._elem = elem
        self.is_accessed: bool = False

    @property
    def elem(self) -> ElementTree.Element:
        """
        Returns element with some book-keeping
        """
        self.is_accessed = True
        return self._elem


class ChildElementMap:
    """
    Container for ARXML child elements
    """

    def __init__(self, elem: ElementTree.Element) -> None:
        self.elements: dict[str, WrappedElement] = {}
        for child_elem in elem.findall('./*'):
            tag = str(child_elem.tag)
            if tag not in self.elements:
                self.elements[tag] = WrappedElement(child_elem)

    def get(self, tag: str) -> ElementTree.Element:
        """
        Returns unwrapped element if it exists
        """
        wrapped = self.elements.get(tag, None)
        if wrapped is not None:
            return wrapped.elem
        return None

    def skip(self, tag: str) -> None:
        """
        Touches element but does not return it.
        This is used to skip elements that are not implemented
        but where we don't want to warn about them not being
        supported.
        """
        wrapped = self.elements.get(tag, None)
        if wrapped is not None:
            wrapped.is_accessed = True

    def values(self) -> Iterable[WrappedElement]:
        """
        Returns values of inner dict
        """
        return self.elements.values()


# Reader class


class Reader:
    """Parser for Classic AUTOSAR XML (ARXML) documents and standalone elements.

    Args:
        warn_on_unprocessed_element: If ``True``, emit warnings to ``stderr`` when
            unsupported XML child tags are encountered.
        use_full_path_on_warning: If ``True``, include full file paths in warning
            messages instead of basenames.
        schema_version: Default AUTOSAR XML schema revision number used when parsing
            standalone elements or documents lacking a schema declaration.
    """

    def __init__(self,
                 warn_on_unprocessed_element: bool = True,
                 use_full_path_on_warning: bool = False,
                 schema_version: int = ar_base.DEFAULT_SCHEMA_VERSION) -> None:
        self.xml_root: ElementTree.Element = None
        self.file_path: str | None = None
        self.file_base_name: str | None = None
        self.warn_on_unprocessed_element = warn_on_unprocessed_element
        self.use_full_path_on_warning = use_full_path_on_warning
        self.observed_unsupported_elements: set[str] = set()
        self.cumulative_unsupported_elements: set[str] = set()
        self.schema_file: str = ''
        self._default_schema_version = schema_version
        self.schema_version = schema_version
        self.document: ar_document.Document | None = None
        self.stop_on_error = False
        self.switcher_collectable = {  # Collectable elements
            # CompuMethod
            'COMPU-METHOD': self._read_compu_method,

            # Common structure and general template elements
            'DATA-FILTER': self._read_data_filter,
            'AUTOSAR-ENGINEERING-OBJECT': self._read_autosar_engineering_object,
            'CODE': self._read_code,
            'TRIGGER': self._read_trigger,

            # DataType and DataDictionary elements
            'APPLICATION-ARRAY-DATA-TYPE': self._read_application_array_data_type,
            'APPLICATION-RECORD-DATA-TYPE': self._read_application_record_data_type,
            'APPLICATION-PRIMITIVE-DATA-TYPE': self._read_application_primitive_data_type,
            'SW-BASE-TYPE': self._read_sw_base_type,
            'SW-ADDR-METHOD': self._read_sw_addr_method,
            'IMPLEMENTATION-DATA-TYPE': self._read_implementation_data_type,
            'DATA-TYPE-MAPPING-SET': self._read_data_type_mapping_set,


            # Constraint elements
            'DATA-CONSTR': self._read_data_constraint,

            # Port interface
            'NV-DATA-INTERFACE': self._read_nv_data_interface,
            'PARAMETER-INTERFACE': self._read_parameter_interface,
            'SENDER-RECEIVER-INTERFACE': self._read_sender_receiver_interface,
            'CLIENT-SERVER-INTERFACE': self._read_client_server_interface,
            'MODE-SWITCH-INTERFACE': self._read_mode_switch_interface,
            'TRIGGER-INTERFACE': self._read_trigger_interface,

            # Unit elements
            'UNIT': self._read_unit,

            # Constant elements
            'CONSTANT-SPECIFICATION': self._read_constant_specification,
            'CONSTANT-SPECIFICATION-MAPPING-SET': self._read_constant_specification_mapping_set,

            # Mode declaration elements
            'MODE-DECLARATION-GROUP': self._read_mode_declaration_group,

            # System template elements
            'E-2-E-PROFILE-COMPATIBILITY-PROPS': self._read_e2e_profile_compatibility_props,

            # Software component elements
            'APPLICATION-SW-COMPONENT-TYPE': self._read_application_sw_component_type,
            'COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE': self._read_complex_device_driver_sw_component_type,
            'NV-BLOCK-SW-COMPONENT-TYPE': self._read_nv_block_sw_component_type,
            'ECU-ABSTRACTION-SW-COMPONENT-TYPE': self._read_ecu_abstraction_sw_component_type,
            'SENSOR-ACTUATOR-SW-COMPONENT-TYPE': self._read_sensor_actuator_sw_component_type,
            'SERVICE-SW-COMPONENT-TYPE': self._read_service_sw_component_type,
            'SERVICE-PROXY-SW-COMPONENT-TYPE': self._read_service_proxy_sw_component_type,
            'COMPOSITION-SW-COMPONENT-TYPE': self._read_composition_sw_component_type,
            'SWC-IMPLEMENTATION': self._read_swc_implementation,

        }
        # Value specification elements
        self.switcher_value_specification = {
            'TEXT-VALUE-SPECIFICATION': self._read_text_value_specification,
            'NUMERICAL-VALUE-SPECIFICATION': self._read_numerical_value_specification,
            'NOT-AVAILABLE-VALUE-SPECIFICATION': self._read_not_available_value_specification,
            'ARRAY-VALUE-SPECIFICATION': self._read_array_value_specification,
            'RECORD-VALUE-SPECIFICATION': self._read_record_value_specification,
            'APPLICATION-VALUE-SPECIFICATION': self._read_application_value_specification,
            'CONSTANT-REFERENCE': self._read_constant_reference,
            'REFERENCE-VALUE-SPECIFICATION': self._read_reference_value_specification,
            'NUMERICAL-RULE-BASED-VALUE-SPECIFICATION': self._read_numerical_rule_based_value_specification,
            'APPLICATION-RULE-BASED-VALUE-SPECIFICATION': self._read_application_rule_based_value_specification,
            'COMPOSITE-RULE-BASED-VALUE-SPECIFICATION': self._read_composite_rule_based_value_specification,
        }
        self.switcher_provided_com_spec = {
            'QUEUED-SENDER-COM-SPEC': self._read_queued_sender_com_spec,
            'MODE-SWITCH-SENDER-COM-SPEC': self._read_mode_switch_sender_com_spec,
            'NONQUEUED-SENDER-COM-SPEC': self._read_nonqueued_sender_com_spec,
            'NV-PROVIDE-COM-SPEC': self._read_nv_provider_com_spec,
            'PARAMETER-PROVIDE-COM-SPEC': self._read_parameter_provide_com_spec,
            'SERVER-COM-SPEC': self._read_server_com_spec,
        }
        self.switcher_required_com_spec = {
            'QUEUED-RECEIVER-COM-SPEC': self._read_queued_receiver_com_spec,
            'NONQUEUED-RECEIVER-COM-SPEC': self._read_nonqueued_receiver_com_spec,
            'NV-REQUIRE-COM-SPEC': self._read_nv_require_com_spec,
            'PARAMETER-REQUIRE-COM-SPEC': self._read_parameter_require_com_spec,
            'MODE-SWITCH-RECEIVER-COM-SPEC': self._read_mode_switch_receiver_com_spec,
            'CLIENT-COM-SPEC': self._read_client_com_spec,
        }
        self.switcher_rte_event = {
            'ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT': self._read_async_server_call_returns_event,
            'BACKGROUND-EVENT': self._read_background_event,
            'DATA-RECEIVE-ERROR-EVENT': self._read_data_receive_error_event,
            'DATA-RECEIVED-EVENT': self._read_data_received_event,
            'DATA-SEND-COMPLETED-EVENT': self._read_data_send_completed_event,
            'DATA-WRITE-COMPLETED-EVENT': self._read_data_write_completed_event,
            'EXTERNAL-TRIGGER-OCCURRED-EVENT': self._read_external_trigger_occured_event,
            'INIT-EVENT': self._read_init_event,
            'INTERNAL-TRIGGER-OCCURRED-EVENT': self._read_internal_trigger_occured_event,
            'MODE-SWITCHED-ACK-EVENT': self._read_mode_switched_ack_event,
            'OPERATION-INVOKED-EVENT': self._read_operation_invoked_event,
            'OS-TASK-EXECUTION-EVENT': self._read_os_task_execution_event,
            'SWC-MODE-MANAGER-ERROR-EVENT': self._read_swc_mode_manager_error_event,
            'SWC-MODE-SWITCH-EVENT': self._read_swc_mode_switch_event,
            'TIMING-EVENT': self._read_timing_event,
            'TRANSFORMER-HARD-ERROR-EVENT': self._read_transformer_hard_error_event,
        }
        self.switcher_non_collectable = {  # Non-collectable, used only for unit testing
            # Documentation elements
            'ANNOTATION': self._read_annotation,
            'ANNOTATION-TEXT': self._read_documentation_block,
            'BR': self._read_break,
            'DESC': self._read_multi_language_overview_paragraph,
            'E': self._read_emphasis_text,
            'IE': self._read_index_entry,
            'L-4': self._read_language_long_name,
            'L-1': self._read_language_paragraph,
            'L-5': self._read_language_verbatim,
            'LABEL': self._read_multi_language_long_name,
            'LONG-NAME': self._read_multi_language_long_name,
            'P': self._read_multi_language_paragraph,
            'DISPLAY-NAME': self._read_single_language_unit_names,
            'SUP': self._read_superscript,
            'SUB': self._read_subscript,
            'TT': self._read_technical_term,
            'VERBATIM': self._read_multi_language_verbatim,
            'USED-LANGUAGES': self._read_multi_language_plain_text,
            'DATE': self._read_date,
            'REVISION-LABEL': self._read_revision_label_string,
            # AdminData elements
            'SDG': self._read_special_data_group,
            'MODIFICATION': self._read_modification,
            'DOC-REVISION': self._read_doc_revision,
            'ADMIN-DATA': self._read_admin_data,
            'FILE-INFO-COMMENT': self._read_file_info_comment,
            # CompuMethod elements
            'COMPU-INTERNAL-TO-PHYS': self._read_computation,
            'COMPU-RATIONAL-COEFFS': self._read_compu_rational,
            'COMPU-SCALE': self._read_compu_scale,
            # Constant elements
            'VTF': self._read_numerical_or_text,
            'RULE-ARGUMENTS': self._read_rule_arguments,
            'RULE-BASED-VALUE-SPECIFICATION': self._read_rule_based_value_specification,
            'RULE-BASED-VALUES': self._read_rule_based_value_specification,
            # Constraint elements
            'SCALE-CONSTR': self._read_scale_constraint,
            'INTERNAL-CONSTRS': self._read_internal_constraint,
            'PHYS-CONSTRS': self._read_physical_constraint,
            'DATA-CONSTR-RULE': self._read_data_constraint_rule,
            # DataType and DataDictionary elements
            'BASE-TYPE-REF': self._read_sw_base_type_ref,
            'SW-BIT-REPRESENTATION': self._read_sw_bit_representation,
            'SW-DATA-DEF-PROPS-CONDITIONAL': self._read_sw_data_def_props_conditional,
            'SW-TEXT-PROPS': self._read_sw_text_props,
            'SW-POINTER-TARGET-PROPS': self._read_sw_pointer_target_props,
            'SYMBOL-PROPS': self._read_symbol_props,
            'IMPLEMENTATION-DATA-TYPE-ELEMENT': self._read_implementation_data_type_element,
            'APPLICATION-RECORD-ELEMENT': self._read_application_record_element,
            'ARGUMENT-DATA-PROTOTYPE': self._read_argument_data_prototype,
            'DATA-TYPE-MAP': self._read_data_type_map,
            'CONSTANT-SPECIFICATION-MAPPING': self._read_constant_specification_mapping,
            'SW-ARRAYSIZE': self._read_value_list,
            'MODE-REQUEST-TYPE-MAP': self._read_mode_request_type_map,
            # CalibrationData elements
            'SW-VALUES-PHYS': self._read_sw_values,
            'SW-AXIS-CONT': self._read_sw_axis_cont,
            'SW-VALUE-CONT': self._read_sw_value_cont,
            'RULE-BASED-AXIS-CONT': self._read_rule_based_axis_cont,
            'RULE-BASED-VALUE-CONT': self._read_rule_based_value_cont,
            'TRIGGER-PERIOD': self._read_multidimensional_time,
            'MULTIDIMENSIONAL-TIME': self._read_multidimensional_time,
            # Reference elements
            'PHYSICAL-DIMENSION-REF': self._read_physical_dimension_ref,
            'APPLICATION-DATA-TYPE-REF': self._read_application_data_type_ref,
            'CONSTANT-REF': self._read_constant_ref,
            # Port interface elements
            'INVALIDATION-POLICY': self._read_invalidation_policy,
            'APPLICATION-ERROR': self._read_application_error,
            'CLIENT-SERVER-OPERATION': self._read_client_server_operation,
            # ModeDeclaration elements
            'MODE-DECLARATION': self._read_mode_declaration,
            'MODE-MANAGER-ERROR-BEHAVIOR': self._read_mode_error_behavior,
            'MODE-USER-ERROR-BEHAVIOR': self._read_mode_error_behavior,
            'MODE-TRANSITION': self._read_mode_transition,
            'MODE-DECLARATION-GROUP-PROTOTYPE': self._read_mode_declaration_group_prototype,
            # SystemTemplate elements
            'END-TO-END-TRANSFORMATION-COM-SPEC-PROPS': self._read_e2e_transformation_com_spec_props,
            # Software component elements
            'MODE-SWITCHED-ACK': self._read_mode_switched_ack_request,
            'TRANSMISSION-PROPS': self._read_tranmsission_com_spec_props,
            'TRANSMISSION-ACKNOWLEDGE': self._read_transmission_acknowledgement_request,
            'RECEPTION-PROPS': self._read_reception_com_spec_props,
            'P-PORT-PROTOTYPE': self._read_provide_port_prototype,
            'R-PORT-PROTOTYPE': self._read_require_port_prototype,
            'PR-PORT-PROTOTYPE': self._read_pr_port_prototype,
            'SW-COMPONENT-PROTOTYPE': self._read_sw_component_prototype,
            'PROVIDER-IREF': self._read_port_in_composition_type_instance_ref,
            'REQUESTER-IREF': self._read_port_in_composition_type_instance_ref,
            'ASSEMBLY-SW-CONNECTOR': self._read_assembly_sw_connector,
            'DELEGATION-SW-CONNECTOR': self._read_delegation_sw_connector,
            'PASS-THROUGH-SW-CONNECTOR': self._read_pass_through_sw_connector,
            'R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF': self._read_r_mode_group_in_atomic_swc_instance_ref,
            # Service needs elements
            'BSW-MGR-NEEDS': self._read_bsw_mgr_needs,
            'COM-MGR-USER-NEEDS': self._read_com_mgr_user_needs,
            'CRYPTO-CERTIFICATE-KEY-SLOT-NEEDS': self._read_crypto_certificate_key_slot_needs,
            'CRYPTO-KEY-MANAGEMENT-NEEDS': self._read_crypto_key_management_needs,
            'CRYPTO-SERVICE-JOB-NEEDS': self._read_crypto_service_job_needs,
            'CRYPTO-SERVICE-NEEDS': self._read_crypto_service_needs,
            'DEVELOPMENT-ERROR': self._read_development_error,
            'DIAG-EVENT-DEBOUNCE-COUNTER-BASED': self._read_diag_event_debounce_counter_based,
            'DIAG-EVENT-DEBOUNCE-MONITOR-INTERNAL': self._read_diag_event_debounce_monitor_internal,
            'DIAG-EVENT-DEBOUNCE-TIME-BASED': self._read_diag_event_debounce_time_based,
            'DIAGNOSTIC-CLEAR-CONDITION-NEEDS': self._read_diagnostic_clear_condition_needs,
            'DIAGNOSTIC-COMMUNICATION-MANAGER-NEEDS': self._read_diagnostic_communication_manager_needs,
            'DIAGNOSTIC-COMPONENT-NEEDS': self._read_diagnostic_component_needs,
            'DIAGNOSTIC-CONTROL-NEEDS': self._read_diagnostic_control_needs,
            'DIAGNOSTIC-ENABLE-CONDITION-NEEDS': self._read_diagnostic_enable_condition_needs,
            'DIAGNOSTIC-EVENT-INFO-NEEDS': self._read_diagnostic_event_info_needs,
            'DIAGNOSTIC-EVENT-MANAGER-NEEDS': self._read_diagnostic_event_manager_needs,
            'DIAGNOSTIC-EVENT-NEEDS': self._read_diagnostic_event_needs,
            'DIAGNOSTIC-GENERIC-UDS-NEEDS': self._read_diagnostic_generic_uds_needs,
            'DIAGNOSTIC-INDICATOR-NEEDS': self._read_diagnostic_indicator_needs,
            'DIAGNOSTIC-IO-CONTROL-NEEDS': self._read_diagnostic_io_control_needs,
            'DIAGNOSTIC-OPERATION-CYCLE-NEEDS': self._read_diagnostic_operation_cycle_needs,
            'DIAGNOSTIC-REQUEST-FILE-TRANSFER-NEEDS': self._read_diagnostic_request_file_transfer_needs,
            'DIAGNOSTIC-RESPONSE-ON-EVENT-NEEDS': self._read_diagnostic_response_on_event_needs,
            'DIAGNOSTIC-ROUTINE-NEEDS': self._read_diagnostic_routine_needs,
            'DIAGNOSTIC-STORAGE-CONDITION-NEEDS': self._read_diagnostic_storage_condition_needs,
            'DIAGNOSTIC-UPLOAD-DOWNLOAD-NEEDS': self._read_diagnostic_upload_download_needs,
            'DIAGNOSTIC-VALUE-NEEDS': self._read_diagnostic_value_needs,
            'DIAGNOSTICS-COMMUNICATION-SECURITY-NEEDS': self._read_diagnostics_communication_security_needs,
            'DLT-USER-NEEDS': self._read_dlt_user_needs,
            'DO-IP-ACTIVATION-LINE-NEEDS': self._read_do_ip_activation_line_needs,
            'DO-IP-GID-NEEDS': self._read_do_ip_gid_needs,
            'DO-IP-GID-SYNCHRONIZATION-NEEDS': self._read_do_ip_gid_synchronization_needs,
            'DO-IP-POWER-MODE-STATUS-NEEDS': self._read_do_ip_power_mode_status_needs,
            'DO-IP-ROUTING-ACTIVATION-AUTHENTICATION-NEEDS': self._read_do_ip_routing_activation_authentication_needs,
            'DO-IP-ROUTING-ACTIVATION-CONFIRMATION-NEEDS': self._read_do_ip_routing_activation_confirmation_needs,
            'DTC-STATUS-CHANGE-NOTIFICATION-NEEDS': self._read_dtc_status_change_notification_needs,
            'ECU-STATE-MGR-USER-NEEDS': self._read_ecu_state_mgr_user_needs,
            'ERROR-TRACER-NEEDS': self._read_error_tracer_needs,
            'FUNCTION-INHIBITION-AVAILABILITY-NEEDS': self._read_function_inhibition_availability_needs,
            'FUNCTION-INHIBITION-NEEDS': self._read_function_inhibition_needs,
            'FURTHER-ACTION-BYTE-NEEDS': self._read_further_action_byte_needs,
            'GLOBAL-SUPERVISION-NEEDS': self._read_global_supervision_needs,
            'HARDWARE-TEST-NEEDS': self._read_hardware_test_needs,
            'IDS-MGR-CUSTOM-TIMESTAMP-NEEDS': self._read_ids_mgr_custom_timestamp_needs,
            'IDS-MGR-NEEDS': self._read_ids_mgr_needs,
            'INDICATOR-STATUS-NEEDS': self._read_indicator_status_needs,
            'J-1939-DCM-DM-19-SUPPORT': self._read_j1939_dcm_dm_19_support,
            'J-1939-RM-INCOMING-REQUEST-SERVICE-NEEDS': self._read_j1939_rm_incoming_request_service_needs,
            'J-1939-RM-OUTGOING-REQUEST-SERVICE-NEEDS': self._read_j1939_rm_outgoing_request_service_needs,
            'NV-BLOCK-NEEDS': self._read_nv_block_needs,
            'OBD-CONTROL-SERVICE-NEEDS': self._read_obd_control_service_needs,
            'OBD-INFO-SERVICE-NEEDS': self._read_obd_info_service_needs,
            'OBD-MONITOR-SERVICE-NEEDS': self._read_obd_monitor_service_needs,
            'OBD-PID-SERVICE-NEEDS': self._read_obd_pid_service_needs,
            'OBD-RATIO-DENOMINATOR-NEEDS': self._read_obd_ratio_denominator_needs,
            'OBD-RATIO-SERVICE-NEEDS': self._read_obd_ratio_service_needs,
            'POSSIBLE-ERROR-REACTION': self._read_possible_error_reaction,
            'RUNTIME-ERROR': self._read_runtime_error,
            'SECURE-ON-BOARD-COMMUNICATION-NEEDS': self._read_secure_on_board_communication_needs,
            'SUPERVISED-ENTITY-CHECKPOINT-NEEDS': self._read_supervised_entity_checkpoint_needs,
            'SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF-CONDITIONAL':
            self._read_supervised_entity_checkpoint_needs_ref_conditional,
            'SUPERVISED-ENTITY-NEEDS': self._read_supervised_entity_needs,
            'SYNC-TIME-BASE-MGR-USER-NEEDS': self._read_sync_time_base_mgr_user_needs,
            'TRANSIENT-FAULT': self._read_transient_fault,
            'VENDOR-SPECIFIC-SERVICE-NEEDS': self._read_vendor_specific_service_needs,
            'V-2-X-DATA-MANAGER-NEEDS': self._read_v2x_data_manager_needs,
            'V-2-X-FAC-USER-NEEDS': self._read_v2x_fac_user_needs,
            'V-2-X-M-USER-NEEDS': self._read_v2x_m_user_needs,
            'WARNING-INDICATOR-REQUESTED-BIT-NEEDS': self._read_warning_indicator_requested_bit_needs,
            # SWC internal behavior elements
            'AUTOSAR-VARIABLE-IN-IMPL-DATATYPE': self._read_variable_in_impl_data_instance_ref,
            'AUTOSAR-VARIABLE-IREF': self._read_variable_in_atomic_swc_type_instance_ref,
            'ACCESSED-VARIABLE': self._read_autosar_variable_ref,
            'VARIABLE-ACCESS': self._read_variable_access,
            'EXECUTABLE-ENTITY-ACTIVATION-REASON': self._read_executable_entity_activation_reason,
            'EXCLUSIVE-AREA': self._read_exclusive_area,
            'EXCLUSIVE-AREA-NESTING-ORDER': self._read_exclusive_area_nesting_order,
            'EXCLUSIVE-AREA-REF-CONDITIONAL': self._read_exclusive_area_ref_conditional,
            'SWC-EXCLUSIVE-AREA-POLICY': self._read_swc_exclusive_area_policy,
            'INCLUDED-DATA-TYPE-SET': self._read_included_data_type_set,
            'INCLUDED-MODE-DECLARATION-GROUP-SET': self._read_included_mode_declaration_group_set,
            'INSTANTIATION-DATA-DEF-PROPS': self._read_instantiation_data_def_props,
            'PER-INSTANCE-MEMORY': self._read_per_instance_memory,
            'DISABLED-MODE-IREF': self._read_r_mode_in_atomic_swc_instance_ref,
            'SWC-INTERNAL-BEHAVIOR': self._read_swc_internal_behavior,
            'RUNNABLE-ENTITY-ARGUMENT': self._read_runnable_entity_argument,
            'RUNNABLE-ENTITY': self._read_runnable_entity,
            'ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT': self._read_async_server_call_returns_event,
            'BACKGROUND-EVENT': self._read_background_event,
            'DATA-RECEIVE-ERROR-EVENT': self._read_data_receive_error_event,
            'DATA-RECEIVED-EVENT': self._read_data_received_event,
            'DATA-SEND-COMPLETED-EVENT': self._read_data_send_completed_event,
            'DATA-WRITE-COMPLETED-EVENT': self._read_data_write_completed_event,
            'EXTERNAL-TRIGGER-OCCURRED-EVENT': self._read_external_trigger_occured_event,
            'INIT-EVENT': self._read_init_event,
            'INTERNAL-TRIGGER-OCCURRED-EVENT': self._read_internal_trigger_occured_event,
            'MODE-SWITCHED-ACK-EVENT': self._read_mode_switched_ack_event,
            'OPERATION-INVOKED-EVENT': self._read_operation_invoked_event,
            'OS-TASK-EXECUTION-EVENT': self._read_os_task_execution_event,
            'SWC-MODE-MANAGER-ERROR-EVENT': self._read_swc_mode_manager_error_event,
            'SWC-MODE-SWITCH-EVENT': self._read_swc_mode_switch_event,
            'TIMING-EVENT': self._read_timing_event,
            'TRANSFORMER-HARD-ERROR-EVENT': self._read_transformer_hard_error_event,
            'PORT-DEFINED-ARGUMENT-VALUE': self._read_port_defined_argument_value,
            'COMMUNICATION-BUFFER-LOCKING': self._read_communication_buffer_locking,
            'PORT-API-OPTION': self._read_port_api_option,
            'ASYNCHRONOUS-SERVER-CALL-POINT': self._read_async_server_call_point,
            'SYNCHRONOUS-SERVER-CALL-POINT': self._read_sync_server_call_point,
            'ASYNCHRONOUS-SERVER-CALL-RESULT-POINT': self._read_async_server_call_result_point,
            'EXTERNAL-TRIGGERING-POINT': self._read_external_triggering_point,
            'INTERNAL-TRIGGERING-POINT': self._read_internal_triggering_point,
            'MODE-ACCESS-POINT': self._read_mode_access_point,
            'MODE-SWITCH-POINT': self._read_mode_switch_point,
            'AUTOSAR-PARAMETER-IREF': self._read_parameter_in_atomic_swc_type_instance_ref,
            'ACCESSED-PARAMETER': self._read_autosar_parameter_ref,
            'PARAMETER-ACCESS': self._read_parameter_access,
            'ROLE-BASED-DATA-ASSIGNMENT': self._read_role_based_data_assignment,
            'ROLE-BASED-DATA-TYPE-ASSIGNMENT': self._read_role_based_data_type_assignment,
            'ROLE-BASED-PORT-ASSIGNMENT': self._read_role_based_port_assignment,
            'SYMBOLIC-NAME-PROPS': self._read_symbolic_name_props,
            'SWC-SERVICE-DEPENDENCY': self._read_swc_service_dependency,
            'WAIT-POINT': self._read_wait_point,
        }
        self.switcher_all = {}
        self.switcher_all.update(self.switcher_collectable)
        self.switcher_all.update(self.switcher_value_specification)
        self.switcher_all.update(self.switcher_provided_com_spec)
        self.switcher_all.update(self.switcher_required_com_spec)
        self.switcher_all.update(self.switcher_non_collectable)
        self._switcher_type_name = {
            "ApplicationArrayElement": self._read_application_array_element,
            "ParameterDataPrototype": self._read_parameter_data_prototype,
            "VariableDataPrototype": self._read_variable_data_prototype,
        }

    def reset_diagnostics(self) -> None:
        """Clear both per-file and cumulative unsupported-element tracking sets."""
        self.observed_unsupported_elements = set()
        self.cumulative_unsupported_elements = set()

    def read_file(self, file_path: str | os.PathLike[str], stop_on_error: bool = False) -> ar_document.Document:
        """Parse an ARXML document from a file on disk.

        Args:
            file_path: Path to the ``.arxml`` file to read.
            stop_on_error: If ``True``, raise immediately on parse errors instead of
                continuing past unsupported elements.

        Returns:
            Parsed :class:`~autosar.xml.document.Document`.
        """
        path_str = os.fspath(file_path)
        self.document = None
        self.xml_root = ElementTree.ElementTree().parse(path_str)
        self.file_path = path_str
        self.file_base_name = os.path.basename(path_str)
        self.observed_unsupported_elements = set()
        self.stop_on_error = stop_on_error
        self._clean_namespace('http://autosar.org/schema/r4.0')
        self._read_root_element()
        self._read_packages()
        assert self.document is not None
        return self.document

    def read_files(
        self,
        file_paths: Iterable[str | os.PathLike[str]],
        stop_on_error: bool = False,
    ) -> list[ar_document.Document]:
        """Parse multiple ARXML files in order and return their :class:`~autosar.xml.document.Document` objects.

        Unsupported XML tags encountered across all files are aggregated in
        :attr:`cumulative_unsupported_elements`.

        Args:
            file_paths: Iterable of ``.arxml`` file paths to parse.
            stop_on_error: If ``True``, raise immediately on parse errors.

        Returns:
            List of parsed :class:`~autosar.xml.document.Document` instances.
        """
        return [self.read_file(path, stop_on_error=stop_on_error) for path in file_paths]

    def read_str(self, xml: str, stop_on_error: bool = False) -> None | ar_document.Document:
        """Parse an ARXML document from an XML string.

        Args:
            xml: Complete ``<AUTOSAR>`` XML document string.
            stop_on_error: If ``True``, raise immediately on parse errors instead of
                continuing past unsupported elements.

        Returns:
            Parsed :class:`~autosar.xml.document.Document`.
        """
        self.observed_unsupported_elements = set()
        self.document = None
        self.xml_root = ElementTree.fromstring(bytes(xml, encoding="utf-8"))
        self.file_path = ""
        self.file_base_name = ""
        self.stop_on_error = stop_on_error
        self._clean_namespace('http://autosar.org/schema/r4.0')
        self._read_root_element()
        self._read_packages()
        assert self.document is not None
        return self.document

    def read_str_elem(self, xml: str, type_name: str | None = None) -> None | ar_element.ARObject:
        """Parse a single standalone ARXML element snippet from a string.

        Primarily intended for unit tests and inspecting individual XML fragments.

        Args:
            xml: XML string representing a single AUTOSAR element.
            type_name: Optional Python element class name to disambiguate XML tags
                shared across multiple element types.

        Returns:
            Parsed :class:`~autosar.xml.base.ARObject` instance.

        Raises:
            NotImplementedError: If no reader is registered for the element tag or type.
        """
        self.observed_unsupported_elements = set()
        elem = ElementTree.fromstring(xml)
        if type_name is not None:
            read_method = self._switcher_type_name.get(type_name, None)
        else:
            read_method = self.switcher_all.get(elem.tag, None)
        if read_method is not None:
            return read_method(elem)
        else:
            raise NotImplementedError(f"Found no reader for '{elem.tag}'")

    # --- Utility methods

    def _report_unprocessed_elements(self, xml_elements: ChildElementMap):
        """
        Reports about unprocessed child elements
        """
        for xml_elem in [x.elem for x in xml_elements.values() if not x.is_accessed]:
            assert xml_elem is not None
            self._report_unprocessed_element(xml_elem)

    def _report_unprocessed_element(self, xml_elem: ElementTree.Element):
        """
        Reports about a single child element
        """
        if xml_elem.tag not in self.observed_unsupported_elements:
            self.observed_unsupported_elements.add(xml_elem.tag)
            self.cumulative_unsupported_elements.add(xml_elem.tag)
            if self.warn_on_unprocessed_element:
                if self.file_path is not None:
                    file = self.file_path if self.use_full_path_on_warning else self.file_base_name
                    print(f"{file}({xml_elem.sourceline}): Unprocessed element <{xml_elem.tag}>", file=sys.stderr)
                else:
                    print(f"Unprocessed element <{xml_elem.tag}>", file=sys.stderr)

    def _element_error_message(self, element: ElementTree.Element, message: str) -> str:
        """
        Generates an error message with file-name and source-line
        """
        file = self.file_path if self.use_full_path_on_warning else self.file_base_name
        header = f"{file}({element.sourceline}): "
        return header + message

    def _raise_parse_error(self, element: ElementTree.Element, message: str):
        """
        Raises an ARXML parse error with message
        """
        raise ar_exception.ParseError(self._element_error_message(element, message))

    def _clean_namespace(self, namespace: str) -> None:
        """
        Removes XML namespace in place.
        """
        wrapped = '{' + namespace + '}'
        wrapped_len = len(wrapped)
        for elem in self.xml_root.iter():
            if isinstance(elem.tag, str) and elem.tag.startswith(wrapped):
                elem.tag = elem.tag[wrapped_len:]

    def _read_boolean(self, value: str) -> bool:
        """
        Reads simpleType AR:BOOLEAN--SIMPLE
        """
        if value in ('0', 'false'):
            return False
        elif value in ('1', 'true'):
            return True
        else:
            raise ar_exception.ParseError('Not a boolean value: ' + str(value))

    def _read_number(self, text: str) -> int | float:
        """
        Attempts to convert text to either int or float
        """
        try:
            value = int(text)
        except ValueError:
            try:
                value = float(text)
            except ValueError as exc:
                raise ar_exception.ParseError(f"Not a number: {text}") from exc
        return value

    def _read_integer(self, text: str) -> int:
        """
        Reads AR:INTEGER
        """
        try:
            value = int(text, 0)
        except ValueError as exc:
            raise ar_exception.ParseError(f"Failed to parse integer: {text}") from exc
        return value

    def _read_positive_integer(self, text: str) -> int:
        """
        Reads AR:POSITIVE-INTEGER
        """
        value = self._read_integer(text)
        if value < 0:
            raise ar_exception.ParseError(f"Expected positive integer, got: {value}")
        return value

    # --- Abstract base classes

    def _read_referrable(self, element_map: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:REFERRABLE
        """
        short_name = element_map.get('SHORT-NAME')
        if short_name is not None:
            data['name'] = short_name.text
        else:
            raise ar_exception.ParseError(
                "Missing required element SHORT-NAME")
        xml_long_name = element_map.get('LONG-NAME')
        if xml_long_name is not None:
            data['long_name'] = self._read_multi_language_long_name(
                xml_long_name)

    def _read_multi_language_referrable(self, element_map: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:MULTILANGUAGE-REFERRABLE
        """
        xml_long_name = element_map.get('LONG-NAME')
        if xml_long_name is not None:
            data['long_name'] = self._read_multi_language_long_name(xml_long_name)

    def _read_identifiable(self, element_map: ChildElementMap, attr: dict, data: dict) -> None:
        """
        Reads group AR:IDENTIFIABLE
        """
        self._read_identifiable_attributes(attr, data)
        xml_child: ElementTree.Element | None = None
        xml_child = element_map.get('DESC')
        if xml_child is not None:
            data['desc'] = self._read_multi_language_overview_paragraph(
                xml_child)
        xml_child = element_map.get('CATEGORY')
        if xml_child is not None:
            data['category'] = xml_child.text
        xml_child = element_map.get('ADMIN-DATA')
        if xml_child is not None:
            data['admin_data'] = self._read_admin_data(xml_child)
        xml_child = element_map.get('INTRODUCTION')
        if xml_child is not None:
            data['introduction'] = self._read_documentation_block(xml_child)
        xml_child = element_map.get('ANNOTATIONS')
        if xml_child is not None:
            data['annotations'] = self._read_annotations(xml_child)

    def _read_identifiable_attributes(self, attr: dict, data: dict) -> None:
        uuid = attr.get('UUID', None)
        if uuid is not None:
            data['uuid'] = uuid

    # AdminData

    def _read_special_data_group(self, xml_element: ElementTree.Element) -> ar_element.SpecialDataGroup:
        """
        Reads complex type AR:SDG
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_special_data_group_internal(xml_element, data)
        return ar_element.SpecialDataGroup(**data)

    def _read_special_data_group_internal(self, xml_element: ElementTree.Element, data: dict) -> None:
        """
        Reads group AR:SDG
        """
        if "GID" in xml_element.attrib:
            data["gid"] = xml_element.attrib["GID"]
        xml_child = xml_element.find("./SDG-CAPTION")
        if xml_child is not None:
            data["caption"] = xml_child.text
        content: list[Any] = []
        for xml_child in xml_element.findall("./*"):
            if xml_child.tag == "SD":
                gid = xml_child.attrib.get("GID")
                if gid:
                    content.append((gid, xml_child.text))
                else:
                    content.append(xml_child.text)
            elif xml_child.tag == "SDF":
                gid = xml_child.attrib.get("GID")
                value = self._read_number(xml_child.text)
                if gid:
                    content.append((gid, value))
                else:
                    content.append(value)
            elif xml_child.tag == "SDG":
                child = self._read_special_data_group(xml_child)
                content.append({"gid": child.gid, "caption": child.caption, "content": child.content})
        if len(content) > 0:
            data["content"] = content

    def _read_modification(self, xml_element: ElementTree.Element) -> ar_element.Modification:
        """
        Reads complex type AR:MODIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_modification_group(child_elements, data)
        return ar_element.Modification(**data)

    def _read_modification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:MODIFICATION
        """
        xml_child = child_elements.get("CHANGE")
        if xml_child is not None:
            data["change"] = self._read_multi_language_overview_paragraph(xml_child)
        xml_child = child_elements.get("REASON")
        if xml_child is not None:
            data["reason"] = self._read_multi_language_overview_paragraph(xml_child)

    def _read_doc_revision(self, xml_element: ElementTree.Element) -> ar_element.DocRevision:
        """
        Reads complex type AR:DOC-REVISION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_doc_revision_group(child_elements, data)
        return ar_element.DocRevision(**data)

    def _read_doc_revision_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DOC-REVISION
        """
        xml_child = child_elements.get("REVISION-LABEL")
        if xml_child is not None:
            data["revision_label"] = self._read_revision_label_string(xml_child)
        xml_child = child_elements.get("REVISION-LABEL-P1")
        if xml_child is not None:
            data["revision_label_p1"] = self._read_revision_label_string(xml_child)
        xml_child = child_elements.get("REVISION-LABEL-P2")
        if xml_child is not None:
            data["revision_label_p2"] = self._read_revision_label_string(xml_child)
        xml_child = child_elements.get("STATE")
        if xml_child is not None:
            data["state"] = xml_child.text
        xml_child = child_elements.get("ISSUED-BY")
        if xml_child is not None:
            data["issued_by"] = xml_child.text
        xml_child = child_elements.get("DATE")
        if xml_child is not None:
            data["date"] = self._read_date(xml_child)
        xml_child = child_elements.get("MODIFICATIONS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./MODIFICATION"):
                elements.append(self._read_modification(xml_grand_child))
            data["modifications"] = elements

    def _read_admin_data(self, xml_element: ElementTree.Element) -> ar_element.AdminData:
        """
        Reads complex type AR:ADMIN-DATA
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_admin_data_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AdminData(**data)

    def _read_admin_data_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ADMIN-DATA
        """
        xml_child = child_elements.get('LANGUAGE')
        if xml_child is not None:
            data["language"] = ar_enum.xml_to_enum(ar_enum.Language, xml_child.text)
        xml_child = child_elements.get('USED-LANGUAGES')
        if xml_child is not None:
            data["used_languages"] = self._read_multi_language_plain_text(xml_child)
        xml_child = child_elements.get("DOC-REVISIONS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./DOC-REVISION"):
                elements.append(self._read_doc_revision(xml_grand_child))
            data["doc_revisions"] = elements
        xml_child = child_elements.get('SDGS')
        if xml_child is not None:
            data['sdgs'] = self._read_admin_data_sdgs(xml_child)

    def _read_admin_data_sdgs(self, xml_element: ElementTree.Element) -> list:
        """
        Reads SDGS element in ADMIN-DATA
        """
        sdg_list = []
        for xml_child in xml_element.findall('./SDG'):
            sdg = self._read_special_data_group(xml_child)
            sdg_list.append(sdg)
        return sdg_list

    # --- AUTOSAR Document

    def _read_root_element(self) -> None:
        self._read_schema_version()
        file_path = self.file_path if self.file_path else None
        self.document = ar_document.Document(schema_version=self.schema_version, file_path=file_path)
        child_elements = ChildElementMap(self.xml_root)
        xml_child = child_elements.get('FILE-INFO-COMMENT')
        if xml_child is not None:
            self.document.file_info_comment = self._read_file_info_comment(xml_child)
        xml_child = child_elements.get('ADMIN-DATA')
        if xml_child is not None:
            self.document.admin_data = self._read_admin_data(xml_child)
        xml_child = child_elements.get('INTRODUCTION')
        if xml_child is not None:
            self.document.introduction = self._read_documentation_block(xml_child)
        child_elements.skip('AR-PACKAGES')
        self._report_unprocessed_elements(child_elements)

    def _read_schema_version(self) -> None:
        self.schema_file = ''
        self.schema_version = self._default_schema_version
        for key in self.xml_root.attrib.keys():
            if key.endswith('schemaLocation'):
                match = re.search(r'AUTOSAR_(\d+).xsd',
                                  self.xml_root.attrib[key])
                if match is not None:
                    self.schema_file = 'AUTOSAR_' + match.group(1) + '.xsd'
                    self.schema_version = int(match.group(1))

    def _read_file_info_comment(self, xml_element: ElementTree.Element) -> ar_element.FileInfoComment:
        """
        Reads complex type AR:FILE-INFO-COMMENT
        Multi-tagged: False
        """
        child_elements = ChildElementMap(xml_element)
        sdgs: list[ar_element.SpecialDataGroup] | None = None
        xml_sdgs = child_elements.get('SDGS')
        if xml_sdgs is not None:
            sdgs = self._read_admin_data_sdgs(xml_sdgs)
        self._report_unprocessed_elements(child_elements)
        return ar_element.FileInfoComment(sdgs=sdgs)

    # AUTOSAR Package

    def _read_packages(self):
        assert self.document is not None
        for xml_node in self.xml_root.findall('./AR-PACKAGES/*'):
            if xml_node.tag == 'AR-PACKAGE':
                package = self._read_package(xml_node)
                self.document.append(package)

    def _read_package(self, elem: ElementTree.Element) -> ar_element.Package:
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(elem)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, elem.attrib, data)
        package = ar_element.Package(**data)
        self._read_package_group(child_elements, package)
        self._report_unprocessed_elements(child_elements)
        return package

    def _read_package_group(self, element_map: ChildElementMap, package: ar_element.Package) -> None:
        """
        Reads group AR:AR-PACKAGE
        """
        # REFERECE-BASES not implemented
        xml_elements = element_map.get('ELEMENTS')
        xml_packages = element_map.get('AR-PACKAGES')
        # VARIATION-POINT will not be supported
        if xml_elements is not None:
            self._read_package_elements(package, xml_elements)
        if xml_packages is not None:
            self._read_sub_packages(package, xml_packages)

    def _read_package_elements(self, package: ar_element.Package, xml_elements: ElementTree.Element) -> None:
        """
        Reads AR:AR-PACKAGE.ELEMENTS
        """
        for xml_child_elem in xml_elements.findall('./*'):
            read_method = self.switcher_collectable.get(
                xml_child_elem.tag, None)
            if read_method is not None:
                try:
                    element = read_method(xml_child_elem)
                    assert isinstance(element, ar_element.ARElement)
                    package.append(element)
                except ar_exception.ParseError as exc:
                    msg = "Parse error encountered while reading element starting on this line"
                    message = self._element_error_message(xml_child_elem, msg)
                    if self.stop_on_error:
                        raise ar_exception.ParseError(message) from exc
                    print(message + ":")
                    print("    " + str(exc))
                except ar_exception.DuplicateElement as exc:
                    message = self._element_error_message(xml_child_elem,
                                                          str(exc))
                    if self.stop_on_error:
                        raise ar_exception.DuplicateElement(message) from exc
                    print(message)
            else:
                self._report_unprocessed_element(xml_child_elem)

    def _read_sub_packages(self, package: ar_element.Package, xml_packages: ElementTree.Element) -> None:
        """
        Reads AR:AR-PACKAGE.ELEMENTS
        """
        for xml_child_package in xml_packages.findall('./AR-PACKAGE'):
            child_package = self._read_package(xml_child_package)
            assert isinstance(child_package, ar_element.Package)
            package.append(child_package)

    # --- Documentation elements

    def _read_annotation(self, xml_elem: ElementTree.Element) -> ar_element.Annotation:
        """
        Reads complex type AR:ANNOTATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_general_annotation(xml_elem, data)
        elem = ar_element.Annotation(**data)
        return elem

    def _read_annotations(self, xml_elem: ElementTree.Element) -> list[ar_element.Annotation]:
        """
        Reads unbounded list of AR:ANNOTATION
        """
        elements = []
        for xml_child in xml_elem.findall('./ANNOTATION'):
            elements.append(self._read_annotation(xml_child))
        return elements

    def _read_general_annotation(self, xml_elem: ElementTree.Element, data: dict) -> None:
        """
        Reads group AR:GENERAL-ANNOTATION
        """
        xml_label = xml_elem.find('./LABEL')
        xml_origin = xml_elem.find('./ANNOTATION-ORIGIN')
        xml_text = xml_elem.find('./ANNOTATION-TEXT')

        if xml_label is not None:
            data['label'] = self._read_multi_language_long_name(xml_label)
        if xml_origin is not None:
            data['origin'] = xml_origin.text
        if xml_text is not None:
            data['text'] = self._read_documentation_block(xml_text)

    def _read_break(self, xml_elem: ElementTree.Element) -> ar_element.Break:  # pylint: disable=unused-argument
        """
        Reads complex type AR:BR
        Multi-tagged: False
        """
        return ar_element.Break()

    def _read_documentation_block(self, xml_elem: ElementTree.Element) -> ar_element.DocumentationBlock:
        """
        Reads complex type AR:DOCUMENTATION-BLOCK
        Multi-tagged: True
        """
        elem = ar_element.DocumentationBlock()
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'P':
                elem.append(
                    self._read_multi_language_paragraph(xml_child_elem))
            elif xml_child_elem.tag == 'VERBATIM':
                elem.append(self._read_multi_language_verbatim(xml_child_elem))
            else:
                self._report_unprocessed_element(xml_child_elem)
        return elem

    def _read_emphasis_text(self, elem: ElementTree.Element) -> ar_element.EmphasisText:
        """
        Reads complex type AR:EMPHASIS-TEXT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_emphasis_text_attr(elem.attrib, data)
        emphasis = ar_element.EmphasisText(elem.text, **data)
        for child in elem.findall('./*'):
            if child.tag == 'SUB':
                emphasis.elements.append(self._read_subscript(child))
            elif child.tag == 'SUP':
                emphasis.elements.append(self._read_superscript(child))
            elif child.tag == 'TT':
                emphasis.elements.append(self._read_technical_term(child))
            else:
                self._report_unprocessed_element(child)
            if child.tail:
                emphasis.elements.append(child.tail)
        return emphasis

    def _read_emphasis_text_attr(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:EMPHASIS-TEXT
        """
        if 'COLOR' in attrib:
            data['color'] = str(attrib['COLOR'])
        if 'FONT' in attrib:
            data['font'] = ar_enum.xml_to_enum(ar_enum.EmphasisFont, attrib['FONT'], self.schema_version)
        if 'TYPE' in attrib:
            data['type'] = ar_enum.xml_to_enum(ar_enum.EmphasisType, attrib['TYPE'], self.schema_version)

    def _read_index_entry(self, elem: ElementTree.Element) -> ar_element.IndexEntry:
        """
        Reads complex type AR:INDEX-ENTRY
        Multi-tagged: False

        Limitations: Doesn't support child-elements even though it's allowed in the scehema
        """
        return ar_element.IndexEntry(elem.text or '')

    def _read_technical_term(self,
                             elem: ElementTree.Element) -> ar_element.TechnicalTerm:
        """
        Reads complex type AR:TT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_technical_term_attr(elem.attrib, data)
        if len(elem.findall('./*')) > 0:
            self._raise_parse_error(
                elem, 'Child elements in "AR:TT" not allowed')
        data['text'] = elem.text or ''
        return ar_element.TechnicalTerm(**data)

    def _read_technical_term_attr(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:TT
        """
        if 'TEX-RENDER' in attrib:
            data['tex_render'] = str(attrib['TEX-RENDER'])
        if 'TYPE' in attrib:
            data['type'] = str(attrib['TYPE'])

    def _read_superscript(self, elem: ElementTree.Element) -> ar_element.Superscript:
        """
        Reads complex type AR:SUPSCRIPT
        Multi-tagged: False
        """
        return ar_element.Superscript(elem.text or '')

    def _read_subscript(self, elem: ElementTree.Element) -> ar_element.Subscript:
        """
        Reads complex type AR:SUPSCRIPT
        Multi-tagged: False
        """
        return ar_element.Subscript(elem.text or '')

    def _read_multi_language_long_name(self, xml_elem: ElementTree.Element) -> ar_element.MultilanguageLongName:
        """
        Reads complex type AR:MULTILANGUAGE-LONG-NAME
        Multi-tagged: True
        """
        assert xml_elem.tag in {'LONG-NAME', 'LABEL'}
        elem = ar_element.MultilanguageLongName()
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'L-4':
                elem.append(self._read_language_long_name(xml_child_elem))
        return elem

    def _read_language_long_name(self, xml_elem: ElementTree.Element) -> ar_element.LanguageLongName:
        """
        Reads complex type AR:L-LONG-NAME
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_language_specific_attr(xml_elem.attrib, data)
        elem = ar_element.LanguageLongName(data['language'])
        self._read_mixed_content_for_long_name(xml_elem, elem)
        return elem

    def _read_language_specific_attr(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:LANGUAGE-SPECIFIC
        """
        data['language'] = ar_enum.xml_to_enum(ar_enum.Language, attrib['L'])  # L is a mandatory attribute

    def _read_mixed_content_for_long_name(self,
                                          xml_elem: ElementTree.Element,
                                          elem: ar_element.LanguageLongName) -> None:
        """
        Reads group AR:MIXED-CONTENT-FOR-LONG-NAME

        This includes reading mixed content from L-LONG-NAME or
        SINGLE-LANGUAGE-LONG-NAME
        """
        if xml_elem.text:
            elem.append(xml_elem.text)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'E':
                elem.append(self._read_emphasis_text(xml_child_elem))
            elif xml_child_elem.tag == 'IE':
                elem.append(self._read_index_entry(xml_child_elem))
            elif xml_child_elem.tag == 'SUB':
                elem.append(self._read_subscript(xml_child_elem))
            elif xml_child_elem.tag == 'SUP':
                elem.append(self._read_superscript(xml_child_elem))
            elif xml_child_elem.tag == 'TT':
                elem.append(self._read_technical_term(xml_child_elem))
            else:
                self._raise_parse_error(
                    xml_child_elem, f"Invalid element: <{xml_child_elem.tag}>")
            if xml_child_elem.tail:
                elem.append(xml_child_elem.tail)

    def _read_multi_language_overview_paragraph(self,
                                                xml_elem: ElementTree.Element) -> MultiLanguageOverviewParagraph:
        """
        Reads complex type AR:MULTI-LANGUAGE-OVERVIEW-PARAGRAPH
        Multi-tagged: True
        """
        assert xml_elem.tag in {'DESC', 'ITEM-LABEL', 'CHANGE', 'REASON'}
        elem = MultiLanguageOverviewParagraph()
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'L-2':
                elem.append(
                    self._read_language_overview_paragraph(xml_child_elem))
        return elem

    def _read_language_overview_paragraph(self,
                                          xml_elem: ElementTree.Element) -> ar_element.LanguageOverviewParagraph:
        """
        Reads complex type AR:L-OVERVIEW-PARAGRAPH
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_language_specific_attr(xml_elem.attrib, data)
        elem = ar_element.LanguageOverviewParagraph(data['language'])
        self._read_mixed_content_for_overview_paragraph(xml_elem, elem)
        return elem

    def _read_mixed_content_for_overview_paragraph(self,
                                                   xml_elem: ElementTree.Element,
                                                   elem: ar_element.LanguageOverviewParagraph) -> None:
        """
        Reads group AR:MIXED-CONTENT-FOR-OVERVIEW-PARAGRAPH
        """
        if xml_elem.text:
            elem.append(xml_elem.text)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'BR':
                elem.append(self._read_break(xml_child_elem))
            elif xml_child_elem.tag == 'E':
                elem.append(self._read_emphasis_text(xml_child_elem))
            elif xml_child_elem.tag == 'IE':
                elem.append(self._read_index_entry(xml_child_elem))
            elif xml_child_elem.tag == 'SUB':
                elem.append(self._read_subscript(xml_child_elem))
            elif xml_child_elem.tag == 'SUP':
                elem.append(self._read_superscript(xml_child_elem))
            elif xml_child_elem.tag == 'TT':
                elem.append(self._read_technical_term(xml_child_elem))
            elif xml_child_elem.tag in {'FT', 'TRACE-REF', 'XREF'}:
                # These elements are not yet supported
                self._report_unprocessed_element(xml_child_elem)
            else:
                self._raise_parse_error(
                    xml_child_elem, f"Invalid element: <{xml_child_elem.tag}>")
            if xml_child_elem.tail:
                elem.append(xml_child_elem.tail)

    def _read_language_paragraph(self, xml_elem: ElementTree.Element) -> ar_element.LanguageParagraph:
        """
        Reads complex type AR:L-PARAGRAPH
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_language_specific_attr(xml_elem.attrib, data)
        elem = ar_element.LanguageParagraph(data['language'])
        self._read_mixed_content_for_paragraph(xml_elem, elem)
        return elem

    def _read_language_verbatim(self, xml_elem: ElementTree.Element) -> ar_element.LanguageVerbatim:
        """
        Reads complex type AR:L-VERBATIM
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_language_specific_attr(xml_elem.attrib, data)
        elem = ar_element.LanguageVerbatim(data['language'])
        self._read_mixed_content_for_verbatim(xml_elem, elem)
        return elem

    def _read_mixed_content_for_paragraph(self,
                                          xml_elem: ElementTree.Element,
                                          elem: ar_element.LanguageParagraph) -> None:
        """
        Reads group AR:MIXED-CONTENT-FOR-PARAGRAPH
        """
        if xml_elem.text:
            elem.append(xml_elem.text)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'BR':
                elem.append(self._read_break(xml_child_elem))
            elif xml_child_elem.tag == 'E':
                elem.append(self._read_emphasis_text(xml_child_elem))
            elif xml_child_elem.tag == 'IE':
                elem.append(self._read_index_entry(xml_child_elem))
            elif xml_child_elem.tag == 'SUB':
                elem.append(self._read_subscript(xml_child_elem))
            elif xml_child_elem.tag == 'SUP':
                elem.append(self._read_superscript(xml_child_elem))
            elif xml_child_elem.tag == 'TT':
                elem.append(self._read_technical_term(xml_child_elem))
            elif xml_child_elem.tag in {'FT',
                                        'STD',
                                        'TRACE-REF',
                                        'XDOC',
                                        'XFILE',
                                        'XREF',
                                        'XREF-TARGET'}:
                # These elements are not yet supported
                self._report_unprocessed_element(xml_child_elem)
            else:
                self._raise_parse_error(
                    xml_child_elem, f"Invalid element: <{xml_child_elem.tag}>")
            if xml_child_elem.tail:
                elem.append(xml_child_elem.tail)

    def _read_mixed_content_for_verbatim(self,
                                         xml_elem: ElementTree.Element,
                                         elem: ar_element.LanguageVerbatim) -> None:
        """
        Reads group AR:MIXED-CONTENT-FOR-VERBATIM
        """
        if xml_elem.text:
            elem.append(xml_elem.text)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'BR':
                elem.append(self._read_break(xml_child_elem))
            elif xml_child_elem.tag == 'E':
                elem.append(self._read_emphasis_text(xml_child_elem))
            elif xml_child_elem.tag == 'TT':
                elem.append(self._read_technical_term(xml_child_elem))
            elif xml_child_elem.tag in {'XREF'}:
                # These elements are not yet supported
                self._report_unprocessed_element(xml_child_elem)
            else:
                self._raise_parse_error(
                    xml_child_elem, f"Invalid element: <{xml_child_elem.tag}>")
            if xml_child_elem.tail:
                elem.append(xml_child_elem.tail)

    def _read_multi_language_paragraph(self,
                                       xml_elem: ElementTree.Element) -> ar_element.MultiLanguageParagraph:
        """
        Reads complex type AR:MULTI-LANGUAGE-PARAGRAPH
        Multi-tagged: False
        """
        attr = {}
        self._read_document_view_selectable_attrib(xml_elem.attrib, attr)
        self._read_paginateable_attrib(xml_elem.attrib, attr)
        self._read_multi_language_paragraph_attrib(xml_elem.attrib, attr)
        elem = ar_element.MultiLanguageParagraph(**attr)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'L-1':
                elem.append(self._read_language_paragraph(xml_child_elem))
        return elem

    def _read_document_view_selectable_attrib(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:DOCUMENT-VIEW-SELECTABLE
        """
        if 'SI' in attrib:
            data['semantic_information'] = str(attrib['SI'])
        if 'VIEW' in attrib:
            data['view'] = str(attrib['VIEW'])

    def _read_paginateable_attrib(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:PAGINATEABLE
        """
        if 'BREAK' in attrib:
            data['page_break'] = ar_enum.xml_to_enum(ar_enum.PageBreak, attrib['BREAK'])
        if 'KEEP-WITH-PREVIOUS' in attrib:
            data['keep_with_previous'] = ar_enum.xml_to_enum(ar_enum.KeepWithPrevious, attrib['KEEP-WITH-PREVIOUS'])

    def _read_multi_language_paragraph_attrib(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:MULTI-LANGUAGE-PARAGRAPH
        """
        if 'HELP-ENTRY' in attrib:
            data['help_entry'] = str(attrib['HELP-ENTRY'])

    def _read_multi_language_verbatim(self,
                                      xml_elem: ElementTree.Element) -> ar_element.MultiLanguageVerbatim:
        """
        Reads complex type AR:MULTI-LANGUAGE-VERBATIM
        Multi-tagged: False
        """
        attr = {}
        self._read_document_view_selectable_attrib(xml_elem.attrib, attr)
        self._read_paginateable_attrib(xml_elem.attrib, attr)
        self._read_multi_language_verbatim_attrib(xml_elem.attrib, attr)
        elem = ar_element.MultiLanguageVerbatim(**attr)
        for xml_child_elem in xml_elem.findall('./*'):
            if xml_child_elem.tag == 'L-5':
                elem.append(self._read_language_verbatim(xml_child_elem))
        return elem

    def _read_multi_language_verbatim_attrib(self, attrib: dict, data: dict) -> None:
        """
        Reads group AR:MULTI-LANGUAGE-VERBATIM
        """
        if 'ALLOW-BREAK' in attrib:
            data['allow_break'] = str(attrib['ALLOW-BREAK'])
        if 'FLOAT' in attrib:
            data['float'] = ar_enum.xml_to_enum(ar_enum.Float, attrib['FLOAT'])
        if 'HELP-ENTRY' in attrib:
            data['help_entry'] = str(attrib['HELP-ENTRY'])
        if 'PGWIDE' in attrib:
            data['page_wide'] = ar_enum.xml_to_enum(ar_enum.PageWide, attrib['PGWIDE'])

    def _read_single_language_unit_names(self, xml_element: ElementTree.Element) -> ar_element.SingleLanguageUnitNames:
        """
        Reads complex type AR:SINGLE-LANGUAGE-UNIT-NAMES
        Multi-tagged: True
        """
        elem = ar_element.SingleLanguageUnitNames()
        self._read_mixed_content_for_unit_names(xml_element, elem)
        return elem

    def _read_mixed_content_for_unit_names(self,
                                           xml_element: ElementTree.Element,
                                           elem: ar_element.SingleLanguageUnitNames) -> None:
        """
        Reads group AR:MIXED-CONTENT-FOR-UNIT-NAMES
        """
        if xml_element.text:
            elem.append(xml_element.text)
        for xml_child_elem in xml_element.findall('./*'):
            if xml_child_elem.tag == 'SUB':
                elem.append(self._read_subscript(xml_child_elem))
            elif xml_child_elem.tag == 'SUP':
                elem.append(self._read_superscript(xml_child_elem))
            else:
                self._raise_parse_error(
                    xml_child_elem, f"Invalid element: <{xml_child_elem.tag}>")
            if xml_child_elem.tail:
                elem.append(xml_child_elem.tail)

    def _read_describable(self,
                          child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DESCRIBABLE
        """
        xml_child = child_elements.get("DESC")
        if xml_child is not None:
            data["desc"] = self._read_multi_language_overview_paragraph(xml_child)
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = xml_child.text
        xml_child = child_elements.get("INTRODUCTION")
        if xml_child is not None:
            data["introduction"] = self._read_documentation_block(xml_child)
        xml_child = child_elements.get("ADMIN-DATA")
        if xml_child is not None:
            data["admin_data"] = self._read_admin_data(xml_child)

    def _read_language_plain_text(self, xml_element: ElementTree.Element) -> ar_element.LanguagePlainText:
        """
        Reads complex type AR:L-PLAIN-TEXT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        self._read_language_specific_attr(xml_element.attrib, data)
        return ar_element.LanguagePlainText(data["language"], xml_element.text)

    def _read_multi_language_plain_text(self, xml_element: ElementTree.Element) -> ar_element.MultiLanguagePlainText:
        """
        Reads complex type AR:MULTI-LANGUAGE-PLAIN-TEXT
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        elements = []
        for xml_child in xml_element.findall("./L-10"):
            elements.append(self._read_language_plain_text(xml_child))
        data["elements"] = elements
        return ar_element.MultiLanguagePlainText(**data)

    def _read_date(self, xml_element: ElementTree.Element) -> ar_element.Date:
        """
        Reads complex type AR:DATE
        Multi-tagged: False
        """
        return ar_element.Date(xml_element.text)

    def _read_revision_label_string(self, xml_element: ElementTree.Element) -> ar_element.RevisionLabelString:
        """
        Reads complex type AR:REVISION-LABEL-STRING
        Multi-tagged: True
        """
        return ar_element.RevisionLabelString(xml_element.text)

    # --- CompuMethod elements

    def _read_compu_method(self, xml_element: ElementTree.Element) -> ar_element.CompuMethod:
        """
        Reads complex type AR:COMPU-METHOD
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_compu_method_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.CompuMethod(**data)

    def _read_compu_method_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:type
        """
        xml_child = child_elements.get("DISPLAY-FORMAT")
        if xml_child is not None:
            data["display_format"] = xml_child.text
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        xml_child = child_elements.get("COMPU-INTERNAL-TO-PHYS")
        if xml_child is not None:
            data["int_to_phys"] = self._read_computation(xml_child)
        xml_child = child_elements.get("COMPU-PHYS-TO-INTERNAL")
        if xml_child is not None:
            data["phys_to_int"] = self._read_computation(xml_child)

    def _read_computation(self, xml_element: ElementTree.Element) -> ar_element.Computation:
        """
        Reads AR:COMPUTATION
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('COMPU-SCALES')
        if xml_child is not None:
            data["compu_scales"] = self._read_compu_scales(xml_child)
        xml_child = child_elements.get('COMPU-DEFAULT-VALUE')
        if xml_child is not None:
            data["default_value"] = self._read_compu_const(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.Computation(**data)

    def _read_compu_scales(self, xml_element: ElementTree.Element) -> list[ar_element.CompuScale]:
        """
        Reads AR:COMPU-SCALES
        """
        compu_scales = []
        for xml_child in xml_element.findall("./COMPU-SCALE"):
            compu_scales.append(self._read_compu_scale(xml_child))
        return compu_scales

    def _read_compu_scale(self, xml_element: ElementTree.Element) -> ar_element.CompuScale:
        """
        Reads AR:COMPU-SCALE
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("A-2-L-DISPLAY-TEXT")
        if xml_child is not None:
            if isinstance(self.schema_version, int) and self.schema_version < 52:
                raise ar_exception.VersionError("A-2-L-DISPLAY-TEXT requires schema version 52 (R23-11) or later")
            data["a2l_display_text"] = xml_child.text
        xml_child = child_elements.get("SHORT-LABEL")
        if xml_child is not None:
            data["label"] = xml_child.text
        xml_child = child_elements.get("SYMBOL")
        if xml_child is not None:
            data["symbol"] = xml_child.text
        xml_child = child_elements.get("DESC")
        if xml_child is not None:
            data["desc"] = self._read_multi_language_overview_paragraph(xml_child)
        xml_child = child_elements.get("MASK")
        if xml_child is not None:
            data["mask"] = int(xml_child.text)
        xml_child = child_elements.get("LOWER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["lower_limit"] = limit
            data["lower_limit_type"] = interval_type
        xml_child = child_elements.get("UPPER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["upper_limit"] = limit
            data["upper_limit_type"] = interval_type
        xml_child = child_elements.get("COMPU-INVERSE-VALUE")
        if xml_child is not None:
            data["inverse_value"] = self._read_compu_const(xml_child)
        compu_const_xml = child_elements.get("COMPU-CONST")
        compu_rational_xml = child_elements.get("COMPU-RATIONAL-COEFFS")
        if (compu_const_xml is not None) and (compu_rational_xml is not None):
            raise ar_exception.ParseError("Can't define both COMPU-CONST and COMPU-RATIONAL-COEFFS"
                                          "in the same COMPU-SCALE element")
        if compu_const_xml is not None:
            data["content"] = self._read_compu_const(compu_const_xml)
        elif compu_rational_xml is not None:
            data["content"] = self._read_compu_rational(compu_rational_xml)
        child_elements.skip("VARIATION-POINT")  # Not supported
        self._report_unprocessed_elements(child_elements)
        return ar_element.CompuScale(**data)

    def _read_limit(self, xml_element: ElementTree.Element) -> tuple[int | float, ar_enum.IntervalType]:
        interval_type_text = xml_element.attrib.get("INTERVAL-TYPE")
        if interval_type_text is not None:
            interval_type = ar_enum.xml_to_enum(ar_enum.IntervalType, interval_type_text)
        else:
            # If the attribute is missing the interval shall be considered as "CLOSED"
            interval_type = ar_enum.IntervalType.CLOSED
        limit = self._read_number(xml_element.text)
        return limit, interval_type

    def _read_compu_const(self, xml_element: ElementTree.Element) -> ar_element.CompuConst:
        """
        Reads AR:COMPU-CONST
        """
        v_xml = xml_element.find("V")
        vt_xml = xml_element.find("VT")
        if (v_xml is not None) and (vt_xml is not None):
            raise ar_exception.ParseError("Can't define both V and VT"
                                          "in the same COMPU-CONST element")
        if v_xml is not None:
            value = self._read_number(v_xml.text)
        elif vt_xml is not None:
            value = vt_xml.text if vt_xml.text is not None else ""
        else:
            raise ar_exception.ParseError("COMPU-CONST without value isn't supported")
        return ar_element.CompuConst(value)

    def _read_compu_rational(self, xml_element: ElementTree.Element) -> ar_element.CompuRational:
        """
        Reads AR:COMPU-RATIONAL-COEFFS
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('COMPU-NUMERATOR')
        if xml_child is not None:
            data['numerator'] = self._read_compu_numerator_denominator_values(xml_child)
        xml_child = child_elements.get('COMPU-DENOMINATOR')
        if xml_child is not None:
            data['denominator'] = self._read_compu_numerator_denominator_values(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.CompuRational(**data)

    def _read_compu_numerator_denominator_values(self, xml_element: ElementTree.Element) -> tuple:
        """
        Reads AR:COMPU-NOMINATOR-DENOMINATOR
        """
        values = []
        for xml_child in xml_element.findall('./V'):
            num_val = ar_element.NumericalValue(xml_child.text)
            values.append(num_val.value)
        return tuple(values)

    # --- Constraint elements

    def _read_data_constraint(self, xml_element: ElementTree.Element) -> ar_element.DataConstraint:
        """
        Reads complex type AR:DATA-CONSTRS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_data_constraint_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataConstraint(**data)

    def _read_data_constraint_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:type
        """
        xml_child = child_elements.get("DATA-CONSTR-RULES")
        if xml_child is not None:
            rules = []
            for xml_data_constr_rule in xml_child.findall("./DATA-CONSTR-RULE"):
                rules.append(self._read_data_constraint_rule(xml_data_constr_rule))
            data["rules"] = rules

    def _read_data_constraint_rule(self, xml_element: ElementTree.Element) -> ar_element.DataConstraintRule:
        """
        Reads complex type AR:INTERNAL-CONSTRS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONSTR-LEVEL")
        if xml_child is not None:
            data["level"] = int(xml_child.text)
        xml_child = child_elements.get("PHYS-CONSTRS")
        if xml_child is not None:
            data["physical"] = self._read_physical_constraint(xml_child)
        xml_child = child_elements.get("INTERNAL-CONSTRS")
        if xml_child is not None:
            data["internal"] = self._read_internal_constraint(xml_child)
        return ar_element.DataConstraintRule(**data)

    def _read_internal_constraint(self, xml_element: ElementTree.Element) -> ar_element.InternalConstraint:
        """
        Reads complex type AR:INTERNAL-CONSTRS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_constraint_base(child_elements, data)
        return ar_element.InternalConstraint(**data)

    def _read_physical_constraint(self, xml_element: ElementTree.Element) -> ar_element.PhysicalConstraint:
        """
        Reads complex type AR:PHYS-CONSTRS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_constraint_base(child_elements, data)
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        return ar_element.PhysicalConstraint(**data)

    def _read_constraint_base(self, child_elements: ChildElementMap, data: dict[str, Any]) -> None:
        """
        Reads elements common for both AR:INTERNAL-CONSTRS and AR:PHYS-CONSTRS
        """
        xml_child = child_elements.get("LOWER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["lower_limit"] = limit
            data["lower_limit_type"] = interval_type
        xml_child = child_elements.get("UPPER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["upper_limit"] = limit
            data["upper_limit_type"] = interval_type
        xml_child = child_elements.get("SCALE-CONSTRS")
        if xml_child is not None:
            data["scale_constrs"] = self._read_scale_constraints(xml_child)
        xml_child = child_elements.get("MAX-GRADIENT")
        if xml_child is not None:
            data["max_gradient"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("MAX-DIFF")
        if xml_child is not None:
            data["max_diff"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("MONOTONY")
        if xml_child is not None:
            data["monotony"] = ar_enum.xml_to_enum(ar_enum.Monotony, xml_child.text)

    def _read_scale_constraints(self, xml_element: ElementTree.Element) -> list[ar_element.ScaleConstraint]:
        """
        Reads SCALE-CONSTRS (list of AR:SCALE-CONSTR)
        """
        scale_constrs = []
        for xml_child in xml_element.findall('./SCALE-CONSTR'):
            props_conditional = self._read_scale_constraint(
                xml_child)
            scale_constrs.append(props_conditional)
        return scale_constrs

    def _read_scale_constraint(self, xml_element: ElementTree.Element) -> ar_element.ScaleConstraint:
        """
        Reads complex type AR:SCALE-CONSTR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("SHORT-LABEL")
        if xml_child is not None:
            data["label"] = xml_child.text
        xml_child = child_elements.get("DESC")
        if xml_child is not None:
            data["desc"] = self._read_multi_language_overview_paragraph(xml_child)
        xml_child = child_elements.get("LOWER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["lower_limit"] = limit
            data["lower_limit_type"] = interval_type
        xml_child = child_elements.get("UPPER-LIMIT")
        if xml_child is not None:
            limit, interval_type = self._read_limit(xml_child)
            data["upper_limit"] = limit
            data["upper_limit_type"] = interval_type
        return ar_element.ScaleConstraint(**data)

    # --- Unit elements

    def _read_unit(self, xml_element: ElementTree.Element) -> ar_element.Unit:
        """
        Reads complex type AR:UNIT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_unit_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.Unit(**data)

    def _read_unit_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SW-ADDR-METHOD
        """
        xml_child = child_elements.get("DISPLAY-NAME")
        if xml_child is not None:
            data["display_name"] = self._read_single_language_unit_names(xml_child)
        xml_child = child_elements.get("FACTOR-SI-TO-UNIT")
        if xml_child is not None:
            data["factor"] = float(xml_child.text)
        xml_child = child_elements.get("OFFSET-SI-TO-UNIT")
        if xml_child is not None:
            data["offset"] = float(xml_child.text)
        xml_child = child_elements.get("PHYSICAL-DIMENSION-REF")
        if xml_child is not None:
            data["physical_dimension_ref"] = self._read_physical_dimension_ref(xml_child)

    # --- Common structure elements

    def _read_data_filter(self, xml_element: ElementTree.Element) -> ar_element.DataFilter:
        """
        Reads complex type AR:DATA-FILTER
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("DATA-FILTER-TYPE")
        if xml_child is not None:
            data["data_filter_type"] = ar_enum.xml_to_enum(ar_enum.DataFilterType, xml_child.text)
        xml_child = child_elements.get("MASK")
        if xml_child is not None:
            data["mask"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("MAX")
        if xml_child is not None:
            data["max_val"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("MIN")
        if xml_child is not None:
            data["min_val"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("OFFSET")
        if xml_child is not None:
            data["offset"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("PERIOD")
        if xml_child is not None:
            data["period"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("X")
        if xml_child is not None:
            data["x"] = self._read_integer(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataFilter(**data)

    def _read_engineering_object(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ENGINEERING-OBJECT
        """
        xml_child = child_elements.get("SHORT-LABEL")
        if xml_child is not None:
            data["label"] = xml_child.text
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = xml_child.text

    def _read_autosar_engineering_object(self, xml_element: ElementTree.Element) -> ar_element.AutosarEngineeringObject:
        """
        Reads complex type AR:AUTOSAR-ENGINEERING-OBJECT
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_engineering_object(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AutosarEngineeringObject(**data)

    def _read_code(self, xml_element: ElementTree.Element) -> ar_element.Code:
        """
        Reads complex type AR:CODE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        xml_child = child_elements.get('ARTIFACT-DESCRIPTORS')
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./AUTOSAR-ENGINEERING-OBJECT"):
                elements.append(self._read_autosar_engineering_object(xml_grand_child))
            data["artifact_descriptors"] = elements
        child_elements.skip('CALLBACK-HEADER-REFS')  # Not yet supported
        self._report_unprocessed_elements(child_elements)
        return ar_element.Code(**data)

    def _read_implementation(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:IMPLEMENTATION
        """
        child_elements.skip("BUILD-ACTION-MANIFESTS")
        xml_child = child_elements.get("CODE-DESCRIPTORS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./CODE"):
                elements.append(self._read_code(xml_grand_child))
            data["code_descriptors"] = elements
        child_elements.skip("COMPILERS")
        child_elements.skip("GENERATED-ARTIFACTS")
        child_elements.skip("HW-ELEMENT-REFS")
        child_elements.skip("LINKERS")
        child_elements.skip("MC-SUPPORT")
        child_elements.skip("PROGRAMMING-LANGUAGE")
        child_elements.skip("REQUIRED-ARTIFACTS")
        child_elements.skip("REQUIRED-GENERATOR-TOOLS")
        child_elements.skip("RESOURCE-CONSUMPTION")
        child_elements.skip("SW-VERSION")
        child_elements.skip("SWC-BSW-MAPPING-REF")
        child_elements.skip("USED-CODE-GENERATOR")
        child_elements.skip("VENDOR-ID")

    def _read_trigger(self, xml_element: ElementTree.Element) -> ar_element.Trigger:
        """
        Reads complex type AR:TRIGGER
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_trigger_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.Trigger(**data)

    def _read_trigger_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:TRIGGER
        """
        xml_child = child_elements.get('SW-IMPL-POLICY')
        if xml_child is not None:
            data['sw_impl_policy'] = ar_enum.xml_to_enum(ar_enum.SwImplPolicy, xml_child.text)
        xml_child = child_elements.get('TRIGGER-PERIOD')
        if xml_child is not None:
            data['trigger_period'] = self._read_multidimensional_time(xml_child)

    # --- Data type elements

    def _read_sw_addr_method(self, xml_element: ElementTree.Element) -> ar_element.SwAddrMethod:
        """
        Reads complex type AR:SW-ADDR-METHOD
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_addr_method_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwAddrMethod(**data)

    def _read_sw_addr_method_group(self, child_elements: ChildElementMap, _: dict) -> None:
        """
        Reads group AR:SW-ADDR-METHOD
        """
        child_elements.skip('MEMORY-ALLOCATION-KEYWORD-POLICY')  # Not implemented
        child_elements.skip('OPTIONS')  # Not implemented
        child_elements.skip('SECTION-INITIALIZATION-POLICY')  # Not implemented
        child_elements.skip('SECTION-TYPE')  # Not Implemented

    def _read_sw_base_type(self, xml_element: ElementTree.Element) -> ar_element.SwBaseType:
        """
        Reads complex type AR:SW-BASE-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_base_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwBaseType(**data)

    def _read_base_type(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads groups AR:BASE-TYPE and AR:BASE-TYPE-DIRECT-DEFINITION
        """
        xml_child: ElementTree.Element | None = None
        xml_child = child_elements.get('BASE-TYPE-SIZE')
        if xml_child is not None:
            data['size'] = ar_element.PositiveIntegerValue(xml_child.text).value
        child_elements.skip('MAX-BASE-TYPE-SIZE')
        xml_child = child_elements.get('BASE-TYPE-ENCODING')
        if xml_child is not None:
            encoding_text = str(xml_child.text)
            try:
                data['encoding'] = ar_enum.BaseTypeEncoding(encoding_text)
            except ValueError:
                data['encoding'] = encoding_text
        xml_child = child_elements.get('MEM-ALIGNMENT')
        if xml_child is not None:
            data['alignment'] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get('BYTE-ORDER')
        if xml_child is not None:
            data['byte_order'] = ar_enum.xml_to_enum(ar_enum.ByteOrder, xml_child.text)
        xml_child = child_elements.get('NATIVE-DECLARATION')
        if xml_child is not None:
            data['native_declaration'] = str(xml_child.text)

    def _read_sw_bit_representation(self, xml_element: ElementTree.Element) -> ar_element.SwBitRepresentation:
        """
        Reads AR:SW-BIT-REPRESENTATION
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        bit_position = child_elements.get('BIT-POSITION')
        if bit_position is not None:
            data['position'] = int(bit_position.text)
        number_of_bits = child_elements.get('NUMBER-OF-BITS')
        if number_of_bits is not None:
            data['num_bits'] = int(number_of_bits.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwBitRepresentation(**data)

    def _read_sw_data_def_props(self, xml_element: ElementTree.Element) -> ar_element.SwDataDefProps:
        """
        Reads complex type AR:SW-DATA-DEF-PROPS
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("SW-DATA-DEF-PROPS-VARIANTS")
        if xml_child is not None:
            data['variants'] = self._read_sw_data_def_props_variants(xml_child)
        return ar_element.SwDataDefProps(**data)

    def _read_sw_data_def_props_variants(self,
                                         xml_elem: ElementTree.Element) -> list[ar_element.SwDataDefPropsConditional]:
        """
        Reads SW-DATA-DEF-PROPS-VARIANTS
        """
        variants = []
        for xml_child in xml_elem.findall('./SW-DATA-DEF-PROPS-CONDITIONAL'):
            props_conditional = self._read_sw_data_def_props_conditional(
                xml_child)
            variants.append(props_conditional)
        return variants

    def _read_sw_data_def_props_conditional(self,
                                            xml_elem: ElementTree.Element) -> ar_element.SwDataDefPropsConditional:
        """
        Reads complex type AR:SW-DATA-DEF-PROPS-CONDITIONAL
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_elem)
        self._read_sw_data_def_props_content(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwDataDefPropsConditional(**data)

    def _read_sw_data_def_props_content(self, child_elements: ChildElementMap, data: dict[str, Any]) -> None:
        """
        Reads group AR:SW-DATA-DEF-PROPS-CONTENT
        """
        xml_child: ElementTree.Element = child_elements.get('DISPLAY-PRESENTATION')
        if xml_child is not None:
            data['display_presentation'] = ar_enum.xml_to_enum(ar_enum.DisplayPresentation, xml_child.text)
        xml_child = child_elements.get('STEP-SIZE')
        if xml_child is not None:
            data['step_size'] = float(xml_child.text)
        # Variant-handling not supported
        child_elements.skip('SW-VALUE-BLOCK-SIZE-MULTS')
        xml_child = child_elements.get('ANNOTATIONS')
        if xml_child is not None:
            data['annotations'] = self._read_annotations(xml_child)
        xml_child = child_elements.get('SW-ADDR-METHOD-REF')
        if xml_child is not None:
            data['sw_addr_method_ref'] = self._read_sw_addr_method_ref(xml_child)
        xml_child = child_elements.get('SW-ALIGNMENT')
        if xml_child is not None:
            try:
                sw_alignment = int(xml_child.text, 0)
            except ValueError:
                sw_alignment = xml_child.text
            data['alignment'] = sw_alignment
        xml_child = child_elements.get('BASE-TYPE-REF')
        if xml_child is not None:
            data['base_type_ref'] = self._read_sw_base_type_ref(xml_child)
        xml_child = child_elements.get('SW-BIT-REPRESENTATION')
        if xml_child is not None:
            data['bit_representation'] = self._read_sw_bit_representation(
                xml_child)
        xml_child = child_elements.get('SW-CALIBRATION-ACCESS')
        if xml_child is not None:
            data['calibration_access'] = ar_enum.xml_to_enum(ar_enum.SwCalibrationAccess,
                                                             xml_child.text)
        xml_child = child_elements.get('SW-TEXT-PROPS')
        if xml_child is not None:
            data['text_props'] = self._read_sw_text_props(xml_child)
        xml_child = child_elements.get('COMPU-METHOD-REF')
        if xml_child is not None:
            data['compu_method_ref'] = self._read_compu_method_ref(xml_child)
        xml_child = child_elements.get('DATA-CONSTR-REF')
        if xml_child is not None:
            data['data_constraint_ref'] = self._read_data_constraint_ref(xml_child)
        xml_child = child_elements.get('DISPLAY-FORMAT')
        if xml_child is not None:
            data['display_format'] = xml_child.text
        xml_child = child_elements.get('IMPLEMENTATION-DATA-TYPE-REF')
        if xml_child is not None:
            data['impl_data_type_ref'] = self._read_impl_data_type_ref(xml_child)
        xml_child = child_elements.get('SW-IMPL-POLICY')
        if xml_child is not None:
            data['impl_policy'] = ar_enum.xml_to_enum(ar_enum.SwImplPolicy, xml_child.text)
        xml_child = child_elements.get('ADDITIONAL-NATIVE-TYPE-QUALIFIER')
        if xml_child is not None:
            data['additional_native_type_qualifier'] = xml_child.text
        xml_child = child_elements.get('SW-INTENDED-RESOLUTION')
        if xml_child is not None:
            data['intended_resolution'] = self._read_number(xml_child.text)
        xml_child = child_elements.get('SW-INTERPOLATION-METHOD')
        if xml_child is not None:
            data['interpolation_method'] = xml_child.text
        xml_child = child_elements.get('INVALID-VALUE')
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data['invalid_value'] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get('SW-IS-VIRTUAL')
        if xml_child is not None:
            data['is_virtual'] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get('SW-POINTER-TARGET-PROPS')
        if xml_child is not None:
            data['ptr_target_props'] = self._read_sw_pointer_target_props(xml_child)
        xml_child = child_elements.get('UNIT-REF')
        if xml_child is not None:
            data['unit_ref'] = self._read_unit_ref(xml_child)

    def _read_sw_text_props(self, xml_element: ElementTree.Element) -> ar_element.SwTextProps:
        """
        Reads AR:SW-TEXT-PROPS
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('ARRAY-SIZE-SEMANTICS')
        if xml_child is not None:
            data['array_size_semantics'] = ar_enum.xml_to_enum(ar_enum.ArraySizeSemantics, xml_child.text)
        xml_child = child_elements.get('SW-MAX-TEXT-SIZE')
        if xml_child is not None:
            data['max_text_size'] = self._read_integer(xml_child.text)
        xml_child = child_elements.get('BASE-TYPE-REF')
        if xml_child is not None:
            data['base_type_ref'] = self._read_sw_base_type_ref(xml_child)
        xml_child = child_elements.get('SW-FILL-CHARACTER')
        if xml_child is not None:
            data['fill_char'] = self._read_integer(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwTextProps(**data)

    def _read_sw_pointer_target_props(self, xml_element: ElementTree.Element) -> ar_element.SwPointerTargetProps:
        """
        Reads AR:SW-POINTER-TARGET-PROPS
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('TARGET-CATEGORY')
        if xml_child is not None:
            data['target_category'] = xml_child.text
        xml_child = child_elements.get('SW-DATA-DEF-PROPS')
        if xml_child is not None:
            data['sw_data_def_props'] = self._read_sw_data_def_props(xml_child)
        xml_child = child_elements.get('FUNCTION-POINTER-SIGNATURE-REF')
        if xml_child is not None:
            data['function_ptr_signature_ref'] = self._read_function_ptr_signature_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwPointerTargetProps(**data)

    def _read_symbol_props(self, xml_element: ElementTree.Element) -> ar_element.SymbolProps:
        """
        Reads complex type AR:SYMBOL-PROPS
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_implementation_props(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SymbolProps(**data)

    def _read_implementation_props(self,
                                   child_elements: ChildElementMap,
                                   data: dict) -> None:
        """
        Reads group AR:IMPLEMENTATION-PROPS
        """
        xml_child = child_elements.get('SYMBOL')
        if xml_child is not None:
            data['symbol'] = xml_child.text

    def _read_implementation_data_type_element(self,
            xml_element: ElementTree.Element) -> ar_element.ImplementationDataTypeElement:  # noqa E128
        """
        Reads complex type AR:IMPLEMENTATION-DATA-TYPE-ELEMENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_implementation_data_type_element_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ImplementationDataTypeElement(**data)

    def _read_implementation_data_type_element_group(self,
                                                     child_elements: ChildElementMap,
                                                     data: dict) -> None:
        """
        Reads group AR:IMPLEMENTATION-DATA-TYPE-ELEMENT
        """
        xml_child = child_elements.get("ARRAY-IMPL-POLICY")
        if xml_child is not None:
            data["array_impl_policy"] = ar_enum.xml_to_enum(ar_enum.ArrayImplPolicy, xml_child.text)
        xml_child = child_elements.get("ARRAY-SIZE")
        if xml_child is not None:
            data["array_size"] = int(xml_child.text)
        xml_child = child_elements.get("ARRAY-SIZE-HANDLING")
        if xml_child is not None:
            data["array_size_handling"] = ar_enum.xml_to_enum(ar_enum.ArraySizeHandling, xml_child.text)
        xml_child = child_elements.get("ARRAY-SIZE-SEMANTICS")
        if xml_child is not None:
            data["array_size_semantics"] = ar_enum.xml_to_enum(ar_enum.ArraySizeSemantics, xml_child.text)
        xml_child = child_elements.get("IS-OPTIONAL")
        if xml_child is not None:
            data["is_optional"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("SUB-ELEMENTS")
        if xml_child is not None:
            sub_elements = []
            for sub_element_xml in xml_child.findall("./IMPLEMENTATION-DATA-TYPE-ELEMENT"):
                sub_elements.append(self._read_implementation_data_type_element(sub_element_xml))
            data["sub_elements"] = sub_elements
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)
        child_elements.skip("VARIATION-POINT")  # Not supported

    def _read_implementation_data_type(self, xml_element: ElementTree.Element) -> ar_element.ImplementationDataType:
        """
        Reads complex type AR:IMPLEMENTATION-DATA-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_autosar_data_type(child_elements, data)
        self._read_implementation_data_type_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ImplementationDataType(**data)

    def _read_implementation_data_type_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:IMPLEMENTATION-DATA-TYPE
        """
        xml_child = child_elements.get("DYNAMIC-ARRAY-SIZE-PROFILE")
        if xml_child is not None:
            data["dynamic_array_size_profile"] = xml_child.text
        xml_child = child_elements.get("IS-STRUCT-WITH-OPTIONAL-ELEMENT")
        if xml_child is not None:
            data["is_struct_with_optional_element"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("SUB-ELEMENTS")
        if xml_child is not None:
            sub_elements = []
            for sub_element_xml in xml_child.findall("./IMPLEMENTATION-DATA-TYPE-ELEMENT"):
                sub_elements.append(self._read_implementation_data_type_element(sub_element_xml))
            data["sub_elements"] = sub_elements
        xml_child = child_elements.get("SYMBOL-PROPS")
        if xml_child is not None:
            data["symbol_props"] = self._read_symbol_props(xml_child)
        xml_child = child_elements.get("TYPE-EMITTER")
        if xml_child is not None:
            data["type_emitter"] = xml_child.text

    def _read_autosar_data_type(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:AUTOSAR-DATA-TYPE
        """
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)

    def _read_data_prototype(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DATA-PROTOTYPE
        """
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)

    def _read_application_primitive_data_type(
            self,
            xml_element: ElementTree.Element) -> ar_element.ApplicationPrimitiveDataType:
        """
        Reads complex type AR:APPLICATION-PRIMITIVE-DATA-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_autosar_data_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationPrimitiveDataType(**data)

    def _read_application_composite_element_data_prototype(
            self,
            child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE
        """
        xml_child = child_elements.get("TYPE-TREF")
        if xml_child is not None:
            data["type_ref"] = self._read_application_data_type_ref(xml_child)

    def _read_autosar_data_prototype(
            self,
            child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:AUTOSAR-DATA-PROTOTYPE
        """
        xml_child = child_elements.get("TYPE-TREF")
        if xml_child is not None:
            data["type_ref"] = self._read_autosar_data_type_ref(xml_child)

    def _read_application_array_element(self, xml_element: ElementTree.Element) -> ar_element.ApplicationArrayElement:
        """
        Reads complex type AR:APPLICATION-ARRAY-ELEMENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_data_prototype(child_elements, data)
        self._read_application_composite_element_data_prototype(child_elements, data)
        self._read_application_array_element_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationArrayElement(**data)

    def _read_application_array_element_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads complex type AR:APPLICATION-ARRAY-ELEMENT
        Multi-tagged: False
        """
        xml_child = child_elements.get("ARRAY-SIZE-HANDLING")
        if xml_child is not None:
            data["array_size_handling"] = ar_enum.xml_to_enum(ar_enum.ArraySizeHandling, xml_child.text)
        xml_child = child_elements.get("ARRAY-SIZE-SEMANTICS")
        if xml_child is not None:
            data["array_size_semantics"] = ar_enum.xml_to_enum(ar_enum.ArraySizeSemantics, xml_child.text)
        xml_child = child_elements.get("INDEX-DATA-TYPE-REF")
        if xml_child is not None:
            data["index_data_type_ref"] = self._read_index_data_type_ref(xml_child)
        xml_child = child_elements.get("MAX-NUMBER-OF-ELEMENTS")
        if xml_child is not None:
            data["max_number_of_elements"] = int(xml_child.text)

    def _read_application_record_element(self, xml_element: ElementTree.Element) -> ar_element.ApplicationRecordElement:
        """
        Reads complex type AR:APPLICATION-RECORD-ELEMENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_data_prototype(child_elements, data)
        self._read_application_composite_element_data_prototype(child_elements, data)
        self._read_application_record_element_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationRecordElement(**data)

    def _read_application_record_element_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads complex type AR:APPLICATION-RECORD-ELEMENT
        Multi-tagged: False
        """
        xml_child = child_elements.get("IS-OPTIONAL")
        if xml_child is not None:
            data["is_optional"] = self._read_boolean(xml_child.text)

    def _read_application_array_data_type(
            self,
            xml_element: ElementTree.Element) -> ar_element.ApplicationArrayDataType:
        """
        Reads complex type AR:APPLICATION-ARRAY-DATA-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_autosar_data_type(child_elements, data)
        self._read_application_array_data_type_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationArrayDataType(**data)

    def _read_application_array_data_type_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:APPLICATION-ARRAY-DATA-TYPE
        """
        xml_child = child_elements.get("DYNAMIC-ARRAY-SIZE-PROFILE")
        if xml_child is not None:
            data["dynamic_array_size_profile"] = xml_child.text
        xml_child = child_elements.get("ELEMENT")
        if xml_child is not None:
            data["element"] = self._read_application_array_element(xml_child)

    def _read_application_record_data_type(
            self,
            xml_element: ElementTree.Element) -> ar_element.ApplicationRecordDataType:
        """
        Reads complex type AR:APPLICATION-RECORD-DATA-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_autosar_data_type(child_elements, data)
        self._read_application_record_data_type_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationRecordDataType(**data)

    def _read_application_record_data_type_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:APPLICATION-RECORD-DATA-TYPE
        """
        xml_child = child_elements.get("ELEMENTS")
        if xml_child is not None:
            elements = []
            for xml_record_element in xml_child.findall("./APPLICATION-RECORD-ELEMENT"):
                elements.append(self._read_application_record_element(xml_record_element))
            data["elements"] = elements

    def _read_data_type_map(self, xml_element: ElementTree.Element) -> ar_element.DataTypeMap:
        """
        Reads AR:DATA-TYPE-MAP
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("APPLICATION-DATA-TYPE-REF")
        if xml_child is not None:
            data["appl_data_type_ref"] = self._read_application_data_type_ref(xml_child)
        xml_child = child_elements.get("IMPLEMENTATION-DATA-TYPE-REF")
        if xml_child is not None:
            data["impl_data_type_ref"] = self._read_impl_data_type_ref(xml_child)
        return ar_element.DataTypeMap(**data)

    def _read_data_type_mapping_set(self, xml_element: ElementTree.Element) -> ar_element.DataTypeMappingSet:
        """
        Reads AR:DATA-TYPE-MAPPING-SET
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_read_data_type_mapping_set_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.DataTypeMappingSet(**data)
        return element

    def _read_read_data_type_mapping_set_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DATA-TYPE-MAPPING-SET
        """
        xml_child = child_elements.get("DATA-TYPE-MAPS")
        if xml_child is not None:
            data_type_maps = []
            for xml_grand_child in xml_child.findall("./DATA-TYPE-MAP"):
                data_type_maps.append(self._read_data_type_map(xml_grand_child))
            data["data_type_maps"] = data_type_maps
        xml_child = child_elements.get("MODE-REQUEST-TYPE-MAPS")
        if xml_child is not None:
            mode_request_type_maps = []
            for xml_grand_child in xml_child.findall("./MODE-REQUEST-TYPE-MAP"):
                mode_request_type_maps.append(self._read_mode_request_type_map(xml_grand_child))
            data["mode_request_type_maps"] = mode_request_type_maps

    def _read_constant_specification_mapping(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.ConstantSpecificationMapping:
        """
        Reads AR:CONSTANT-SPECIFICATION-MAPPING
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_constant_specification_mapping_group(child_elements, data)
        return ar_element.ConstantSpecificationMapping(**data)

    def _read_constant_specification_mapping_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CONSTANT-SPECIFICATION-MAPPING
        """
        xml_child = child_elements.get("APPL-CONSTANT-REF")
        if xml_child is not None:
            data["appl_constant_ref"] = self._read_constant_ref(xml_child)
        xml_child = child_elements.get("IMPL-CONSTANT-REF")
        if xml_child is not None:
            data["impl_constant_ref"] = self._read_constant_ref(xml_child)

    def _read_constant_specification_mapping_set(self,
                                                 xml_element: ElementTree.Element
                                                 ) -> ar_element.ConstantSpecificationMappingSet:
        """
        Reads AR:CONSTANT-SPECIFICATION-MAPPING-SET
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_constant_specification_mapping_set_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ConstantSpecificationMappingSet(**data)
        return element

    def _read_constant_specification_mapping_set_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CONSTANT-SPECIFICATION-MAPPING-SET
        """
        xml_child = child_elements.get("MAPPINGS")
        if xml_child is not None:
            mappings = []
            for xml_grand_child in xml_child.findall("./CONSTANT-SPECIFICATION-MAPPING"):
                mappings.append(self._read_constant_specification_mapping(xml_grand_child))
            data["mappings"] = mappings

    def _read_value_list(self, xml_element: ElementTree.Element) -> ar_element.ValueList:
        """
        Reads complex type AR:VALUE-LIST
        Multi-tagged: False
        """
        values = []
        data = {"values": values}
        for xml_value in xml_element.findall("./V"):
            number = ar_element.NumericalValue(xml_value.text)
            if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                       ar_enum.ValueFormat.BINARY,
                                       ar_enum.ValueFormat.SCIENTIFIC):
                values.append(number)
            else:
                values.append(number.value)
        element = ar_element.ValueList(**data)
        return element

    def _read_parameter_data_prototype(self, elem: ElementTree.Element) -> ar_element.ParameterDataPrototype:
        """
        Reads complex type AR:PARAMETER-DATA-PROTOTYPE
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(elem)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, elem.attrib, data)
        self._read_data_prototype(child_elements, data)
        self._read_autosar_data_prototype(child_elements, data)
        self._read_parameter_data_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterDataPrototype(**data)

    def _read_parameter_data_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PARAMETER-DATA-PROTOTYPE
        """
        xml_child = child_elements.get('INIT-VALUE')
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        child_elements.skip('VARIATION-POINT')  # Not supported

    def _read_variable_data_prototype(self, elem: ElementTree.Element) -> ar_element.VariableDataPrototype:
        """
        Reads complex type AR:VARIABLE-DATA-PROTOTYPE
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(elem)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, elem.attrib, data)
        self._read_data_prototype(child_elements, data)
        self._read_autosar_data_prototype(child_elements, data)
        self._read_variable_data_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.VariableDataPrototype(**data)

    def _read_variable_data_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:VARIABLE-DATA-PROTOTYPE
        """
        xml_child = child_elements.get('INIT-VALUE')
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        child_elements.skip('VARIATION-POINT')  # Not supported

    def _read_argument_data_prototype(self, elem: ElementTree.Element) -> ar_element.ArgumentDataPrototype:
        """
        Reads complex type AR:ARGUMENT-DATA-PROTOTYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(elem)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, elem.attrib, data)
        self._read_data_prototype(child_elements, data)
        self._read_autosar_data_prototype(child_elements, data)
        self._read_argument_data_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ArgumentDataPrototype(**data)

    def _read_argument_data_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ARGUMENT-DATA-PROTOTYPE
        """
        xml_child = child_elements.get('DIRECTION')
        if xml_child is not None:
            data["direction"] = ar_enum.xml_to_enum(ar_enum.ArgumentDirection, xml_child.text)
        xml_child = child_elements.get('SERVER-ARGUMENT-IMPL-POLICY')
        if xml_child is not None:
            data["server_arg_impl_policy"] = ar_enum.xml_to_enum(ar_enum.ServerArgImplPolicy, xml_child.text)
        child_elements.skip("TYPE-BLUEPRINTS")  # Not supported
        child_elements.skip("VARIATION-POINT")  # Not supported

    def _read_mode_request_type_map(self, xml_element: ElementTree.Element) -> ar_element.ModeRequestTypeMap:
        """
        Reads complex type AR:MODE-REQUEST-TYPE-MAP
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('IMPLEMENTATION-DATA-TYPE-REF')
        if xml_child is not None:
            data['implementation_data_type_ref'] = self._read_impl_data_type_ref(xml_child)
        xml_child = child_elements.get('MODE-GROUP-REF')
        if xml_child is not None:
            data['mode_group_ref'] = self._read_mode_declaration_group_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeRequestTypeMap(**data)

    # --- Reference elements

    def _read_base_ref_attributes(self, attr: dict, data: dict) -> None:
        """
        Reads DEST attribute
        """
        data['dest'] = attr.get('DEST', None)
        if data['dest'] is None:
            raise ar_exception.ParseError("Missing required attribute 'DEST'")

    def _read_ref_dest(self, xml_elem: ElementTree.Element) -> ar_enum.IdentifiableSubTypes:
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        return ar_enum.xml_to_enum(ar_enum.IdentifiableSubTypes, data['dest'], self.schema_version)

    def _read_compu_method_ref(self, xml_elem: ElementTree.Element) -> ar_element.CompuMethodRef:
        """
        Reads AR:COMPU-METHOD-REF
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'COMPU-METHOD':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'COMPU-METHOD', got '{data['dest']}'")
        return ar_element.CompuMethodRef(xml_elem.text)

    def _read_data_constraint_ref(self, xml_elem: ElementTree.Element) -> ar_element.DataConstraintRef:
        """
        Reads AR:DATA-CONSTR-REF

        Note: the name of this complex type is anonymous in the XML achema
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'DATA-CONSTR':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'DATA-CONSTR', got '{data['dest']}'")
        return ar_element.DataConstraintRef(xml_elem.text)

    def _read_function_ptr_signature_ref(self, xml_elem: ElementTree.Element) -> ar_element.FunctionPtrSignatureRef:
        """
        Reads AR:FUNCTION-POINTER-SIGNATURE-REF

        Note: the name of this complex type is anonymous in the XML achema
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'BSW-MODULE-ENTRY':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'BSW-MODULE-ENTRY', got '{data['dest']}'")
        return ar_element.FunctionPtrSignatureRef(xml_elem.text)

    def _read_impl_data_type_ref(self, xml_elem: ElementTree.Element) -> ar_element.ImplementationDataTypeRef:
        """
        Reads AR:IMPLEMENTATION-DATA-TYPE-REF

        Note: the name of this complex type is anonymous in the XML achema
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'IMPLEMENTATION-DATA-TYPE':
            raise ar_exception.ParseError(f"Invalid value for DEST. "
                                          f"Expected 'IMPLEMENTATION-DATA-TYPE', got '{data['dest']}'")
        return ar_element.ImplementationDataTypeRef(xml_elem.text)

    def _read_sw_base_type_ref(self, xml_elem: ElementTree.Element) -> ar_element.SwBaseTypeRef:
        """
        Reads AR:SW-BASE-TYPE-REF

        Note: the name of this complex type is anonymous in the XML achema
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'SW-BASE-TYPE':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'SW-BASE-TYPE', got '{data['dest']}'")
        return ar_element.SwBaseTypeRef(xml_elem.text)

    def _read_sw_addr_method_ref(self, xml_elem: ElementTree.Element) -> ar_element.SwAddrMethodRef:
        """
        Reads AR:SW-ADDR-METHOD-REF
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'SW-ADDR-METHOD':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'SW-ADDR-METHOD', got '{data['dest']}'")
        return ar_element.SwAddrMethodRef(xml_elem.text)

    def _read_unit_ref(self, xml_elem: ElementTree.Element):
        """
        Reads AR:UNIT-REF
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'UNIT':
            raise ar_exception.ParseError(f"Invalid value for DEST. Expected 'UNIT', got '{data['dest']}'")
        return ar_element.UnitRef(xml_elem.text)

    def _read_physical_dimension_ref(self, xml_elem: ElementTree.Element) -> ar_element.PhysicalDimensionRef:
        """
        Reads PHYSICAL-DIMENSION-REF
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'PHYSICAL-DIMENSION':
            msg = f"Invalid value for DEST. Expected 'PHYSICAL-DIMENSION', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.PhysicalDimensionRef(xml_elem.text)

    def _read_index_data_type_ref(self, xml_elem: ElementTree.Element) -> ar_element.IndexDataTypeRef:
        """
        Reads reference to IndexDataType
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'APPLICATION-PRIMITIVE-DATA-TYPE':
            msg = f"Invalid value for DEST. Expected 'APPLICATION-PRIMITIVE-DATA-TYPE', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.IndexDataTypeRef(xml_elem.text)

    def _read_application_data_type_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.ApplicationDataTypeRef:
        """
        Reads reference to ApplicationDataType
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ApplicationDataTypeRef(xml_elem.text, dest_enum)

    def _read_autosar_data_type_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.AutosarDataTypeRef:
        """
        Reads reference to AutosarDataType
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AutosarDataTypeRef(xml_elem.text, dest_enum)

    def _read_constant_ref(self,
                           xml_elem: ElementTree.Element
                           ) -> ar_element.ConstantRef:
        """
        Reads reference to ConstantSpecification
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'CONSTANT-SPECIFICATION':
            msg = f"Invalid value for DEST. Expected 'CONSTANT-SPECIFICATION', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ConstantRef(xml_elem.text)

    def _read_variable_data_prototype_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.VariableDataPrototypeRef:
        """
        Reads reference to VariableDataPrototype
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'VARIABLE-DATA-PROTOTYPE':
            msg = f"Invalid value for DEST. Expected 'VARIABLE-DATA-PROTOTYPE', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.VariableDataPrototypeRef(xml_elem.text)

    def _read_parameter_data_prototype_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.ParameterDataPrototypeRef:
        """
        Reads reference to ParameterDataPrototype
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'PARAMETER-DATA-PROTOTYPE':
            msg = f"Invalid value for DEST. Expected 'PARAMETER-DATA-PROTOTYPE', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ParameterDataPrototypeRef(xml_elem.text)

    def _read_application_error_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.ApplicationErrorRef:
        """
        Reads reference to ApplicationError
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'APPLICATION-ERROR':
            msg = f"Invalid value for DEST. Expected 'APPLICATION-ERROR', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ApplicationErrorRef(xml_elem.text)

    def _read_mode_declaration_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.ModeDeclarationRef:
        """
        Reads reference to ModeDeclaration
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'MODE-DECLARATION':
            msg = f"Invalid value for DEST. Expected 'MODE-DECLARATION', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ModeDeclarationRef(xml_elem.text)

    def _read_mode_declaration_group_ref(
            self,
            xml_elem: ElementTree.Element) -> ar_element.ModeDeclarationGroupRef:
        """
        Reads reference to ModeDeclarationGroup
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'MODE-DECLARATION-GROUP':
            msg = f"Invalid value for DEST. Expected 'MODE-DECLARATION-GROUP', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ModeDeclarationGroupRef(xml_elem.text)

    def _read_mode_declaration_group_prototype_ref(self,
                                                   xml_elem: ElementTree.Element
                                                   ) -> ar_element.ModeDeclarationGroupPrototypeRef:
        """
        Reads reference to ModeDeclarationGroupPrototype
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'MODE-DECLARATION-GROUP-PROTOTYPE':
            msg = f"Invalid value for DEST. Expected 'MODE-DECLARATION-GROUP-PROTOTYPE', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ModeDeclarationGroupPrototypeRef(xml_elem.text)

    def _read_autosar_data_prototype_ref(self,
                                         xml_elem: ElementTree.Element
                                         ) -> ar_element.AutosarDataPrototypeRef:
        """
        Reads reference to elements that derives from AutosarDataPrototype
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AutosarDataPrototypeRef(xml_elem.text, dest_enum)

    def _read_e2e_profile_compatibility_props_ref(self,
                                                  xml_elem: ElementTree.Element
                                                  ) -> ar_element.E2EProfileCompatibilityPropsRef:
        """
        Reads reference to E2EProfileCompatibilityProps
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'E-2-E-PROFILE-COMPATIBILITY-PROPS':
            msg = f"Invalid value for DEST. Expected 'E-2-E-PROFILE-COMPATIBILITY-PROPS', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.E2EProfileCompatibilityPropsRef(xml_elem.text)

    def _read_client_server_operation_ref(self,
                                          xml_elem: ElementTree.Element
                                          ) -> ar_element.ClientServerOperationRef:
        """
        Reads reference to ClientServerOperation
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'CLIENT-SERVER-OPERATION':
            msg = f"Invalid value for DEST. Expected 'CLIENT-SERVER-OPERATION', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.ClientServerOperationRef(xml_elem.text)

    def _read_port_prototype_ref(self,
                                 xml_elem: ElementTree.Element
                                 ) -> ar_element.PortPrototypeRef:
        """
        Reads reference to ClientServerOperation
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.PortPrototypeRef(xml_elem.text, dest_enum)

    def _read_abstract_impl_data_type_element_ref(self,
                                                  xml_elem: ElementTree.Element
                                                  ) -> ar_element.AbstractImplementationDataTypeElementRef:
        """
        Reads references to AR:VARIABLE-DATA-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AbstractImplementationDataTypeElementRef(xml_elem.text, dest_enum)

    def _read_appl_composite_element_data_proto_ref(self,
                                                    xml_elem: ElementTree.Element
                                                    ) -> ar_element.ApplicationCompositeElementDataPrototypeRef:
        """
        Reads references to APPLICATION-COMPOSITE-ELEMENT-DATA-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ApplicationCompositeElementDataPrototypeRef(xml_elem.text, dest_enum)

    def _read_data_prototype_ref(self,
                                 xml_elem: ElementTree.Element
                                 ) -> ar_element.DataPrototypeRef:
        """
        Reads references to DATA-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.DataPrototypeRef(xml_elem.text, dest_enum)

    def _read_port_interface_ref(self,
                                 xml_elem: ElementTree.Element
                                 ) -> ar_element.PortInterfaceRef:
        """
        Reads references to PORT-INTERFACE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.PortInterfaceRef(xml_elem.text, dest_enum)

    def _read_sw_component_type_ref(self,
                                    xml_elem: ElementTree.Element
                                    ) -> ar_element.SwComponentTypeRef:
        """
        Reads references to SW-COMPONENT-TYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.SwComponentTypeRef(xml_elem.text, dest_enum)

    def _read_sw_component_prototype_ref(self,
                                         xml_elem: ElementTree.Element
                                         ) -> ar_element.SwComponentPrototypeRef:
        """
        Reads reference to SW-COMPONENT-PROTOTYPE--SUBTYPES-ENUM
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'SW-COMPONENT-PROTOTYPE':
            msg = f"Invalid value for DEST. Expected 'SW-COMPONENT-PROTOTYPE', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.SwComponentPrototypeRef(xml_elem.text)

    def _read_swc_internal_behavior_ref(self,
                                        xml_elem: ElementTree.Element
                                        ) -> ar_element.SwcInternalBehaviorRef:
        """
        Reads reference to SWC-INTERNAL-BEHAVIOR--SUBTYPES-ENUM
        """
        data: dict[str, Any] = {}
        self._read_base_ref_attributes(xml_elem.attrib, data)
        if data['dest'] != 'SWC-INTERNAL-BEHAVIOR':
            msg = f"Invalid value for DEST. Expected 'SWC-INTERNAL-BEHAVIOR', got '{data['dest']}'"
            raise ar_exception.ParseError(msg)
        return ar_element.SwcInternalBehaviorRef(xml_elem.text)

    def _read_exclusive_area_ref(self,
                                 xml_elem: ElementTree.Element
                                 ) -> ar_element.ExclusiveAreaRef:
        """
        Reads references to AR:EXCLUSIVE-AREA--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ExclusiveAreaRef(xml_elem.text, dest_enum)

    def _read_exclusive_area_nesting_order_ref(self,
                                               xml_elem: ElementTree.Element
                                               ) -> ar_element.ExclusiveAreaNestingOrderRef:
        """
        Reads references to AR:EXCLUSIVE-AREA-NESTING-ORDER--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ExclusiveAreaNestingOrderRef(xml_elem.text, dest_enum)

    def _read_abstract_required_port_prototype_ref(self,
                                                   xml_elem: ElementTree.Element
                                                   ) -> ar_element.AbstractRequiredPortPrototypeRef:
        """
        Reads references to AR:ABSTRACT-REQUIRED-PORT-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AbstractRequiredPortPrototypeRef(xml_elem.text, dest_enum)

    def _read_abstract_provided_port_prototype_ref(self,
                                                   xml_elem: ElementTree.Element
                                                   ) -> ar_element.AbstractProvidedPortPrototypeRef:
        """
        Reads references to AR:ABSTRACT-PROVIDED-PORT-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AbstractProvidedPortPrototypeRef(xml_elem.text, dest_enum)

    def _read_runnable_entity_ref(self,
                                  xml_elem: ElementTree.Element
                                  ) -> ar_element.RunnableEntityRef:
        """
        Reads references to RUNNABLE-ENTITY--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.RunnableEntityRef(xml_elem.text, dest_enum)

    def _read_variable_access_ref(self,
                                  xml_elem: ElementTree.Element
                                  ) -> ar_element.VariableAccessRef:
        """
        Reads references to AR:VARIABLE-ACCESS--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.VariableAccessRef(xml_elem.text, dest_enum)

    def _read_mode_switch_point_ref(self,
                                    xml_elem: ElementTree.Element
                                    ) -> ar_element.ModeSwitchPointRef:
        """
        Reads references to AR:MODE-SWITCH-POINT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ModeSwitchPointRef(xml_elem.text, dest_enum)

    def _read_async_server_call_point_ref(self,
                                          xml_elem: ElementTree.Element
                                          ) -> ar_element.AsynchronousServerCallPointRef:
        """
        Reads references to AR:ASYNCHRONOUS-SERVER-CALL-POINT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AsynchronousServerCallPointRef(xml_elem.text, dest_enum)

    def _read_async_server_call_result_point_ref(self,
                                                 xml_elem: ElementTree.Element
                                                 ) -> ar_element.AsynchronousServerCallResultPointRef:
        """
        Reads references to AR:ASYNCHRONOUS-SERVER-CALL-RESULT-POINT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.AsynchronousServerCallResultPointRef(xml_elem.text, dest_enum)

    def _read_trigger_ref(self,
                          xml_elem: ElementTree.Element
                          ) -> ar_element.TriggerRef:
        """
        Reads references to AR:TRIGGER--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.TriggerRef(xml_elem.text, dest_enum)

    def _read_internal_triggering_point_ref(self,
                                            xml_elem: ElementTree.Element
                                            ) -> ar_element.InternalTriggeringPointRef:
        """
        Reads references to AR:INTERNAL-TRIGGERING-POINT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.InternalTriggeringPointRef(xml_elem.text, dest_enum)

    def _read_rte_event_ref(self,
                            xml_elem: ElementTree.Element
                            ) -> ar_element.RteEventRef:
        """
        Reads references to AR:RTE-EVENT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.RteEventRef(xml_elem.text, dest_enum)

    def _read_data_type_mapping_set_ref(self,
                                        xml_elem: ElementTree.Element
                                        ) -> ar_element.DataTypeMappingSetRef:
        """
        Reads references to AR:DATA-TYPE-MAPPING-SET--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.DataTypeMappingSetRef(xml_elem.text, dest_enum)

    def _read_constant_specification_mapping_set_ref(self,
                                                     xml_elem: ElementTree.Element
                                                     ) -> ar_element.ConstantSpecificationMappingSetRef:
        """
        Reads references to AR:CONSTANT-SPECIFICATION-MAPPING-SET--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ConstantSpecificationMappingSetRef(xml_elem.text, dest_enum)

    def _read_argument_data_prototype_ref(self,
                                          xml_elem: ElementTree.Element
                                          ) -> ar_element.ArgumentDataPrototypeRef:
        """
        Reads reference to AR:ARGUMENT-DATA-PROTOTYPE--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ArgumentDataPrototypeRef(xml_elem.text, dest_enum)

    def _read_application_array_element_ref(self,
                                            xml_elem: ElementTree.Element
                                            ) -> ar_element.ApplicationArrayElementRef:
        """
        Reads references to AR:APPLICATION-ARRAY-ELEMENT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ApplicationArrayElementRef(xml_elem.text, dest_enum)

    def _read_application_record_element_ref(self,
                                             xml_elem: ElementTree.Element
                                             ) -> ar_element.ApplicationRecordElementRef:
        """
        Reads references to AR:APPLICATION-RECORD-ELEMENT--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.ApplicationRecordElementRef(xml_elem.text, dest_enum)

    def _read_diagnostic_event_needs_ref(self,
                                         xml_elem: ElementTree.Element
                                         ) -> ar_element.DiagnosticEventNeedsRef:
        """
        Reads references to AR:DIAGNOSTIC-EVENT-NEEDS--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.DiagnosticEventNeedsRef(xml_elem.text, dest_enum)

    def _read_diagnostic_value_needs_ref(self,
                                         xml_elem: ElementTree.Element
                                         ) -> ar_element.DiagnosticValueNeedsRef:
        """
        Reads references to AR:DIAGNOSTIC-VALUE-NEEDS--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.DiagnosticValueNeedsRef(xml_elem.text, dest_enum)

    def _read_function_inhibition_needs_ref(self,
                                            xml_elem: ElementTree.Element
                                            ) -> ar_element.FunctionInhibitionNeedsRef:
        """
        Reads references to AR:FUNCTION-INHIBITION-NEEDS--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.FunctionInhibitionNeedsRef(xml_elem.text, dest_enum)

    def _read_supervised_entity_checkpoint_needs_ref(self,
                                                     xml_elem: ElementTree.Element
                                                     ) -> ar_element.SupervisedEntityCheckpointNeedsRef:
        """
        Reads references to AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.SupervisedEntityCheckpointNeedsRef(xml_elem.text, dest_enum)

    def _read_port_group_ref(self,
                             xml_elem: ElementTree.Element
                             ) -> ar_element.PortGroupRef:
        """
        Reads references to AR:PORT-GROUP--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.PortGroupRef(xml_elem.text, dest_enum)

    def _read_per_instance_memory_ref(self,
                                      xml_elem: ElementTree.Element
                                      ) -> ar_element.PerInstanceMemoryRef:
        """
        Reads references to AR:PER-INSTANCE-MEMORY--SUBTYPES-ENUM
        """
        dest_enum = self._read_ref_dest(xml_elem)
        return ar_element.PerInstanceMemoryRef(xml_elem.text, dest_enum)

    # --- Constant and value specifications

    def _read_text_value_specification(self,
                                       xml_element: ElementTree.Element) -> ar_element.TextValueSpecification:
        """
        Reads complex type AR:TEXT-VALUE-SPECIFICATION
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_text_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.TextValueSpecification(**data)
        return element

    def _read_text_value_specification_group(self,
                                             child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:TEXT-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("VALUE")
        if xml_child is not None:
            data["value"] = xml_child.text

    def _read_numerical_value_specification(self,
                                            xml_element: ElementTree.Element
                                            ) -> ar_element.NumericalValueSpecification:
        """
        Reads complex type AR:NUMERICAL-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_numerical_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.NumericalValueSpecification(**data)
        return element

    def _read_numerical_value_specification_group(self,
                                                  child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NUMERICAL-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("VALUE")
        if xml_child is not None:
            data["value"] = self._read_number(xml_child.text)

    def _read_not_available_value_specification(self,
                                                xml_element: ElementTree.Element
                                                ) -> ar_element.NotAvailableValueSpecification:
        """
        Reads complex type AR:NOT-AVAILABLE-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_not_available_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.NotAvailableValueSpecification(**data)
        return element

    def _read_not_available_value_specification_group(self,
                                                      child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NOT-AVAILABLE-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("DEFAULT-PATTERN")
        if xml_child is not None:
            wrapped_value = ar_element.PositiveIntegerValue(xml_child.text)
            data["default_pattern"] = wrapped_value.value
            # TODO: Add support for retaining used number format

    def _read_array_value_specification(self,
                                        xml_element: ElementTree.Element) -> ar_element.ArrayValueSpecification:
        """
        Reads complex type AR:ARRAY-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_array_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ArrayValueSpecification(**data)
        return element

    def _read_array_value_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ARRAY-VALUE-SPECIFICATION
        """
        xml_elements = child_elements.get("ELEMENTS")
        if xml_elements is not None:
            elements = []
            for xml_child_elem in xml_elements.findall('./*'):
                element = self._read_value_specification_element(xml_child_elem)
                elements.append(element)
            data["elements"] = elements

    def _read_record_value_specification(self,
                                         xml_element: ElementTree.Element) -> ar_element.RecordValueSpecification:
        """
        Reads complex type AR:RECORD-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_record_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.RecordValueSpecification(**data)
        return element

    def _read_record_value_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RECORD-VALUE-SPECIFICATION
        """
        xml_elements = child_elements.get("FIELDS")
        if xml_elements is not None:
            fields = []
            for xml_child_elem in xml_elements.findall('./*'):
                field = self._read_value_specification_element(xml_child_elem)
                fields.append(field)
            data["fields"] = fields

    def _read_value_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("SHORT-LABEL")
        if xml_child is not None:
            data["label"] = xml_child.text

    def _read_application_value_specification(self,
                                              xml_element: ElementTree.Element
                                              ) -> ar_element.ApplicationValueSpecification:
        """
        Reads complex type AR:APPLICATION-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_application_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ApplicationValueSpecification(**data)
        return element

    def _read_application_value_specification_group(self,
                                                    child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:APPLICATION-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = xml_child.text
        xml_child = child_elements.get("SW-AXIS-CONTS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./SW-AXIS-CONT"):
                elements.append(self._read_sw_axis_cont(xml_grand_child))
            data["sw_axis_conts"] = elements
        xml_child = child_elements.get("SW-VALUE-CONT")
        if xml_child is not None:
            data["sw_value_cont"] = self._read_sw_value_cont(xml_child)

    def _read_value_specification_element(self,
                                          xml_element: ElementTree.Element
                                          ) -> ar_element.ValueSpecificationElement:
        """
        Reads any ValueSpecificationElement
        """
        read_method = self.switcher_value_specification.get(xml_element.tag, None)
        if read_method is not None:
            return read_method(xml_element)
        else:
            raise KeyError(f"Found no reader for '{xml_element.tag}'")

    def _read_constant_specification(self,
                                     xml_element: ElementTree.Element) -> ar_element.ConstantSpecification:
        """
        Reads complex type AR:CONSTANT-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_constant_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ConstantSpecification(**data)

    def _read_constant_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CONSTANT-SPECIFICATION
        """
        xml_child = child_elements.get("VALUE-SPEC")
        if xml_child is not None:
            xml_grand_child = xml_child.find("./*")
            if xml_grand_child is not None:
                data["value"] = self._read_value_specification_element(xml_grand_child)

    def _read_constant_reference(self,
                                 xml_element: ElementTree.Element
                                 ) -> ar_element.ConstantReference:
        """
        Reads complex type AR:CONSTANT-REFERENCE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_constant_reference_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ConstantReference(**data)
        return element

    def _read_constant_reference_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CONSTANT-REFERENCE
        """
        xml_child = child_elements.get("CONSTANT-REF")
        if xml_child is not None:
            data["constant_ref"] = self._read_constant_ref(xml_child)

    def _read_reference_value_specification(self,
                                            xml_element: ElementTree.Element
                                            ) -> ar_element.ReferenceValueSpecification:
        """
        Reads complex type AR:REFERENCE-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_reference_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ReferenceValueSpecification(**data)
        return element

    def _read_reference_value_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:REFERENCE-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("REFERENCE-VALUE-REF")
        if xml_child is not None:
            data["reference_value_ref"] = self._read_data_prototype_ref(xml_child)

    def _read_numerical_rule_based_value_specification(self,
                                                       xml_element: ElementTree.Element
                                                       ) -> ar_element.NumericalRuleBasedValueSpecification:
        """
        Reads complex type AR:NUMERICAL-RULE-BASED-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_numerical_rule_based_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.NumericalRuleBasedValueSpecification(**data)
        return element

    def _read_numerical_rule_based_value_specification_group(self,
                                                             child_elements: ChildElementMap,
                                                             data: dict) -> None:
        """
        Reads group AR:NUMERICAL-RULE-BASED-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("RULE-BASED-VALUES")
        if xml_child is not None:
            data["rule_based_values"] = self._read_rule_based_value_specification(xml_child)

    def _read_application_rule_based_value_specification(self,
                                                         xml_element: ElementTree.Element
                                                         ) -> ar_element.ApplicationRuleBasedValueSpecification:
        """
        Reads complex type AR:APPLICATION-RULE-BASED-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_application_rule_based_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.ApplicationRuleBasedValueSpecification(**data)
        return element

    def _read_application_rule_based_value_specification_group(self,
                                                               child_elements: ChildElementMap,
                                                               data: dict) -> None:
        """
        Reads group AR:APPLICATION-RULE-BASED-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = xml_child.text
        xml_child = child_elements.get("SW-AXIS-CONTS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child.findall("./RULE-BASED-AXIS-CONT"):
                elements.append(self._read_rule_based_axis_cont(xml_grand_child))
            data["sw_axis_conts"] = elements
        xml_child = child_elements.get("SW-VALUE-CONT")
        if xml_child is not None:
            data["sw_value_cont"] = self._read_rule_based_value_cont(xml_child)

    def _read_composite_rule_based_value_specification(self,
                                                       xml_element: ElementTree.Element
                                                       ) -> ar_element.CompositeRuleBasedValueSpecification:
        """
        Reads complex type AR:COMPOSITE-RULE-BASED-VALUE-SPECIFICATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_value_specification_group(child_elements, data)
        self._read_composite_rule_based_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.CompositeRuleBasedValueSpecification(**data)
        return element

    def _read_composite_rule_based_value_specification_group(self,
                                                             child_elements: ChildElementMap,
                                                             data: dict) -> None:
        """
        Reads group AR:COMPOSITE-RULE-BASED-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("RULE")
        if xml_child is not None:
            data["rule"] = xml_child.text
        xml_child = child_elements.get("ARGUMENTS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child:
                elements.append(self._read_value_specification_element(xml_grand_child))
            data["arguments"] = elements
        xml_child = child_elements.get("COMPOUND-PRIMITIVE-ARGUMENTS")
        if xml_child is not None:
            elements = []
            for xml_grand_child in xml_child:
                elements.append(self._read_value_specification_element(xml_grand_child))
            data["compound_primitive_arguments"] = elements
        xml_child = child_elements.get("MAX-SIZE-TO-FILL")
        if xml_child is not None:
            data["max_size_to_fill"] = self._read_positive_integer(xml_child.text)

    def _read_numerical_or_text(self,
                                xml_element: ElementTree.Element
                                ) -> ar_element.NumericalOrText:
        """
        Reads complex type AR:NUMERICAL-OR-TEXT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_numerical_or_text_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.NumericalOrText(**data)
        return element

    def _read_numerical_or_text_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NUMERICAL-OR-TEXT
        """
        child_elements.skip("VARIATION-POINT")
        xml_child = child_elements.get("VF")
        if xml_child is not None and xml_child.text:
            number = ar_element.NumericalValue(xml_child.text)
            if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                       ar_enum.ValueFormat.BINARY,
                                       ar_enum.ValueFormat.SCIENTIFIC):
                data["vf"] = number
            else:
                data["vf"] = number.value
        xml_child = child_elements.get("VT")
        if xml_child is not None:
            data["vt"] = xml_child.text

    def _read_rule_arguments(self, xml_element: ElementTree.Element) -> ar_element.RuleArguments:
        """
        Reads complex type AR:RULE-ARGUMENTS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = list(xml_element.findall("./*"))
        self._read_rule_arguments_group(child_elements, data)
        element = ar_element.RuleArguments(**data)
        return element

    def _read_rule_arguments_group(self, child_elements: list[ElementTree.Element], data: dict) -> None:
        """
        Reads group AR:RULE-ARGUMENTS
        """
        if len(child_elements) > 0:
            values = []
            data["values"] = values
            for xml_child in child_elements:
                if xml_child.tag == "VTF":
                    values.append(self._read_numerical_or_text(xml_child))
                elif xml_child.tag == "VF":
                    number = ar_element.NumericalValue(xml_child.text)
                    if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                               ar_enum.ValueFormat.BINARY,
                                               ar_enum.ValueFormat.SCIENTIFIC):
                        values.append(number)
                    else:
                        values.append(number.value)
                elif xml_child.tag == "VT":
                    values.append(xml_child.text)
                elif xml_child.tag == "V":
                    number = ar_element.NumericalValue(xml_child.text)
                    if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                               ar_enum.ValueFormat.BINARY,
                                               ar_enum.ValueFormat.SCIENTIFIC):
                        values.append(number)
                    else:
                        values.append(number.value)
                elif xml_child.tag == "VARIATION-POINT":
                    pass
                else:
                    self._report_unprocessed_element(xml_child)

    def _read_rule_based_value_specification(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.RuleBasedValueSpecification:
        """
        Reads complex type AR:RULE-BASED-VALUE-SPECIFICATION
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_rule_based_value_specification_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.RuleBasedValueSpecification(**data)
        return element

    def _read_rule_based_value_specification_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RULE-BASED-VALUE-SPECIFICATION
        """
        xml_child = child_elements.get("RULE")
        if xml_child is not None:
            data["rule"] = xml_child.text
        xml_child = child_elements.get("ARGUMENTSS")
        if xml_child is not None:
            data["arguments"] = [self._read_rule_arguments(x) for x in xml_child.findall("./RULE-ARGUMENTS")]
        xml_child = child_elements.get("MAX-SIZE-TO-FILL")
        if xml_child is not None:
            data["max_size_to_fill"] = self._read_integer(xml_child.text)

    # CalibrationData elements

    def _read_sw_values(self,
                        xml_element: ElementTree.Element) -> ar_element.SwValues:
        """
        Reads complex type AR:SW-VALUES
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = list(xml_element.findall("./*"))
        self._read_sw_values_group(child_elements, data)
        element = ar_element.SwValues(**data)
        return element

    def _read_sw_values_group(self,
                              xml_child_list: list[ElementTree.Element],
                              data: dict) -> None:
        """
        Reads group AR:SW-VALUES
        """
        values = []
        data["values"] = values
        for xml_child in xml_child_list:
            if xml_child.tag == "VTF":
                values.append(self._read_numerical_or_text(xml_child))
            elif xml_child.tag == "VF":
                number = ar_element.NumericalValue(xml_child.text)
                if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                           ar_enum.ValueFormat.BINARY,
                                           ar_enum.ValueFormat.SCIENTIFIC):
                    values.append(number)
                else:
                    values.append(number.value)
            elif xml_child.tag == "VT":
                values.append(xml_child.text)
            elif xml_child.tag == "V":
                number = ar_element.NumericalValue(xml_child.text)
                if number.value_format in (ar_enum.ValueFormat.HEXADECIMAL,
                                           ar_enum.ValueFormat.BINARY,
                                           ar_enum.ValueFormat.SCIENTIFIC):
                    values.append(number)
                else:
                    values.append(number.value)
            elif xml_child.tag == "VG":
                values.append(self._read_value_group(xml_child))
            else:
                self._report_unprocessed_element(xml_child)

    def _read_value_group(self, xml_element: ElementTree.Element) -> ar_element.ValueGroup:
        """
        Reads complex type AR:VALUE-GROUP
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = list(xml_element.findall("./*"))
        if len(child_elements) > 0 and child_elements[0].tag == 'LABEL':
            data["label"] = self._read_multi_language_long_name(child_elements.pop(0))
        self._read_sw_values_group(child_elements, data)
        element = ar_element.ValueGroup(**data)
        return element

    def _read_sw_axis_cont(self, xml_element: ElementTree.Element) -> ar_element.SwAxisCont:
        """
        Reads complex type AR:SW-AXIS-CONT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_sw_axis_cont_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.SwAxisCont(**data)
        return element

    def _read_sw_axis_cont_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SW-AXIS-CONT
        """
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = ar_enum.xml_to_enum(ar_enum.CalibrationAxisCategory, xml_child.text)
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        xml_child = child_elements.get("UNIT-DISPLAY-NAME")
        if xml_child is not None:
            data["unit_display_name"] = self._read_single_language_unit_names(xml_child)
        xml_child = child_elements.get("SW-AXIS-INDEX")
        if xml_child is not None:
            try:
                value = int(xml_child.text)
            except ValueError:
                value = xml_child.text
            data["sw_axis_index"] = value
        xml_child = child_elements.get("SW-ARRAYSIZE")
        if xml_child is not None:
            data["sw_array_size"] = self._read_value_list(xml_child)
        xml_child = child_elements.get("SW-VALUES-PHYS")
        if xml_child is not None:
            data["sw_values_phys"] = self._read_sw_values(xml_child)

    def _read_sw_value_cont(self, xml_element: ElementTree.Element) -> ar_element.SwValueCont:
        """
        Reads complex type AR:SW-VALUE-CONT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_sw_value_cont_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.SwValueCont(**data)
        return element

    def _read_sw_value_cont_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SW-VALUE-CONT
        """
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        xml_child = child_elements.get("UNIT-DISPLAY-NAME")
        if xml_child is not None:
            data["unit_display_name"] = self._read_single_language_unit_names(xml_child)
        xml_child = child_elements.get("SW-ARRAYSIZE")
        if xml_child is not None:
            data["sw_array_size"] = self._read_value_list(xml_child)
        xml_child = child_elements.get("SW-VALUES-PHYS")
        if xml_child is not None:
            data["sw_values_phys"] = self._read_sw_values(xml_child)

    def _read_rule_based_axis_cont(self, xml_element: ElementTree.Element) -> ar_element.RuleBasedAxisCont:
        """
        Reads complex type AR:RULE-BASED-AXIS-CONT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_rule_based_axis_cont_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.RuleBasedAxisCont(**data)
        return element

    def _read_rule_based_axis_cont_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RULE-BASED-AXIS-CONT
        """
        xml_child = child_elements.get("CATEGORY")
        if xml_child is not None:
            data["category"] = ar_enum.xml_to_enum(ar_enum.CalibrationAxisCategory, xml_child.text)
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        xml_child = child_elements.get("SW-AXIS-INDEX")
        if xml_child is not None:
            try:
                value = int(xml_child.text)
            except ValueError:
                value = xml_child.text
            data["sw_axis_index"] = value
        xml_child = child_elements.get("SW-ARRAYSIZE")
        if xml_child is not None:
            data["sw_array_size"] = self._read_value_list(xml_child)
        xml_child = child_elements.get("RULE-BASED-VALUES")
        if xml_child is not None:
            data["rule_based_values"] = self._read_rule_based_value_specification(xml_child)

    def _read_rule_based_value_cont(self, xml_element: ElementTree.Element) -> ar_element.RuleBasedValueCont:
        """
        Reads complex type AR:RULE-BASED-VALUE-CONT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_rule_based_value_cont_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        element = ar_element.RuleBasedValueCont(**data)
        return element

    def _read_rule_based_value_cont_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RULE-BASED-VALUE-CONT
        """
        xml_child = child_elements.get("UNIT-REF")
        if xml_child is not None:
            data["unit_ref"] = self._read_unit_ref(xml_child)
        xml_child = child_elements.get("SW-ARRAYSIZE")
        if xml_child is not None:
            data["sw_array_size"] = self._read_value_list(xml_child)
        xml_child = child_elements.get("RULE-BASED-VALUES")
        if xml_child is not None:
            data["rule_based_values"] = self._read_rule_based_value_specification(xml_child)

    def _read_multidimensional_time(self,
                                    xml_element: ElementTree.Element) -> ar_element.MultidimensionalTime:
        """
        Reads complex type AR:MULTIDIMENSIONAL-TIME
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CSE-CODE")
        if xml_child is not None:
            data["time_base"] = int(xml_child.text, 0)
        xml_child = child_elements.get("CSE-CODE-FACTOR")
        if xml_child is not None:
            data["scaling_factor"] = int(xml_child.text, 0)
        self._report_unprocessed_elements(child_elements)
        return ar_element.MultidimensionalTime(**data)

        # --- ModeDeclaration elements

    def _read_mode_declaration(self, xml_element: ElementTree.Element) -> ar_element.ModeDeclaration:
        """
        Reads complex type AR:MODE-DECLARATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        xml_child = child_elements.get('VALUE')
        if xml_child is not None:
            data["value"] = ar_element.PositiveIntegerValue(xml_child.text).value
        child_elements.skip("MODE-DECLARATION")  # Not supported
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeDeclaration(**data)

    def _read_mode_error_behavior(self, xml_element: ElementTree.Element) -> ar_element.ModeErrorBehavior:
        """
        Reads complex type AR:MODE-ERROR-BEHAVIOR
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get('DEFAULT-MODE-REF')
        if xml_child is not None:
            data["default_mode_ref"] = self._read_mode_declaration_ref(xml_child)
        xml_child = child_elements.get('ERROR-REACTION-POLICY')
        if xml_child is not None:
            data["error_reaction_policy"] = ar_enum.xml_to_enum(ar_enum.ModeErrorReactionPolicy, xml_child.text)
        return ar_element.ModeErrorBehavior(**data)

    def _read_mode_transition(self, xml_element: ElementTree.Element) -> ar_element.ModeTransition:
        """
        Reads complex type AR:MODE-TRANSITION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_mode_transition_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeTransition(**data)

    def _read_mode_transition_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:MODE-TRANSITION
        """
        xml_child = child_elements.get('ENTERED-MODE-REF')
        if xml_child is not None:
            data["entered_mode_ref"] = self._read_mode_declaration_ref(xml_child)
        xml_child = child_elements.get('EXITED-MODE-REF')
        if xml_child is not None:
            data["exited_mode_ref"] = self._read_mode_declaration_ref(xml_child)

    def _read_mode_declaration_group(self, xml_element: ElementTree.Element) -> ar_element.ModeDeclarationGroup:
        """
        Reads complex type AR:MODE-DECLARATION-GROUP
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_mode_declaration_group_data(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeDeclarationGroup(**data)

    def _read_mode_declaration_group_data(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:MODE-DECLARATION-GROUP
        """
        xml_child = child_elements.get("INITIAL-MODE-REF")
        if xml_child is not None:
            data["initial_mode_ref"] = self._read_mode_declaration_ref(xml_child)
        xml_child = child_elements.get("MODE-DECLARATIONS")
        if xml_child is not None:
            mode_declarations = []
            data["mode_declarations"] = mode_declarations
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'MODE-DECLARATION':
                    element = self._read_mode_declaration(xml_grand_child)
                    mode_declarations.append(element)
        xml_child = child_elements.get("MODE-MANAGER-ERROR-BEHAVIOR")
        if xml_child is not None:
            data["mode_manager_error_behavior"] = self._read_mode_error_behavior(xml_child)
        xml_child = child_elements.get("MODE-TRANSITIONS")
        if xml_child is not None:
            mode_transitions = []
            data["mode_transitions"] = mode_transitions
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'MODE-TRANSITION':
                    element = self._read_mode_transition(xml_grand_child)
                    mode_transitions.append(element)
        xml_child = child_elements.get("MODE-USER-ERROR-BEHAVIOR")
        if xml_child is not None:
            data["mode_user_error_behavior"] = self._read_mode_error_behavior(xml_child)
        xml_child = child_elements.get("ON-TRANSITION-VALUE")
        if xml_child is not None:
            data["on_transition_value"] = ar_element.PositiveIntegerValue(xml_child.text).value

    def _read_mode_declaration_group_prototype(self,
                                               xml_element: ElementTree.Element
                                               ) -> ar_element.ModeDeclarationGroupPrototype:
        """
        Reads complex type AR:MODE-DECLARATION-GROUP-PROTOTYPE
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_mode_declaration_group_prototype_data(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeDeclarationGroupPrototype(**data)

    def _read_mode_declaration_group_prototype_data(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:MODE-DECLARATION-GROUP-PROTOTYPE
        """
        xml_child = child_elements.get("SW-CALIBRATION-ACCESS")
        if xml_child is not None:
            data['calibration_access'] = ar_enum.xml_to_enum(ar_enum.SwCalibrationAccess,
                                                             xml_child.text)
        xml_child = child_elements.get("TYPE-TREF")
        if xml_child is not None:
            data['type_ref'] = self._read_mode_declaration_group_ref(xml_child)
        child_elements.skip("VARIATION-POINT")  # not supported

    # ---Port interface elements

    def _read_port_interface(self, xml_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PORT-INTERFACE
        """
        inner_elem = xml_elements.get('IS-SERVICE')
        if inner_elem is not None:
            data['is_service'] = self._read_boolean(inner_elem.text)
        xml_elements.skip('NAMESPACES')  # Not supported
        xml_elements.skip('SERVICE-KIND')  # Implement later

    def _read_nv_data_interface(self, xml_element: ElementTree.Element) -> ar_element.NvDataInterface:
        """
        Reads complex type AR:NV-DATA-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        self._read_nv_data_interface_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NvDataInterface(**data)

    def _read_nv_data_interface_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NV-DATA-INTERFACE
        """
        xml_child = child_elements.get('NV-DATAS')
        if xml_child is not None:
            data_elements = []
            data["data_elements"] = data_elements
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'VARIABLE-DATA-PROTOTYPE':
                    element = self._read_variable_data_prototype(xml_grand_child)
                    data_elements.append(element)

    def _read_parameter_interface(self, xml_element: ElementTree.Element) -> ar_element.ParameterInterface:
        """
        Reads complex type AR:PARAMETER-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        self._read_parameter_interface_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterInterface(**data)

    def _read_parameter_interface_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PARAMETER-INTERFACE
        """
        xml_child = child_elements.get('PARAMETERS')
        if xml_child is not None:
            parameters = []
            data["parameters"] = parameters
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'PARAMETER-DATA-PROTOTYPE':
                    element = self._read_parameter_data_prototype(xml_grand_child)
                    parameters.append(element)

    def _read_sender_receiver_interface(self, xml_element: ElementTree.Element) -> ar_element.SenderReceiverInterface:
        """
        Reads complex type AR:SENDER-RECEIVER-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        self._read_sender_receiver_interface_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SenderReceiverInterface(**data)

    def _read_sender_receiver_interface_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:AR-SENDER-RECEIVER-INTERFACE
        """
        xml_child = child_elements.get('DATA-ELEMENTS')
        if xml_child is not None:
            data_elements = []
            data["data_elements"] = data_elements
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'VARIABLE-DATA-PROTOTYPE':
                    element = self._read_variable_data_prototype(xml_grand_child)
                    data_elements.append(element)
        xml_child = child_elements.get('INVALIDATION-POLICYS')
        if xml_child is not None:
            policies = []
            data["invalidation_policies"] = policies
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'INVALIDATION-POLICY':
                    policy = self._read_invalidation_policy(xml_grand_child)
                    policies.append(policy)
        child_elements.skip("META-DATA-ITEM-SETS")  # Not supported

    def _read_invalidation_policy(self, xml_element: ElementTree.Element) -> ar_element.InvalidationPolicy:
        """
        Reads complex type AR:INVALIDATION-POLICY
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("DATA-ELEMENT-REF")
        if xml_child is not None:
            data["data_element_ref"] = self._read_variable_data_prototype_ref(xml_child)
        xml_child = child_elements.get("HANDLE-INVALID")
        if xml_child is not None:
            data["handle_invalid"] = ar_enum.xml_to_enum(ar_enum.HandleInvalid, xml_child.text)
        return ar_element.InvalidationPolicy(**data)

    def _read_application_error(self, xml_element: ElementTree.Element) -> ar_element.ApplicationError:
        """
        Reads complex type AR:APPLICATION-ERROR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_application_error_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationError(**data)

    def _read_application_error_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:APPLICATION-ERROR
        """
        xml_child = child_elements.get("ERROR-CODE")
        if xml_child is not None:
            data["error_code"] = self._read_integer(xml_child.text)

    def _read_client_server_operation(self, xml_element: ElementTree.Element) -> ar_element.ClientServerOperation:
        """
        Reads complex type AR:CLIENT-SERVER-OPERATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_client_server_operation_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ClientServerOperation(**data)

    def _read_client_server_operation_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CLIENT-SERVER-OPERATION
        """
        xml_child = child_elements.get("ARGUMENTS")
        if xml_child is not None:
            arguments = []
            data["arguments"] = arguments
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "ARGUMENT-DATA-PROTOTYPE":
                    element = self._read_argument_data_prototype(xml_grand_child)
                    arguments.append(element)
        xml_child = child_elements.get("DIAG-ARG-INTEGRITY")
        if xml_child is not None:
            data["diag_arg_integrity"] = self._read_boolean(xml_child.text)
        child_elements.skip("FIRE-AND-FORGET")  # not supported
        child_elements.skip("POSSIBLE-AP-ERROR-REFS")  # not supported
        child_elements.skip("POSSIBLE-AP-ERROR-SET-REFS")  # not supported
        xml_child = child_elements.get("POSSIBLE-ERROR-REFS")
        if xml_child is not None:
            possible_error_refs = []
            data["possible_error_refs"] = possible_error_refs
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "POSSIBLE-ERROR-REF":
                    element = self._read_application_error_ref(xml_grand_child)
                    possible_error_refs.append(element)
        child_elements.skip("VARIATION-POINT")  # not supported

    def _read_client_server_interface(self, xml_element: ElementTree.Element) -> ar_element.ClientServerInterface:
        """
        Reads complex type AR:CLIENT-SERVER-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        self._read_client_server_interface_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ClientServerInterface(**data)

    def _read_client_server_interface_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CLIENT-SERVER-INTERFACE
        """
        xml_child = child_elements.get('OPERATIONS')
        if xml_child is not None:
            operations = []
            data["operations"] = operations
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'CLIENT-SERVER-OPERATION':
                    element = self._read_client_server_operation(xml_grand_child)
                    operations.append(element)
        xml_child = child_elements.get('POSSIBLE-ERRORS')
        if xml_child is not None:
            possible_errors = []
            data["possible_errors"] = possible_errors
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'APPLICATION-ERROR':
                    element = self._read_application_error(xml_grand_child)
                    possible_errors.append(element)

    def _read_mode_switch_interface(self, xml_element: ElementTree.Element) -> ar_element.ModeSwitchInterface:
        """
        Reads complex type AR:MODE-SWITCH-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        xml_child = child_elements.get('MODE-GROUP')
        if xml_child is not None:
            data['mode_group'] = self._read_mode_declaration_group_prototype(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchInterface(**data)

    def _read_trigger_interface(self, xml_element: ElementTree.Element) -> ar_element.TriggerInterface:
        """
        Reads complex type AR:TRIGGER-INTERFACE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_port_interface(child_elements, data)
        xml_child = child_elements.get('TRIGGERS')
        if xml_child is not None:
            triggers = []
            data['triggers'] = triggers
            for xml_grand_child in xml_child.findall('./*'):
                if xml_grand_child.tag == 'TRIGGER':
                    triggers.append(self._read_trigger(xml_grand_child))
        self._report_unprocessed_elements(child_elements)
        return ar_element.TriggerInterface(**data)

    # --- System template elements

    def _read_e2e_transformation_com_spec_props(self,
                                                xml_element: ElementTree.Element
                                                ) -> ar_element.EndToEndTransformationComSpecProps:
        """
        Reads complex type AR:END-TO-END-TRANSFORMATION-COM-SPEC-PROPS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_describable(child_elements, data)
        self._read_e2e_transformation_com_spec_props_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.EndToEndTransformationComSpecProps(**data)

    def _read_e2e_transformation_com_spec_props_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:END-TO-END-TRANSFORMATION-COM-SPEC-PROPS
        """
        xml_child = child_elements.get("CLEAR-FROM-VALID-TO-INVALID")
        if xml_child is not None:
            data["clear_from_valid_to_invalid"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("DISABLE-END-TO-END-CHECK")
        if xml_child is not None:
            data["disable_e2e_check"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("DISABLE-END-TO-END-STATE-MACHINE")
        if xml_child is not None:
            data["disable_e2e_state_machine"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("E-2-E-PROFILE-COMPATIBILITY-PROPS-REF")
        if xml_child is not None:
            data["e2e_profile_compatibility_props_ref"] = self._read_e2e_profile_compatibility_props_ref(xml_child)
        xml_child = child_elements.get("MAX-DELTA-COUNTER")
        if xml_child is not None:
            data["max_delta_counter"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MAX-ERROR-STATE-INIT")
        if xml_child is not None:
            data["max_error_state_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MAX-ERROR-STATE-INVALID")
        if xml_child is not None:
            data["max_error_state_invalid"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MAX-ERROR-STATE-VALID")
        if xml_child is not None:
            data["max_error_state_valid"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MAX-NO-NEW-OR-REPEATED-DATA")
        if xml_child is not None:
            data["max_no_new_repeated_data"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MIN-OK-STATE-INIT")
        if xml_child is not None:
            data["min_ok_state_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MIN-OK-STATE-INVALID")
        if xml_child is not None:
            data["min_ok_state_invalid"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MIN-OK-STATE-VALID")
        if xml_child is not None:
            data["min_ok_state_valid"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("SYNC-COUNTER-INIT")
        if xml_child is not None:
            data["sync_counter_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        child_elements.skip("WINDOW-SIZE")
        xml_child = child_elements.get("WINDOW-SIZE-INIT")
        if xml_child is not None:
            data["window_size_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("WINDOW-SIZE-INVALID")
        if xml_child is not None:
            data["window_size_invalid"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("WINDOW-SIZE-VALID")
        if xml_child is not None:
            data["window_size_valid"] = ar_element.PositiveIntegerValue(xml_child.text).value

    def _read_e2e_profile_compatibility_props(self,
                                              xml_element: ElementTree.Element
                                              ) -> ar_element.E2EProfileCompatibilityProps:
        """
        Reads complex type AR:E-2-E-PROFILE-COMPATIBILITY-PROPS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_e2e_profile_compatibility_props_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.E2EProfileCompatibilityProps(**data)

    def _read_e2e_profile_compatibility_props_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:END-TO-END-TRANSFORMATION-COM-SPEC-PROPS
        """
        xml_child = child_elements.get("TRANSIT-TO-INVALID-EXTENDED")
        if xml_child is not None:
            data["transit_to_invalid_extended"] = self._read_boolean(xml_child.text)

    # --- SoftwareComponent elements

    def _read_mode_switched_ack_request(self, xml_element: ElementTree.Element) -> ar_element.ModeSwitchedAckRequest:
        """
        Reads complex type AR:MODE-SWITCHED-ACK-REQUEST
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("TIMEOUT")
        if xml_child is not None:
            data["timeout"] = self._read_number(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchedAckRequest(**data)

    def _read_mode_switch_sender_com_spec(self, xml_element: ElementTree.Element) -> ar_element.ModeSwitchSenderComSpec:
        """
        Reads complex type AR:MODE-SWITCH-SENDER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("ENHANCED-MODE-API")
        if xml_child is not None:
            data["enhanced_mode_api"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("MODE-GROUP-REF")
        if xml_child is not None:
            data["mode_group_ref"] = self._read_mode_declaration_group_prototype_ref(xml_child)
        xml_child = child_elements.get("MODE-SWITCHED-ACK")
        if xml_child is not None:
            data["mode_switched_ack"] = self._read_mode_switched_ack_request(xml_child)
        xml_child = child_elements.get("QUEUE-LENGTH")
        if xml_child is not None:
            data["queue_length"] = ar_element.PositiveIntegerValue(xml_child.text).value
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchSenderComSpec(**data)

    def _read_transmission_acknowledgement_request(self,
                                                   xml_element: ElementTree.Element
                                                   ) -> ar_element.TransmissionAcknowledgementRequest:
        """
        Reads complex type AR:TRANSMISSION-ACKNOWLEDGEMENT-REQUEST
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("TIMEOUT")
        if xml_child is not None:
            data["timeout"] = self._read_number(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.TransmissionAcknowledgementRequest(**data)

    def _read_tranmsission_com_spec_props(self,
                                          xml_element: ElementTree.Element
                                          ) -> ar_element.TransmissionComSpecProps:
        """
        Reads complex type AR:TRANSMISSION-COM-SPEC-PROPS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("DATA-UPDATE-PERIOD")
        if xml_child is not None:
            data["data_update_period"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("MINIMUM-SEND-INTERVAL")
        if xml_child is not None:
            data["minimum_send_interval"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TRANSMISSION-MODE")
        if xml_child is not None:
            data["transmission_mode"] = ar_enum.xml_to_enum(ar_enum.TransmissionMode, xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.TransmissionComSpecProps(**data)

    def _read_sender_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SENDER-COM-SPEC
        """
        child_elements.skip("COMPOSITE-NETWORK-REPRESENTATIONS")  # not implemented
        xml_child = child_elements.get("DATA-ELEMENT-REF")
        if xml_child is not None:
            data["data_element_ref"] = self._read_autosar_data_prototype_ref(xml_child)
        child_elements.skip("DATA-UPDATE-PERIOD")
        xml_child = child_elements.get("HANDLE-OUT-OF-RANGE")
        if xml_child is not None:
            data["handle_out_of_range"] = ar_enum.xml_to_enum(ar_enum.HandleOutOfRange, xml_child.text)
        xml_child = child_elements.get("NETWORK-REPRESENTATION")
        if xml_child is not None:
            data["network_representation"] = self._read_sw_data_def_props(xml_child)
        child_elements.skip("SENDER-INTENT")  # not supported
        xml_child = child_elements.get("TRANSMISSION-ACKNOWLEDGE")
        if xml_child is not None:
            data["transmission_acknowledge"] = self._read_transmission_acknowledgement_request(xml_child)
        xml_child = child_elements.get("TRANSMISSION-PROPS")
        if xml_child is not None:
            data["tranmsission_props"] = self._read_tranmsission_com_spec_props(xml_child)
        xml_child = child_elements.get("USES-END-TO-END-PROTECTION")
        if xml_child is not None:
            data["uses_end_to_end_protection"] = self._read_boolean(xml_child.text)

    def _read_queued_sender_com_spec(self,
                                     xml_element: ElementTree.Element
                                     ) -> ar_element.QueuedSenderComSpec:
        """
        Reads complex type AR:QUEUED-SENDER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_sender_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.QueuedSenderComSpec(**data)

    def _read_nonqueued_sender_com_spec(self,
                                        xml_element: ElementTree.Element
                                        ) -> ar_element.NonqueuedSenderComSpec:
        """
        Reads complex type AR:NONQUEUED-SENDER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_sender_com_spec_group(child_elements, data)
        self._read_nonqueued_sender_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NonqueuedSenderComSpec(**data)

    def _read_nonqueued_sender_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NONQUEUED-SENDER-COM-SPEC
        """
        xml_child = child_elements.get("DATA-FILTER")
        if xml_child is not None:
            data["data_filter"] = self._read_data_filter(xml_child)
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass

    def _read_nv_provider_com_spec(self,
                                   xml_element: ElementTree.Element
                                   ) -> ar_element.NvProvideComSpec:
        """
        Reads complex type AR:NV-PROVIDE-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_nv_provider_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NvProvideComSpec(**data)

    def _read_nv_provider_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NV-PROVIDE-COM-SPEC
        """
        xml_child = child_elements.get("RAM-BLOCK-INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["ram_block_init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("ROM-BLOCK-INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["rom_block_init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("VARIABLE-REF")
        if xml_child is not None:
            data["variable_ref"] = self._read_variable_data_prototype_ref(xml_child)

    def _read_parameter_provide_com_spec(self,
                                         xml_element: ElementTree.Element
                                         ) -> ar_element.ParameterProvideComSpec:
        """
        Reads complex type AR:PARAMETER-PROVIDE-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("PARAMETER-REF")
        if xml_child is not None:
            data["parameter_ref"] = self._read_parameter_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterProvideComSpec(**data)

    def _read_server_com_spec(self,
                              xml_element: ElementTree.Element
                              ) -> ar_element.ServerComSpec:
        """
        Reads complex type AR:SERVER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_server_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ServerComSpec(**data)

    def _read_server_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SERVER-COM-SPEC
        """
        child_elements.skip("GETTER-REF")
        xml_child = child_elements.get("OPERATION-REF")
        if xml_child is not None:
            data["operation_ref"] = self._read_client_server_operation_ref(xml_child)
        xml_child = child_elements.get("QUEUE-LENGTH")
        if xml_child is not None:
            data["queue_length"] = ar_element.PositiveIntegerValue(xml_child.text).value
        child_elements.skip("SETTER-REF")
        xml_child = child_elements.get("TRANSFORMATION-COM-SPEC-PROPSS")
        if xml_child is not None:
            com_spec_props = []
            for xml_grand_child in xml_child.findall("./END-TO-END-TRANSFORMATION-COM-SPEC-PROPS"):
                com_spec_props.append(self._read_e2e_transformation_com_spec_props(xml_grand_child))
            data["transformation_com_spec_props"] = com_spec_props

    def _read_reception_com_spec_props(self, xml_element: ElementTree.Element) -> ar_element.ReceptionComSpecProps:
        """
        Reads complex type AR:RECEPTION-COM-SPEC-PROPS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_receiver_com_spec(child_elements, data)
        xml_child = child_elements.get("DATA-UPDATE-PERIOD")
        if xml_child is not None:
            data["data_update_period"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TIMEOUT")
        if xml_child is not None:
            data["timeout"] = self._read_number(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ReceptionComSpecProps(**data)

    def _read_receiver_com_spec(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RECEIVER-COM-SPEC
        """
        child_elements.skip("COMPOSITE-NETWORK-REPRESENTATIONS")  # Not yet implemented
        xml_child = child_elements.get("DATA-ELEMENT-REF")
        if xml_child is not None:
            data["data_element_ref"] = self._read_autosar_data_prototype_ref(xml_child)
        child_elements.skip("DATA-UPDATE-PERIOD")  # Status removed
        child_elements.skip("EXTERNAL-REPLACEMENT-REF")  # Status removed
        xml_child = child_elements.get("HANDLE-OUT-OF-RANGE")
        if xml_child is not None:
            data["handle_out_of_range"] = ar_enum.xml_to_enum(ar_enum.HandleOutOfRange, xml_child.text)
        xml_child = child_elements.get("HANDLE-OUT-OF-RANGE-STATUS")
        if xml_child is not None:
            data["handle_out_of_range_status"] = ar_enum.xml_to_enum(ar_enum.HandleOutOfRangeStatus, xml_child.text)
        xml_child = child_elements.get("MAX-DELTA-COUNTER-INIT")
        if xml_child is not None:
            data["max_delta_counter_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("MAX-NO-NEW-OR-REPEATED-DATA")
        if xml_child is not None:
            data["max_no_new_repeated_data"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("NETWORK-REPRESENTATION")
        if xml_child is not None:
            data["network_representation"] = self._read_sw_data_def_props(xml_child)
        child_elements.skip("RECEIVER-INTENT")  # Not supported (Adaptive Platform)
        xml_child = child_elements.get("RECEPTION-PROPS")
        if xml_child is not None:
            data["reception_props"] = self._read_reception_com_spec_props(xml_child)
        xml_child = child_elements.get("REPLACE-WITH")
        if xml_child is not None:
            data["replace_with"] = self._read_variable_access(xml_child)
        xml_child = child_elements.get("SYNC-COUNTER-INIT")
        if xml_child is not None:
            data["sync_counter_init"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("TRANSFORMATION-COM-SPEC-PROPSS")
        if xml_child is not None:
            com_spec_props = []
            for xml_grand_child in xml_child.findall("./END-TO-END-TRANSFORMATION-COM-SPEC-PROPS"):
                com_spec_props.append(self._read_e2e_transformation_com_spec_props(xml_grand_child))
            data["transformation_com_spec_props"] = com_spec_props
        xml_child = child_elements.get("USES-END-TO-END-PROTECTION")
        if xml_child is not None:
            data["uses_end_to_end_protection"] = self._read_boolean(xml_child.text)

    def _read_queued_receiver_com_spec(self, xml_element: ElementTree.Element) -> ar_element.QueuedReceiverComSpec:
        """
        Reads complex type AR:QUEUED-RECEIVER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_receiver_com_spec(child_elements, data)
        xml_child = child_elements.get("QUEUE-LENGTH")
        if xml_child is not None:
            data["queue_length"] = ar_element.PositiveIntegerValue(xml_child.text).value
        self._report_unprocessed_elements(child_elements)
        return ar_element.QueuedReceiverComSpec(**data)

    def _read_nonqueued_receiver_com_spec(self,
                                          xml_element: ElementTree.Element) -> ar_element.NonqueuedReceiverComSpec:
        """
        Reads complex type AR:NONQUEUED-RECEIVER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_receiver_com_spec(child_elements, data)
        self._read_nonqueued_receiver_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NonqueuedReceiverComSpec(**data)

    def _read_nonqueued_receiver_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NONQUEUED-RECEIVER-COM-SPEC
        """
        xml_child = child_elements.get("ALIVE-TIMEOUT")
        if xml_child is not None:
            data["alive_timeout"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("ENABLE-UPDATE")
        if xml_child is not None:
            data["enable_update"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("FILTER")
        if xml_child is not None:
            data["data_filter"] = self._read_data_filter(xml_child)
        xml_child = child_elements.get("HANDLE-DATA-STATUS")
        if xml_child is not None:
            data["handle_data_status"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("HANDLE-NEVER-RECEIVED")
        if xml_child is not None:
            data["handle_never_received"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("HANDLE-TIMEOUT-TYPE")
        if xml_child is not None:
            data["handle_timeout_type"] = ar_enum.xml_to_enum(ar_enum.HandleTimeout, xml_child.text)
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("TIMEOUT-SUBSTITUTION-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["timeout_substitution_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass

    def _read_nv_require_com_spec(self, xml_element: ElementTree.Element) -> ar_element.NvRequireComSpec:
        """
        Reads complex type AR:NV-REQUIRE-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("VARIABLE-REF")
        if xml_child is not None:
            data["variable_ref"] = self._read_variable_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NvRequireComSpec(**data)

    def _read_parameter_require_com_spec(self,
                                         xml_element: ElementTree.Element
                                         ) -> ar_element.ParameterRequireComSpec:
        """
        Reads complex type AR:PARAMETER-REQUIRE-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["init_value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("PARAMETER-REF")
        if xml_child is not None:
            data["parameter_ref"] = self._read_parameter_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterRequireComSpec(**data)

    def _read_mode_switch_receiver_com_spec(self,
                                            xml_element: ElementTree.Element
                                            ) -> ar_element.ModeSwitchReceiverComSpec:
        """
        Reads complex type AR:MODE-SWITCH-RECEIVER-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("ENHANCED-MODE-API")
        if xml_child is not None:
            data["enhanced_mode_api"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("MODE-GROUP-REF")
        if xml_child is not None:
            data["mode_group_ref"] = self._read_mode_declaration_group_prototype_ref(xml_child)
        xml_child = child_elements.get("SUPPORTS-ASYNCHRONOUS-MODE-SWITCH")
        if xml_child is not None:
            data["supports_async"] = self._read_boolean(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchReceiverComSpec(**data)

    def _read_client_com_spec(self,
                              xml_element: ElementTree.Element
                              ) -> ar_element.ClientComSpec:
        """
        Reads complex type AR:CLIENT-COM-SPEC
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_client_com_spec_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ClientComSpec(**data)

    def _read_client_com_spec_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CLIENT-COM-SPEC
        """
        child_elements.skip("CLIENT-INTENT")
        xml_child = child_elements.get("END-TO-END-CALL-RESPONSE-TIMEOUT")
        if xml_child is not None:
            data["e2e_call_respone_timeout"] = self._read_number(xml_child.text)
        child_elements.skip("GETTER-REF")
        xml_child = child_elements.get("OPERATION-REF")
        if xml_child is not None:
            data["operation_ref"] = self._read_client_server_operation_ref(xml_child)
        child_elements.skip("SETTER-REF")
        xml_child = child_elements.get("TRANSFORMATION-COM-SPEC-PROPSS")
        if xml_child is not None:
            com_spec_props = []
            for xml_grand_child in xml_child.findall("./END-TO-END-TRANSFORMATION-COM-SPEC-PROPS"):
                com_spec_props.append(self._read_e2e_transformation_com_spec_props(xml_grand_child))
            data["transformation_com_spec_props"] = com_spec_props

    def _read_provided_com_spec(self, xml_element: ElementTree.Element) -> ProvidePortComSpecElement:
        """
        Reads com-spec element for p-port
        """
        read_method = self.switcher_provided_com_spec.get(xml_element.tag, None)
        if read_method is not None:
            return read_method(xml_element)
        else:
            raise KeyError(f"Found no reader for '{xml_element.tag}'")

    def _read_required_com_spec(self, xml_element: ElementTree.Element) -> RequirePortComSpecElement:
        """
        Reads com-spec element for r-port
        """
        read_method = self.switcher_required_com_spec.get(xml_element.tag, None)
        if read_method is not None:
            return read_method(xml_element)
        else:
            raise KeyError(f"Found no reader for '{xml_element.tag}'")

    def _read_provide_port_prototype(self, xml_element: ElementTree.Element) -> ar_element.ProvidePortPrototype:
        """
        Reads complex type AR:P-PORT-PROTOTYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_provide_port_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ProvidePortPrototype(**data)

    def _read_provide_port_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:P-PORT-PROTOTYPE
        """
        xml_child = child_elements.get("PROVIDED-COM-SPECS")
        if xml_child is not None:
            com_spec_list = []
            for xml_grand_child in xml_child.findall("./*"):
                com_spec_list.append(self._read_provided_com_spec(xml_grand_child))
            data["com_spec"] = com_spec_list
        xml_child = child_elements.get("PROVIDED-INTERFACE-TREF")
        if xml_child is not None:
            data["port_interface_ref"] = self._read_port_interface_ref(xml_child)

    def _read_require_port_prototype(self, xml_element: ElementTree.Element) -> ar_element.RequirePortPrototype:
        """
        Reads complex type AR:R-PORT-PROTOTYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_required_port_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RequirePortPrototype(**data)

    def _read_required_port_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:R-PORT-PROTOTYPE
        """
        xml_child = child_elements.get("REQUIRED-COM-SPECS")
        if xml_child is not None:
            com_spec_list = []
            for xml_grand_child in xml_child.findall("./*"):
                com_spec_list.append(self._read_required_com_spec(xml_grand_child))
            data["com_spec"] = com_spec_list
        xml_child = child_elements.get("MAY-BE-UNCONNECTED")
        if xml_child is not None:
            data["allow_unconnected"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("REQUIRED-INTERFACE-TREF")
        if xml_child is not None:
            data["port_interface_ref"] = self._read_port_interface_ref(xml_child)

    def _read_pr_port_prototype(self, xml_element: ElementTree.Element) -> ar_element.PRPortPrototype:
        """
        Reads complex type AR:PR-PORT-PROTOTYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_pr_port_prototype_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PRPortPrototype(**data)

    def _read_pr_port_prototype_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PR-PORT-PROTOTYPE
        """
        xml_child = child_elements.get("PROVIDED-COM-SPECS")
        if xml_child is not None:
            com_spec_list = []
            for xml_grand_child in xml_child.findall("./*"):
                com_spec_list.append(self._read_provided_com_spec(xml_grand_child))
            data["provided_com_spec"] = com_spec_list
        xml_child = child_elements.get("REQUIRED-COM-SPECS")
        if xml_child is not None:
            com_spec_list = []
            for xml_grand_child in xml_child.findall("./*"):
                com_spec_list.append(self._read_required_com_spec(xml_grand_child))
            data["required_com_spec"] = com_spec_list
        xml_child = child_elements.get("PROVIDED-REQUIRED-INTERFACE-TREF")
        if xml_child is not None:
            data["port_interface_ref"] = self._read_port_interface_ref(xml_child)

    def _read_sw_component_type(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SW-COMPONENT-TYPE
        """
        child_elements.skip("SW-COMPONENT-DOCUMENTATIONS")
        child_elements.skip("CONSISTENCY-NEEDSS")
        xml_child = child_elements.get("PORTS")
        if xml_child is not None:
            ports: list[ar_element.PortPrototypeElement] = []
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "P-PORT-PROTOTYPE":
                    ports.append(self._read_provide_port_prototype(xml_grand_child))
                elif xml_grand_child.tag == "R-PORT-PROTOTYPE":
                    ports.append(self._read_require_port_prototype(xml_grand_child))
                elif xml_grand_child.tag == "PR-PORT-PROTOTYPE":
                    ports.append(self._read_pr_port_prototype(xml_grand_child))
            data["ports"] = ports
        child_elements.skip("PORT_GROUPS")
        child_elements.skip("SWC-MAPPING-CONSTRAINT-REFS")
        child_elements.skip("UNIT-GROUP-REFS")

    def _read_atomic_sw_component_type(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ATOMIC-SW-COMPONENT-TYPE
        """
        xml_child = child_elements.get("INTERNAL-BEHAVIORS")
        if xml_child is not None:
            # We only support max 1 internal behavior element
            xml_grand_child = xml_child.find("./SWC-INTERNAL-BEHAVIOR")
            if xml_grand_child is not None:
                data["internal_behavior"] = self._read_swc_internal_behavior(xml_grand_child)
        xml_child = child_elements.get("SYMBOL-PROPS")
        if xml_child is not None:
            data["symbol_props"] = self._read_symbol_props(xml_child)

    def _read_application_sw_component_type(self,
                                            xml_element: ElementTree.Element
                                            ) -> ar_element.ApplicationSoftwareComponentType:
        """
        Reads complex type AR:APPLICATION-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ApplicationSoftwareComponentType(**data)

    def _read_complex_device_driver_sw_component_type(self,
                                                      xml_element: ElementTree.Element
                                                      ) -> ar_element.ComplexDeviceDriverSwComponentType:
        """
        Reads complex type AR:COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ComplexDeviceDriverSwComponentType(**data)

    def _read_nv_block_sw_component_type(self,
                                         xml_element: ElementTree.Element
                                         ) -> ar_element.NvBlockSwComponentType:
        """
        Reads complex type AR:NV-BLOCK-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NvBlockSwComponentType(**data)

    def _read_ecu_abstraction_sw_component_type(self,
                                                xml_element: ElementTree.Element
                                                ) -> ar_element.EcuAbstractionSwComponentType:
        """
        Reads complex type AR:ECU-ABSTRACTION-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.EcuAbstractionSwComponentType(**data)

    def _read_sensor_actuator_sw_component_type(self,
                                                xml_element: ElementTree.Element
                                                ) -> ar_element.SensorActuatorSwComponentType:
        """
        Reads complex type AR:SENSOR-ACTUATOR-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SensorActuatorSwComponentType(**data)

    def _read_service_sw_component_type(self,
                                        xml_element: ElementTree.Element
                                        ) -> ar_element.ServiceSwComponentType:
        """
        Reads complex type AR:SERVICE-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ServiceSwComponentType(**data)

    def _read_service_proxy_sw_component_type(self,
                                              xml_element: ElementTree.Element
                                              ) -> ar_element.ServiceProxySwComponentType:
        """
        Reads complex type AR:SERVICE-PROXY-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_atomic_sw_component_type(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ServiceProxySwComponentType(**data)

    def _read_sw_component_prototype(self, xml_element: ElementTree.Element) -> ar_element.SwComponentPrototype:
        """
        Reads complex type AR:SW-COMPONENT-PROTOTYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        xml_child = child_elements.get("TYPE-TREF")
        if xml_child is not None:
            data["type_ref"] = self._read_sw_component_type_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwComponentPrototype(**data)

    def _read_port_in_composition_type_instance_ref(self,
                                                    xml_element: ElementTree.Element
                                                    ) -> ar_element.PortInCompositionTypeInstanceRef:
        """
        Reads merge of complex types AR:P-PORT-IN-COMPOSITION-INSTANCE-REF and R-PORT-IN-COMPOSITION-INSTANCE-REF

        and R-PORT-IN-COMPOSITION-INSTANCE-REF
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-COMPONENT-REF")
        if xml_child is not None:
            data["component_ref"] = self._read_sw_component_prototype_ref(xml_child)
        if xml_element.tag in ("PROVIDER-IREF", "P-PORT-IN-COMPOSITION-INSTANCE-REF"):
            port_ref_tag = "TARGET-P-PORT-REF"
        elif xml_element.tag in ("REQUESTER-IREF", "R-PORT-IN-COMPOSITION-INSTANCE-REF"):
            port_ref_tag = "TARGET-R-PORT-REF"
        else:
            raise ValueError(f"Unknown XML tag: '{xml_element.tag}'")
        xml_child = child_elements.get(port_ref_tag)
        if xml_child is not None:
            data["port_ref"] = self._read_port_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PortInCompositionTypeInstanceRef(**data)

    def _read_assembly_sw_connector(self, xml_element: ElementTree.Element) -> ar_element.AssemblySwConnector:
        """
        Reads complex type AR:ASSEMBLY-SW-CONNECTOR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_connector(child_elements, data)
        xml_child = child_elements.get("PROVIDER-IREF")
        if xml_child is not None:
            data["provide_port"] = self._read_port_in_composition_type_instance_ref(xml_child)
        xml_child = child_elements.get("REQUESTER-IREF")
        if xml_child is not None:
            data["require_port"] = self._read_port_in_composition_type_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AssemblySwConnector(**data)

    def _read_sw_connector(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SW-CONNECTOR
        """
        child_elements.skip("MAPPING-REF")
        child_elements.skip("VARIATION-POINT")

    def _read_delegation_sw_connector(self, xml_element: ElementTree.Element) -> ar_element.DelegationSwConnector:
        """
        Reads complex type AR:DELEGATION-SW-CONNECTOR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_connector(child_elements, data)
        xml_child = child_elements.get("INNER-PORT-IREF")
        if xml_child is not None:
            xml_grand_child = xml_child.find("./*")
            if xml_grand_child.tag in ("P-PORT-IN-COMPOSITION-INSTANCE-REF",
                                       "R-PORT-IN-COMPOSITION-INSTANCE-REF"):
                data["inner_port"] = self._read_port_in_composition_type_instance_ref(xml_grand_child)
        xml_child = child_elements.get("OUTER-PORT-REF")
        if xml_child is not None:
            data["outer_port_ref"] = self._read_port_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DelegationSwConnector(**data)

    def _read_pass_through_sw_connector(self, xml_element: ElementTree.Element) -> ar_element.PassThroughSwConnector:
        """
        Reads complex type AR:PASS-THROUGH-SW-CONNECTOR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_connector(child_elements, data)
        xml_child = child_elements.get("PROVIDED-OUTER-PORT-REF")
        if xml_child is not None:
            data["provide_port_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("REQUIRED-OUTER-PORT-REF")
        if xml_child is not None:
            data["require_port_ref"] = self._read_port_prototype_ref(xml_child)
        child_elements.skip("SERVICE-INTERFACE-ELEMENT-MAPPING-REFS")
        self._report_unprocessed_elements(child_elements)
        return ar_element.PassThroughSwConnector(**data)

    def _read_composition_sw_component_type(self,
                                            xml_element: ElementTree.Element
                                            ) -> ar_element.CompositionSwComponentType:
        """
        Reads complex type AR:COMPOSITION-SW-COMPONENT-TYPE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_sw_component_type(child_elements, data)
        self._read_composition_sw_component_type_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.CompositionSwComponentType(**data)

    def _read_composition_sw_component_type_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:COMPOSITION-SW-COMPONENT-TYPE
        """
        xml_child = child_elements.get("COMPONENTS")
        if xml_child is not None:
            component_list = []
            for xml_grand_child in xml_child.findall("./*"):
                component_list.append(self._read_sw_component_prototype(xml_grand_child))
            data["components"] = component_list
        xml_child = child_elements.get("CONNECTORS")
        if xml_child is not None:
            connector_list: list[ar_element.SwConnector] = []
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "ASSEMBLY-SW-CONNECTOR":
                    connector_list.append(self._read_assembly_sw_connector(xml_grand_child))
                elif xml_grand_child.tag == "DELEGATION-SW-CONNECTOR":
                    connector_list.append(self._read_delegation_sw_connector(xml_grand_child))
                elif xml_grand_child.tag == "PASS-THROUGH-SW-CONNECTOR":
                    connector_list.append(self._read_pass_through_sw_connector(xml_grand_child))
            data["connectors"] = connector_list
        child_elements.skip("CONSTANT-VALUE-MAPPING-REFS")
        child_elements.skip("DATA-TYPE-MAPPING-REFS")
        child_elements.skip("INSTANTIATION-RTE-EVENT-PROPSS")

    def _read_swc_implementation(self,
                                 xml_element: ElementTree.Element
                                 ) -> ar_element.SwcImplementation:
        """
        Reads complex type AR:SWC-IMPLEMENTATION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_implementation(child_elements, data)
        self._read_swc_implementation_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwcImplementation(**data)

    def _read_swc_implementation_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:COMPOSITION-SW-COMPONENT-TYPE
        """
        xml_child = child_elements.get("BEHAVIOR-REF")
        if xml_child is not None:
            data["behavior_ref"] = self._read_swc_internal_behavior_ref(xml_child)
        child_elements.skip("PER-INSTANCE-MEMORY-SIZES")  # Not yet supported
        xml_child = child_elements.get("REQUIRED-RTE-VENDOR")
        if xml_child is not None:
            data["required_rte_vendor"] = xml_child.text

    def _read_p_mode_group_in_atomic_swc_instance_ref(self,
                                                      xml_element: ElementTree.Element
                                                      ) -> ar_element.PModeGroupInAtomicSwcInstanceRef:
        """
        Reads complex type AR:P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-P-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_provided_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-MODE-GROUP-REF")
        if xml_child is not None:
            child_element = self._read_mode_declaration_group_prototype_ref(xml_child)
            data["target_mode_group_ref"] = child_element
        return ar_element.PModeGroupInAtomicSwcInstanceRef(**data)

    def _read_p_operation_in_atomic_swc_instance_ref(self,
                                                     xml_element: ElementTree.Element
                                                     ) -> ar_element.POperationInAtomicSwcInstanceRef:
        """
        Reads complex type AR:P-OPERATION-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-P-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_provided_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-PROVIDED-OPERATION-REF")
        if xml_child is not None:
            data["target_provided_operation_ref"] = self._read_client_server_operation_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.POperationInAtomicSwcInstanceRef(**data)

    def _read_p_trigger_in_atomic_swc_instance_ref(self,
                                                   xml_element: ElementTree.Element
                                                   ) -> ar_element.PTriggerInAtomicSwcTypeInstanceRef:
        """
        Reads complex type AR:P-TRIGGER-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-P-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_provided_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-TRIGGER-REF")
        if xml_child is not None:
            data["target_trigger_ref"] = self._read_trigger_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PTriggerInAtomicSwcTypeInstanceRef(**data)

    def _read_r_mode_in_atomic_swc_instance_ref(self,
                                                xml_element: ElementTree.Element
                                                ) -> ar_element.RModeInAtomicSwcInstanceRef:
        """
        Reads complex type AR:R-MODE-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_required_port_prototype_ref(xml_child)
        xml_child = child_elements.get("CONTEXT-MODE-DECLARATION-GROUP-PROTOTYPE-REF")
        if xml_child is not None:
            child_element = self._read_mode_declaration_group_prototype_ref(xml_child)
            data["context_mode_declaration_group_prototype_ref"] = child_element
        xml_child = child_elements.get("TARGET-MODE-DECLARATION-REF")
        if xml_child is not None:
            data["target_mode_declaration_ref"] = self._read_mode_declaration_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RModeInAtomicSwcInstanceRef(**data)

    def _read_r_mode_group_in_atomic_swc_instance_ref(self,
                                                      xml_element: ElementTree.Element
                                                      ) -> ar_element.RModeGroupInAtomicSwcInstanceRef:
        """
        Reads complex type AR:R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-R-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_required_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-MODE-GROUP-REF")
        if xml_child is not None:
            child_element = self._read_mode_declaration_group_prototype_ref(xml_child)
            data["target_mode_group_ref"] = child_element
        return ar_element.RModeGroupInAtomicSwcInstanceRef(**data)

    def _read_r_operation_in_atomic_swc_instance_ref(self,
                                                     xml_element: ElementTree.Element
                                                     ) -> ar_element.ROperationInAtomicSwcInstanceRef:
        """
        Reads complex type AR:R-OPERATION-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-R-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_required_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-REQUIRED-OPERATION-REF")
        if xml_child is not None:
            data["target_required_operation_ref"] = self._read_client_server_operation_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ROperationInAtomicSwcInstanceRef(**data)

    def _read_r_variable_in_atomic_swc_instance_ref(self,
                                                    xml_element: ElementTree.Element
                                                    ) -> ar_element.RVariableInAtomicSwcInstanceRef:
        """
        Reads complex type AR:R-VARIABLE-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-R-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_required_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-DATA-ELEMENT-REF")
        if xml_child is not None:
            data["target_data_element_ref"] = self._read_variable_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RVariableInAtomicSwcInstanceRef(**data)

    def _read_r_trigger_in_atomic_swc_instance_ref(self,
                                                   xml_element: ElementTree.Element
                                                   ) -> ar_element.RTriggerInAtomicSwcInstanceRef:
        """
        Reads complex type AR:R-TRIGGER-IN-ATOMIC-SWC-INSTANCE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("CONTEXT-R-PORT-REF")
        if xml_child is not None:
            data["context_port_ref"] = self._read_abstract_required_port_prototype_ref(xml_child)
        xml_child = child_elements.get("TARGET-TRIGGER-REF")
        if xml_child is not None:
            data["target_trigger_ref"] = self._read_trigger_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RTriggerInAtomicSwcInstanceRef(**data)

    # --- Internal Behavior elements

    def _read_variable_in_impl_data_instance_ref(self,
                                                 xml_element: ElementTree.Element
                                                 ) -> ar_element.ArVariableInImplementationDataInstanceRef:
        """
        Reads complex type AR:AR-VARIABLE-IN-IMPLEMENTATION-DATA-INSTANCE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_variable_in_impl_data_instance_ref_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ArVariableInImplementationDataInstanceRef(**data)

    def _read_variable_in_impl_data_instance_ref_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:AR-VARIABLE-IN-IMPLEMENTATION-DATA-INSTANCE-REF
        """
        xml_child = child_elements.get("PORT-PROTOTYPE-REF")
        if xml_child is not None:
            data["port_prototype_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("ROOT-VARIABLE-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["root_variable_data_prototype_ref"] = self._read_variable_data_prototype_ref(xml_child)
        xml_child = child_elements.get("CONTEXT-DATA-PROTOTYPE-REFS")
        if xml_child is not None:
            data_prototype_refs = []
            for xml_grand_child in xml_child.findall("./CONTEXT-DATA-PROTOTYPE-REF"):
                data_prototype_refs.append(self._read_abstract_impl_data_type_element_ref(xml_grand_child))
            data["context_data_prototype_refs"] = data_prototype_refs
        xml_child = child_elements.get("TARGET-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["target_data_prototype_ref"] = self._read_abstract_impl_data_type_element_ref(xml_child)

    def _read_variable_in_atomic_swc_type_instance_ref(self,
                                                       xml_element: ElementTree.Element
                                                       ) -> ar_element.VariableInAtomicSWCTypeInstanceRef:
        """
        Reads complex type AR:VARIABLE-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("PORT-PROTOTYPE-REF")
        if xml_child is not None:
            data["port_prototype_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("ROOT-VARIABLE-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["root_variable_data_prototype_ref"] = self._read_variable_data_prototype_ref(xml_child)
        # For some reason there can be an unbounded amount of CONTEXT-DATA-PROTOTYPE-REF directly in the
        #  xml element. We need to call skip on child_elements then attempt to manually find the children.
        child_elements.skip("CONTEXT-DATA-PROTOTYPE-REF")
        data_prototype_refs = []
        for xml_child in xml_element.findall("./CONTEXT-DATA-PROTOTYPE-REF"):
            data_prototype_refs.append(self._read_appl_composite_element_data_proto_ref(xml_child))
        if data_prototype_refs:
            data["context_data_prototype_refs"] = data_prototype_refs
        xml_child = child_elements.get("TARGET-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["target_data_prototype_ref"] = self._read_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.VariableInAtomicSWCTypeInstanceRef(**data)

    def _read_variable_access(self, xml_element: ElementTree.Element) -> ar_element.VariableAccess:
        """
        Reads complex type AR:VARIABLE-ACCESS
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_variable_access_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.VariableAccess(**data)

    def _read_variable_access_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:VARIABLE-ACCESS
        """
        xml_child = child_elements.get("ACCESSED-VARIABLE")
        if xml_child is not None:
            data["accessed_variable"] = self._read_autosar_variable_ref(xml_child)
        xml_child = child_elements.get("SCOPE")
        if xml_child is not None:
            data["scope"] = ar_enum.xml_to_enum(ar_enum.VariableAccessScope, xml_child.text)

    def _read_autosar_variable_ref(self, xml_element: ElementTree.Element) -> ar_element.AutosarVariableRef:
        """
        Reads complex type AR:AUTOSAR-VARIABLE-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_autosar_variable_ref_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AutosarVariableRef(**data)

    def _read_autosar_variable_ref_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:AUTOSAR-VARIABLE-REF
        """
        xml_child = child_elements.get("AUTOSAR-VARIABLE-IN-IMPL-DATATYPE")
        if xml_child is not None:
            elem = self._read_variable_in_impl_data_instance_ref(xml_child)
            data["ar_variable_in_impl_datatype"] = elem
        xml_child = child_elements.get("AUTOSAR-VARIABLE-IREF")
        if xml_child is not None:
            data["ar_variable_iref"] = self._read_variable_in_atomic_swc_type_instance_ref(xml_child)
        xml_child = child_elements.get("LOCAL-VARIABLE-REF")
        if xml_child is not None:
            data["local_variable_ref"] = self._read_variable_data_prototype_ref(xml_child)

    def _read_executable_entity_activation_reason(self,
                                                  xml_element: ElementTree.Element
                                                  ) -> ar_element.ExecutableEntityActivationReason:
        """
        Reads complex type AR:EXECUTABLE-ENTITY-ACTIVATION-REASON
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_implementation_props(child_elements, data)
        xml_child = child_elements.get("BIT-POSITION")
        if xml_child is not None:
            data["bit_position"] = ar_element.PositiveIntegerValue(xml_child.text).value
        self._report_unprocessed_elements(child_elements)
        return ar_element.ExecutableEntityActivationReason(**data)

    def _read_exclusive_area_ref_conditional(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.ExclusiveAreaRefConditional:
        """
        Reads complex type AR:EXCLUSIVE-AREA-REF-CONDITIONAL
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("EXCLUSIVE-AREA-REF")
        if xml_child is not None:
            data["exclusive_area_ref"] = self._read_exclusive_area_ref(xml_child)
        child_elements.skip("VARIATION-POINT")  # Not supported
        self._report_unprocessed_elements(child_elements)
        return ar_element.ExclusiveAreaRefConditional(**data)

    def _read_runnable_entity_argument(self, xml_element: ElementTree.Element) -> ar_element.RunnableEntityArgument:
        """
        Reads complex type AR:RUNNABLE-ENTITY-ARGUMENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("SYMBOL")
        if xml_child is not None:
            data["symbol"] = xml_child.text  # TODO: Check if valid C-STRING
        self._report_unprocessed_elements(child_elements)
        return ar_element.RunnableEntityArgument(**data)

    def _read_abstract_access_point(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SERVER-CALL-POINT
        """
        xml_child = child_elements.get("RETURN-VALUE-PROVISION")
        if xml_child is not None:
            data["return_value_provision"] = ar_enum.xml_to_enum(ar_enum.RteApiReturnValueProvision, xml_child.text)

    def _read_server_call_point(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ABSTRACT-ACCESS-POINT
        """
        xml_child = child_elements.get("OPERATION-IREF")
        if xml_child is not None:
            data["operation"] = self._read_r_operation_in_atomic_swc_instance_ref(xml_child)
        xml_child = child_elements.get("TIMEOUT")
        if xml_child is not None:
            data["timeout"] = self._read_number(xml_child.text)
        child_elements.skip("VARIATION-POINT")

    def _read_async_server_call_point(self, xml_element: ElementTree.Element) -> ar_element.AsynchronousServerCallPoint:
        """
        Reads complex type AR:ASYNCHRONOUS-SERVER-CALL-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_server_call_point(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AsynchronousServerCallPoint(**data)

    def _read_sync_server_call_point(self, xml_element: ElementTree.Element) -> ar_element.SynchronousServerCallPoint:
        """
        Reads complex type AR:SYNCHRONOUS-SERVER-CALL-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_server_call_point(child_elements, data)
        xml_child = child_elements.get("CALLED-FROM-WITHIN-EXCLUSIVE-AREA-REF")
        if xml_child is not None:
            data["called_from_within_exclusive_area_ref"] = self._read_exclusive_area_nesting_order_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SynchronousServerCallPoint(**data)

    def _read_async_server_call_result_point(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.AsynchronousServerCallResultPoint:
        """
        Reads complex type AR:ASYNCHRONOUS-SERVER-CALL-RESULT-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_async_server_call_result_point_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AsynchronousServerCallResultPoint(**data)

    def _read_async_server_call_result_point_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ASYNCHRONOUS-SERVER-CALL-RESULT-POINT
        """
        xml_child = child_elements.get("ASYNCHRONOUS-SERVER-CALL-POINT-REF")
        if xml_child is not None:
            data["async_server_call_point_ref"] = self._read_async_server_call_point_ref(xml_child)

    def _read_external_triggering_point_ident(self,
                                              xml_element: ElementTree.Element
                                              ) -> ar_element.ExternalTriggeringPointIdent:
        """
        Reads complex type AR:EXTERNAL-TRIGGERING-POINT-IDENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        return ar_element.ExternalTriggeringPointIdent(**data)

    def _read_external_triggering_point(self, xml_element: ElementTree.Element) -> ar_element.ExternalTriggeringPoint:
        """
        Reads complex type AR:EXTERNAL-TRIGGERING-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("IDENT")
        if xml_child is not None:
            data["ident"] = self._read_external_triggering_point_ident(xml_child)
        xml_child = child_elements.get("TRIGGER-IREF")
        if xml_child is not None:
            data["trigger"] = self._read_p_trigger_in_atomic_swc_instance_ref(xml_child)
        child_elements.skip("VARIATION-POINT")
        self._report_unprocessed_elements(child_elements)
        return ar_element.ExternalTriggeringPoint(**data)

    def _read_internal_triggering_point(self, xml_element: ElementTree.Element) -> ar_element.InternalTriggeringPoint:
        """
        Reads complex type AR:INTERNAL-TRIGGERING-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        xml_child = child_elements.get("SW-IMPL-POLICY")
        if xml_child is not None:
            data["sw_impl_policy"] = ar_enum.xml_to_enum(ar_enum.SwImplPolicy, xml_child.text)
        child_elements.skip("VARIATION-POINT")
        self._report_unprocessed_elements(child_elements)
        return ar_element.InternalTriggeringPoint(**data)

    def _read_mode_access_point_ident(self,
                                      xml_element: ElementTree.Element
                                      ) -> ar_element.ModeAccessPointIdent:
        """
        Reads complex type AR:MODE-ACCESS-POINT-IDENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_async_server_call_result_point_group(child_elements, data)
        return ar_element.ModeAccessPointIdent(**data)

    def _read_mode_access_point(self, xml_element: ElementTree.Element) -> ar_element.ModeAccessPoint:
        """
        Reads complex type AR:MODE-ACCESS-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("IDENT")
        if xml_child is not None:
            data["ident"] = self._read_mode_access_point_ident(xml_child)
        xml_child = child_elements.get("MODE-GROUP-IREF")
        if xml_child is not None and len(xml_child) > 0:
            xml_grand_child = xml_child[0]
            if xml_grand_child.tag == "P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF":
                data["mode_group"] = self._read_p_mode_group_in_atomic_swc_instance_ref(xml_grand_child)
            elif xml_grand_child.tag == "R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF":
                data["mode_group"] = self._read_r_mode_group_in_atomic_swc_instance_ref(xml_grand_child)
        child_elements.skip("VARIATION-POINT")
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeAccessPoint(**data)

    def _read_mode_switch_point(self, xml_element: ElementTree.Element) -> ar_element.ModeSwitchPoint:
        """
        Reads complex type AR:MODE-SWITCH-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        xml_child = child_elements.get("MODE-GROUP-IREF")
        if xml_child is not None:
            data["mode_group"] = self._read_p_mode_group_in_atomic_swc_instance_ref(xml_child)
        child_elements.skip("VARIATION-POINT")
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchPoint(**data)

    def _read_parameter_in_atomic_swc_type_instance_ref(self,
                                                        xml_element: ElementTree.Element
                                                        ) -> ar_element.ParameterInAtomicSwcTypeInstanceRef:
        """
        Reads complex type AR:PARAMETER-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("PORT-PROTOTYPE-REF")
        if xml_child is not None:
            data["port_prototype_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("ROOT-PARAMETER-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["root_parameter_data_prototype_ref"] = self._read_data_prototype_ref(xml_child)
        xml_child = child_elements.get("CONTEXT-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["context_data_prototype_ref"] = self._read_appl_composite_element_data_proto_ref(xml_child)
        xml_child = child_elements.get("TARGET-DATA-PROTOTYPE-REF")
        if xml_child is not None:
            data["target_data_prototype_ref"] = self._read_data_prototype_ref(xml_child)
        xml_child = child_elements.get("MODE-GROUP-IREF")
        child_elements.skip("VARIATION-POINT")
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterInAtomicSwcTypeInstanceRef(**data)

    def _read_autosar_parameter_ref(self, xml_element: ElementTree.Element) -> ar_element.AutosarParameterRef:
        """
        Reads complex type AR:AUTOSAR-PARAMETER-REF
        Multi-tagged: True
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("AUTOSAR-PARAMETER-IREF")
        if xml_child is not None:
            data["autosar_parameter"] = self._read_parameter_in_atomic_swc_type_instance_ref(xml_child)
        xml_child = child_elements.get("LOCAL-PARAMETER-REF")
        if xml_child is not None:
            data["local_parameter_ref"] = self._read_data_prototype_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AutosarParameterRef(**data)

    def _read_parameter_access(self, xml_element: ElementTree.Element) -> ar_element.ParameterAccess:
        """
        Reads complex type AR:PARAMETER-ACCESS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_abstract_access_point(child_elements, data)
        self._read_parameter_access_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ParameterAccess(**data)

    def _read_parameter_access_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PARAMETER-ACCESS
        """
        xml_child = child_elements.get("ACCESSED-PARAMETER")
        if xml_child is not None:
            data["accessed_parameter"] = self._read_autosar_parameter_ref(xml_child)
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)
        child_elements.skip("VARIATION-POINT")

    def _read_wait_point(self, xml_element: ElementTree.Element) -> ar_element.WaitPoint:
        """
        Reads complex type AR:WAIT-POINT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_wait_point_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.WaitPoint(**data)

    def _read_wait_point_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:WAIT-POINT
        """
        xml_child = child_elements.get("TIMEOUT")
        if xml_child is not None:
            data["timeout"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TRIGGER-REF")
        if xml_child is not None:
            data["trigger_ref"] = self._read_rte_event_ref(xml_child)

    def _read_executable_entity(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:EXECUTABLE-ENTITY
        """
        xml_child = child_elements.get("ACTIVATION-REASONS")
        if xml_child is not None:
            activation_reasons = []
            for xml_grand_child in xml_child.findall("./EXECUTABLE-ENTITY-ACTIVATION-REASON"):
                activation_reasons.append(self._read_executable_entity_activation_reason(xml_grand_child))
            data["activation_reasons"] = activation_reasons
        if not isinstance(self.schema_version, int):
            raise RuntimeError("Schema version is not set, unable to proceed")
        if self.schema_version < 50:
            xml_child = child_elements.get("CAN-ENTER-EXCLUSIVE-AREA-REFS")
            if xml_child is not None:
                can_enter_leave = []
                for xml_grand_child in xml_child.findall("./CAN-ENTER-EXCLUSIVE-AREA-REF"):
                    # The class constructor will automatically upgrade these references to
                    # ExclusiveAreaRefConditional elements.
                    can_enter_leave.append(self._read_exclusive_area_ref(xml_grand_child))
                data["can_enter_leave"] = can_enter_leave
        else:
            xml_child = child_elements.get("CAN-ENTERS")
            if xml_child is not None:
                can_enter_leave = []
                for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA-REF-CONDITIONAL"):
                    can_enter_leave.append(self._read_exclusive_area_ref_conditional(xml_grand_child))
                data["can_enter_leave"] = can_enter_leave
        xml_child = child_elements.get("EXCLUSIVE-AREA-NESTING-ORDER-REFS")
        if xml_child is not None:
            exclusive_area_nesting_order = []
            for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA-NESTING-ORDER-REF"):
                exclusive_area_nesting_order.append(self._read_exclusive_area_nesting_order_ref(xml_grand_child))
            data["exclusive_area_nesting_order"] = exclusive_area_nesting_order
        xml_child = child_elements.get("MINIMUM-START-INTERVAL")
        if xml_child is not None:
            data["minimum_start_interval"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("REENTRANCY-LEVEL")
        if xml_child is not None:
            data["reentrancy_level"] = ar_enum.xml_to_enum(ar_enum.ReentrancyLevel, xml_child.text)
        if self.schema_version < 50:
            xml_child = child_elements.get("RUNS-INSIDE-EXCLUSIVE-AREA-REFS")
            if xml_child is not None:
                runs_insides = []
                for xml_grand_child in xml_child.findall("./RUNS-INSIDE-EXCLUSIVE-AREA-REF"):
                    # The class constructor will automatically upgrade these references to
                    # ExclusiveAreaRefConditional elements.
                    runs_insides.append(self._read_exclusive_area_ref(xml_grand_child))
                data["runs_insides"] = runs_insides
        else:
            xml_child = child_elements.get("RUNS-INSIDES")
            if xml_child is not None:
                runs_insides = []
                for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA-REF-CONDITIONAL"):
                    runs_insides.append(self._read_exclusive_area_ref_conditional(xml_grand_child))
                data["runs_insides"] = runs_insides
        xml_child = child_elements.get('SW-ADDR-METHOD-REF')
        if xml_child is not None:
            data['sw_addr_method_ref'] = self._read_sw_addr_method_ref(xml_child)

    def _read_runnable_entity(self, xml_element: ElementTree.Element) -> ar_element.RunnableEntity:
        """
        Reads complex type AR:RUNNABLE-ENTITY
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_executable_entity(child_elements, data)
        self._read_runnable_entity_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RunnableEntity(**data)

    def _read_runnable_entity_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RUNNABLE-ENTITY
        """
        xml_child = child_elements.get("ARGUMENTS")
        if xml_child is not None:
            arguments = []
            for xml_grand_child in xml_child.findall("./RUNNABLE-ENTITY-ARGUMENT"):
                arguments.append(self._read_runnable_entity_argument(xml_grand_child))
            data["argument"] = arguments
        xml_child = child_elements.get("ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS")
        if xml_child is not None:
            async_server_call_result_points = []
            for xml_grand_child in xml_child.findall("./ASYNCHRONOUS-SERVER-CALL-RESULT-POINT"):
                async_server_call_result_points.append(self._read_async_server_call_result_point(xml_grand_child))
            data["async_server_call_result_point"] = async_server_call_result_points
        xml_child = child_elements.get('CAN-BE-INVOKED-CONCURRENTLY')
        if xml_child is not None:
            data["can_be_invoked_concurrently"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("DATA-READ-ACCESSS")
        if xml_child is not None:
            data_read_access = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                data_read_access.append(self._read_variable_access(xml_grand_child))
            data["data_read_access"] = data_read_access
        xml_child = child_elements.get("DATA-RECEIVE-POINT-BY-ARGUMENTS")
        if xml_child is not None:
            data_receive_point_by_argument = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                data_receive_point_by_argument.append(self._read_variable_access(xml_grand_child))
            data["data_receive_point_by_argument"] = data_receive_point_by_argument
        xml_child = child_elements.get("DATA-RECEIVE-POINT-BY-VALUES")
        if xml_child is not None:
            data_receive_point_by_value = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                data_receive_point_by_value.append(self._read_variable_access(xml_grand_child))
            data["data_receive_point_by_value"] = data_receive_point_by_value
        xml_child = child_elements.get("DATA-SEND-POINTS")
        if xml_child is not None:
            data_send_points = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                data_send_points.append(self._read_variable_access(xml_grand_child))
            data["data_send_point"] = data_send_points
        xml_child = child_elements.get("DATA-WRITE-ACCESSS")
        if xml_child is not None:
            data_write_access = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                data_write_access.append(self._read_variable_access(xml_grand_child))
            data["data_write_access"] = data_write_access
        xml_child = child_elements.get("EXTERNAL-TRIGGERING-POINTS")
        if xml_child is not None:
            external_triggering_point = []
            for xml_grand_child in xml_child.findall("./EXTERNAL-TRIGGERING-POINT"):
                external_triggering_point.append(self._read_external_triggering_point(xml_grand_child))
            data["external_triggering_point"] = external_triggering_point
        xml_child = child_elements.get("INTERNAL-TRIGGERING-POINTS")
        if xml_child is not None:
            internal_triggering_point = []
            for xml_grand_child in xml_child.findall("./INTERNAL-TRIGGERING-POINT"):
                internal_triggering_point.append(self._read_internal_triggering_point(xml_grand_child))
            data["internal_triggering_point"] = internal_triggering_point
        xml_child = child_elements.get("MODE-ACCESS-POINTS")
        if xml_child is not None:
            mode_access_point = []
            for xml_grand_child in xml_child.findall("./MODE-ACCESS-POINT"):
                mode_access_point.append(self._read_mode_access_point(xml_grand_child))
            data["mode_access_point"] = mode_access_point
        xml_child = child_elements.get("MODE-SWITCH-POINTS")
        if xml_child is not None:
            mode_switch_point = []
            for xml_grand_child in xml_child.findall("./MODE-SWITCH-POINT"):
                mode_switch_point.append(self._read_mode_switch_point(xml_grand_child))
            data["mode_switch_point"] = mode_switch_point
        xml_child = child_elements.get("PARAMETER-ACCESSS")
        if xml_child is not None:
            parameter_access = []
            for xml_grand_child in xml_child.findall("./PARAMETER-ACCESS"):
                parameter_access.append(self._read_parameter_access(xml_grand_child))
            data["parameter_access"] = parameter_access
        xml_child = child_elements.get("READ-LOCAL-VARIABLES")
        if xml_child is not None:
            read_local_variable = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                read_local_variable.append(self._read_variable_access(xml_grand_child))
            data["read_local_variable"] = read_local_variable
        xml_child = child_elements.get("SERVER-CALL-POINTS")
        if xml_child is not None:
            server_call_points: list[ar_element.ServerCallPoint] = []
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "ASYNCHRONOUS-SERVER-CALL-POINT":
                    server_call_points.append(self._read_async_server_call_point(xml_grand_child))
                elif xml_grand_child.tag == "SYNCHRONOUS-SERVER-CALL-POINT":
                    server_call_points.append(self._read_sync_server_call_point(xml_grand_child))
            data["server_call_point"] = server_call_points
        xml_child = child_elements.get("SYMBOL")
        if xml_child is not None:
            data["symbol"] = xml_child.text
        xml_child = child_elements.get("WAIT-POINTS")
        if xml_child is not None:
            wait_points = []
            for xml_grand_child in xml_child.findall("./WAIT-POINT"):
                wait_points.append(self._read_wait_point(xml_grand_child))
            data["wait_point"] = wait_points
        xml_child = child_elements.get("WRITTEN-LOCAL-VARIABLES")
        if xml_child is not None:
            write_local_variables = []
            for xml_grand_child in xml_child.findall("./VARIABLE-ACCESS"):
                write_local_variables.append(self._read_variable_access(xml_grand_child))
            data["write_local_variable"] = write_local_variables
        child_elements.skip("VARIATION-POINT")

    def _read_rte_event_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:RTE-EVENT
        """
        xml_child = child_elements.get("DISABLED-MODE-IREFS")
        if xml_child is not None:
            disabled_modes = []
            for xml_grand_child in xml_child.findall("./DISABLED-MODE-IREF"):
                disabled_modes.append(self._read_r_mode_in_atomic_swc_instance_ref(xml_grand_child))
            data["disabled_modes"] = disabled_modes
        xml_child = child_elements.get("START-ON-EVENT-REF")
        if xml_child is not None:
            data["start_on_event_ref"] = self._read_runnable_entity_ref(xml_child)
        child_elements.skip("VARIATION-POINT")  # Not supported

    def _read_async_server_call_returns_event(self,
                                              xml_element: ElementTree.Element
                                              ) -> ar_element.AsynchronousServerCallReturnsEvent:
        """
        Reads complex type AR:ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("EVENT-SOURCE-REF")
        if xml_child is not None:
            data["event_source_ref"] = self._read_async_server_call_result_point_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.AsynchronousServerCallReturnsEvent(**data)

    def _read_background_event(self,
                               xml_element: ElementTree.Element
                               ) -> ar_element.BackgroundEvent:
        """
        Reads complex type AR:BACKGROUND-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.BackgroundEvent(**data)

    def _read_data_receive_error_event(self,
                                       xml_element: ElementTree.Element
                                       ) -> ar_element.DataReceiveErrorEvent:
        """
        Reads complex type AR:DATA-RECEIVE-ERROR-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("DATA-IREF")
        if xml_child is not None:
            data["data"] = self._read_r_variable_in_atomic_swc_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataReceiveErrorEvent(**data)

    def _read_data_received_event(self,
                                  xml_element: ElementTree.Element
                                  ) -> ar_element.DataReceivedEvent:
        """
        Reads complex type AR:DATA-RECEIVED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("DATA-IREF")
        if xml_child is not None:
            data["data"] = self._read_r_variable_in_atomic_swc_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataReceivedEvent(**data)

    def _read_data_send_completed_event(self,
                                        xml_element: ElementTree.Element
                                        ) -> ar_element.DataSendCompletedEvent:
        """
        Reads complex type AR:DATA-SEND-COMPLETED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("EVENT-SOURCE-REF")
        if xml_child is not None:
            data["event_source_ref"] = self._read_variable_access_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataSendCompletedEvent(**data)

    def _read_data_write_completed_event(self,
                                         xml_element: ElementTree.Element
                                         ) -> ar_element.DataWriteCompletedEvent:
        """
        Reads complex type AR:DATA-WRITE-COMPLETED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("EVENT-SOURCE-REF")
        if xml_child is not None:
            data["event_source_ref"] = self._read_variable_access_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DataWriteCompletedEvent(**data)

    def _read_external_trigger_occured_event(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.ExternalTriggerOccurredEvent:
        """
        Reads complex type AR:EXTERNAL-TRIGGER-OCCURRED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("TRIGGER-IREF")
        if xml_child is not None:
            data["trigger"] = self._read_r_trigger_in_atomic_swc_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ExternalTriggerOccurredEvent(**data)

    def _read_init_event(self,
                         xml_element: ElementTree.Element
                         ) -> ar_element.InitEvent:
        """
        Reads complex type AR:INIT-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.InitEvent(**data)

    def _read_os_task_execution_event(self,
                                      xml_element: ElementTree.Element
                                      ) -> ar_element.OsTaskExecutionEvent:
        """
        Reads complex type AR:OS-TASK-EXECUTION-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.OsTaskExecutionEvent(**data)

    def _read_internal_trigger_occured_event(self,
                                             xml_element: ElementTree.Element
                                             ) -> ar_element.InternalTriggerOccurredEvent:
        """
        Reads complex type AR:INTERNAL-TRIGGER-OCCURRED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("EVENT-SOURCE-REF")
        if xml_child is not None:
            data["event_source_ref"] = self._read_internal_triggering_point_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.InternalTriggerOccurredEvent(**data)

    def _read_mode_switched_ack_event(self,
                                      xml_element: ElementTree.Element
                                      ) -> ar_element.ModeSwitchedAckEvent:
        """
        Reads complex type AR:MODE-SWITCHED-ACK-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("EVENT-SOURCE-REF")
        if xml_child is not None:
            data["event_source_ref"] = self._read_mode_switch_point_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ModeSwitchedAckEvent(**data)

    def _read_operation_invoked_event(self,
                                      xml_element: ElementTree.Element
                                      ) -> ar_element.OperationInvokedEvent:
        """
        Reads complex type AR:OPERATION-INVOKED-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("OPERATION-IREF")
        if xml_child is not None:
            data["operation"] = self._read_p_operation_in_atomic_swc_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.OperationInvokedEvent(**data)

    def _read_swc_mode_manager_error_event(self,
                                           xml_element: ElementTree.Element
                                           ) -> ar_element.SwcModeManagerErrorEvent:
        """
        Reads complex type AR:SWC-MODE-MANAGER-ERROR-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("MODE-GROUP-IREF")
        if xml_child is not None:
            data["mode_group"] = self._read_p_mode_group_in_atomic_swc_instance_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwcModeManagerErrorEvent(**data)

    def _read_swc_mode_switch_event(self,
                                    xml_element: ElementTree.Element
                                    ) -> ar_element.SwcModeSwitchEvent:
        """
        Reads complex type AR:SWC-MODE-SWITCH-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        self._read_swc_mode_switch_event_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwcModeSwitchEvent(**data)

    def _read_swc_mode_switch_event_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SWC-MODE-SWITCH-EVENT
        """
        xml_child = child_elements.get("ACTIVATION")
        if xml_child is not None:
            data["activation"] = ar_enum.xml_to_enum(ar_enum.ModeActivationKind, xml_child.text)
        xml_child = child_elements.get("MODE-IREFS")
        if xml_child is not None:
            modes = []
            for xml_grand_child in xml_child.findall("./MODE-IREF"):
                modes.append(self._read_r_mode_in_atomic_swc_instance_ref(xml_grand_child))
            if len(modes) == 0:
                pass
            elif len(modes) == 1:
                data["mode"] = modes[0]
            elif len(modes) == 2:
                data["mode"] = (modes[0], modes[1])
            else:
                self._raise_parse_error(xml_child, "Max two mode references are allowed")

    def _read_timing_event(self,
                           xml_element: ElementTree.Element
                           ) -> ar_element.TimingEvent:
        """
        Reads complex type AR:TIMING-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        xml_child = child_elements.get("OFFSET")
        if xml_child is not None:
            data["offset"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("PERIOD")
        if xml_child is not None:
            data["period"] = self._read_number(xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.TimingEvent(**data)

    def _read_transformer_hard_error_event(self,
                                           xml_element: ElementTree.Element
                                           ) -> ar_element.TransformerHardErrorEvent:
        """
        Reads complex type AR:TRANSFORMER-HARD-ERROR-EVENT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_rte_event_group(child_elements, data)
        self._read_transformer_hard_error_event_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.TransformerHardErrorEvent(**data)

    def _read_transformer_hard_error_event_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:TRANSFORMER-HARD-ERROR-EVENT
        """
        xml_child = child_elements.get("OPERATION-IREF")
        if xml_child is not None:
            data["operation"] = self._read_p_operation_in_atomic_swc_instance_ref(xml_child)
        xml_child = child_elements.get("REQUIRED-TRIGGER-IREF")
        if xml_child is not None:
            data["required_trigger"] = self._read_r_trigger_in_atomic_swc_instance_ref(xml_child)
        child_elements.skip("TRIGGER-IREF")

    def _read_port_defined_argument_value(self,
                                          xml_element: ElementTree.Element
                                          ) -> ar_element.PortDefinedArgumentValue:
        """
        Reads complex type AR:PORT-DEFINED-ARGUMENT-VALUE
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("VALUE")
        if xml_child is not None:
            try:
                xml_grand_child = xml_child.find("./*")
                if xml_grand_child is not None:
                    data["value"] = self._read_value_specification_element(xml_grand_child)
            except KeyError:
                pass
        xml_child = child_elements.get("VALUE-TYPE-TREF")
        if xml_child is not None:
            data["value_type"] = self._read_impl_data_type_ref(xml_child)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PortDefinedArgumentValue(**data)

    def _read_communication_buffer_locking(self,
                                           xml_element: ElementTree.Element
                                           ) -> ar_element.CommunicationBufferLocking:
        """
        Reads complex type AR:COMMUNICATION-BUFFER-LOCKING
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        xml_child = child_elements.get("SUPPORT-BUFFER-LOCKING")
        if xml_child is not None:
            data["support_buffer_locking"] = ar_enum.xml_to_enum(ar_enum.SupportBufferLocking, xml_child.text)
        self._report_unprocessed_elements(child_elements)
        return ar_element.CommunicationBufferLocking(**data)

    def _read_port_api_option(self,
                              xml_element: ElementTree.Element
                              ) -> ar_element.PortApiOption:
        """
        Reads complex type AR:PORT-API-OPTION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_port_api_option_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PortApiOption(**data)

    def _read_port_api_option_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PORT-API-OPTION
        """
        xml_child = child_elements.get("ENABLE-TAKE-ADDRESS")
        if xml_child is not None:
            data["enable_take_address"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("ERROR-HANDLING")
        if xml_child is not None:
            data["error_handling"] = ar_enum.xml_to_enum(ar_enum.DataTransformationErrorHandling, xml_child.text)
        xml_child = child_elements.get("INDIRECT-API")
        if xml_child is not None:
            data["indirect_api"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("PORT-ARG-VALUES")
        if xml_child is not None:
            port_arg_values = []
            for xml_grand_child in xml_child.findall("./PORT-DEFINED-ARGUMENT-VALUE"):
                port_arg_values.append(self._read_port_defined_argument_value(xml_grand_child))
            data["port_arg_values"] = port_arg_values
        xml_child = child_elements.get("PORT-REF")
        if xml_child is not None:
            data["port_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("PORT-REF")
        if xml_child is not None:
            data["port_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("SUPPORTED-FEATURES")
        if xml_child is not None:
            supported_features = []
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "COMMUNICATION-BUFFER-LOCKING":
                    supported_features.append(self._read_communication_buffer_locking(xml_grand_child))
            data["supported_features"] = supported_features
        xml_child = child_elements.get("TRANSFORMER-STATUS-FORWARDING")
        if xml_child is not None:
            data["transformer_status_forwarding"] = ar_enum.xml_to_enum(ar_enum.DataTransformationStatusForwarding,
                                                                        xml_child.text)

    def _read_exclusive_area(self, xml_element: ElementTree.Element) -> ar_element.ExclusiveArea:
        """
        Reads complex type AR:EXCLUSIVE-AREA
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        return ar_element.ExclusiveArea(**data)

    def _read_exclusive_area_nesting_order(self,
                                           xml_element: ElementTree.Element
                                           ) -> ar_element.ExclusiveAreaNestingOrder:
        """
        Reads complex type AR:EXCLUSIVE-AREA-NESTING-ORDER
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_exclusive_area_nesting_order_group(child_elements, data)
        return ar_element.ExclusiveAreaNestingOrder(**data)

    def _read_exclusive_area_nesting_order_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:EXCLUSIVE-AREA-NESTING-ORDER
        """
        xml_child = child_elements.get("EXCLUSIVE-AREA-REFS")
        if xml_child is not None:
            exclusive_areas = []
            for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA-REF"):
                exclusive_areas.append(self._read_exclusive_area_ref(xml_grand_child))
            data["exclusive_area"] = exclusive_areas

    def _read_swc_exclusive_area_policy(self,
                                        xml_element: ElementTree.Element
                                        ) -> ar_element.SwcExclusiveAreaPolicy:
        """
        Reads complex type AR:SWC-EXCLUSIVE-AREA-POLICY
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_swc_exclusive_area_policy_group(child_elements, data)
        return ar_element.SwcExclusiveAreaPolicy(**data)

    def _read_swc_exclusive_area_policy_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SWC-EXCLUSIVE-AREA-POLICY
        """
        xml_child = child_elements.get("API-PRINCIPLE")
        if xml_child is not None:
            data["api_principle"] = ar_enum.xml_to_enum(ar_enum.ApiPrinciple, xml_child.text)
        xml_child = child_elements.get("EXCLUSIVE-AREA-REF")
        if xml_child is not None:
            data["exclusive_area_ref"] = self._read_exclusive_area_ref(xml_child)

    def _read_included_data_type_set(self,
                                     xml_element: ElementTree.Element
                                     ) -> ar_element.IncludedDataTypeSet:
        """
        Reads complex type AR:INCLUDED-DATA-TYPE-SET
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_included_data_type_set_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.IncludedDataTypeSet(**data)

    def _read_included_data_type_set_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:INCLUDED-DATA-TYPE-SET
        """
        xml_child = child_elements.get("DATA-TYPE-REFS")
        if xml_child is not None:
            data_types = []
            for xml_grand_child in xml_child.findall("./DATA-TYPE-REF"):
                data_types.append(self._read_autosar_data_type_ref(xml_grand_child))
            data["data_type"] = data_types
        xml_child = child_elements.get("LITERAL-PREFIX")
        if xml_child is not None:
            data["literal_prefix"] = xml_child.text

    def _read_included_mode_declaration_group_set(self,
                                                  xml_element: ElementTree.Element
                                                  ) -> ar_element.IncludedModeDeclarationGroupSet:
        """
        Reads complex type AR:INCLUDED-MODE-DECLARATION-GROUP-SET
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_included_mode_declaration_group_set_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.IncludedModeDeclarationGroupSet(**data)

    def _read_included_mode_declaration_group_set_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:INCLUDED-MODE-DECLARATION-GROUP-SET
        """
        xml_child = child_elements.get("MODE-DECLARATION-GROUP-REFS")
        if xml_child is not None:
            mode_declaration_groups = []
            for xml_grand_child in xml_child.findall("./MODE-DECLARATION-GROUP-REF"):
                mode_declaration_groups.append(self._read_mode_declaration_group_ref(xml_grand_child))
            data["mode_declaration_group"] = mode_declaration_groups
        xml_child = child_elements.get("PREFIX")
        if xml_child is not None:
            data["prefix"] = xml_child.text

    def _read_instantiation_data_def_props(self,
                                           xml_element: ElementTree.Element
                                           ) -> ar_element.InstantiationDataDefProps:
        """
        Reads complex type AR:INSTANTIATION-DATA-DEF-PROPS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_instantiation_data_def_props_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.InstantiationDataDefProps(**data)

    def _read_instantiation_data_def_props_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:INSTANTIATION-DATA-DEF-PROPS
        """
        xml_child = child_elements.get("PARAMETER-INSTANCE")
        if xml_child is not None:
            data["parameter_instance"] = self._read_autosar_parameter_ref(xml_child)
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)
        xml_child = child_elements.get("VARIABLE-INSTANCE")
        if xml_child is not None:
            data["variable_instance"] = self._read_autosar_variable_ref(xml_child)
        child_elements.skip("VARIATION-POINT")

    def _read_per_instance_memory(self, xml_element: ElementTree.Element) -> ar_element.PerInstanceMemory:
        """
        Reads complex type AR:PER-INSTANCE-MEMORY
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_per_instance_memory_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PerInstanceMemory(**data)

    def _read_per_instance_memory_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:PER-INSTANCE-MEMORY
        """
        xml_child = child_elements.get("INIT-VALUE")
        if xml_child is not None:
            data["init_value"] = xml_child.text
        xml_child = child_elements.get("SW-DATA-DEF-PROPS")
        if xml_child is not None:
            data["sw_data_def_props"] = self._read_sw_data_def_props(xml_child)
        xml_child = child_elements.get("TYPE")
        if xml_child is not None:
            data["type"] = xml_child.text
        xml_child = child_elements.get("TYPE-DEFINITION")
        if xml_child is not None:
            data["type_definition"] = xml_child.text
        child_elements.skip("VARIATION-POINT")

    # Service needs elements

    def _read_bsw_mgr_needs(self, xml_element: ElementTree.Element) -> ar_element.BswMgrNeeds:
        """
        Reads complex type AR:BSW-MGR-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:BSW-MGR-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.BswMgrNeeds(**data)

    def _read_com_mgr_user_needs(self, xml_element: ElementTree.Element) -> ar_element.ComMgrUserNeeds:
        """
        Reads complex type AR:COM-MGR-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_com_mgr_user_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ComMgrUserNeeds(**data)

    def _read_com_mgr_user_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:COM-MGR-USER-NEEDS
        """
        xml_child = child_elements.get("MAX-COMM-MODE")
        if xml_child is not None:
            data["max_comm_mode"] = ar_enum.xml_to_enum(ar_enum.MaxCommMode, xml_child.text)

    def _read_crypto_certificate_key_slot_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.CryptoCertificateKeySlotNeeds:
        """
        Reads complex type AR:CRYPTO-CERTIFICATE-KEY-SLOT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:CRYPTO-CERTIFICATE-KEY-SLOT-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.CryptoCertificateKeySlotNeeds(**data)

    def _read_crypto_key_management_needs(self,
                                          xml_element: ElementTree.Element) -> ar_element.CryptoKeyManagementNeeds:
        """
        Reads complex type AR:CRYPTO-KEY-MANAGEMENT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:CRYPTO-KEY-MANAGEMENT-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.CryptoKeyManagementNeeds(**data)

    def _read_crypto_service_job_needs(self,
                                       xml_element: ElementTree.Element) -> ar_element.CryptoServiceJobNeeds:
        """
        Reads complex type AR:CRYPTO-SERVICE-JOB-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:CRYPTO-SERVICE-JOB-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.CryptoServiceJobNeeds(**data)

    def _read_crypto_service_needs(self, xml_element: ElementTree.Element) -> ar_element.CryptoServiceNeeds:
        """
        Reads complex type AR:CRYPTO-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_crypto_service_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.CryptoServiceNeeds(**data)

    def _read_crypto_service_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:CRYPTO-SERVICE-NEEDS
        """
        xml_child = child_elements.get("ALGORITHM-FAMILY")
        if xml_child is not None:
            data["algorithm_family"] = xml_child.text
        xml_child = child_elements.get("ALGORITHM-MODE")
        if xml_child is not None:
            data["algorithm_mode"] = xml_child.text
        xml_child = child_elements.get("CRYPTO-KEY-DESCRIPTION")
        if xml_child is not None:
            data["crypto_key_description"] = xml_child.text
        xml_child = child_elements.get("MAXIMUM-KEY-LENGTH")
        if xml_child is not None:
            data["maximum_key_length"] = ar_element.PositiveIntegerValue(xml_child.text).value

    def _read_traced_failure_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:TRACED-FAILURE
        """
        xml_child = child_elements.get("ID")
        if xml_child is not None:
            data["id"] = self._read_positive_integer(xml_child.text)

    def _read_development_error(self, xml_element: ElementTree.Element) -> ar_element.DevelopmentError:
        """
        Reads complex type AR:DEVELOPMENT-ERROR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_traced_failure_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DevelopmentError(**data)

    def _read_diag_event_debounce_algorithm(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagEventDebounceAlgorithmType:
        """
        Reads choice AR:DIAG-EVENT-DEBOUNCE-ALGORITHM
        """
        for xml_child in xml_element:
            read_method = self.switcher_non_collectable.get(xml_child.tag, None)
            if read_method is not None:
                result = read_method(xml_child)
                if isinstance(result, (ar_element.DiagEventDebounceCounterBased,
                                       ar_element.DiagEventDebounceMonitorInternal,
                                       ar_element.DiagEventDebounceTimeBased)):
                    return result
            self._raise_parse_error(xml_child, f"Unexpected element <{xml_child.tag}>")
        raise ar_exception.ParseError("Empty DIAG-EVENT-DEBOUNCE-ALGORITHM")

    def _read_diag_event_debounce_counter_based(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagEventDebounceCounterBased:
        """
        Reads complex type AR:DIAG-EVENT-DEBOUNCE-COUNTER-BASED
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:DIAG-EVENT-DEBOUNCE-ALGORITHM contains no elements
        self._read_diag_event_debounce_counter_based_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagEventDebounceCounterBased(**data)

    def _read_diag_event_debounce_counter_based_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:DIAG-EVENT-DEBOUNCE-COUNTER-BASED
        """
        xml_child = child_elements.get("COUNTER-BASED-FDC-THRESHOLD-STORAGE-VALUE")
        if xml_child is not None:
            data["counter_based_fdc_threshold_storage_value"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-DECREMENT-STEP-SIZE")
        if xml_child is not None:
            data["counter_decrement_step_size"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-FAILED-THRESHOLD")
        if xml_child is not None:
            data["counter_failed_threshold"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-INCREMENT-STEP-SIZE")
        if xml_child is not None:
            data["counter_increment_step_size"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-JUMP-DOWN")
        if xml_child is not None:
            data["counter_jump_down"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("COUNTER-JUMP-DOWN-VALUE")
        if xml_child is not None:
            data["counter_jump_down_value"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-JUMP-UP")
        if xml_child is not None:
            data["counter_jump_up"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("COUNTER-JUMP-UP-VALUE")
        if xml_child is not None:
            data["counter_jump_up_value"] = self._read_integer(xml_child.text)
        xml_child = child_elements.get("COUNTER-PASSED-THRESHOLD")
        if xml_child is not None:
            data["counter_passed_threshold"] = self._read_integer(xml_child.text)

    def _read_diag_event_debounce_monitor_internal(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagEventDebounceMonitorInternal:
        """
        Reads complex type AR:DIAG-EVENT-DEBOUNCE-MONITOR-INTERNAL
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:DIAG-EVENT-DEBOUNCE-ALGORITHM contains no elements
        # Group AR:DIAG-EVENT-DEBOUNCE-MONITOR-INTERNAL contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagEventDebounceMonitorInternal(**data)

    def _read_diag_event_debounce_time_based(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagEventDebounceTimeBased:
        """
        Reads complex type AR:DIAG-EVENT-DEBOUNCE-TIME-BASED
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:DIAG-EVENT-DEBOUNCE-ALGORITHM contains no elements
        self._read_diag_event_debounce_time_based_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagEventDebounceTimeBased(**data)

    def _read_diag_event_debounce_time_based_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:DIAG-EVENT-DEBOUNCE-TIME-BASED
        """
        xml_child = child_elements.get("TIME-BASED-FDC-THRESHOLD-STORAGE-VALUE")
        if xml_child is not None:
            data["time_based_fdc_threshold_storage_value"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TIME-FAILED-THRESHOLD")
        if xml_child is not None:
            data["time_failed_threshold"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TIME-PASSED-THRESHOLD")
        if xml_child is not None:
            data["time_passed_threshold"] = self._read_number(xml_child.text)

    def _read_diagnostic_capability_element_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-CAPABILITY-ELEMENT
        """
        xml_child = child_elements.get("AUDIENCES")
        if xml_child is not None:
            audience = []
            for xml_audience in xml_child.findall("./AUDIENCE"):
                audience.append(ar_enum.xml_to_enum(ar_enum.DiagnosticAudience, xml_audience.text))
            data["audience"] = audience
        xml_child = child_elements.get("DIAG-REQUIREMENT")
        if xml_child is not None:
            data["diag_requirement"] = xml_child.text
        xml_child = child_elements.get("SECURITY-ACCESS-LEVEL")
        if xml_child is not None:
            data["security_access_level"] = ar_element.PositiveIntegerValue(xml_child.text).value

    def _read_diagnostic_clear_condition_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticClearConditionNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-CLEAR-CONDITION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-CLEAR-CONDITION-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticClearConditionNeeds(**data)

    def _read_diagnostic_communication_manager_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticCommunicationManagerNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-COMMUNICATION-MANAGER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_communication_manager_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticCommunicationManagerNeeds(**data)

    def _read_diagnostic_communication_manager_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-COMMUNICATION-MANAGER-NEEDS
        """
        xml_child = child_elements.get("SERVICE-REQUEST-CALLBACK-TYPE")
        if xml_child is not None:
            data["service_request_callback_type"] = ar_enum.xml_to_enum(ar_enum.DiagnosticServiceRequestCallbackType,
                                                                        xml_child.text)

    def _read_diagnostic_component_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticComponentNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-COMPONENT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-COMPONENT-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticComponentNeeds(**data)

    def _read_diagnostic_control_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticControlNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-CONTROL-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-CONTROL-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticControlNeeds(**data)

    def _read_diagnostic_enable_condition_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticEnableConditionNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-ENABLE-CONDITION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_enable_condition_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticEnableConditionNeeds(**data)

    def _read_diagnostic_enable_condition_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-ENABLE-CONDITION-NEEDS
        """
        xml_child = child_elements.get("INITIAL-STATUS")
        if xml_child is not None:
            data["initial_status"] = ar_enum.xml_to_enum(ar_enum.EventAcceptanceStatus, xml_child.text)

    def _read_diagnostic_event_info_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticEventInfoNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-EVENT-INFO-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_event_info_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticEventInfoNeeds(**data)

    def _read_diagnostic_event_info_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-EVENT-INFO-NEEDS
        """
        child_elements.skip("DTC-KIND")
        child_elements.skip("DTC-NUMBER")
        xml_child = child_elements.get("OBD-DTC-NUMBER")
        if xml_child is not None:
            data["obd_dtc_number"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("UDS-DTC-NUMBER")
        if xml_child is not None:
            data["uds_dtc_number"] = self._read_positive_integer(xml_child.text)

    def _read_diagnostic_event_manager_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticEventManagerNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-EVENT-MANAGER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-EVENT-MANAGER-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticEventManagerNeeds(**data)

    def _read_diagnostic_event_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticEventNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-EVENT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_event_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticEventNeeds(**data)

    def _read_diagnostic_event_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-EVENT-NEEDS
        """
        xml_child = child_elements.get("CONSIDER-PTO-STATUS")
        if xml_child is not None:
            data["consider_pto_status"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("DIAG-EVENT-DEBOUNCE-ALGORITHM")
        if xml_child is not None:
            data["diag_event_debounce_algorithm"] = self._read_diag_event_debounce_algorithm(xml_child)
        xml_child = child_elements.get("DTC-KIND")
        if xml_child is not None:
            data["dtc_kind"] = ar_enum.xml_to_enum(ar_enum.DtcKind, xml_child.text)
        xml_child = child_elements.get("DTC-NUMBER")
        if xml_child is not None:
            data["dtc_number"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("INHIBITING-FID-REF")
        if xml_child is not None:
            data["inhibiting_fid_ref"] = self._read_function_inhibition_needs_ref(xml_child)
        xml_child = child_elements.get("INHIBITING-SECONDARY-FID-REFS")
        if xml_child is not None:
            inhibiting_secondary_fid_refs = []
            for xml_elem in xml_child.findall("./INHIBITING-SECONDARY-FID-REF"):
                inhibiting_secondary_fid_refs.append(self._read_function_inhibition_needs_ref(xml_elem))
            data["inhibiting_secondary_fid_refs"] = inhibiting_secondary_fid_refs
        xml_child = child_elements.get("OBD-DTC-NUMBER")
        if xml_child is not None:
            data["obd_dtc_number"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("PRESTORED-FREEZEFRAME-STORED-IN-NVM")
        if xml_child is not None:
            data["prestored_freezeframe_stored_in_nvm"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("REPORT-BEHAVIOR")
        if xml_child is not None:
            data["report_behavior"] = ar_enum.xml_to_enum(ar_enum.ReportBehavior, xml_child.text)
        xml_child = child_elements.get("UDS-DTC-NUMBER")
        if xml_child is not None:
            data["uds_dtc_number"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("USES-MONITOR-DATA")
        if xml_child is not None:
            data["uses_monitor_data"] = self._read_boolean(xml_child.text)

    def _read_diagnostic_generic_uds_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticGenericUdsNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-GENERIC-UDS-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-GENERIC-UDS-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticGenericUdsNeeds(**data)

    def _read_diagnostic_indicator_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticIndicatorNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-INDICATOR-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-INDICATOR-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticIndicatorNeeds(**data)

    def _read_diagnostic_io_control_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticIoControlNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-IO-CONTROL-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_io_control_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticIoControlNeeds(**data)

    def _read_diagnostic_io_control_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-IO-CONTROL-NEEDS
        """
        xml_child = child_elements.get("CURRENT-VALUE-REF")
        if xml_child is not None:
            data["current_value_ref"] = self._read_diagnostic_value_needs_ref(xml_child)
        child_elements.skip("DID-NUMBER")
        xml_child = child_elements.get("FREEZE-CURRENT-STATE-SUPPORTED")
        if xml_child is not None:
            data["freeze_current_state_supported"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("RESET-TO-DEFAULT-SUPPORTED")
        if xml_child is not None:
            data["reset_to_default_supported"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("SHORT-TERM-ADJUSTMENT-SUPPORTED")
        if xml_child is not None:
            data["short_term_adjustment_supported"] = self._read_boolean(xml_child.text)

    def _read_diagnostic_operation_cycle_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticOperationCycleNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-OPERATION-CYCLE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_operation_cycle_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticOperationCycleNeeds(**data)

    def _read_diagnostic_operation_cycle_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-OPERATION-CYCLE-NEEDS
        """
        xml_child = child_elements.get("OPERATION-CYCLE")
        if xml_child is not None:
            data["operation_cycle"] = ar_enum.xml_to_enum(ar_enum.OperationCycleType, xml_child.text)
        child_elements.skip("OPERATION-CYCLE-AUTOMATIC-END")
        child_elements.skip("OPERATION-CYCLE-AUTOSTART")

    def _read_diagnostic_request_file_transfer_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticRequestFileTransferNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-REQUEST-FILE-TRANSFER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-REQUEST-FILE-TRANSFER-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticRequestFileTransferNeeds(**data)

    def _read_diagnostic_response_on_event_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticResponseOnEventNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-RESPONSE-ON-EVENT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-RESPONSE-ON-EVENT-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticResponseOnEventNeeds(**data)

    def _read_diagnostic_routine_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticRoutineNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-ROUTINE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_routine_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticRoutineNeeds(**data)

    def _read_diagnostic_routine_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-ROUTINE-NEEDS
        """
        xml_child = child_elements.get("DIAG-ROUTINE-TYPE")
        if xml_child is not None:
            data["diag_routine_type"] = ar_enum.xml_to_enum(ar_enum.DiagnosticRoutineType, xml_child.text)
        child_elements.skip("RID-NUMBER")

    def _read_diagnostic_storage_condition_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticStorageConditionNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-STORAGE-CONDITION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_storage_condition_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticStorageConditionNeeds(**data)

    def _read_diagnostic_storage_condition_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-STORAGE-CONDITION-NEEDS
        """
        xml_child = child_elements.get("INITIAL-STATUS")
        if xml_child is not None:
            data["initial_status"] = ar_enum.xml_to_enum(ar_enum.StorageConditionStatus, xml_child.text)

    def _read_diagnostic_upload_download_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticUploadDownloadNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-UPLOAD-DOWNLOAD-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTIC-UPLOAD-DOWNLOAD-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticUploadDownloadNeeds(**data)

    def _read_diagnostic_value_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticValueNeeds:
        """
        Reads complex type AR:DIAGNOSTIC-VALUE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_diagnostic_value_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticValueNeeds(**data)

    def _read_diagnostic_value_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:DIAGNOSTIC-VALUE-NEEDS
        """
        xml_child = child_elements.get("DATA-LENGTH")
        if xml_child is not None:
            data["data_length"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("DIAGNOSTIC-VALUE-ACCESS")
        if xml_child is not None:
            data["diagnostic_value_access"] = ar_enum.xml_to_enum(ar_enum.DiagnosticValueAccess, xml_child.text)
        child_elements.skip("DID-NUMBER")
        xml_child = child_elements.get("FIXED-LENGTH")
        if xml_child is not None:
            data["fixed_length"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("PROCESSING-STYLE")
        if xml_child is not None:
            data["processing_style"] = ar_enum.xml_to_enum(ar_enum.DiagnosticProcessingStyle, xml_child.text)

    def _read_diagnostics_communication_security_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DiagnosticsCommunicationSecurityNeeds:
        """
        Reads complex type AR:DIAGNOSTICS-COMMUNICATION-SECURITY-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:DIAGNOSTICS-COMMUNICATION-SECURITY-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DiagnosticsCommunicationSecurityNeeds(**data)

    def _read_dlt_user_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DltUserNeeds:
        """
        Reads complex type AR:DLT-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:DLT-USER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DltUserNeeds(**data)

    def _read_do_ip_activation_line_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpActivationLineNeeds:
        """
        Reads complex type AR:DO-IP-ACTIVATION-LINE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS, AR:DO-IP-SERVICE-NEEDS, and AR:DO-IP-ACTIVATION-LINE-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpActivationLineNeeds(**data)

    def _read_do_ip_gid_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpGidNeeds:
        """
        Reads complex type AR:DO-IP-GID-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS, AR:DO-IP-SERVICE-NEEDS, and AR:DO-IP-GID-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpGidNeeds(**data)

    def _read_do_ip_gid_synchronization_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpGidSynchronizationNeeds:
        """
        Reads complex type AR:DO-IP-GID-SYNCHRONIZATION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS, AR:DO-IP-SERVICE-NEEDS, and AR:DO-IP-GID-SYNCHRONIZATION-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpGidSynchronizationNeeds(**data)

    def _read_do_ip_power_mode_status_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpPowerModeStatusNeeds:
        """
        Reads complex type AR:DO-IP-POWER-MODE-STATUS-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS, AR:DO-IP-SERVICE-NEEDS, and AR:DO-IP-POWER-MODE-STATUS-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpPowerModeStatusNeeds(**data)

    def _read_do_ip_routing_activation_authentication_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpRoutingActivationAuthenticationNeeds:
        """
        Reads complex type AR:DO-IP-ROUTING-ACTIVATION-AUTHENTICATION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:DO-IP-SERVICE-NEEDS contain no elements
        self._read_do_ip_routing_activation_authentication_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpRoutingActivationAuthenticationNeeds(**data)

    def _read_do_ip_routing_activation_authentication_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:DO-IP-ROUTING-ACTIVATION-AUTHENTICATION-NEEDS
        """
        xml_child = child_elements.get("DATA-LENGTH-REQUEST")
        if xml_child is not None:
            data["data_length_request"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("DATA-LENGTH-RESPONSE")
        if xml_child is not None:
            data["data_length_response"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("ROUTING-ACTIVATION-TYPE")
        if xml_child is not None:
            data["routing_activation_type"] = xml_child.text

    def _read_do_ip_routing_activation_confirmation_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DoIpRoutingActivationConfirmationNeeds:
        """
        Reads complex type AR:DO-IP-ROUTING-ACTIVATION-CONFIRMATION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:DO-IP-SERVICE-NEEDS contain no elements
        self._read_do_ip_routing_activation_confirmation_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DoIpRoutingActivationConfirmationNeeds(**data)

    def _read_do_ip_routing_activation_confirmation_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:DO-IP-ROUTING-ACTIVATION-CONFIRMATION-NEEDS
        """
        xml_child = child_elements.get("DATA-LENGTH-REQUEST")
        if xml_child is not None:
            data["data_length_request"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("DATA-LENGTH-RESPONSE")
        if xml_child is not None:
            data["data_length_response"] = ar_element.PositiveIntegerValue(xml_child.text).value
        xml_child = child_elements.get("ROUTING-ACTIVATION-TYPE")
        if xml_child is not None:
            data["routing_activation_type"] = xml_child.text

    def _read_dtc_status_change_notification_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.DtcStatusChangeNotificationNeeds:
        """
        Reads complex type AR:DTC-STATUS-CHANGE-NOTIFICATION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_dtc_status_change_notification_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.DtcStatusChangeNotificationNeeds(**data)

    def _read_dtc_status_change_notification_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:DTC-STATUS-CHANGE-NOTIFICATION-NEEDS
        """
        xml_child = child_elements.get("NOTIFICATION-TIME")
        if xml_child is not None:
            data["notification_time"] = ar_enum.xml_to_enum(ar_enum.DiagnosticClearDtcNotification, xml_child.text)

    def _read_ecu_state_mgr_user_needs(self, xml_element: ElementTree.Element) -> ar_element.EcuStateMgrUserNeeds:
        """
        Reads complex type AR:ECU-STATE-MGR-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:ECU-STATE-MGR-USER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.EcuStateMgrUserNeeds(**data)

    def _read_error_tracer_needs(self, xml_element: ElementTree.Element) -> ar_element.ErrorTracerNeeds:
        """
        Reads complex type AR:ERROR-TRACER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_error_tracer_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ErrorTracerNeeds(**data)

    def _read_error_tracer_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ERROR-TRACER-NEEDS
        """
        xml_child = child_elements.get("TRACED-FAILURES")
        if xml_child is not None:
            failures: list[ar_element.TracedFailure] = []
            for xml_grand_child in xml_child.findall("./*"):
                if xml_grand_child.tag == "DEVELOPMENT-ERROR":
                    failures.append(self._read_development_error(xml_grand_child))
                elif xml_grand_child.tag == "RUNTIME-ERROR":
                    failures.append(self._read_runtime_error(xml_grand_child))
                elif xml_grand_child.tag == "TRANSIENT-FAULT":
                    failures.append(self._read_transient_fault(xml_grand_child))
            data["traced_failures"] = failures

    def _read_function_inhibition_availability_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.FunctionInhibitionAvailabilityNeeds:
        """
        Reads complex type AR:FUNCTION-INHIBITION-AVAILABILITY-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_function_inhibition_availability_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.FunctionInhibitionAvailabilityNeeds(**data)

    def _read_function_inhibition_availability_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:FUNCTION-INHIBITION-AVAILABILITY-NEEDS
        """
        xml_child = child_elements.get("CONTROLLED-FID-REF")
        if xml_child is not None:
            data["controlled_fid_ref"] = self._read_function_inhibition_needs_ref(xml_child)

    def _read_function_inhibition_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.FunctionInhibitionNeeds:
        """
        Reads complex type AR:FUNCTION-INHIBITION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Group AR:FUNCTION-INHIBITION-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.FunctionInhibitionNeeds(**data)

    def _read_further_action_byte_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.FurtherActionByteNeeds:
        """
        Reads complex type AR:FURTHER-ACTION-BYTE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:DO-IP-SERVICE-NEEDS and AR:FURTHER-ACTION-BYTE-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.FurtherActionByteNeeds(**data)

    def _read_global_supervision_needs(self, xml_element: ElementTree.Element) -> ar_element.GlobalSupervisionNeeds:
        """
        Reads complex type AR:GLOBAL-SUPERVISION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:GLOBAL-SUPERVISION-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.GlobalSupervisionNeeds(**data)

    def _read_hardware_test_needs(self, xml_element: ElementTree.Element) -> ar_element.HardwareTestNeeds:
        """
        Reads complex type AR:HARDWARE-TEST-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:HARDWARE-TEST-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.HardwareTestNeeds(**data)

    def _read_ids_mgr_custom_timestamp_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.IdsMgrCustomTimestampNeeds:
        """
        Reads complex type AR:IDS-MGR-CUSTOM-TIMESTAMP-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:IDS-MGR-CUSTOM-TIMESTAMP-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.IdsMgrCustomTimestampNeeds(**data)

    def _read_ids_mgr_needs(self, xml_element: ElementTree.Element) -> ar_element.IdsMgrNeeds:
        """
        Reads complex type AR:IDS-MGR-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_ids_mgr_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.IdsMgrNeeds(**data)

    def _read_ids_mgr_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:IDS-MGR-NEEDS
        """
        xml_child = child_elements.get("USE-SMART-SENSOR-API")
        if xml_child is not None:
            data["use_smart_sensor_api"] = self._read_boolean(xml_child.text)

    def _read_indicator_status_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.IndicatorStatusNeeds:
        """
        Reads complex type AR:INDICATOR-STATUS-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_indicator_status_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.IndicatorStatusNeeds(**data)

    def _read_indicator_status_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:INDICATOR-STATUS-NEEDS
        """
        xml_child = child_elements.get("TYPE")
        if xml_child is not None:
            data["type"] = ar_enum.xml_to_enum(ar_enum.DiagnosticIndicatorType, xml_child.text)

    def _read_j1939_dcm_dm_19_support(self, xml_element: ElementTree.Element) -> ar_element.J1939DcmDm19Support:
        """
        Reads complex type AR:J-1939-DCM-DM-19-SUPPORT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:J-1939-DCM-DM-19-SUPPORT contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.J1939DcmDm19Support(**data)

    def _read_j1939_rm_incoming_request_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.J1939RmIncomingRequestServiceNeeds:
        """
        Reads complex type AR:J-1939-RM-INCOMING-REQUEST-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:J-1939-RM-INCOMING-REQUEST-SERVICE-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.J1939RmIncomingRequestServiceNeeds(**data)

    def _read_j1939_rm_outgoing_request_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.J1939RmOutgoingRequestServiceNeeds:
        """
        Reads complex type AR:J-1939-RM-OUTGOING-REQUEST-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:J-1939-RM-OUTGOING-REQUEST-SERVICE-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.J1939RmOutgoingRequestServiceNeeds(**data)

    def _read_nv_block_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.NvBlockNeeds:
        """
        Reads complex type AR:NV-BLOCK-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_nv_block_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.NvBlockNeeds(**data)

    def _read_nv_block_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:NV-BLOCK-NEEDS
        """
        xml_child = child_elements.get("CALC-RAM-BLOCK-CRC")
        if xml_child is not None:
            data["calc_ram_block_crc"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("CHECK-STATIC-BLOCK-ID")
        if xml_child is not None:
            data["check_static_block_id"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("CYCLIC-WRITING-PERIOD")
        if xml_child is not None:
            data["cyclic_writing_period"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("N-DATA-SETS")
        if xml_child is not None:
            data["n_data_sets"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("N-ROM-BLOCKS")
        if xml_child is not None:
            data["n_rom_blocks"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("RAM-BLOCK-STATUS-CONTROL")
        if xml_child is not None:
            data["ram_block_status_control"] = ar_enum.xml_to_enum(ar_enum.RamBlockStatusControl, xml_child.text)
        xml_child = child_elements.get("READONLY")
        if xml_child is not None:
            data["readonly"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("RELIABILITY")
        if xml_child is not None:
            data["reliability"] = ar_enum.xml_to_enum(ar_enum.NvBlockNeedsReliability, xml_child.text)
        xml_child = child_elements.get("RESISTANT-TO-CHANGED-SW")
        if xml_child is not None:
            data["resistant_to_changed_sw"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("RESTORE-AT-START")
        if xml_child is not None:
            data["restore_at_start"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("SELECT-BLOCK-FOR-FIRST-INIT-ALL")
        if xml_child is not None:
            data["select_block_for_first_init_all"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("STORE-AT-SHUTDOWN")
        if xml_child is not None:
            data["store_at_shutdown"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("STORE-CYCLIC")
        if xml_child is not None:
            data["store_cyclic"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("STORE-EMERGENCY")
        if xml_child is not None:
            data["store_emergency"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("STORE-IMMEDIATE")
        if xml_child is not None:
            data["store_immediate"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("STORE-ON-CHANGE")
        if xml_child is not None:
            data["store_on_change"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("USE-AUTO-VALIDATION-AT-SHUT-DOWN")
        if xml_child is not None:
            data["use_auto_validation_at_shut_down"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("USE-CRC-COMP-MECHANISM")
        if xml_child is not None:
            data["use_crc_comp_mechanism"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("WRITE-ONLY-ONCE")
        if xml_child is not None:
            data["write_only_once"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("WRITE-VERIFICATION")
        if xml_child is not None:
            data["write_verification"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("WRITING-FREQUENCY")
        if xml_child is not None:
            data["writing_frequency"] = self._read_positive_integer(xml_child.text)
        xml_child = child_elements.get("WRITING-PRIORITY")
        if xml_child is not None:
            data["writing_priority"] = ar_enum.xml_to_enum(ar_enum.NvBlockNeedsWritingPriority, xml_child.text)

    def _read_obd_control_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdControlServiceNeeds:
        """
        Reads complex type AR:OBD-CONTROL-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:OBD-CONTROL-SERVICE-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdControlServiceNeeds(**data)

    def _read_obd_info_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdInfoServiceNeeds:
        """
        Reads complex type AR:OBD-INFO-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:OBD-INFO-SERVICE-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdInfoServiceNeeds(**data)

    def _read_obd_monitor_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdMonitorServiceNeeds:
        """
        Reads complex type AR:OBD-MONITOR-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_obd_monitor_service_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdMonitorServiceNeeds(**data)

    def _read_obd_monitor_service_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:OBD-MONITOR-SERVICE-NEEDS
        """
        xml_child = child_elements.get("APPLICATION-DATA-TYPE-REF")
        if xml_child is not None:
            data["appl_data_type_ref"] = self._read_application_data_type_ref(xml_child)
        xml_child = child_elements.get("EVENT-NEEDS-REF")
        if xml_child is not None:
            data["event_needs_ref"] = self._read_diagnostic_event_needs_ref(xml_child)
        xml_child = child_elements.get("UNIT-AND-SCALING-ID")
        if xml_child is not None:
            data["unit_and_scaling_id"] = self._read_positive_integer(xml_child.text)

    def _read_obd_pid_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdPidServiceNeeds:
        """
        Reads complex type AR:OBD-PID-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:OBD-PID-SERVICE-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdPidServiceNeeds(**data)

    def _read_obd_ratio_denominator_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdRatioDenominatorNeeds:
        """
        Reads complex type AR:OBD-RATIO-DENOMINATOR-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_obd_ratio_denominator_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdRatioDenominatorNeeds(**data)

    def _read_obd_ratio_denominator_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:OBD-RATIO-DENOMINATOR-NEEDS
        """
        xml_child = child_elements.get("DENOMINATOR-CONDITION")
        if xml_child is not None:
            data["denominator_condition"] = ar_enum.xml_to_enum(
                ar_enum.DiagnosticDenominatorCondition,
                xml_child.text,
                self.schema_version,
            )

    def _read_obd_ratio_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.ObdRatioServiceNeeds:
        """
        Reads complex type AR:OBD-RATIO-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        self._read_obd_ratio_service_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.ObdRatioServiceNeeds(**data)

    def _read_obd_ratio_service_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:OBD-RATIO-SERVICE-NEEDS
        """
        xml_child = child_elements.get("CONNECTION-TYPE")
        if xml_child is not None:
            data["connection_type"] = ar_enum.xml_to_enum(ar_enum.ObdRatioConnectionKind, xml_child.text)
        xml_child = child_elements.get("RATE-BASED-MONITORED-EVENT-REF")
        if xml_child is not None:
            data["rate_based_monitored_event_ref"] = self._read_diagnostic_event_needs_ref(xml_child)
        xml_child = child_elements.get("USED-FID-REF")
        if xml_child is not None:
            data["used_fid_ref"] = self._read_function_inhibition_needs_ref(xml_child)

    def _read_possible_error_reaction(self, xml_element: ElementTree.Element) -> ar_element.PossibleErrorReaction:
        """
        Reads complex type AR:POSSIBLE-ERROR-REACTION
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_possible_error_reaction_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.PossibleErrorReaction(**data)

    def _read_possible_error_reaction_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:POSSIBLE-ERROR-REACTION
        """
        xml_child = child_elements.get("REACTION-CODE")
        if xml_child is not None:
            data["reaction_code"] = self._read_positive_integer(xml_child.text)

    def _read_runtime_error(self, xml_element: ElementTree.Element) -> ar_element.RuntimeError:
        """
        Reads complex type AR:RUNTIME-ERROR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_traced_failure_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RuntimeError(**data)

    def _read_secure_on_board_communication_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.SecureOnBoardCommunicationNeeds:
        """
        Reads complex type AR:SECURE-ON-BOARD-COMMUNICATION-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_secure_on_board_communication_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SecureOnBoardCommunicationNeeds(**data)

    def _read_secure_on_board_communication_needs_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:SECURE-ON-BOARD-COMMUNICATION-NEEDS
        """
        xml_child = child_elements.get("VERIFICATION-STATUS-INDICATION-MODE")
        if xml_child is not None:
            data["verification_status_indication_mode"] = ar_enum.xml_to_enum(ar_enum.VerificationStatusIndicationMode,
                                                                              xml_child.text)

    def _read_supervised_entity_checkpoint_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.SupervisedEntityCheckpointNeeds:
        """
        Reads complex type AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.SupervisedEntityCheckpointNeeds(**data)

    def _read_supervised_entity_checkpoint_needs_ref_conditional(
            self,
            xml_element: ElementTree.Element) -> ar_element.SupervisedEntityCheckpointNeedsRefConditional:
        """
        Reads complex type AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF-CONDITIONAL
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_supervised_entity_checkpoint_needs_ref_conditional_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SupervisedEntityCheckpointNeedsRefConditional(**data)

    def _read_supervised_entity_checkpoint_needs_ref_conditional_group(
            self,
            child_elements: ChildElementMap,
            data: dict) -> None:
        """
        Reads group AR:SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF-CONDITIONAL
        """
        xml_child = child_elements.get("SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF")
        if xml_child is not None:
            data["checkpoint_ref"] = self._read_supervised_entity_checkpoint_needs_ref(xml_child)
        child_elements.skip("VARIATION-POINT")

    def _read_supervised_entity_needs(self, xml_element: ElementTree.Element) -> ar_element.SupervisedEntityNeeds:
        """
        Reads complex type AR:SUPERVISED-ENTITY-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_supervised_entity_needs_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SupervisedEntityNeeds(**data)

    def _read_supervised_entity_needs_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SUPERVISED-ENTITY-NEEDS
        """
        xml_child = child_elements.get("ACTIVATE-AT-START")
        if xml_child is not None:
            data["activate_at_start"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("CHECKPOINTSS")
        if xml_child is not None:
            checkpoints = []
            for xml_grand_child in xml_child.findall("./SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF-CONDITIONAL"):
                checkpoints.append(self._read_supervised_entity_checkpoint_needs_ref_conditional(xml_grand_child))
            data["checkpoints"] = checkpoints
        xml_child = child_elements.get("ENABLE-DEACTIVATION")
        if xml_child is not None:
            data["enable_deactivation"] = self._read_boolean(xml_child.text)
        xml_child = child_elements.get("EXPECTED-ALIVE-CYCLE")
        if xml_child is not None:
            data["expected_alive_cycle"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("MAX-ALIVE-CYCLE")
        if xml_child is not None:
            data["max_alive_cycle"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("MIN-ALIVE-CYCLE")
        if xml_child is not None:
            data["min_alive_cycle"] = self._read_number(xml_child.text)
        xml_child = child_elements.get("TOLERATED-FAILED-CYCLES")
        if xml_child is not None:
            data["tolerated_failed_cycles"] = self._read_positive_integer(xml_child.text)

    def _read_sync_time_base_mgr_user_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.SyncTimeBaseMgrUserNeeds:
        """
        Reads complex type AR:SYNC-TIME-BASE-MGR-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:SYNC-TIME-BASE-MGR-USER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.SyncTimeBaseMgrUserNeeds(**data)

    def _read_transient_fault(self, xml_element: ElementTree.Element) -> ar_element.TransientFault:
        """
        Reads complex type AR:TRANSIENT-FAULT
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_traced_failure_group(child_elements, data)
        self._read_transient_fault_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.TransientFault(**data)

    def _read_transient_fault_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:TRANSIENT-FAULT
        """
        xml_child = child_elements.get("POSSIBLE-ERROR-REACTIONS")
        if xml_child is not None:
            reactions = []
            for xml_grand_child in xml_child.findall("./POSSIBLE-ERROR-REACTION"):
                reactions.append(self._read_possible_error_reaction(xml_grand_child))
            data["possible_error_reactions"] = reactions

    def _read_vendor_specific_service_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.VendorSpecificServiceNeeds:
        """
        Reads complex type AR:VENDOR-SPECIFIC-SERVICE-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:VENDOR-SPECIFIC-SERVICE-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.VendorSpecificServiceNeeds(**data)

    def _read_v2x_data_manager_needs(self, xml_element: ElementTree.Element) -> ar_element.V2xDataManagerNeeds:
        """
        Reads complex type AR:V-2-X-DATA-MANAGER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:V-2-X-DATA-MANAGER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.V2xDataManagerNeeds(**data)

    def _read_v2x_fac_user_needs(self, xml_element: ElementTree.Element) -> ar_element.V2xFacUserNeeds:
        """
        Reads complex type AR:V-2-X-FAC-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:V-2-X-FAC-USER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.V2xFacUserNeeds(**data)

    def _read_v2x_m_user_needs(self, xml_element: ElementTree.Element) -> ar_element.V2xMUserNeeds:
        """
        Reads complex type AR:V-2-X-M-USER-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        # Groups AR:SERVICE-NEEDS and AR:V-2-X-M-USER-NEEDS contain no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.V2xMUserNeeds(**data)

    def _read_warning_indicator_requested_bit_needs(
            self,
            xml_element: ElementTree.Element) -> ar_element.WarningIndicatorRequestedBitNeeds:
        """
        Reads complex type AR:WARNING-INDICATOR-REQUESTED-BIT-NEEDS
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_diagnostic_capability_element_group(child_elements, data)
        # Group AR:WARNING-INDICATOR-REQUESTED-BIT-NEEDS contains no elements
        self._report_unprocessed_elements(child_elements)
        return ar_element.WarningIndicatorRequestedBitNeeds(**data)

    def _read_swc_internal_behavior(self, xml_element: ElementTree.Element) -> ar_element.SwcInternalBehavior:
        """
        Reads complex type AR:SWC-INTERNAL-BEHAVIOR
        Multi-tagged: False
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_internal_behavior_group(child_elements, data)
        self._read_swc_internal_behavior_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwcInternalBehavior(**data)

    def _read_internal_behavior_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:INTERNAL-BEHAVIOR
        """
        xml_child = child_elements.get("CONSTANT-MEMORYS")
        if xml_child is not None:
            constant_memory = []
            for xml_grand_child in xml_child.findall("./PARAMETER-DATA-PROTOTYPE"):
                constant_memory.append(self._read_parameter_data_prototype(xml_grand_child))
            data["constant_memory"] = constant_memory
        xml_child = child_elements.get("CONSTANT-VALUE-MAPPING-REFS")
        if xml_child is not None:
            constant_value_mappings = []
            for xml_grand_child in xml_child.findall("./CONSTANT-VALUE-MAPPING-REF"):
                constant_value_mappings.append(self._read_constant_specification_mapping_set_ref(xml_grand_child))
            data["constant_value_mapping"] = constant_value_mappings
        xml_child = child_elements.get("DATA-TYPE-MAPPING-REFS")
        if xml_child is not None:
            data_type_mappings = []
            for xml_grand_child in xml_child.findall("./DATA-TYPE-MAPPING-REF"):
                data_type_mappings.append(self._read_data_type_mapping_set_ref(xml_grand_child))
            data["data_type_mapping"] = data_type_mappings
        xml_child = child_elements.get("EXCLUSIVE-AREAS")
        if xml_child is not None:
            exclusive_areas = []
            for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA"):
                exclusive_areas.append(self._read_exclusive_area(xml_grand_child))
            data["exclusive_area"] = exclusive_areas
        xml_child = child_elements.get("EXCLUSIVE-AREA-NESTING-ORDERS")
        if xml_child is not None:
            exclusive_area_nesting_orders = []
            for xml_grand_child in xml_child.findall("./EXCLUSIVE-AREA-NESTING-ORDER"):
                exclusive_area_nesting_orders.append(self._read_exclusive_area_nesting_order(xml_grand_child))
            data["exclusive_area_nesting_order"] = exclusive_area_nesting_orders
        xml_child = child_elements.get("STATIC-MEMORYS")
        if xml_child is not None:
            static_memory = []
            for xml_grand_child in xml_child.findall("./VARIABLE-DATA-PROTOTYPE"):
                static_memory.append(self._read_variable_data_prototype(xml_grand_child))
            data["static_memory"] = static_memory

    def _read_swc_internal_behavior_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SWC-INTERNAL-BEHAVIOR

        Most of it will be implemented in a future version
        """
        xml_child = child_elements.get("AR-TYPED-PER-INSTANCE-MEMORYS")
        if xml_child is not None:
            ar_typed_per_instance_memory = []
            for xml_grand_child in xml_child.findall("./VARIABLE-DATA-PROTOTYPE"):
                ar_typed_per_instance_memory.append(self._read_variable_data_prototype(xml_grand_child))
            data["ar_typed_per_instance_memory"] = ar_typed_per_instance_memory
        xml_child = child_elements.get("EVENTS")
        if xml_child is not None:
            events = []
            for xml_grand_child in xml_child.findall("./*"):
                events.append(self._read_rte_event_element(xml_grand_child))
            data["event"] = events
        xml_child = child_elements.get("EXCLUSIVE-AREA-POLICYS")
        if xml_child is not None:
            exclusive_area_policies = []
            for xml_grand_child in xml_child.findall("./SWC-EXCLUSIVE-AREA-POLICY"):
                exclusive_area_policies.append(self._read_swc_exclusive_area_policy(xml_grand_child))
            data["exclusive_area_policy"] = exclusive_area_policies
        xml_child = child_elements.get("EXPLICIT-INTER-RUNNABLE-VARIABLES")
        if xml_child is not None:
            explicit_inter_runnable_variables = []
            for xml_grand_child in xml_child.findall("./VARIABLE-DATA-PROTOTYPE"):
                explicit_inter_runnable_variables.append(self._read_variable_data_prototype(xml_grand_child))
            data["explicit_inter_runnable_variable"] = explicit_inter_runnable_variables
        xml_child = child_elements.get("HANDLE-TERMINATION-AND-RESTART")
        if xml_child is not None:
            data["handle_termination_and_restart"] = ar_enum.xml_to_enum(
                ar_enum.HandleTerminationAndRestart, xml_child.text)
        xml_child = child_elements.get("IMPLICIT-INTER-RUNNABLE-VARIABLES")
        if xml_child is not None:
            implicit_inter_runnable_variables = []
            for xml_grand_child in xml_child.findall("./VARIABLE-DATA-PROTOTYPE"):
                implicit_inter_runnable_variables.append(self._read_variable_data_prototype(xml_grand_child))
            data["implicit_inter_runnable_variable"] = implicit_inter_runnable_variables
        xml_child = child_elements.get("INCLUDED-DATA-TYPE-SETS")
        if xml_child is not None:
            included_data_type_sets = []
            for xml_grand_child in xml_child.findall("./INCLUDED-DATA-TYPE-SET"):
                included_data_type_sets.append(self._read_included_data_type_set(xml_grand_child))
            data["included_data_type_set"] = included_data_type_sets
        xml_child = child_elements.get("INCLUDED-MODE-DECLARATION-GROUP-SETS")
        if xml_child is not None:
            included_mode_declaration_group_sets = []
            for xml_grand_child in xml_child.findall("./INCLUDED-MODE-DECLARATION-GROUP-SET"):
                included_mode_declaration_group_sets.append(
                    self._read_included_mode_declaration_group_set(xml_grand_child))
            data["included_mode_declaration_group_set"] = included_mode_declaration_group_sets
        xml_child = child_elements.get("INSTANTIATION-DATA-DEF-PROPSS")
        if xml_child is not None:
            instantiation_data_def_props = []
            for xml_grand_child in xml_child.findall("./INSTANTIATION-DATA-DEF-PROPS"):
                instantiation_data_def_props.append(
                    self._read_instantiation_data_def_props(xml_grand_child))
            data["instantiation_data_def_props"] = instantiation_data_def_props
        xml_child = child_elements.get("PER-INSTANCE-MEMORYS")
        if xml_child is not None:
            per_instance_memories = []
            for xml_grand_child in xml_child.findall("./PER-INSTANCE-MEMORY"):
                per_instance_memories.append(self._read_per_instance_memory(xml_grand_child))
            data["per_instance_memory"] = per_instance_memories
        xml_child = child_elements.get("PER-INSTANCE-PARAMETERS")
        if xml_child is not None:
            per_instance_parameters = []
            for xml_grand_child in xml_child.findall("./PARAMETER-DATA-PROTOTYPE"):
                per_instance_parameters.append(self._read_parameter_data_prototype(xml_grand_child))
            data["per_instance_parameter"] = per_instance_parameters
        xml_child = child_elements.get("PORT-API-OPTIONS")
        if xml_child is not None:
            port_api_options = []
            for xml_grand_child in xml_child.findall("./PORT-API-OPTION"):
                port_api_options.append(self._read_port_api_option(xml_grand_child))
            data["port_api_option"] = port_api_options
        xml_child = child_elements.get("RUNNABLES")
        if xml_child is not None:
            runnables = []
            for xml_grand_child in xml_child.findall("./RUNNABLE-ENTITY"):
                runnables.append(self._read_runnable_entity(xml_grand_child))
            data["runnable"] = runnables
        xml_child = child_elements.get("SERVICE-DEPENDENCYS")
        if xml_child is not None:
            service_dependency = []
            for xml_grand_child in xml_child.findall("./SWC-SERVICE-DEPENDENCY"):
                service_dependency.append(self._read_swc_service_dependency(xml_grand_child))
            data["service_dependency"] = service_dependency
        xml_child = child_elements.get("SHARED-PARAMETERS")
        if xml_child is not None:
            shared_parameters = []
            for xml_grand_child in xml_child.findall("./PARAMETER-DATA-PROTOTYPE"):
                shared_parameters.append(self._read_parameter_data_prototype(xml_grand_child))
            data["shared_parameter"] = shared_parameters
        xml_child = child_elements.get("SUPPORTS-MULTIPLE-INSTANTIATION")
        if xml_child is not None:
            data["supports_multiple_instantiation"] = self._read_boolean(xml_child.text)
        child_elements.skip("VARIATION-POINT-PROXYS")
        child_elements.skip("VARIATION-POINT")

    def _read_rte_event_element(self, xml_element: ElementTree.Element) -> RteEventElement:
        """
        Reads one RTE event element
        """
        read_method = self.switcher_rte_event.get(xml_element.tag, None)
        if read_method is not None:
            return read_method(xml_element)
        else:
            raise KeyError(f"Found no reader for '{xml_element.tag}'")

    def _read_role_based_data_assignment(
            self,
            xml_element: ElementTree.Element) -> ar_element.RoleBasedDataAssignment:
        """
        Reads complex type AR:ROLE-BASED-DATA-ASSIGNMENT
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_role_based_data_assignment_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RoleBasedDataAssignment(**data)

    def _read_role_based_data_assignment_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ROLE-BASED-DATA-ASSIGNMENT
        """
        xml_child = child_elements.get("ROLE")
        if xml_child is not None:
            data["role"] = xml_child.text
        xml_child = child_elements.get("USED-DATA-ELEMENT")
        if xml_child is not None:
            data["used_data_element"] = self._read_autosar_variable_ref(xml_child)
        xml_child = child_elements.get("USED-PARAMETER-ELEMENT")
        if xml_child is not None:
            data["used_parameter_element"] = self._read_autosar_parameter_ref(xml_child)
        xml_child = child_elements.get("USED-PIM-REF")
        if xml_child is not None:
            data["used_pim_ref"] = self._read_per_instance_memory_ref(xml_child)
        child_elements.skip("VARIATION-POINT")

    def _read_role_based_data_type_assignment(
            self,
            xml_element: ElementTree.Element) -> ar_element.RoleBasedDataTypeAssignment:
        """
        Reads complex type AR:ROLE-BASED-DATA-TYPE-ASSIGNMENT
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_role_based_data_type_assignment_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RoleBasedDataTypeAssignment(**data)

    def _read_role_based_data_type_assignment_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ROLE-BASED-DATA-TYPE-ASSIGNMENT
        """
        xml_child = child_elements.get("ROLE")
        if xml_child is not None:
            data["role"] = xml_child.text
        xml_child = child_elements.get("USED-IMPLEMENTATION-DATA-TYPE-REF")
        if xml_child is not None:
            data["used_implementation_data_type_ref"] = self._read_impl_data_type_ref(xml_child)
        child_elements.skip("VARIATION-POINT")

    def _read_role_based_port_assignment(
            self,
            xml_element: ElementTree.Element) -> ar_element.RoleBasedPortAssignment:
        """
        Reads complex type AR:ROLE-BASED-PORT-ASSIGNMENT
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_role_based_port_assignment_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.RoleBasedPortAssignment(**data)

    def _read_role_based_port_assignment_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:ROLE-BASED-PORT-ASSIGNMENT
        """
        xml_child = child_elements.get("PORT-PROTOTYPE-REF")
        if xml_child is not None:
            data["port_prototype_ref"] = self._read_port_prototype_ref(xml_child)
        xml_child = child_elements.get("ROLE")
        if xml_child is not None:
            data["role"] = xml_child.text
        child_elements.skip("VARIATION-POINT")

    def _read_symbolic_name_props(
            self,
            xml_element: ElementTree.Element) -> ar_element.SymbolicNameProps:
        """
        Reads complex type AR:SYMBOLIC-NAME-PROPS
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        xml_child = child_elements.get("SYMBOL")
        if xml_child is not None:
            data["symbol"] = xml_child.text
        self._report_unprocessed_elements(child_elements)
        return ar_element.SymbolicNameProps(**data)

    def _read_service_dependency_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SERVICE-DEPENDENCY
        """
        xml_child = child_elements.get("ASSIGNED-DATA-TYPES")
        if xml_child is not None:
            assigned_data_types = []
            for xml_grand_child in xml_child.findall("./ROLE-BASED-DATA-TYPE-ASSIGNMENT"):
                assigned_data_types.append(self._read_role_based_data_type_assignment(xml_grand_child))
            data["assigned_data_types"] = assigned_data_types
        xml_child = child_elements.get("DIAGNOSTIC-RELEVANCE")
        if xml_child is not None:
            data["diagnostic_relevance"] = ar_enum.xml_to_enum(
                ar_enum.ServiceDiagnosticRelevance, xml_child.text, self.schema_version)
        xml_child = child_elements.get("SYMBOLIC-NAME-PROPS")
        if xml_child is not None:
            data["symbolic_name_props"] = self._read_symbolic_name_props(xml_child)

    def _read_swc_service_dependency_group(self, child_elements: ChildElementMap, data: dict) -> None:
        """
        Reads group AR:SWC-SERVICE-DEPENDENCY
        """
        xml_child = child_elements.get("ASSIGNED-DATAS")
        if xml_child is not None:
            assigned_datas = []
            for xml_grand_child in xml_child.findall("./ROLE-BASED-DATA-ASSIGNMENT"):
                assigned_datas.append(self._read_role_based_data_assignment(xml_grand_child))
            data["assigned_datas"] = assigned_datas
        xml_child = child_elements.get("ASSIGNED-PORTS")
        if xml_child is not None:
            assigned_ports = []
            for xml_grand_child in xml_child.findall("./ROLE-BASED-PORT-ASSIGNMENT"):
                assigned_ports.append(self._read_role_based_port_assignment(xml_grand_child))
            data["assigned_ports"] = assigned_ports
        xml_child = child_elements.get("REPRESENTED-PORT-GROUP-REF")
        if xml_child is not None:
            data["represented_port_group_ref"] = self._read_port_group_ref(xml_child)
        xml_child = child_elements.get("SERVICE-NEEDS")
        if xml_child is not None:
            for xml_grand_child in xml_child:
                read_method = self.switcher_non_collectable.get(xml_grand_child.tag, None)
                if read_method is None:
                    raise KeyError(f"Found no reader for service needs '{xml_grand_child.tag}'")
                data["service_needs"] = read_method(xml_grand_child)
                break
        child_elements.skip("VARIATION-POINT")

    def _read_swc_service_dependency(
            self,
            xml_element: ElementTree.Element) -> ar_element.SwcServiceDependency:
        """
        Reads complex type AR:SWC-SERVICE-DEPENDENCY
        """
        data: dict[str, Any] = {}
        child_elements = ChildElementMap(xml_element)
        self._read_referrable(child_elements, data)
        self._read_multi_language_referrable(child_elements, data)
        self._read_identifiable(child_elements, xml_element.attrib, data)
        self._read_service_dependency_group(child_elements, data)
        self._read_swc_service_dependency_group(child_elements, data)
        self._report_unprocessed_elements(child_elements)
        return ar_element.SwcServiceDependency(**data)
