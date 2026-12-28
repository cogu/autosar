# Changelog

All notable changes to `autosar` from `v0.5.0` onward are documented in this file.
For legacy `v0.4.x` releases, see the `maintenance/0.4` branch.

## [Unreleased]

### Fixed

* Preserve empty text values in COMPU-CONST when reading and writing XML.

## [v0.5.16] - 2026-12-27

### Added

* Pure-C99 RTE Test Double Generator (`autosar.generator.TestDoubleGenerator`):
  * Generates test-framework-agnostic `Rte_<SWC>_Test.h` and `Rte_<SWC>_Test.c` files with a
    hybrid `Rte_Test_<SWC>_State` struct and `Rte_Test_<SWC>_*` helper API.
  * Can be invoked standalone or via `GeneratorConfig(generate_test_doubles=True)` in
    `ContractPhaseGenerator`.
  * Initializes scalar and composite (struct, array, string) ARXML `initValue` entries on
    `Reset()`.
  * Supports Sender/Receiver ports (non-queued "last is best" spies, fault injection, write
    callbacks, and queued FIFOs).
  * Supports Client/Server stubs, spies, and callbacks (`GetIn_*`, `SetOut_*`, `SetCallback_*`),
    plus ModeSwitch ports with `TransitionMode_*` runnable dispatch.
  * Supports `Prm`/`CData`, `Pim`, `Irv`, `Trigger`, `Enter`/`Exit` balance checks, indirect
    port handles, and multi-instantiation `Rte_Test_<SWC>_Context` isolation.
  * Added user guide [docs/generators/test_double.rst](docs/generators/test_double.rst) and API
    reference documentation.
* Resolved RTE events on `autosar.model.ComponentModel`:
  * Added `ComponentModel.events` and `ComponentModel.mode_switch_events` with frozen event
    models (`ResolvedInitEvent`, `ResolvedTimingEvent`, `ResolvedDataReceivedEvent`,
    `ResolvedModeSwitchEvent`, `ResolvedOperationInvokedEvent`, `ResolvedExternalTriggerEvent`,
    and `ResolvedDisabledMode`).
  * Added `ResolvedCData.init_value` for local calibration parameter initial values.

### Changed

* Updated minimum `cfile` dependency to `>=0.5.3` (and CI workflow to `v0.5.3`) to use native
  `cfile` initializer and string-literal AST nodes.

## [v0.5.15] - 2026-12-27

### Added

* AUTOSAR R23-11 (`AUTOSAR_00052.xsd` / `schema_version=52`) support:
  * Added `'00052'` (`R23-11`) schema validation in `dev_utils/validate_xml.py` and updated
    `DEFAULT_SCHEMA_VERSION` in `autosar.base` to `52`.
  * Added `dev_utils/diff_schema.py` to diff AUTOSAR XSD revisions across implemented complex
    types, groups, enumerations, and reference subtype enums.
  * Added R23-11 `CompuScale.a2l_display_text` (`<A-2-L-DISPLAY-TEXT>`) and
    `DiagnosticDenominatorCondition.EVAP_PURGE_FLOW` (`EVAPPURGEFLOW`) with schema-version
    validation (`>= 52`).

### Changed

* Replaced hardcoded schema-version sets in `autosar.xml.enumeration` with minimum-version checks
  so version-gated enum values (such as `ArrayImplPolicy`) work across schema `52` and future
  revisions.
* Updated docstrings for R23-11 status transitions (`NotAvailableValueSpecification` and
  `OsTaskExecutionEvent` promoted to valid; `HandleTerminationAndRestart` and `ScaleConstraint`
  marked removed/obsolete while retained for backwards compatibility).
* Reorganized Sphinx documentation into five top-level sections (`User Guide`, `Concepts`,
  `Code Generators`, `API Reference`, and `XML Element Index`), streamlined Getting Started, and
  added guides for Creating ARXML, Workspaces & References, and standalone `TypeGenerator` usage.

## [v0.5.14] - 2026-12-27

### Added

* Composite `ValueSpecification` evaluation in `autosar.model.value_evaluator` (re-exported from
  `autosar.model`):
  * Added `evaluate_value()` to recursively evaluate `NumericalValueSpecification`,
    `TextValueSpecification` (distinguishing character/string literals from `TEXTTABLE` enum
    labels), `ArrayValueSpecification` (including multi-dimensional arrays),
    `RecordValueSpecification`, `ApplicationValueSpecification`,
    `NotAvailableValueSpecification`, and nested `ConstantReference` trees (with cycle detection)
    into native Python `int | float | bool | str | list | dict | None` values.
  * Added `CompuMethod` and `Unit` resolution helpers (`resolve_compu_method()`,
    `rational_to_scaling()`, `extract_unit_display_name()`, `ResolvedCompuMethod`,
    `RationalScalingInfo`, and `ValueTableEntry`) to extract exact reduced integer rational scaling
    factors, offsets, value-table ranges, and unit display names.
* Software component metadata and mapping helpers on `autosar.model.ComponentModel`:
  * Added optional `data_type_mapping_refs` parameter to `ComponentModel.__init__()` and
    `ComponentModel.from_xml()` for SWCs without an `SwcInternalBehavior` attaching a
    `DataTypeMappingSet`.
  * Added `evaluate_init_value()`, `get_type_compu_method()`, `get_type_limits()`,
    `find_compu_method()`, and `find_data_constraint()` helpers.

## [v0.5.13] - 2026-12-23

### Added

* Standalone (XML-free) programmatic data-type construction on `autosar.model.ImplementationModel`:
  * Made `workspace` optional (`ImplementationModel(workspace=None)`) and added
    `ImplementationModel.standalone(base_types=None)` supporting case-insensitive `"c99"`,
    `"autosar"`, or `None` presets, along with `ImplementationModel.c99()` as an alias for
    `standalone(base_types="c99")`.
  * Added `register_c99_base_types()` (standard C99 `<stdint.h>`, `<stdbool.h>`, `char`, and
    IEEE-754 types) and `register_autosar_base_types()` (AUTOSAR `Platform_Types.h` base types).
  * Added `MemberSpec` and programmatic builders `create_base_type()`, `create_scalar_type()`,
    `create_ref_type()`, `create_array_type()`, `create_record_type()`, `add_record_member()`,
    `create_union_type()`, and `create_pointer_type()`, plus lookup/ordering helpers `find()`,
    `get_base_type()`, `get_impl_type()`, and `get_ordered_implementation_types()`.
  * Added optional symbolic array bound expressions (`ArrayTypeElement.size_symbol`,
    `ArrayTypeElement.c_size`, and `ArrayType.c_dimensions`) rendered automatically by
    `TypeGenerator`.

### Changed

* Disabled Pyrefly's `unnecessary-type-conversion` rule in `pyproject.toml` and restored defensive
  runtime `str(...)` conversions across `autosar.xml` and `autosar.model`.

## [v0.5.12] - 2026-12-18

### Added

* Recursive traversal and merge helpers on `Package` and `PackageCollection`:
  * Added `iter_packages()`, typed `iter_elements(element_type=None)`,
    `Package.merge(other, on_duplicate=...)`, and `PackageCollection.remove(package)`.
* Direct ARXML loading into `Workspace` with preserved document metadata:
  * Added `Workspace.load_document()`, `Workspace.load_documents()`, `Workspace.merge_document()`,
    `Workspace.loaded_documents`, `Workspace.observed_unsupported_elements`, and `LoadedDocument`.
* Document-level XML metadata and batch reader diagnostics:
  * Added `FileInfoComment` (`<FILE-INFO-COMMENT>`) and completed `Reader` / `Writer` round-trip
    support for `<FILE-INFO-COMMENT>`, `<ADMIN-DATA>`, and `<INTRODUCTION>` on `<AUTOSAR>`.
  * Added `Reader.read_files()`, `Reader.cumulative_unsupported_elements`,
    `Reader.reset_diagnostics()`, and `os.PathLike` support on `Reader.read_file()`.

### Fixed

* Preserve mixed emphasis markup (`<SUB>`, `<SUP>`, and `<TT>` inside `<E>`) when reading and
  writing document introductions and other documentation fields.
* Use the reader's configured default schema revision for each ARXML document without a schema
  declaration, even when reusing the reader across files.
* Reject attempts to merge a package into its own descendant before changing the package tree.
* Exclude skipped elements and package subtrees from loaded document provenance.

## [v0.5.11] - 2026-12-15

### Added

* Added Sphinx documentation in `docs/` with Read the Docs support (`.readthedocs.yaml`):
  * User guides for Getting Started, Reading & Traversing ARXML Files, Templates & Namespaces,
    Semantic Model (`autosar.model`), Contract-Phase RTE Generator (`autosar.generator`), and
    Migrating from v0.4.x to v0.5.x.
  * API Reference covering `autosar.xml`, `autosar.model`, and `autosar.generator`.
* Added a user guide with examples for the XML element convenience methods.
* Added Google-style docstrings across `autosar.xml`.

* Implemented missing convenience functions creating RTE events
  * `SwcInternalBehavior.create_data_send_completed_event`
  * `create_data_write_completed_event`

### Changed

* Moved the XML Element Index from the GitHub Wiki into the Sphinx documentation and linked
  the indexed tags to their Python classes in the API reference.
* Moved AUTOSAR XSD schema files from `doc/schema/` to `references/schema/` and retired the
  legacy `doc/` directory and `build_docs` scripts.
* Improved RTE contract-phase header compatibility:
  * Added `Rte_HasOverlayedError`, `Rte_IsInfrastructureError`, and `Rte_ApplicationError` macros
    to generated `Rte.h`.
  * Added `Rte_ModeType_<Group>` typedefs (guarded by `RTE_MODETYPE_<Group>`) to
    `Rte_<SWC>_Type.h` and skipped redundant `FALSE`/`TRUE` macros from external `Platform_Types.h`.
  * Added `RTE_PTR2ARRAYBASETYPE_PASSING` to `Rte_<SWC>.h`, formatted boolean `Rte_InitValue_*`
    macros as `(TRUE)`/`(FALSE)`, aligned `Rte_Type.h` include guard to `RTE_TYPE_H`, and
    parenthesized numeric macro values.

## [v0.5.10] - 2026-12-13

### Added

* Component template helpers in `autosar.xml.template`:
  * Added `SwComponentTemplate`, `ApplicationSwcTemplate`, `CompositionSwcTemplate`,
    and decorators `@element_template`, `@swc_template`, and `@composition_swc_template`.
  * Component templates attach the SWC to its package before populating ports,
    behavior, and connectors, rolling back via `Package.remove()` on failure.
* Reusable port and signal templates in `autosar.xml.template`:
  * Added `PortTemplate`, `SignalTemplate`, `PortApiOptions`, `ProvidePortEndpoint`,
    `RequirePortEndpoint`, and `apply_ports`.
  * Bundles port names, port interfaces, init constants, default `com_spec` options,
    and per-port `PortApiOption` settings (`enable_take_address`, `indirect_api`, etc.).
* Added `GeneratorConfig.emit_impl_type_limits` (default `False`) and
  `ComponentModel.impl_range_constants` to optionally emit `<Type>_LowerLimit` /
  `<Type>_UpperLimit` macros in `Rte_<SWC>_Type.h` for non-platform
  `ImplementationDataType`s referencing a `DataConstraint`.
* Added `ElementTemplate.package(workspace)` and `Package.remove(item)` helpers.
* Added Pyrefly type checking (`./run_pyrefly.sh`) and integrated it into CI.

### Changed

* Overhauled `autosar.xml.template` and `Workspace.apply` (breaking change):
  * Parameterized `ElementTemplate[T]` and `GenericTemplate[T]` with typed
    `Workspace.apply` overloads so `workspace.apply(tpl)` returns `T` directly.
  * Simplified `ElementTemplate.create(workspace)` to one argument and removed
    `append_to_package`; resolve dependencies on demand via `workspace.apply(dep)`
    (with optional `depends=[...]` retained for side-effect templates).
  * Reordered `ElementTemplate.__init__(element_name, package_role, namespace_name="Default", depends=None)`
    with `DEFAULT_NAMESPACE = "Default"`.
* Refactored `examples/demo_system/model/` (including new `ports.py`) to showcase
  the new template API.
* Migrated XML enumerations in `autosar.xml.enumeration` and `autosar.model.enumeration`
  to `StrEnum`, removing ~1,000+ lines of `xml_to_enum_map` / `enum_to_xml_map` /
  `str_to_enum_map` tables and adding typed `@overload` support on `xml_to_enum`.

### Fixed

* Fixed missing `ServiceKind` XML mapping support (now handled natively as `StrEnum`).
* Fixed latent type and runtime bugs uncovered by Pyright/Pyrefly across `autosar.xml`.

## [v0.5.9] - 2026-12-13

### Added

* Base header generation and configuration:
  * Added `GeneratorConfig`, `PlatformProfile`, and `BaseHeaderGenerator` for optional
    AUTOSAR R22-11 base headers (`Platform_Types.h`, `Std_Types.h`, `ComStack_Types.h`,
    and `Rte.h`).
  * `TypeGenerator` now accepts an optional `style: cfile.StyleOptions` or
    `config: GeneratorConfig` argument.
* Semantic model (`autosar.model`):
  * Added `ModelError`, `ModelValidationError`, `BaseType` metadata (`size`, `encoding`,
    `alignment`, `byte_order`), `RefType.resolve()`, `UnionType`, `PimType`, and full
    `ArrayType` / `RecordType` / `PointerType` attributes.
  * Added `autosar.model.value_evaluator` for C literal suffixes (`[SWS_Rte_03619]`),
    `CompuMethod` physical-to-internal conversion (`[SWS_Rte_07038]`), closed-interval
    `DataConstraint` limits (`[SWS_Rte_05052]`), scalar `ValueSpecification` extraction,
    and bitfield mask metrics (`[SWS_Rte_07411]`/`[SWS_Rte_07412]`).
  * Added `ComponentModel` resolving `AtomicSoftwareComponentType` ports across all six
    interface kinds, `DataTypeMappingSet` mappings, used-type closure, `SymbolProps`
    remaps, enum/bitfield/range/invalid-value constants, mode groups, runnables, access
    points, exclusive areas, PIMs, CData, init values, app errors, and data handles.
* RTE contract-phase generators (`autosar.generator`):
  * Extended `TypeGenerator` for SWS_RTE Section 5.3.4: multi-dimensional arrays,
    `payloadAsPointerToArray`, arrays of struct/union/pointer, unions, nested members,
    qualified pointers, `SymbolProps.symbol`, `typeEmitter` includes and conflict
    checks, deduplication, forward-declared structs, C-typed PIMs, and
    `Rte_Cs_TransactionHandleType`.
  * Added `AppTypeGenerator` (`Rte_<SWC>_Type.h`, SWS_RTE Sections 5.3.6 & 5.5.3–5.5.6).
  * Added `DataHandleGenerator` (`Rte_DataHandleType.h`).
  * Added `AppHeaderGenerator` (`Rte_<SWC>.h`) supporting single- and multi-instantiation
    (`Rte_CDS_<SWC>`), `PortAPIOption` (`enableTakeAddress`, `indirectAPI`,
    `portArgValues`, `transformerErrorHandling`), `return_value_provision`,
    `RTE_RUNNABLEAPI_<rn>` scoping, multi-inclusion guards, and optional MemMap.
  * Added `MemMapGenerator` (`Rte_MemMap.h` / `<SWC>_MemMap.h` stubs) and
    `ContractPhaseGenerator` facade.
* XML additions (`autosar.xml`):
  * Added `BaseTypeEncoding` (`StrEnum`) for standardized `SwBaseType` encodings
    (`[TPS_SWCT_01845]`, with `UNSIGNED` alias for `"NONE"`).
  * Added `SwDataDefPropsConditional.invalid_value` (`<INVALID-VALUE>`).
  * Added `VariableAccess.return_value_provision` (`<RETURN-VALUE-PROVISION>`),
    `ApplicationDataType.ref()`, and `IncludedDataTypeSet` data-type references.
* Examples:
  * Replaced `examples/template` with `examples/demo_system`, featuring a full
    `Platform_Types` template model plus `arxml_export/` and `contract_phase/`
    (compilable ISO C99 SWCs + CMake) workflows.

### Changed

* Upgraded `cfile` dependency to `>=0.5.2` and refactored generators to use native
  multi-dimensional arrays, `volatile` pointers, `C.header_guard` / `C.extern_c_guard`,
  and function-like / multi-line `#define` macros (`write_type_header_str()` and
  `write_type_defs_str()` no longer append a trailing newline).
* `TypeGenerator` now conforms to `[SWS_Rte_07104]` and `[SWS_Rte_06711]`: `SwBaseType`
  no longer emits its own typedef, primitive `VALUE` `ImplementationDataType`s emit
  `typedef <nativeDeclaration> <symbol>;`, and missing `nativeDeclaration` raises
  `ModelValidationError`.

### Fixed

* Fixed enum conversion and multi-dimensional array extraction bugs in
  `ImplementationModel`.
* Fixed `AtomicSoftwareComponentType.__init__` not assigning `parent` on a
  constructor-supplied `SwcInternalBehavior`.

## [v0.5.8] - 2026-12-12

### Added

* Added package version attribute `autosar.__version__`.
* Added a `dev` extra for installing build, Flake8, Pylint, Pyright, and Twine.
* Constraint constructors and factories accept a single `ScaleConstraint` or a list via `scale_constrs=`.

### Changed

* Dropped support for Python 3.10; Python 3.11 or later is now required.
* Split `autosar.xml.element` into smaller modules while preserving existing public imports.
* Improved type annotations across `autosar.xml.element`, including inherited constructor and factory
  keywords, mixed-content inputs, package lookup results, optional fields, and reference types.
* Constructor keywords and attributes for plain XML `-REF` elements now consistently end in `_ref`.
  For example, use `reference_value_ref` instead of `reference_value` on `ReferenceValueSpecification`.
  XML tags and the names for other reference kinds are unchanged.
* Use `scale_constrs=` instead of `scale_constr=` in constraint constructors and factories.
  Use `ClientServerInterface.append_possible_error()` instead of `append_possible_errors()`
  to append a single application error.

### Fixed

* Optional Boolean constructor arguments reject strings and integers instead of coercing them with
  Python truthiness.
* Fixed `ModeTransition.parent` pointing to the transition itself instead of its containing
  `ModeDeclarationGroup`.
* `LimitObject.check_value` now raises `ValueError` when either constraint limit is unset,
  rather than failing during comparison.
* Fixed parameter access through interfaces with a single parameter in `RunnableEntity.create_port_access`.
* Fixed internal triggering points being added through the external-triggering-point API.
* Fixed reference generation for `ExclusiveAreaNestingOrder`.
* Fixed port builders discarding a supplied single com-spec and failing to handle named com-specs for
  interfaces with a single data element, operation, or mode group. Invalid com-spec inputs and missing
  port interfaces now raise explicit errors.
* Fixed required-port com-spec factories raising `TypeError` instead of reporting unknown data-element
  or operation names with `ValueError`.
* Fixed pass-through connector port ordering when the require-port is specified first. Connector
  creation now validates incompatible pass-through port directions and unresolved component/port references.
* Fixed `AdminData.used_languages` initialization from a single `Language` enum value.
* Fixed mixed-content XML round trips for long names, overview paragraphs, paragraphs, verbatim
  text, and unit display names. Supported inline elements and the text around them are preserved.
  The writer now emits the required `xml:space="preserve"` attribute on verbatim text.
* Fixed reference lookup for named port interface children, including nested client-server
  arguments. Mode groups and operation arguments now get parent links when created or read from XML.
* Fixed reference generation and lookup for application array and record elements and nested
  implementation data-type elements.
* Fixed XML round trips for introductions and annotations on identifiable elements. Multiple
  annotations are written under a single `ANNOTATIONS` element.
* The implementation model now rejects unattached XML types instead of caching them under the
  same key. It preserves the type emitter on aliases so the generator can omit non-RTE typedefs.
* `SwValues`, `ArrayValueSpecification`, `RecordValueSpecification`, `ApplicationRecordDataType`,
  and `Computation` now raise `ElementTypeError` rather than silently ignoring invalid constructor
  input. Their relevant append methods also use `ElementTypeError`.
* Corrected the type hints for `ValueGroup` labels, `CompuRational` coefficients, and
  `CompuScale` inverse values to match the inputs those constructors already accept.
* Unit display names keep a plain string as one text part. Multilingual documentation constructors
  consistently reject malformed `(Language, str)` tuples, and `EmphasisText` no longer advertises
  list input.

## [v0.5.7] - 2026-09-07

### Added

#### XML - Constant elements

* ApplicationRuleBasedValueSpecification | APPLICATION-RULE-BASED-VALUE-SPECIFICATION
* CompositeRuleBasedValueSpecification | COMPOSITE-RULE-BASED-VALUE-SPECIFICATION
* ConstantSpecificationMapping | CONSTANT-SPECIFICATION-MAPPING
* ConstantSpecificationMappingSet | CONSTANT-SPECIFICATION-MAPPING-SET | `collectable`
* NumericalOrText | NUMERICAL-OR-TEXT
* NumericalRuleBasedValueSpecification | NUMERICAL-RULE-BASED-VALUE-SPECIFICATION
* ReferenceValueSpecification | REFERENCE-VALUE-SPECIFICATION
* RuleArguments | RULE-ARGUMENTS
* RuleBasedAxisCont | RULE-BASED-AXIS-CONT
* RuleBasedValueCont | RULE-BASED-VALUE-CONT
* RuleBasedValueSpecification | RULE-BASED-VALUE-SPECIFICATION

#### XML - Service needs elements

* BswMgrNeeds | BSW-MGR-NEEDS
* ComMgrUserNeeds | COM-MGR-USER-NEEDS
* CryptoCertificateKeySlotNeeds | CRYPTO-CERTIFICATE-KEY-SLOT-NEEDS
* CryptoKeyManagementNeeds | CRYPTO-KEY-MANAGEMENT-NEEDS
* CryptoServiceJobNeeds | CRYPTO-SERVICE-JOB-NEEDS
* CryptoServiceNeeds | CRYPTO-SERVICE-NEEDS
* DevelopmentError | DEVELOPMENT-ERROR
* DiagEventDebounceCounterBased | DIAG-EVENT-DEBOUNCE-COUNTER-BASED
* DiagEventDebounceMonitorInternal | DIAG-EVENT-DEBOUNCE-MONITOR-INTERNAL
* DiagEventDebounceTimeBased | DIAG-EVENT-DEBOUNCE-TIME-BASED
* DiagnosticClearConditionNeeds | DIAGNOSTIC-CLEAR-CONDITION-NEEDS
* DiagnosticCommunicationManagerNeeds | DIAGNOSTIC-COMMUNICATION-MANAGER-NEEDS
* DiagnosticComponentNeeds | DIAGNOSTIC-COMPONENT-NEEDS
* DiagnosticControlNeeds | DIAGNOSTIC-CONTROL-NEEDS
* DiagnosticEnableConditionNeeds | DIAGNOSTIC-ENABLE-CONDITION-NEEDS
* DiagnosticEventInfoNeeds | DIAGNOSTIC-EVENT-INFO-NEEDS
* DiagnosticEventManagerNeeds | DIAGNOSTIC-EVENT-MANAGER-NEEDS
* DiagnosticEventNeeds | DIAGNOSTIC-EVENT-NEEDS
* DiagnosticGenericUdsNeeds | DIAGNOSTIC-GENERIC-UDS-NEEDS
* DiagnosticIndicatorNeeds | DIAGNOSTIC-INDICATOR-NEEDS
* DiagnosticIoControlNeeds | DIAGNOSTIC-IO-CONTROL-NEEDS
* DiagnosticOperationCycleNeeds | DIAGNOSTIC-OPERATION-CYCLE-NEEDS
* DiagnosticRequestFileTransferNeeds | DIAGNOSTIC-REQUEST-FILE-TRANSFER-NEEDS
* DiagnosticResponseOnEventNeeds | DIAGNOSTIC-RESPONSE-ON-EVENT-NEEDS
* DiagnosticRoutineNeeds | DIAGNOSTIC-ROUTINE-NEEDS
* DiagnosticStorageConditionNeeds | DIAGNOSTIC-STORAGE-CONDITION-NEEDS
* DiagnosticUploadDownloadNeeds | DIAGNOSTIC-UPLOAD-DOWNLOAD-NEEDS
* DiagnosticValueNeeds | DIAGNOSTIC-VALUE-NEEDS
* DiagnosticsCommunicationSecurityNeeds | DIAGNOSTICS-COMMUNICATION-SECURITY-NEEDS
* DltUserNeeds | DLT-USER-NEEDS
* DoIpActivationLineNeeds | DO-IP-ACTIVATION-LINE-NEEDS
* DoIpGidNeeds | DO-IP-GID-NEEDS
* DoIpGidSynchronizationNeeds | DO-IP-GID-SYNCHRONIZATION-NEEDS
* DoIpPowerModeStatusNeeds | DO-IP-POWER-MODE-STATUS-NEEDS
* DoIpRoutingActivationAuthenticationNeeds | DO-IP-ROUTING-ACTIVATION-AUTHENTICATION-NEEDS
* DoIpRoutingActivationConfirmationNeeds | DO-IP-ROUTING-ACTIVATION-CONFIRMATION-NEEDS
* DtcStatusChangeNotificationNeeds | DTC-STATUS-CHANGE-NOTIFICATION-NEEDS
* EcuStateMgrUserNeeds | ECU-STATE-MGR-USER-NEEDS
* ErrorTracerNeeds | ERROR-TRACER-NEEDS
* FunctionInhibitionAvailabilityNeeds | FUNCTION-INHIBITION-AVAILABILITY-NEEDS
* FunctionInhibitionNeeds | FUNCTION-INHIBITION-NEEDS
* FurtherActionByteNeeds | FURTHER-ACTION-BYTE-NEEDS
* GlobalSupervisionNeeds | GLOBAL-SUPERVISION-NEEDS
* HardwareTestNeeds | HARDWARE-TEST-NEEDS
* IdsMgrCustomTimestampNeeds | IDS-MGR-CUSTOM-TIMESTAMP-NEEDS
* IdsMgrNeeds | IDS-MGR-NEEDS
* IndicatorStatusNeeds | INDICATOR-STATUS-NEEDS
* J1939DcmDm19Support | J-1939-DCM-DM-19-SUPPORT
* J1939RmIncomingRequestServiceNeeds | J-1939-RM-INCOMING-REQUEST-SERVICE-NEEDS
* J1939RmOutgoingRequestServiceNeeds | J-1939-RM-OUTGOING-REQUEST-SERVICE-NEEDS
* NvBlockNeeds | NV-BLOCK-NEEDS
* ObdControlServiceNeeds | OBD-CONTROL-SERVICE-NEEDS
* ObdInfoServiceNeeds | OBD-INFO-SERVICE-NEEDS
* ObdMonitorServiceNeeds | OBD-MONITOR-SERVICE-NEEDS
* ObdPidServiceNeeds | OBD-PID-SERVICE-NEEDS
* ObdRatioDenominatorNeeds | OBD-RATIO-DENOMINATOR-NEEDS
* ObdRatioServiceNeeds | OBD-RATIO-SERVICE-NEEDS
* PossibleErrorReaction | POSSIBLE-ERROR-REACTION
* RuntimeError | RUNTIME-ERROR
* SecureOnBoardCommunicationNeeds | SECURE-ON-BOARD-COMMUNICATION-NEEDS
* SupervisedEntityCheckpointNeeds | SUPERVISED-ENTITY-CHECKPOINT-NEEDS
* SupervisedEntityCheckpointNeedsRefConditional | SUPERVISED-ENTITY-CHECKPOINT-NEEDS-REF-CONDITIONAL
* SupervisedEntityNeeds | SUPERVISED-ENTITY-NEEDS
* SyncTimeBaseMgrUserNeeds | SYNC-TIME-BASE-MGR-USER-NEEDS
* TransientFault | TRANSIENT-FAULT
* VendorSpecificServiceNeeds | VENDOR-SPECIFIC-SERVICE-NEEDS
* V2xDataManagerNeeds | V-2-X-DATA-MANAGER-NEEDS
* V2xFacUserNeeds | V-2-X-FAC-USER-NEEDS
* V2xMUserNeeds | V-2-X-M-USER-NEEDS
* WarningIndicatorRequestedBitNeeds | WARNING-INDICATOR-REQUESTED-BIT-NEEDS

#### XML - SWC internal behavior elements

* ExclusiveAreaNestingOrder | EXCLUSIVE-AREA-NESTING-ORDER
* IncludedDataTypeSet | INCLUDED-DATA-TYPE-SET
* IncludedModeDeclarationGroupSet | INCLUDED-MODE-DECLARATION-GROUP-SET
* InstantiationDataDefProps | INSTANTIATION-DATA-DEF-PROPS
* OsTaskExecutionEvent | OS-TASK-EXECUTION-EVENT
* PerInstanceMemory | PER-INSTANCE-MEMORY
* RoleBasedDataAssignment | ROLE-BASED-DATA-ASSIGNMENT
* RoleBasedDataTypeAssignment | ROLE-BASED-DATA-TYPE-ASSIGNMENT
* RoleBasedPortAssignment | ROLE-BASED-PORT-ASSIGNMENT
* SwcExclusiveAreaPolicy | SWC-EXCLUSIVE-AREA-POLICY
* SwcServiceDependency | SWC-SERVICE-DEPENDENCY
* SymbolicNameProps | SYMBOLIC-NAME-PROPS

#### Developer Utilities (`dev_utils`)

* Added a new collection of scripts for repo developers

### Changed

* Harmonized docstrings across `element.py`, `reader.py`, and `writer.py`

#### Properly implemented XML Elements

* SwValues
  - Added support for `VF` and `VTF`

## [v0.5.6] - 2026-08-17

### Added

#### XML - Common Structure Elements

* Date | DATE
* DocRevision | DOC-REVISION
* MultidimensionalTime | MULTIDIMENSIONAL-TIME
* Modification | MODIFICATION
* RevisionLabelString | REVISION-LABEL-STRING
* SpecialDataElement | SD
* SpecialDataGroup | SDG
* SpecialDataValue | SDF
* Trigger | TRIGGER

#### XML - Port interface elements

* TriggerInterface | TRIGGER-INTERFACE | `collectable`

#### XML - Software component Elements

* ComplexDeviceDriverSwComponentType | COMPLEX-DEVICE-DRIVER-SW-COMPONENT-TYPE | `collectable`
* EcuAbstractionSwComponentType | ECU-ABSTRACTION-SW-COMPONENT-TYPE | `collectable`
* NvBlockSwComponentType | NV-BLOCK-SW-COMPONENT-TYPE | `collectable`
* SensorActuatorSwComponentType | SENSOR-ACTUATOR-SW-COMPONENT-TYPE | `collectable`
* ServiceSwComponentType | SERVICE-SW-COMPONENT-TYPE | `collectable`
* ServiceProxySwComponentType | SERVICE-PROXY-SW-COMPONENT-TYPE | `collectable`

#### Trigger interface support

The `SwcInternalBehavior` class has new methods for creating trigger events:

* `create_external_trigger_event`
* `create_internal_trigger_event`

The `RunnableEntity` class has a new method for adding internal trigger points:

* `create_internal_triggering_point`

For external trigger points, the existing method `create_port_access` has been updated to
support trigger ports.

### Changed

#### Properly implemented XML Elements

* AdminData | ADMIN-DATA
  - AdminData class should now be fully supported.
  - AdminData can now be added to any element that supports it.
  - Calling `AdminData(gid=..., content=....)` adds a convenient way to create AdminData objects.
* DataTypeMappingSet | DATA-TYPE-MAPPING-SET
  - ModeRequestTypeMap are now supported.

#### Other changes

* Spelling corrections in method names.
  - For example, `append_mode_declatation` is now `append_mode_declaration`.
* Added support for signed integer types in the template demo project.

### Fixed

* Fixed incorrect usage `ifdef __cplusplus` in the RTE code generator.


## [v0.5.5] - 2025-06-23

### Added

#### XML - Software component elements

RModeGroupInAtomicSwcInstanceRef | R-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF
ROperationInAtomicSwcInstanceRef | R-OPERATION-IN-ATOMIC-SWC-INSTANCE-REF

#### XML - SWC internal behavior elements

* AsynchronousServerCallPoint | ASYNCHRONOUS-SERVER-CALL-POINT
* AsynchronousServerCallResultPoint | ASYNCHRONOUS-SERVER-CALL-RESULT-POINT
* AutosarParameterRef | AUTOSAR-PARAMETER-REF
* CommunicationBufferLocking | COMMUNICATION-BUFFER-LOCKING
* ExclusiveArea | EXCLUSIVE-AREA
* ExternalTriggeringPoint | EXTERNAL-TRIGGERING-POINT
* ExternalTriggeringPointIdent | EXTERNAL-TRIGGERING-POINT-IDENT
* InternalTriggeringPoint | INTERNAL-TRIGGERING-POINT
* ModeAccessPoint | MODE-ACCESS-POINT
* ModeAccessPointIdent | MODE-ACCESS-POINT-IDENT
* ModeSwitchPoint | MODE-SWITCH-POINT
* ParameterAccess | PARAMETER-ACCESS
* ParameterInAtomicSwcTypeInstanceRef | PARAMETER-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
* PortApiOption | PORT-API-OPTION
* PortDefinedArgumentValue | PORT-DEFINED-ARGUMENT-VALUE
* RunnableEntityArgument | RUNNABLE-ENTITY-ARGUMENT
* SynchronousServerCallPoint | SYNCHRONOUS-SERVER-CALL-POINT
* WaitPoint | WAIT-POINT

### Changed

* RunnableEntity supports new sub-elements
  * ARGUMENTS
  * ASYNCHRONOUS-SERVER-CALL-RESULT-POINTS
  * CAN-BE-INVOKED-CONCURRENTLY
  * DATA-READ-ACCESSS
  * DATA-RECEIVE-POINT-BY-ARGUMENTS
  * DATA-RECEIVE-POINT-BY-VALUES
  * DATA-SEND-POINTS
  * DATA-WRITE-ACCESSS
  * EXTERNAL-TRIGGERING-POINTS
  * INTERNAL-TRIGGERING-POINTS
  * MODE-ACCESS-POINTS
  * MODE-SWITCH-POINTS
  * PARAMETER-ACCESSS
  * READ-LOCAL-VARIABLES
  * SERVER-CALL-POINTS
  * SYMBOL
  * WAIT-POINTS
  * WRITTEN-LOCAL-VARIABLES
- InternalBehavior support new sub-elements:
  * DATA-TYPE-MAPPING-REFS
  * EXCLUSIVE-AREAS
- SwcInternalBehavior supports new sub-elements:
  * PORT-API-OPTIONS

## [v0.5.4] - 2024-10-28

### Added

#### XML - Software component elements

* PModeGroupInAtomicSwcInstanceRef | P-MODE-GROUP-IN-ATOMIC-SWC-INSTANCE-REF
* POperationInAtomicSwcInstanceRef | P-OPERATION-IN-ATOMIC-SWC-INSTANCE-REF
* PTriggerInAtomicSwcTypeInstanceRef | P-TRIGGER-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
* RModeInAtomicSwcInstanceRef | R-MODE-IN-ATOMIC-SWC-INSTANCE-REF
* RTriggerInAtomicSwcInstanceRef | R-TRIGGER-IN-ATOMIC-SWC-INSTANCE-REF
* RVariableInAtomicSwcInstanceRef | R-VARIABLE-IN-ATOMIC-SWC-INSTANCE-REF

#### XML - SWC internal behavior elements

* AsynchronousServerCallReturnsEvent | ASYNCHRONOUS-SERVER-CALL-RETURNS-EVENT
* BackgroundEvent | BACKGROUND-EVENT
* DataReceivedEvent | DATA-RECEIVED-EVENT
* DataReceiveErrorEvent | DATA-RECEIVE-ERROR-EVENT
* DataSendCompletedEvent | DATA-SEND-COMPLETED-EVENT
* DataWriteCompletedEvent | DATA-WRITE-COMPLETED-EVENT
* ExclusiveAreaRefConditional | EXCLUSIVE-AREA-REF-CONDITIONAL
* ExecutableEntityActivationReason | EXECUTABLE-ENTITY-ACTIVATION-REASON
* ExternalTriggerOccurredEvent | EXTERNAL-TRIGGER-OCCURRED-EVENT
* InitEvent | INIT-EVENT
* InternalTriggerOccurredEvent | INTERNAL-TRIGGER-OCCURRED-EVENT
* ModeSwitchedAckEvent | MODE-SWITCHED-ACK-EVENT
* OperationInvokedEvent | OPERATION-INVOKED-EVENT
* RunnableEntity | RUNNABLE-ENTITY
* SwcInternalBehavior | SWC-INTERNAL-BEHAVIOR (Partly implemented)
  * events
  * runnables
* SwcModeManagerErrorEvent | SWC-MODE-MANAGER-ERROR-EVENT
* SwcModeSwitchEvent | SWC-MODE-SWITCH-EVENT
* TimingEvent | TIMING-EVENT
* TransformerHardErrorEvent | TRANSFORMER-HARD-ERROR-EVENT

#### XML - Reference elements

* AbstractProvidedPortPrototypeRef
* AbstractRequiredPortPrototypeRef
* AsynchronousServerCallResultPointRef
* ExclusiveAreaNestingOrderRef
* ExclusiveAreaRef
* InternalTriggeringPointRef
* ModeSwitchPointRef
* RunnableEntityRef
* SwcImplementationRef
* SwcInternalBehaviorRef
* TriggerRef
* VariableAccessRef

### Fixed

* Fixed parsing error on elements containing `ADMIN-DATA`.

### Changed

* Reader class attempts to resume parsing at next element if an error occurs.
  * To stop parsing on first error, give the option `stop_on_error=True` to method `Reader.read_file`.

## [v0.5.3] - 2024-03-31

### Fixed

* Fixed bug in Reader class for property `QUEUED-RECEIVER-COM-SPEC/QUEUE-LENGTH`

### Added

#### XML - Common structure elements

* DataFilter | DATA-FILTER

#### XML - System template elements

* E2EProfileCompatibilityProps | E-2-E-PROFILE-COMPATIBILITY-PROPS | `collectable`
* EndToEndTransformationComSpecProps | END-TO-END-TRANSFORMATION-COM-SPEC-PROPS

#### XML - Software component elements

* ApplicationSoftwareComponentType | APPLICATION-SW-COMPONENT-TYPE | `collectable`
* CompositionSwComponentType | COMPOSITION-SW-COMPONENT-TYPE | `collectable`
* SwComponentPrototype | SW-COMPONENT-PROTOTYPE
* PortInCompositionTypeInstanceRef | Merge of P-PORT-IN-COMPOSITION-INSTANCE-REF, R-PORT-IN-COMPOSITION-INSTANCE-REF
* AssemblySwConnector | ASSEMBLY-SW-CONNECTOR
* DelegationSwConnector | DELEGATION-SW-CONNECTOR
* PassThroughSwConnector | PASS-THROUGH-SW-CONNECTOR
* ClientComSpec | CLIENT-COM-SPEC
* ModeSwitchedAckRequest | MODE-SWITCHED-ACK-REQUEST
* ModeSwitchReceiverComSpec | MODE-SWITCH-RECEIVER-COM-SPEC
* ModeSwitchSenderComSpec | MODE-SWITCH-SENDER-COM-SPEC
* NonqueuedReceiverComSpec | NONQUEUED-RECEIVER-COM-SPEC
* NonqueuedSenderComSpec | NONQUEUED-SENDER-COM-SPEC
* NvProvideComSpec | NV-PROVIDE-COM-SPEC
* NvRequireComSpec | NV-REQUIRE-COM-SPEC
* ParameterProvideComSpec | PARAMETER-PROVIDE-COM-SPEC
* ParameterRequireComSpec | PARAMETER-REQUIRE-COM-SPEC
* QueuedReceiverComSpec | QUEUED-RECEIVER-COM-SPEC
* QueuedSenderComSpec | QUEUED-SENDER-COM-SPEC
* ReceptionComSpecProps | RECEPTION-COM-SPEC-PROPS
* ServerComSpec | SERVER-COM-SPEC
* TransmissionAcknowledgementRequest | TRANSMISSION-ACKNOWLEDGEMENT-REQUEST
* TransmissionComSpecProps | TRANSMISSION-COM-SPEC-PROPS
* ProvidePortPrototype | P-PORT-PROTOTYPE
* RequirePortPrototype | R-PORT-PROTOTYPE
* PRPortPrototype | PR-PORT-PROTOTYPE

#### XML - SWC internal behavior elements

* ArVariableInImplementationDataInstanceRef | AR-VARIABLE-IN-IMPLEMENTATION-DATA-INSTANCE-REF
* AutosarVariableRef | AUTOSAR-VARIABLE-REF
* VariableAccess | VARIABLE-ACCESS
* VariableInAtomicSWCTypeInstanceRef | VARIABLE-IN-ATOMIC-SWC-TYPE-INSTANCE-REF
* SwcImplementation | SWC-IMPLEMENTATION

#### XML - Reference elements

* ApplicationCompositeElementDataPrototypeRef
* AutosarDataPrototypeRef
* ClientServerOperationRef
* E2EProfileCompatibilityPropsRef
* ModeDeclarationGroupPrototypeRef
* ParameterDataPrototypeRef
* PortPrototypeRef
* SwComponentTypeRef
* SwComponentPrototypeRef

#### Workspace class

New methods:

* create_package_map
* add_element
* find_element
* get_package
* create_document_mapping

### Changed

* The method `Workspace.make_packages` should not be called directly anymore.
  Use `Workspace.create_package_map` instead.

## [v0.5.2] - 2024-02-11

### Added

#### Workspace

* Various improvements to template classes
* Support project config files

#### XML - Data type elements

* ArgumentDataPrototype | ARGUMENT-DATA-PROTOTYPE
* ParameterDataPrototype | PARAMETER-DATA-PROTOTYPE
* VariableDataPrototype | VARIABLE-DATA-PROTOTYPE

#### XML -  Mode declaration elements

* ModeDeclarationGroup | MODE-DECLARATION-GROUP | `collectable`
* ModeDeclaration | MODE-DECLARATION
* ModeDeclarationGroupPrototype | MODE-DECLARATION-GROUP-PROTOTYPE
* ModeErrorBehavior | MODE-ERROR-BEHAVIOR
* ModeTransition | MODE-TRANSITION

#### XML Port interface elements

* ClientServerInterface | CLIENT-SERVER-INTERFACE | `collectable`
* ModeSwitchInterface | MODE-SWITCH-INTERFACE |  `collectable`
* NvDataInterface | NV-DATA-INTERFACE | `collectable`
* ParameterInterface | PARAMETER-INTERFACE | `collectable`
* SenderReceiverInterface | SENDER-RECEIVER-INTERFACE | `collectable`
* ApplicationError | APPLICATION-ERROR
* ClientServerOperation | CLIENT-SERVER-OPERATION
* InvalidationPolicy | INVALIDATION-POLICY

#### XML - Reference elements

* ApplicationErrorRef
* ModeDeclarationGroupRef
* ModeDeclarationRef
* VariableDataPrototypeRef

## [v0.5.1] - 2023-11-09

### Added

* Value checker for positive integers

#### XML - Data type elements

* ValueList | VALUE-LIST

#### XML - Calibration elements

* SwValueCont | SW-VALUE-CONT
* SwAxisCont | SW-AXIS-CONT
* SwValues | SW-VALUES
* ValueGroup | VALUE-GROUP

#### XML - Constant and Value specification elements

* ConstantSpecification | CONSTANT-SPECIFICATION | `collectable`
* ApplicationValueSpecification | APPLICATION-VALUE-SPECIFICATION
* ArrayValueSpecification | ARRAY-VALUE-SPECIFICATION
* ConstantReference | CONSTANT-REFERENCE
* NotAvailableValueSpecification | NOT-AVAILABLE-VALUE-SPECIFICATION
* NumericalValueSpecification | NUMERICAL-VALUE-SPECIFICATION
* RecordValueSpecification | RECORD-VALUE-SPECIFICATION
* TextValueSpecification | TEXT-VALUE-SPECIFICATION

#### XML - Reference elements

* ConstantRef (different class from ConstantReference)

## [v0.5.0] - 2023-10-27

### Added

#### XML - Documentation elements

* DocumentationBlock | DOCUMENTATION-BLOCK
* EmphasisText | EMPHASIS-TEXT
* MultilanguageLongName | MULTILANGUAGE-LONG-NAME
* MultiLanguageOverviewParagraph | MULTI-LANGUAGE-OVERVIEW-PARAGRAPH
* MultiLanguageParagraph | MULTI-LANGUAGE-PARAGRAPH
* MultiLanguageVerbatim | MULTI-LANGUAGE-VERBATIM
* Subscript | SUPSCRIPT (This not a typo)
* Superscript | SUPSCRIPT
* TechnicalTerm | TT

#### XML - Data type elements

* ApplicationArrayDataType | APPLICATION-ARRAY-DATA-TYPE | `collectable`
* ApplicationPrimitiveDataType |  APPLICATION-PRIMITIVE-DATA-TYPE |  `collectable`
* ApplicationRecordDataType |  APPLICATION-RECORD-DATA-TYPE |  `collectable`
* DataTypeMappingSet | DATA-TYPE-MAPPING-SET | `collectable`
* ImplementationDataType |  IMPLEMENTATION-DATA-TYPE |  `collectable`
* SwBaseType |  SW-BASE-TYPE |  `collectable`
* ApplicationArrayElement |  APPLICATION-ARRAY-ELEMENT
* ApplicationRecordElement |  APPLICATION-RECORD-ELEMENT
* AutosarDataType |  AUTOSAR-DATA-TYPE
* DataTypeMap |  DATA-TYPE-MAP
* ImplementationDataTypeElement |  IMPLEMENTATION-DATA-TYPE-ELEMENT
* SwBitRepresentation | SW-BIT-REPRESENTATION
* SwDataDefProps | SW-DATA-DEF-PROPS
* SwDataDefPropsConditional | SW-DATA-DEF-PROPS-CONDITIONAL + SW-DATA-DEF-PROPS-CONTENT
* SwPointerTargetProps | SW-POINTER-TARGET-PROPS
* SwTextProps | SW-TEXT-PROPS
* SymbolProps | SYMBOL-PROPS

#### XML - Unit elements

* Unit | UNIT | `collectable`

#### XML - Computation and constraint elements

* CompuMethod |  COMPU-METHOD |  `collectable`
* DataConstraint |  DATA-CONSTR |  `collectable`
* CompuConst |  COMPU-CONST
* CompuRational |  COMPU-RATIONAL-COEFFS
* CompuScale |  COMPU-SCALE
* Computation |  COMPU
* DataConstraintRule |  DATA-CONSTR-RULE
* InternalConstraint |  INTERNAL-CONSTRS
* PhysicalConstraint |  PHYS-CONSTRS
* ScaleConstraint |  SCALE-CONSTR

#### XML - Reference elements

These elements exist in Python only. They are returned as objects when calling
the `ref` method on various XML elements.

Only a handful of XML element classes have their corresponding `ref` method implemented (will be fixed later).

* ApplicationDataTypeRef
* AutosarDataTypeRef
* CompuMethodRef
* DataConstraintRef
* FunctionPtrSignatureRef
* ImplementationDataTypeRef
* IndexDataTypeRef
* PhysicalDimensionRef
* SwAddrMethodRef
* SwBaseTypeRef
* UnitRef

#### Implementation Model - Elements

* ArrayType
* BaseType
* PointerType
* RecordType
* RefType
* ScalarType

#### RTE Data Type Generator

* ArrayType
* BaseType
* RecordType
* RefType
* ScalarType
