"""
AUTOSAR Software Component resolved model (ComponentModel).

Resolves an AtomicSoftwareComponentType and its SwcInternalBehavior into a validated,
cfile-free intermediate representation suitable for both RTE contract-phase header
generation (autosar.generator) and downstream tools such as py-apx.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.model.element as rte_element
from autosar.model.exception import ModelValidationError
from autosar.model.implementation import ImplementationModel
from autosar.model.value_evaluator import (
    ResolvedCompuMethod,
    evaluate_value,
    extract_bitfield_metrics,
    extract_closed_limits,
    extract_scalar_value,
    find_compu_method_for_type,
    find_data_constraint_for_type,
    get_literal_suffix,
    is_valid_c_identifier,
    resolve_compu_method,
)

_DataTypeMappingRef = str | ar_element.BaseRef | ar_element.DataTypeMappingSet

_ENUM_COMPU_CATEGORIES = {
    "TEXTTABLE",
    "SCALE_LINEAR_AND_TEXTTABLE",
    "SCALE_RATIONAL_AND_TEXTTABLE",
    "BITFIELD_TEXTTABLE",
}


@dataclass(frozen=True)
class EnumLiteral:
    """Resolved enumeration constant ([SWS_Rte_03810])."""

    name: str
    value: int | float
    suffix: str
    prefix: str = ""

    @property
    def macro_name(self) -> str:
        """Full C macro identifier including optional literal prefix."""
        return f"{self.prefix}{self.name}"


@dataclass(frozen=True)
class BitfieldConstant:
    """Resolved bitfield mask/position/length constants ([SWS_Rte_07410]..[SWS_Rte_07412])."""

    label: str
    mask: int
    start_bit: int | None
    bit_length: int | None
    prefix: str = ""

    @property
    def mask_macro_name(self) -> str:
        """Bitfield mask macro name (<prefix><label>_BflMask)."""
        return f"{self.prefix}{self.label}_BflMask"

    @property
    def start_macro_name(self) -> str:
        """Bitfield start position macro name (<prefix><label>_BflPn)."""
        return f"{self.prefix}{self.label}_BflPn"

    @property
    def length_macro_name(self) -> str:
        """Bitfield length macro name (<prefix><label>_BflLn)."""
        return f"{self.prefix}{self.label}_BflLn"


@dataclass(frozen=True)
class RangeConstant:
    """Resolved range lower/upper limit constants ([SWS_Rte_05052])."""

    type_name: str
    lower_limit: int | float | None
    upper_limit: int | float | None
    suffix: str
    prefix: str = ""

    @property
    def lower_macro_name(self) -> str:
        """Lower limit macro name (<prefix><DataType>_LowerLimit)."""
        return f"{self.prefix}{self.type_name}_LowerLimit"

    @property
    def upper_macro_name(self) -> str:
        """Upper limit macro name (<prefix><DataType>_UpperLimit)."""
        return f"{self.prefix}{self.type_name}_UpperLimit"


@dataclass(frozen=True)
class InvalidValueConstant:
    """Resolved invalid value constant ([SWS_Rte_08403], [SWS_Rte_08416])."""

    type_name: str
    value: int | float
    suffix: str
    prefix: str = ""

    @property
    def macro_name(self) -> str:
        """Invalid value macro name (InvalidValue_<prefix><DataType>)."""
        return f"InvalidValue_{self.prefix}{self.type_name}"


@dataclass(frozen=True)
class ModeLiteral:
    """Single mode literal in a ModeDeclarationGroup ([SWS_Rte_02568], [SWS_Rte_03859])."""

    group_name: str
    mode_name: str
    value: int
    prefix: str = ""

    @property
    def macro_name(self) -> str:
        """Mode macro name (RTE_MODE_<prefix><Group>_<Mode>)."""
        return f"RTE_MODE_{self.prefix}{self.group_name}_{self.mode_name}"


@dataclass
class ResolvedModeGroup:
    """Resolved ModeDeclarationGroup for an SWC ([SWS_Rte_02659], [SWS_Rte_03858])."""

    name: str
    category: str
    modes: list[ModeLiteral]
    transition_value: int
    initial_mode: str | None = None
    impl_type: rte_element.ImplementationType | None = None
    prefix: str = ""

    @property
    def transition_macro_name(self) -> str:
        """Transition macro name (RTE_TRANSITION_<prefix><Group>)."""
        return f"RTE_TRANSITION_{self.prefix}{self.name}"

    @property
    def type_guard_name(self) -> str:
        """Mode type guard macro name (RTE_MODETYPE_<prefix><Group>)."""
        return f"RTE_MODETYPE_{self.prefix}{self.name}"

    @property
    def c_type_name(self) -> str:
        """Mode typedef name (Rte_ModeType_<prefix><Group>, [SWS_Rte_02567])."""
        return f"Rte_ModeType_{self.prefix}{self.name}"


@dataclass(frozen=True)
class SymbolRemap:
    """Component-local typedef/symbol remap ([SWS_Rte_06718])."""

    short_name: str
    symbol_name: str


@dataclass(frozen=True)
class OptionalMemberMacro:
    """Availability bitfield macro metadata for an optional struct member ([SWS_Rte_03617], [SWS_Rte_03618])."""

    struct_name: str
    member_name: str
    position: int


@dataclass
class ResolvedDataElement:  # pylint: disable=too-many-instance-attributes
    """Resolved VariableDataPrototype or ParameterDataPrototype on a port."""

    name: str
    impl_type: rte_element.ImplementationType
    app_type: ar_element.ApplicationDataType | None = None
    init_value: Any = None
    is_queued: bool = False
    queue_length: int | None = None
    sw_impl_policy: ar_enum.SwImplPolicy | None = None
    enable_update: bool = False
    handle_data_status: bool = False
    has_transmission_ack: bool = False
    has_invalidation: bool = False


@dataclass
class ResolvedArgument:
    """Resolved ClientServerOperation argument."""

    name: str
    direction: ar_enum.ArgumentDirection
    impl_type: rte_element.ImplementationType
    app_type: ar_element.ApplicationDataType | None = None


@dataclass
class ResolvedOperation:
    """Resolved ClientServerOperation on a client-server port."""

    name: str
    arguments: list[ResolvedArgument] = field(default_factory=list)
    possible_errors: list[tuple[str, int]] = field(default_factory=list)


@dataclass
class ResolvedPortArgValue:
    """Resolved PortDefinedArgumentValue on a PortApiOption ([SWS_Rte_01362])."""

    impl_type: rte_element.ImplementationType
    value: Any = None


@dataclass
class ResolvedPort:  # pylint: disable=too-many-instance-attributes
    """Resolved port on an AtomicSoftwareComponentType."""

    name: str
    direction: str  # "PROVIDE", "REQUIRE", or "PROVIDE_REQUIRE"
    interface_name: str
    interface_kind: str  # "SENDER_RECEIVER", "CLIENT_SERVER", "MODE_SWITCH", "PARAMETER", "NV_DATA", "TRIGGER"
    data_elements: list[ResolvedDataElement] = field(default_factory=list)
    operations: list[ResolvedOperation] = field(default_factory=list)
    mode_group: ResolvedModeGroup | None = None
    mode_group_prototype_name: str | None = None
    has_mode_switched_ack: bool = False
    triggers: list[str] = field(default_factory=list)
    enable_take_address: bool = False
    indirect_api: bool = False
    transformer_error_handling: bool = False
    port_arg_values: list[ResolvedPortArgValue] = field(default_factory=list)


@dataclass(frozen=True)
class ResolvedInitValue:
    """Resolved scalar init value macro for Rte_<SWC>.h ([SWS_Rte_05078])."""

    port_name: str
    data_element_name: str
    value: int | float
    suffix: str
    is_boolean: bool = False

    @property
    def macro_name(self) -> str:
        """Init value macro name (Rte_InitValue_<Port>_<DE>)."""
        return f"Rte_InitValue_{self.port_name}_{self.data_element_name}"


@dataclass(frozen=True)
class ResolvedApplicationError:
    """Resolved Client-Server ApplicationError macro ([SWS_Rte_02575], [SWS_Rte_02576])."""

    interface_name: str
    error_name: str
    error_code: int

    @property
    def macro_name(self) -> str:
        """Application error macro name (RTE_E_<Interface>_<Error>)."""
        return f"RTE_E_{self.interface_name}_{self.error_name}"


@dataclass
class ResolvedPim:
    """Resolved PerInstanceMemory (AR-typed or C-typed) ([SWS_Rte_01299], [SWS_Rte_03782])."""

    name: str
    is_ar_typed: bool
    impl_type: rte_element.ImplementationType | None = None
    c_type_name: str | None = None
    c_rte_type_name: str | None = None


@dataclass
class ResolvedCData:
    """Resolved component calibration parameter (shared, per-instance, or constant memory)."""

    name: str
    impl_type: rte_element.ImplementationType
    app_type: ar_element.ApplicationDataType | None = None
    kind: str = "SHARED"  # "SHARED", "PER_INSTANCE", or "CONSTANT"
    init_value: Any = None


@dataclass
class ResolvedIrv:
    """Resolved Inter-Runnable Variable (implicit or explicit)."""

    name: str
    impl_type: rte_element.ImplementationType
    app_type: ar_element.ApplicationDataType | None = None
    is_implicit: bool = False
    init_value: Any = None


@dataclass
class ResolvedVariableAccess:  # pylint: disable=too-many-instance-attributes
    """Resolved runnable data access point on a S/R or NV port."""

    access_kind: str  # "READ", "DREAD", "RECEIVE", "WRITE", "SEND", "IREAD", "IWRITE"
    port_name: str
    data_element_name: str
    impl_type: rte_element.ImplementationType
    is_queued: bool = False
    enable_update: bool = False
    has_invalidation: bool = False
    has_status: bool = False
    has_feedback: bool = False
    no_return_value: bool = False


@dataclass
class ResolvedServerCall:
    """Resolved runnable Client-Server call point (sync or async)."""

    port_name: str
    operation_name: str
    operation: ResolvedOperation
    is_async: bool = False
    has_result_point: bool = False
    no_return_value: bool = False


@dataclass
class ResolvedModeAccess:
    """Resolved runnable ModeSwitch access or switch point."""

    access_kind: str  # "MODE" or "SWITCH"
    port_name: str
    mode_group_prototype_name: str
    mode_group: ResolvedModeGroup
    has_ack: bool = False
    no_return_value: bool = False


@dataclass
class ResolvedParamAccess:
    """Resolved runnable parameter access (port or local CData)."""

    port_name: str | None
    param_name: str
    impl_type: rte_element.ImplementationType
    is_local: bool = False


@dataclass
class ResolvedIrvAccess:
    """Resolved runnable IRV access."""

    irv_name: str
    impl_type: rte_element.ImplementationType
    is_implicit: bool
    direction: str  # "READ" or "WRITE"


@dataclass(frozen=True)
class ResolvedTriggerAccess:
    """Resolved runnable external triggering point."""

    port_name: str
    trigger_name: str


@dataclass(frozen=True)
class ResolvedDisabledMode:
    """Resolved mode disabling condition (DISABLED-MODE-IREF) on an RTE event."""

    port_name: str
    mode_group_prototype_name: str
    mode_name: str
    mode_group: ResolvedModeGroup | None = None


@dataclass(frozen=True)
class ResolvedInitEvent:
    """Resolved InitEvent triggering a runnable during SWC initialization."""

    name: str
    runnable_name: str
    runnable_symbol: str


@dataclass(frozen=True)
class ResolvedTimingEvent:
    """Resolved periodic TimingEvent triggering a runnable."""

    name: str
    runnable_name: str
    runnable_symbol: str
    period: float
    offset: float = 0.0
    disabled_modes: tuple[ResolvedDisabledMode, ...] = ()


@dataclass(frozen=True)
class ResolvedDataReceivedEvent:
    """Resolved DataReceivedEvent triggering a runnable on require S/R data arrival."""

    name: str
    runnable_name: str
    runnable_symbol: str
    port_name: str
    data_element_name: str
    disabled_modes: tuple[ResolvedDisabledMode, ...] = ()


@dataclass(frozen=True)
class ResolvedModeSwitchEvent:  # pylint: disable=too-many-instance-attributes
    """Resolved SwcModeSwitchEvent triggering a runnable on mode entry, exit, or transition."""

    name: str
    runnable_name: str
    runnable_symbol: str
    port_name: str
    mode_group_prototype_name: str
    mode_group: ResolvedModeGroup
    activation: ar_enum.ModeActivationKind
    mode_name: str
    target_mode_name: str | None = None
    disabled_modes: tuple[ResolvedDisabledMode, ...] = ()


@dataclass(frozen=True)
class ResolvedOperationInvokedEvent:
    """Resolved OperationInvokedEvent binding a server runnable to a Client-Server operation."""

    name: str
    runnable_name: str
    runnable_symbol: str
    port_name: str
    operation_name: str


@dataclass(frozen=True)
class ResolvedExternalTriggerEvent:
    """Resolved ExternalTriggerOccurredEvent triggering a runnable from a require trigger port."""

    name: str
    runnable_name: str
    runnable_symbol: str
    port_name: str
    trigger_name: str
    disabled_modes: tuple[ResolvedDisabledMode, ...] = ()


ResolvedRteEvent = (
    ResolvedInitEvent
    | ResolvedTimingEvent
    | ResolvedDataReceivedEvent
    | ResolvedModeSwitchEvent
    | ResolvedOperationInvokedEvent
    | ResolvedExternalTriggerEvent
)


@dataclass
class ResolvedRunnable:  # pylint: disable=too-many-instance-attributes
    """Resolved RunnableEntity and all of its RTE API access points."""

    name: str
    symbol: str
    can_be_invoked_concurrently: bool = False
    server_operation: ResolvedOperation | None = None
    server_port_name: str | None = None
    sw_addr_method: str | None = None
    data_accesses: list[ResolvedVariableAccess] = field(default_factory=list)
    server_calls: list[ResolvedServerCall] = field(default_factory=list)
    mode_accesses: list[ResolvedModeAccess] = field(default_factory=list)
    param_accesses: list[ResolvedParamAccess] = field(default_factory=list)
    irv_accesses: list[ResolvedIrvAccess] = field(default_factory=list)
    exclusive_areas: list[str] = field(default_factory=list)
    triggers: list[ResolvedTriggerAccess] = field(default_factory=list)


def _get_first_cond(
    sw_data_def_props: ar_element.SwDataDefProps | None,
) -> ar_element.SwDataDefPropsConditional | None:
    if sw_data_def_props is not None and len(sw_data_def_props) > 0:
        return sw_data_def_props[0]
    return None


def _check_not_c_enum_qualifier(
    sw_data_def_props: ar_element.SwDataDefProps | None,
    context_name: str,
) -> None:
    """Reject additionalNativeTypeQualifier == 'enum' per [SWS_Rte_03862]."""
    cond = _get_first_cond(sw_data_def_props)
    if cond is not None and cond.additional_native_type_qualifier == "enum":
        raise ModelValidationError(
            f"DataPrototype '{context_name}' uses forbidden additionalNativeTypeQualifier='enum' ([SWS_Rte_03862])"
        )


def _derive_enum_literal_name(scale: ar_element.CompuScale, compu_name: str) -> str:
    """Derive CompuScale symbolic literal name per [SWS_Rte_03810] and validate [SWS_Rte_03851]."""
    if scale.symbol and is_valid_c_identifier(scale.symbol):
        return scale.symbol
    if isinstance(scale.content, ar_element.CompuConst) and isinstance(scale.content.value, str):
        if is_valid_c_identifier(scale.content.value):
            return scale.content.value
    if scale.label and is_valid_c_identifier(scale.label):
        return scale.label
    raise ModelValidationError(
        f"CompuMethod '{compu_name}' contains a point-range CompuScale without a valid C identifier "
        f"(symbol, VT, or shortLabel) ([SWS_Rte_03851])"
    )


class ComponentModel:  # pylint: disable=too-many-instance-attributes
    """
    Resolved contract-phase semantic model for an AtomicSoftwareComponentType.
    """

    def __init__(
        self,
        workspace: Workspace,
        swc: ar_element.AtomicSoftwareComponentType,
        impl_model: ImplementationModel | None = None,
        data_type_mapping_refs: _DataTypeMappingRef | Sequence[_DataTypeMappingRef] | None = None,
    ) -> None:
        self.workspace = workspace
        self.xml_swc = swc
        self.impl_model = impl_model if impl_model is not None else ImplementationModel(workspace)
        self.name = swc.name
        self.symbol_name: str = (
            swc.symbol_props.symbol
            if swc.symbol_props is not None and swc.symbol_props.symbol
            else swc.name
        )
        self.internal_behavior = swc.internal_behavior
        self.supports_multiple_instantiation = bool(
            self.internal_behavior is not None and self.internal_behavior.supports_multiple_instantiation
        )
        if data_type_mapping_refs is None:
            self._extra_data_type_mapping_refs: tuple[_DataTypeMappingRef, ...] = ()
        elif isinstance(data_type_mapping_refs, (str, ar_element.BaseRef, ar_element.DataTypeMappingSet)):
            self._extra_data_type_mapping_refs = (data_type_mapping_refs,)
        else:
            self._extra_data_type_mapping_refs = tuple(data_type_mapping_refs)

        # Mapping tables resolved from DataTypeMappingSets
        self.app_to_impl_map: dict[str, str] = {}
        self.mode_to_impl_map: dict[str, str] = {}

        # Resolved SWC interface & type artifacts
        self.ports: list[ResolvedPort] = []
        self.used_impl_types: dict[str, rte_element.ImplementationType] = {}
        self.used_app_types: dict[str, ar_element.ApplicationDataType] = {}
        self.type_prefixes: dict[str, list[str]] = {}  # xml_ref -> ordered list of literal prefixes

        # Artifacts for Rte_<SWC>_Type.h (Section 5.3.6 / 5.5.3–5.5.6)
        self.symbol_remaps: list[SymbolRemap] = []
        self.enum_literals: list[EnumLiteral] = []
        self.bitfield_constants: list[BitfieldConstant] = []
        self.range_constants: list[RangeConstant] = []
        self.impl_range_constants: list[RangeConstant] = []
        self.invalid_value_constants: list[InvalidValueConstant] = []
        self.mode_groups: list[ResolvedModeGroup] = []
        self.optional_member_macros: list[OptionalMemberMacro] = []

        # Artifacts for Rte_DataHandleType.h and Rte_<SWC>.h (Section 5.3.3 / 5.3.5)
        self.init_values: list[ResolvedInitValue] = []
        self.application_errors: list[ResolvedApplicationError] = []
        self.pims: list[ResolvedPim] = []
        self.cdata_params: list[ResolvedCData] = []
        self.irvs: list[ResolvedIrv] = []
        self.exclusive_areas: list[str] = []
        self.runnables: list[ResolvedRunnable] = []
        self.events: list[ResolvedRteEvent] = []
        self.mode_switch_events: list[ResolvedModeSwitchEvent] = []
        self.implicit_data_handles: list[tuple[rte_element.ImplementationType, bool]] = []

        self._resolve()

    @classmethod
    def from_xml(
        cls,
        workspace: Workspace,
        swc: ar_element.AtomicSoftwareComponentType,
        impl_model: ImplementationModel | None = None,
        data_type_mapping_refs: _DataTypeMappingRef | Sequence[_DataTypeMappingRef] | None = None,
    ) -> "ComponentModel":
        """Build and validate a ComponentModel from an XML AtomicSoftwareComponentType."""
        return cls(workspace, swc, impl_model, data_type_mapping_refs=data_type_mapping_refs)

    def find_compu_method(
        self,
        impl_type: rte_element.ImplementationType | None,
        app_type: ar_element.ApplicationDataType | None = None,
    ) -> ar_element.CompuMethod | None:
        """Look up the XML :class:`~autosar.xml.element.CompuMethod` associated with a data type."""
        return find_compu_method_for_type(self.workspace, impl_type, app_type)

    def find_data_constraint(
        self,
        impl_type: rte_element.ImplementationType | None,
        app_type: ar_element.ApplicationDataType | None = None,
    ) -> ar_element.DataConstraint | None:
        """Look up the XML :class:`~autosar.xml.element.DataConstraint` associated with a data type."""
        return find_data_constraint_for_type(self.workspace, impl_type, app_type)

    def get_type_compu_method(
        self,
        impl_type: rte_element.ImplementationType | None,
        app_type: ar_element.ApplicationDataType | None = None,
        *,
        max_denominator: int = 1_000_000,
    ) -> ResolvedCompuMethod | None:
        """Resolve a data type's :class:`~autosar.xml.element.CompuMethod` into scaling, value-table,
        and unit metadata."""
        compu_method = self.find_compu_method(impl_type, app_type)
        if compu_method is None:
            return None
        return resolve_compu_method(compu_method, self.workspace, max_denominator=max_denominator)

    def get_type_limits(
        self,
        impl_type: rte_element.ImplementationType | None,
        app_type: ar_element.ApplicationDataType | None = None,
    ) -> tuple[int | float | None, int | float | None]:
        """Extract closed internal ``(lower_limit, upper_limit)`` bounds from a data type's DataConstraint."""
        data_constr = self.find_data_constraint(impl_type, app_type)
        if data_constr is None:
            return None, None
        compu = self.find_compu_method(impl_type, app_type)
        return extract_closed_limits(data_constr, compu, impl_type)

    def evaluate_init_value(self, data_element: ResolvedDataElement) -> Any:
        """Recursively evaluate a port data element's ``init_value`` into native Python values."""
        return evaluate_value(
            data_element.init_value,
            self.workspace,
            impl_type=data_element.impl_type,
            app_type=data_element.app_type,
        )

    def _resolve(self) -> None:
        self._load_data_type_mappings()
        self._resolve_ports()
        self._resolve_port_api_options()
        self._resolve_internal_behavior_data()
        self._resolve_runnables()
        self._resolve_events()
        self._extract_symbol_remaps()
        self._extract_compu_and_range_constants()
        self._extract_optional_member_macros()
        self._extract_init_values_and_errors()
        self._extract_implicit_data_handles()

    def _resolve_port_api_options(self) -> None:
        ib = self.internal_behavior
        if ib is None:
            return
        for opt in ib.port_api_option.values():
            port = self._find_port(opt.port_ref)
            if port is None:
                continue
            if opt.enable_take_address:
                port.enable_take_address = True
            if opt.indirect_api:
                port.indirect_api = True
            if opt.error_handling == ar_enum.DataTransformationErrorHandling.TRANSFORMER_ERROR_HANDLING:
                port.transformer_error_handling = True
            for pdav in opt.port_arg_values:
                if pdav.value_type is not None:
                    impl_type, _ = self._resolve_autosar_data_type(
                        pdav.value_type, f"{port.name}.PortDefinedArgumentValue"
                    )
                    port.port_arg_values.append(ResolvedPortArgValue(impl_type=impl_type, value=pdav.value))

    def _apply_data_type_mapping_set(self, mapping_set: ar_element.DataTypeMappingSet) -> None:
        for dt_map in mapping_set.data_type_maps:
            if dt_map.appl_data_type_ref is not None and dt_map.impl_data_type_ref is not None:
                self.app_to_impl_map[str(dt_map.appl_data_type_ref)] = str(dt_map.impl_data_type_ref)
        for mode_map in mapping_set.mode_request_type_maps:
            if mode_map.mode_group_ref is not None and mode_map.implementation_data_type_ref is not None:
                self.mode_to_impl_map[str(mode_map.mode_group_ref)] = str(mode_map.implementation_data_type_ref)

    def _load_data_type_mappings(self) -> None:
        sources: list[_DataTypeMappingRef] = []
        if self.internal_behavior is not None:
            sources.extend(self.internal_behavior.data_type_mapping)
        sources.extend(self._extra_data_type_mapping_refs)

        for source in sources:
            if isinstance(source, ar_element.DataTypeMappingSet):
                mapping_set: Any = source
            else:
                mapping_set = self.workspace.find(str(source))
            if not isinstance(mapping_set, ar_element.DataTypeMappingSet):
                raise ModelValidationError(f"Invalid DataTypeMappingSet reference: '{source}'")
            self._apply_data_type_mapping_set(mapping_set)

    def _record_type_prefix(self, xml_ref: str, prefix: str) -> None:
        prefixes = self.type_prefixes.setdefault(xml_ref, [])
        if prefix not in prefixes:
            prefixes.append(prefix)

    def _register_used_impl_type(self, impl_type: rte_element.ImplementationType, prefix: str = "") -> None:
        self.used_impl_types[impl_type.ref] = impl_type
        self._record_type_prefix(impl_type.ref, prefix)

        # Propagate usage to referenced/nested types per [SWS_Rte_08802] without propagating prefix.
        if isinstance(impl_type, rte_element.RefType):
            if impl_type.impl_type.ref not in self.used_impl_types:
                self._register_used_impl_type(impl_type.impl_type, prefix="")
        elif isinstance(impl_type, rte_element.ArrayType):
            self._register_inline_used_types(impl_type.element_type)
        elif isinstance(impl_type, (rte_element.RecordType, rte_element.UnionType)):
            for member in impl_type.sub_elements:
                self._register_inline_used_types(member.data_type)
        elif isinstance(impl_type, rte_element.PointerType):
            if isinstance(impl_type.target_type, rte_element.ImplementationType):
                if impl_type.target_type.ref not in self.used_impl_types:
                    self._register_used_impl_type(impl_type.target_type, prefix="")

    def _register_inline_used_types(self, elem_type: rte_element.ImplementationType | None) -> None:
        if elem_type is None:
            return
        if isinstance(elem_type, rte_element.RefType):
            if elem_type.impl_type.ref not in self.used_impl_types:
                self._register_used_impl_type(elem_type.impl_type, prefix="")
        elif isinstance(elem_type, rte_element.ArrayType):
            self._register_inline_used_types(elem_type.element_type)
        elif isinstance(elem_type, (rte_element.RecordType, rte_element.UnionType)):
            for member in elem_type.sub_elements:
                self._register_inline_used_types(member.data_type)
        elif isinstance(elem_type, rte_element.PointerType):
            if isinstance(elem_type.target_type, rte_element.ImplementationType):
                if elem_type.target_type.ref not in self.used_impl_types:
                    self._register_used_impl_type(elem_type.target_type, prefix="")

    def _resolve_autosar_data_type(
        self,
        type_ref: ar_element.BaseRef | str | None,
        context_name: str,
        prefix: str = "",
    ) -> tuple[rte_element.ImplementationType, ar_element.ApplicationDataType | None]:
        """Resolve an AutosarDataType reference into (ImplementationType, optional ApplicationDataType)."""
        if type_ref is None:
            raise ModelValidationError(f"Missing type_ref on '{context_name}'")
        xml_type = self.workspace.find(str(type_ref))
        if xml_type is None:
            raise ModelValidationError(f"Unresolved type reference '{type_ref}' on '{context_name}'")

        if isinstance(xml_type, ar_element.ImplementationDataType):
            impl_type: rte_element.ImplementationType = self.impl_model.create_from_element(xml_type)
            self._register_used_impl_type(impl_type, prefix=prefix)
            return impl_type, None

        if isinstance(xml_type, ar_element.ApplicationDataType):
            app_ref = str(xml_type.ref()) if xml_type.ref() is not None else str(type_ref)
            self.used_app_types[app_ref] = xml_type
            self._record_type_prefix(app_ref, prefix)

            impl_ref = self.app_to_impl_map.get(app_ref)
            if impl_ref is None:
                raise ModelValidationError(
                    f"ApplicationDataType '{xml_type.name}' used by '{context_name}' is not mapped to an "
                    f"ImplementationDataType via DataTypeMappingSet ([SWS_Rte_07028])"
                )
            impl_type = self.impl_model.create_from_ref(impl_ref)
            if not isinstance(impl_type, rte_element.ImplementationType):
                raise ModelValidationError(
                    f"DataTypeMap for '{xml_type.name}' does not reference an ImplementationDataType: '{impl_ref}'"
                )
            # Per [SWS_Rte_03810] note: IncludedDataTypeSet.literalPrefix does not propagate via DataTypeMap.
            self._register_used_impl_type(impl_type, prefix="")

            # Walk nested ApplicationCompositeDataType sub-types per [SWS_Rte_08802].
            if isinstance(xml_type, ar_element.ApplicationRecordDataType):
                for rec_elem in xml_type.elements:
                    if rec_elem.type_ref is not None:
                        self._register_used_app_sub_type(rec_elem.type_ref)
            elif isinstance(xml_type, ar_element.ApplicationArrayDataType):
                if xml_type.element is not None and xml_type.element.type_ref is not None:
                    self._register_used_app_sub_type(xml_type.element.type_ref)

            return impl_type, xml_type

        raise ModelValidationError(f"Unsupported data type '{type(xml_type).__name__}' on '{context_name}'")

    def _register_used_app_sub_type(self, type_ref: ar_element.BaseRef) -> None:
        xml_type = self.workspace.find(str(type_ref))
        if not isinstance(xml_type, ar_element.ApplicationDataType):
            return
        app_ref = str(xml_type.ref()) if xml_type.ref() is not None else str(type_ref)
        if app_ref in self.used_app_types:
            return
        self.used_app_types[app_ref] = xml_type
        self._record_type_prefix(app_ref, "")
        impl_ref = self.app_to_impl_map.get(app_ref)
        if impl_ref is not None:
            impl_type = self.impl_model.create_from_ref(impl_ref)
            if isinstance(impl_type, rte_element.ImplementationType):
                self._register_used_impl_type(impl_type, prefix="")
        if isinstance(xml_type, ar_element.ApplicationRecordDataType):
            for rec_elem in xml_type.elements:
                if rec_elem.type_ref is not None:
                    self._register_used_app_sub_type(rec_elem.type_ref)
        elif isinstance(xml_type, ar_element.ApplicationArrayDataType):
            if xml_type.element is not None and xml_type.element.type_ref is not None:
                self._register_used_app_sub_type(xml_type.element.type_ref)

    def _resolve_ports(self) -> None:
        for port in self.xml_swc.ports:
            if isinstance(port, ar_element.ProvidePortPrototype):
                direction = "PROVIDE"
                com_specs: list[Any] = list(port.com_spec)
            elif isinstance(port, ar_element.RequirePortPrototype):
                direction = "REQUIRE"
                com_specs = list(port.com_spec)
            elif isinstance(port, ar_element.PRPortPrototype):
                direction = "PROVIDE_REQUIRE"
                com_specs = list(port.provided_com_spec) + list(port.required_com_spec)
            else:
                continue

            if port.port_interface_ref is None:
                raise ModelValidationError(f"Port '{port.name}' is missing port_interface_ref")
            iface = self.workspace.find(str(port.port_interface_ref))
            if iface is None:
                raise ModelValidationError(
                    f"Port '{port.name}' references missing PortInterface '{port.port_interface_ref}'"
                )

            if isinstance(iface, (ar_element.SenderReceiverInterface, ar_element.NvDataInterface)):
                kind = "SENDER_RECEIVER" if isinstance(iface, ar_element.SenderReceiverInterface) else "NV_DATA"
                inv_policies = (
                    iface.invalidation_policies
                    if isinstance(iface, ar_element.SenderReceiverInterface)
                    else []
                )
                resolved_elems = self._resolve_data_elements(port.name, iface.data_elements, com_specs, inv_policies)
                self.ports.append(ResolvedPort(port.name, direction, iface.name, kind, data_elements=resolved_elems))
            elif isinstance(iface, ar_element.ParameterInterface):
                resolved_params = self._resolve_data_elements(port.name, iface.parameters, com_specs, [])
                self.ports.append(
                    ResolvedPort(port.name, direction, iface.name, "PARAMETER", data_elements=resolved_params)
                )
            elif isinstance(iface, ar_element.ClientServerInterface):
                resolved_ops = self._resolve_operations(port.name, iface)
                self.ports.append(
                    ResolvedPort(port.name, direction, iface.name, "CLIENT_SERVER", operations=resolved_ops)
                )
            elif isinstance(iface, ar_element.ModeSwitchInterface):
                resolved_mg: ResolvedModeGroup | None = None
                mg_proto_name: str | None = None
                if iface.mode_group is not None and iface.mode_group.type_ref is not None:
                    mg_proto_name = iface.mode_group.name
                    resolved_mg = self._resolve_mode_group_ref(iface.mode_group.type_ref, prefix="")
                has_mode_ack = any(
                    isinstance(spec, ar_element.ModeSwitchSenderComSpec) and spec.mode_switched_ack is not None
                    for spec in com_specs
                )
                self.ports.append(
                    ResolvedPort(
                        port.name,
                        direction,
                        iface.name,
                        "MODE_SWITCH",
                        mode_group=resolved_mg,
                        mode_group_prototype_name=mg_proto_name,
                        has_mode_switched_ack=has_mode_ack,
                    )
                )
            elif isinstance(iface, ar_element.TriggerInterface):
                trigger_names = [t.name for t in iface.triggers]
                self.ports.append(
                    ResolvedPort(port.name, direction, iface.name, "TRIGGER", triggers=trigger_names)
                )

    def _resolve_data_elements(  # pylint: disable=too-many-locals
        self,
        port_name: str,
        prototypes: list[ar_element.VariableDataPrototype] | list[ar_element.ParameterDataPrototype],
        com_specs: list[Any],
        invalidation_policies: list[ar_element.InvalidationPolicy],
    ) -> list[ResolvedDataElement]:
        result: list[ResolvedDataElement] = []
        for proto in prototypes:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{port_name}.{proto.name}")
            impl_type, app_type = self._resolve_autosar_data_type(proto.type_ref, f"{port_name}.{proto.name}")
            cond = _get_first_cond(proto.sw_data_def_props)
            sw_policy = cond.impl_policy if cond is not None else None
            is_queued = sw_policy == ar_enum.SwImplPolicy.QUEUED
            queue_length: int | None = None
            init_value = proto.init_value
            enable_update = False
            handle_data_status = False
            has_tx_ack = False
            proto_ref = str(proto.ref()) if proto.ref() is not None else None
            for spec in com_specs:
                spec_target = getattr(spec, "data_element_ref", None) or getattr(spec, "parameter_ref", None)
                if spec_target is not None and proto_ref is not None and str(spec_target) != proto_ref:
                    continue
                if hasattr(spec, "init_value") and spec.init_value is not None:
                    init_value = spec.init_value
                if hasattr(spec, "queue_length") and spec.queue_length is not None:
                    is_queued = True
                    queue_length = spec.queue_length
                if getattr(spec, "enable_update", False):
                    enable_update = True
                if getattr(spec, "handle_data_status", False):
                    handle_data_status = True
                if getattr(spec, "transmission_acknowledge", None) is not None:
                    has_tx_ack = True
            has_invalidation = any(
                (pol.data_element_ref is None or proto_ref is None or str(pol.data_element_ref) == proto_ref)
                and pol.handle_invalid != ar_enum.HandleInvalid.DONT_INVALIDATE
                for pol in invalidation_policies
            )
            result.append(
                ResolvedDataElement(
                    name=proto.name,
                    impl_type=impl_type,
                    app_type=app_type,
                    init_value=init_value,
                    is_queued=is_queued,
                    queue_length=queue_length,
                    sw_impl_policy=sw_policy,
                    enable_update=enable_update,
                    handle_data_status=handle_data_status,
                    has_transmission_ack=has_tx_ack,
                    has_invalidation=has_invalidation,
                )
            )
        return result

    def _resolve_operations(
        self,
        port_name: str,
        iface: ar_element.ClientServerInterface,
    ) -> list[ResolvedOperation]:
        result: list[ResolvedOperation] = []
        for op in iface.operations:
            args: list[ResolvedArgument] = []
            for arg in op.arguments:
                _check_not_c_enum_qualifier(arg.sw_data_def_props, f"{port_name}.{op.name}.{arg.name}")
                impl_type, app_type = self._resolve_autosar_data_type(
                    arg.type_ref, f"{port_name}.{op.name}.{arg.name}"
                )
                direction = arg.direction if arg.direction is not None else ar_enum.ArgumentDirection.IN
                args.append(ResolvedArgument(arg.name, direction, impl_type, app_type))
            errors: list[tuple[str, int]] = []
            for err_ref in op.possible_error_refs:
                err_obj = self.workspace.find(str(err_ref))
                if isinstance(err_obj, ar_element.ApplicationError) and err_obj.error_code is not None:
                    errors.append((err_obj.name, err_obj.error_code))
            result.append(ResolvedOperation(op.name, arguments=args, possible_errors=errors))
        return result

    def _resolve_internal_behavior_data(self) -> None:
        ib = self.internal_behavior
        if ib is None:
            return

        for proto in ib.ar_typed_per_instance_memory:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
            impl_type, _ = self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")
            self.pims.append(ResolvedPim(name=proto.name, is_ar_typed=True, impl_type=impl_type))

        for proto in ib.explicit_inter_runnable_variable:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
            impl_type, app_type = self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")
            self.irvs.append(
                ResolvedIrv(proto.name, impl_type, app_type, is_implicit=False, init_value=proto.init_value)
            )

        for proto in ib.implicit_inter_runnable_variable:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
            impl_type, app_type = self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")
            self.irvs.append(
                ResolvedIrv(proto.name, impl_type, app_type, is_implicit=True, init_value=proto.init_value)
            )

        for kind, params in (
            ("PER_INSTANCE", ib.per_instance_parameter),
            ("SHARED", ib.shared_parameter),
            ("CONSTANT", ib.constant_memory),
        ):
            for proto in params:
                _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
                impl_type, app_type = self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")
                self.cdata_params.append(
                    ResolvedCData(proto.name, impl_type, app_type, kind=kind, init_value=proto.init_value)
                )

        for proto in ib.static_memory:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
            self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")

        # Register C-typed PerInstanceMemory entries ([SWS_Rte_07133], [SWS_Rte_03782])
        for pim in ib.per_instance_memory:
            if pim.type and pim.type_definition:
                pim_ref = str(pim.ref()) if pim.ref() is not None else ""
                pim_model = self.impl_model.add_pim_type(
                    self.symbol_name, pim.type, pim.type_definition, xml_ref=pim_ref
                )
                self.pims.append(
                    ResolvedPim(
                        name=pim.name,
                        is_ar_typed=False,
                        c_type_name=pim.type,
                        c_rte_type_name=pim_model.rte_type_name,
                    )
                )

        # Exclusive areas
        for ea in ib.exclusive_area:
            if ea.name not in self.exclusive_areas:
                self.exclusive_areas.append(ea.name)

        # Resolve IncludedDataTypeSets with literal prefixes ([SWS_Rte_03810], [SWS_Rte_08401])
        for idts in ib.included_data_type_set:
            prefix = idts.literal_prefix or ""
            for dt_ref in idts.data_type:
                self._resolve_autosar_data_type(dt_ref, f"{self.name}.IncludedDataTypeSet", prefix=prefix)

        # Resolve IncludedModeDeclarationGroupSets with prefixes ([SWS_Rte_02659], [SWS_Rte_03858])
        for imdgs in ib.included_mode_declaration_group_set:
            prefix = imdgs.prefix or ""
            for mg_ref in imdgs.mode_declaration_group:
                self._resolve_mode_group_ref(mg_ref, prefix=prefix)

    def _resolve_mode_group_ref(
        self,
        mg_ref: ar_element.BaseRef | str,
        prefix: str = "",
    ) -> ResolvedModeGroup:
        group = self.workspace.find(str(mg_ref))
        if not isinstance(group, ar_element.ModeDeclarationGroup):
            raise ModelValidationError(f"Unresolved ModeDeclarationGroup reference: '{mg_ref}'")

        category = group.category or "ALPHABETIC_ORDER"
        modes: list[ModeLiteral] = []
        if category == "EXPLICIT_ORDER":
            for decl in group.mode_declarations:
                if decl.value is None:
                    raise ModelValidationError(
                        f"ModeDeclaration '{decl.name}' in EXPLICIT_ORDER group '{group.name}' is missing value"
                    )
                modes.append(ModeLiteral(group.name, decl.name, decl.value, prefix=prefix))
            if group.on_transition_value is None:
                raise ModelValidationError(
                    f"EXPLICIT_ORDER ModeDeclarationGroup '{group.name}' is missing on_transition_value "
                    f"([SWS_Rte_03858])"
                )
            transition_value = group.on_transition_value
        else:
            sorted_decls = sorted(group.mode_declarations, key=lambda d: d.name)
            for idx, decl in enumerate(sorted_decls):
                modes.append(ModeLiteral(group.name, decl.name, idx, prefix=prefix))
            transition_value = len(sorted_decls)

        initial_mode: str | None = None
        if group.initial_mode_ref is not None:
            init_obj = self.workspace.find(str(group.initial_mode_ref))
            if init_obj is None:
                init_obj = group.find(str(group.initial_mode_ref))
            if isinstance(init_obj, ar_element.ModeDeclaration):
                initial_mode = init_obj.name

        impl_type: rte_element.ImplementationType | None = None
        group_ref_str = str(group.ref()) if group.ref() is not None else str(mg_ref)
        mapped_impl_ref = self.mode_to_impl_map.get(group_ref_str)
        if mapped_impl_ref is not None:
            resolved_impl = self.impl_model.create_from_ref(mapped_impl_ref)
            if isinstance(resolved_impl, rte_element.ImplementationType):
                impl_type = resolved_impl
                self._register_used_impl_type(impl_type, prefix="")

        resolved = ResolvedModeGroup(
            name=group.name,
            category=category,
            modes=modes,
            transition_value=transition_value,
            initial_mode=initial_mode,
            impl_type=impl_type,
            prefix=prefix,
        )

        # Validate [SWS_Rte_07640] (reject conflicting mode groups with same name) and deduplicate.
        for existing in self.mode_groups:
            if existing.name == resolved.name and existing.prefix == resolved.prefix:
                existing_sig = (existing.transition_value, [(m.mode_name, m.value) for m in existing.modes])
                resolved_sig = (resolved.transition_value, [(m.mode_name, m.value) for m in resolved.modes])
                if existing_sig == resolved_sig:
                    return existing
                raise ModelValidationError(
                    f"Conflicting ModeDeclarationGroup definitions for '{group.name}' ([SWS_Rte_07640])"
                )
        self.mode_groups.append(resolved)
        return resolved

    def _extract_symbol_remaps(self) -> None:
        """Extract [SWS_Rte_06718] remappings and validate [SWS_Rte_06724]."""
        short_to_symbol: dict[str, str] = {}
        for impl_type in self.used_impl_types.values():
            existing = short_to_symbol.get(impl_type.name)
            if existing is not None and existing != impl_type.symbol_name:
                raise ModelValidationError(
                    f"Conflicting SymbolProps mapping for '{impl_type.name}': "
                    f"'{existing}' vs '{impl_type.symbol_name}' ([SWS_Rte_06724])"
                )
            short_to_symbol[impl_type.name] = impl_type.symbol_name
            if impl_type.symbol_name != impl_type.name:
                remap = SymbolRemap(impl_type.name, impl_type.symbol_name)
                if remap not in self.symbol_remaps:
                    self.symbol_remaps.append(remap)

    def _extract_compu_and_range_constants(self) -> None:
        """
        Extract enumeration literals ([SWS_Rte_03810]), bitfield macros ([SWS_Rte_07410..12]),
        range limits ([SWS_Rte_05052]), and invalid values ([SWS_Rte_08403]).
        """
        seen_enum_values: dict[str, tuple[int | float, str]] = {}
        seen_bitfields: set[tuple[str, str, int]] = set()
        seen_ranges: set[tuple[str, str]] = set()
        seen_impl_ranges: set[tuple[str, str]] = set()
        seen_invalids: set[tuple[str, str]] = set()

        # 1. From used ImplementationTypes (and their inline sub-elements)
        for impl_ref, impl_type in self.used_impl_types.items():
            prefixes = self.type_prefixes.get(impl_ref, [""])
            for prefix in prefixes:
                self._extract_compu_from_impl_type(impl_type, prefix, seen_enum_values, seen_bitfields)
            self._extract_impl_range_constants(impl_type, prefixes, seen_impl_ranges)
            if impl_type.invalid_value is not None:
                compu = self._lookup_compu_method(impl_type.compu_method_ref)
                inv_val = extract_scalar_value(impl_type.invalid_value, self.workspace, compu, impl_type)
                if inv_val is not None:
                    suffix = get_literal_suffix(impl_type)
                    for prefix in prefixes:
                        key = (prefix, impl_type.name)
                        if key not in seen_invalids:
                            seen_invalids.add(key)
                            self.invalid_value_constants.append(
                                InvalidValueConstant(impl_type.name, inv_val, suffix, prefix)
                            )

        # 2. From used ApplicationPrimitiveDataTypes
        for app_ref, app_type in self.used_app_types.items():
            if not isinstance(app_type, ar_element.ApplicationPrimitiveDataType):
                continue
            impl_ref = self.app_to_impl_map.get(app_ref)
            mapped_impl = self.used_impl_types.get(impl_ref) if impl_ref is not None else None
            cond = _get_first_cond(app_type.sw_data_def_props)
            compu_method = self._lookup_compu_method(cond.compu_method_ref if cond is not None else None)

            app_prefixes = list(self.type_prefixes.get(app_ref, [""]))
            for prefix in app_prefixes:
                if compu_method is not None:
                    self._collect_compu_constants(compu_method, mapped_impl, prefix, seen_enum_values, seen_bitfields)

            # [SWS_Rte_05052], [SWS_Rte_08402], [SWS_Rte_08416]: non-empty prefix may come from
            # either app_type or mapped impl_type via IncludedDataTypeSet.
            combined_prefixes = list(app_prefixes)
            if impl_ref is not None:
                for p in self.type_prefixes.get(impl_ref, []):
                    if p and p not in combined_prefixes:
                        combined_prefixes.append(p)
            data_constr = self._lookup_data_constraint(cond.data_constraint_ref if cond is not None else None)
            if data_constr is not None:
                lower, upper = extract_closed_limits(data_constr, compu_method, mapped_impl)
                if lower is not None or upper is not None:
                    suffix = get_literal_suffix(mapped_impl)
                    for prefix in combined_prefixes:
                        key = (prefix, app_type.name)
                        if key not in seen_ranges:
                            seen_ranges.add(key)
                            self.range_constants.append(RangeConstant(app_type.name, lower, upper, suffix, prefix))
            if cond is not None and cond.invalid_value is not None:
                inv_val = extract_scalar_value(cond.invalid_value, self.workspace, compu_method, mapped_impl)
                if inv_val is not None:
                    suffix = get_literal_suffix(mapped_impl)
                    for prefix in combined_prefixes:
                        key = (prefix, app_type.name)
                        if key not in seen_invalids:
                            seen_invalids.add(key)
                            self.invalid_value_constants.append(
                                InvalidValueConstant(app_type.name, inv_val, suffix, prefix)
                            )

    def _extract_compu_from_impl_type(
        self,
        impl_type: rte_element.ImplementationType,
        prefix: str,
        seen_enum_values: dict[str, tuple[int | float, str]],
        seen_bitfields: set[tuple[str, str, int]],
    ) -> None:
        is_rte_emitted = impl_type.type_emitter is None or impl_type.type_emitter.upper() == "RTE"
        if is_rte_emitted and impl_type.compu_method_ref is not None:
            compu = self._lookup_compu_method(impl_type.compu_method_ref)
            if compu is not None:
                self._collect_compu_constants(compu, impl_type, prefix, seen_enum_values, seen_bitfields)

        if isinstance(impl_type, (rte_element.RecordType, rte_element.UnionType)):
            for member in impl_type.sub_elements:
                if member.data_type is not None:
                    self._extract_compu_from_impl_type(member.data_type, "", seen_enum_values, seen_bitfields)
        elif isinstance(impl_type, rte_element.ArrayType) and impl_type.element_type is not None:
            self._extract_compu_from_impl_type(impl_type.element_type, "", seen_enum_values, seen_bitfields)

    def _extract_impl_range_constants(
        self,
        impl_type: rte_element.ImplementationType,
        prefixes: list[str],
        seen_impl_ranges: set[tuple[str, str]],
    ) -> None:
        if impl_type.data_constraint_ref is None:
            return
        if impl_type.type_emitter is not None and impl_type.type_emitter.upper() != "RTE":
            return
        data_constr = self._lookup_data_constraint(impl_type.data_constraint_ref)
        if data_constr is None:
            return
        compu = self._lookup_compu_method(impl_type.compu_method_ref)
        lower, upper = extract_closed_limits(data_constr, compu, impl_type)
        if lower is None and upper is None:
            return
        suffix = get_literal_suffix(impl_type)
        for prefix in prefixes:
            key = (prefix, impl_type.name)
            if key not in seen_impl_ranges:
                seen_impl_ranges.add(key)
                self.impl_range_constants.append(
                    RangeConstant(impl_type.name, lower, upper, suffix, prefix)
                )

    def _lookup_compu_method(self, ref: ar_element.BaseRef | str | None) -> ar_element.CompuMethod | None:
        if ref is None:
            return None
        obj = self.workspace.find(str(ref))
        return obj if isinstance(obj, ar_element.CompuMethod) else None

    def _lookup_data_constraint(self, ref: ar_element.BaseRef | str | None) -> ar_element.DataConstraint | None:
        if ref is None:
            return None
        obj = self.workspace.find(str(ref))
        return obj if isinstance(obj, ar_element.DataConstraint) else None

    def _collect_compu_constants(
        self,
        compu_method: ar_element.CompuMethod,
        impl_type: rte_element.ImplementationType | None,
        prefix: str,
        seen_enum_values: dict[str, tuple[int | float, str]],
        seen_bitfields: set[tuple[str, str, int]],
    ) -> None:
        if compu_method.category not in _ENUM_COMPU_CATEGORIES:
            return
        if compu_method.int_to_phys is None or not compu_method.int_to_phys.compu_scales:
            return

        suffix = get_literal_suffix(impl_type)
        local_names: set[str] = set()
        for scale in compu_method.int_to_phys.compu_scales:
            # Bitfield mask/position/length macros ([SWS_Rte_07410]..[SWS_Rte_07414])
            if (
                compu_method.category == "BITFIELD_TEXTTABLE"
                and scale.label
                and scale.mask is not None
            ):
                bfl_key = (prefix, scale.label, scale.mask)
                if bfl_key not in seen_bitfields:
                    seen_bitfields.add(bfl_key)
                    metrics = extract_bitfield_metrics(scale.mask)
                    start_bit = metrics[0] if metrics is not None else None
                    bit_length = metrics[1] if metrics is not None else None
                    self.bitfield_constants.append(
                        BitfieldConstant(scale.label, scale.mask, start_bit, bit_length, prefix)
                    )

            # Point-range enumeration literal ([SWS_Rte_03810])
            if not isinstance(scale.lower_limit, (int, float)):
                continue
            if scale.upper_limit is not None and scale.upper_limit != scale.lower_limit:
                continue

            lit_name = _derive_enum_literal_name(scale, compu_method.name)
            if lit_name in local_names:
                raise ModelValidationError(
                    f"Duplicate CompuScale symbolic name '{lit_name}' in CompuMethod '{compu_method.name}' "
                    f"([SWS_Rte_07175])"
                )
            local_names.add(lit_name)

            macro_name = f"{prefix}{lit_name}"
            existing = seen_enum_values.get(macro_name)
            if existing is not None:
                if existing[0] != scale.lower_limit:
                    raise ModelValidationError(
                        f"Conflicting enumeration literal '{macro_name}': "
                        f"{existing[0]} vs {scale.lower_limit} ([SWS_Rte_03813])"
                    )
                continue
            seen_enum_values[macro_name] = (scale.lower_limit, suffix)
            self.enum_literals.append(EnumLiteral(lit_name, scale.lower_limit, suffix, prefix))

    def _extract_optional_member_macros(self) -> None:
        """Extract [SWS_Rte_03617] / [SWS_Rte_03618] availability bitfield macros for optional struct members."""
        seen_structs: set[str] = set()
        for impl_type in self.used_impl_types.values():
            if not isinstance(impl_type, rte_element.RecordType):
                continue
            if impl_type.name in seen_structs:
                continue
            optional_members = [m for m in impl_type.sub_elements if m.is_optional and m.name is not None]
            if not optional_members:
                continue
            seen_structs.add(impl_type.name)
            for pos, member in enumerate(optional_members):
                assert member.name is not None
                self.optional_member_macros.append(
                    OptionalMemberMacro(struct_name=impl_type.name, member_name=member.name, position=pos)
                )

    def _resolve_ref_name(self, ref: ar_element.BaseRef | str) -> str:
        obj = self.workspace.find(str(ref))
        if isinstance(obj, ar_element.Referrable):
            return obj.name
        return str(ref).rsplit("/", 1)[-1]

    def _find_port(self, port_ref: ar_element.BaseRef | str | None) -> ResolvedPort | None:
        if port_ref is None:
            return None
        port_name = self._resolve_ref_name(port_ref)
        for port in self.ports:
            if port.name == port_name:
                return port
        return None

    def _resolve_var_access_target(
        self,
        var_access: ar_element.VariableAccess,
    ) -> tuple[ResolvedPort, ResolvedDataElement] | None:
        av = var_access.accessed_variable
        if av is None or av.ar_variable_iref is None:
            return None
        iref = av.ar_variable_iref
        port = self._find_port(iref.port_prototype_ref)
        if port is None:
            return None
        target_ref = iref.target_data_prototype_ref or iref.root_variable_data_prototype_ref
        if target_ref is None:
            return None
        de_name = self._resolve_ref_name(target_ref)
        for de in port.data_elements:
            if de.name == de_name:
                return port, de
        return None

    def _resolve_runnables(self) -> None:
        ib = self.internal_behavior
        if ib is None:
            return

        # Map runnable ref/name -> (port_name, server operation) when triggered by OperationInvokedEvent
        op_by_runnable: dict[str, tuple[str, ResolvedOperation]] = {}
        for event in ib.event:
            if isinstance(event, ar_element.OperationInvokedEvent):
                if event.start_on_event_ref is None or event.operation is None:
                    continue
                port = self._find_port(event.operation.context_port_ref)
                op_ref = event.operation.target_provided_operation_ref
                if port is None or op_ref is None:
                    continue
                op_name = self._resolve_ref_name(op_ref)
                for op in port.operations:
                    if op.name == op_name:
                        run_name = self._resolve_ref_name(event.start_on_event_ref)
                        op_by_runnable[run_name] = (port.name, op)
                        break

        # Index AsynchronousServerCallPoints by ref and name for AsynchronousServerCallResultPoint lookup
        async_cp_map: dict[str, tuple[str, str, ResolvedOperation]] = {}
        for runnable in ib.runnable:
            for scp in runnable.server_call_point:
                if isinstance(scp, ar_element.AsynchronousServerCallPoint) and scp.operation is not None:
                    resolved = self._resolve_server_op(scp.operation)
                    if resolved is not None:
                        if scp.ref() is not None:
                            async_cp_map[str(scp.ref())] = resolved
                        async_cp_map[scp.name] = resolved

        irv_by_name = {irv.name: irv for irv in self.irvs}
        cdata_by_name = {p.name: p for p in self.cdata_params}

        for runnable in ib.runnable:
            srv_entry = op_by_runnable.get(runnable.name)
            sadm = (
                self._resolve_ref_name(runnable.sw_addr_method_ref)
                if runnable.sw_addr_method_ref is not None
                else None
            )
            resolved_run = ResolvedRunnable(
                name=runnable.name,
                symbol=runnable.symbol or runnable.name,
                can_be_invoked_concurrently=bool(runnable.can_be_invoked_concurrently),
                server_operation=srv_entry[1] if srv_entry is not None else None,
                server_port_name=srv_entry[0] if srv_entry is not None else None,
                sw_addr_method=sadm,
            )
            self._populate_runnable_data_accesses(runnable, resolved_run)
            self._populate_runnable_server_calls(runnable, resolved_run, async_cp_map)
            self._populate_runnable_modes_and_triggers(runnable, resolved_run)
            self._populate_runnable_params_irvs_eas(runnable, resolved_run, irv_by_name, cdata_by_name)
            self.runnables.append(resolved_run)

    def _resolve_disabled_modes(
        self,
        disabled_modes: list[ar_element.RModeInAtomicSwcInstanceRef],
    ) -> tuple[ResolvedDisabledMode, ...]:
        result: list[ResolvedDisabledMode] = []
        for dm in disabled_modes:
            port = self._find_port(dm.context_port_ref)
            if port is None or dm.target_mode_declaration_ref is None:
                continue
            mg_proto = (
                self._resolve_ref_name(dm.context_mode_declaration_group_prototype_ref)
                if dm.context_mode_declaration_group_prototype_ref is not None
                else (port.mode_group_prototype_name or "")
            )
            mode_name = self._resolve_ref_name(dm.target_mode_declaration_ref)
            result.append(ResolvedDisabledMode(port.name, mg_proto, mode_name, port.mode_group))
        return tuple(result)

    def _resolve_events(self) -> None:  # pylint: disable=too-many-branches,too-many-locals
        ib = self.internal_behavior
        if ib is None:
            return
        run_by_name = {r.name: r for r in self.runnables}
        for event in ib.event:
            if event.start_on_event_ref is None:
                continue
            run_name = self._resolve_ref_name(event.start_on_event_ref)
            runnable = run_by_name.get(run_name)
            run_symbol = runnable.symbol if runnable is not None else run_name
            disabled = self._resolve_disabled_modes(event.disabled_modes)

            if isinstance(event, ar_element.InitEvent):
                self.events.append(ResolvedInitEvent(event.name, run_name, run_symbol))
            elif isinstance(event, ar_element.TimingEvent):
                period = float(event.period) if event.period is not None else 0.0
                offset = float(event.offset) if event.offset is not None else 0.0
                self.events.append(ResolvedTimingEvent(event.name, run_name, run_symbol, period, offset, disabled))
            elif isinstance(event, ar_element.DataReceivedEvent):
                if event.data is None:
                    continue
                port = self._find_port(event.data.context_port_ref)
                if port is None or event.data.target_data_element_ref is None:
                    continue
                de_name = self._resolve_ref_name(event.data.target_data_element_ref)
                self.events.append(
                    ResolvedDataReceivedEvent(event.name, run_name, run_symbol, port.name, de_name, disabled)
                )
            elif isinstance(event, ar_element.SwcModeSwitchEvent):
                if event.mode is None or event.activation is None:
                    continue
                if isinstance(event.mode, tuple):
                    first_iref, second_iref = event.mode
                else:
                    first_iref, second_iref = event.mode, None
                port = self._find_port(first_iref.context_port_ref)
                if port is None or port.mode_group is None or first_iref.target_mode_declaration_ref is None:
                    continue
                mg_proto = (
                    self._resolve_ref_name(first_iref.context_mode_declaration_group_prototype_ref)
                    if first_iref.context_mode_declaration_group_prototype_ref is not None
                    else (port.mode_group_prototype_name or port.mode_group.name)
                )
                mode_name = self._resolve_ref_name(first_iref.target_mode_declaration_ref)
                target_mode_name = (
                    self._resolve_ref_name(second_iref.target_mode_declaration_ref)
                    if (second_iref is not None and second_iref.target_mode_declaration_ref is not None)
                    else None
                )
                ms_evt = ResolvedModeSwitchEvent(
                    name=event.name,
                    runnable_name=run_name,
                    runnable_symbol=run_symbol,
                    port_name=port.name,
                    mode_group_prototype_name=mg_proto,
                    mode_group=port.mode_group,
                    activation=event.activation,
                    mode_name=mode_name,
                    target_mode_name=target_mode_name,
                    disabled_modes=disabled,
                )
                self.events.append(ms_evt)
                self.mode_switch_events.append(ms_evt)
            elif isinstance(event, ar_element.OperationInvokedEvent):
                if event.operation is None or event.operation.target_provided_operation_ref is None:
                    continue
                port = self._find_port(event.operation.context_port_ref)
                if port is None:
                    continue
                op_name = self._resolve_ref_name(event.operation.target_provided_operation_ref)
                self.events.append(
                    ResolvedOperationInvokedEvent(event.name, run_name, run_symbol, port.name, op_name)
                )
            elif isinstance(event, ar_element.ExternalTriggerOccurredEvent):
                if event.trigger is None or event.trigger.target_trigger_ref is None:
                    continue
                port = self._find_port(event.trigger.context_port_ref)
                if port is None:
                    continue
                trig_name = self._resolve_ref_name(event.trigger.target_trigger_ref)
                self.events.append(
                    ResolvedExternalTriggerEvent(event.name, run_name, run_symbol, port.name, trig_name, disabled)
                )

    def _populate_runnable_data_accesses(
        self,
        runnable: ar_element.RunnableEntity,
        resolved: ResolvedRunnable,
    ) -> None:
        access_groups: list[tuple[list[ar_element.VariableAccess], str]] = [
            (runnable.data_receive_point_by_argument, "ARG_RX"),
            (runnable.data_receive_point_by_value, "DREAD"),
            (runnable.data_send_point, "TX"),
            (runnable.data_read_access, "IREAD"),
            (runnable.data_write_access, "IWRITE"),
        ]
        for access_list, group_kind in access_groups:
            for va in access_list:
                target = self._resolve_var_access_target(va)
                if target is None:
                    continue
                port, de = target
                if group_kind == "ARG_RX":
                    kind = "RECEIVE" if de.is_queued else "READ"
                elif group_kind == "TX":
                    kind = "SEND" if de.is_queued else "WRITE"
                else:
                    kind = group_kind
                no_ret = (
                    va.return_value_provision == ar_enum.RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED
                )
                resolved.data_accesses.append(
                    ResolvedVariableAccess(
                        access_kind=kind,
                        port_name=port.name,
                        data_element_name=de.name,
                        impl_type=de.impl_type,
                        is_queued=de.is_queued,
                        enable_update=de.enable_update,
                        has_invalidation=de.has_invalidation,
                        has_status=de.handle_data_status,
                        has_feedback=de.has_transmission_ack,
                        no_return_value=no_ret,
                    )
                )

    def _resolve_server_op(
        self,
        iref: ar_element.ROperationInAtomicSwcInstanceRef,
    ) -> tuple[str, str, ResolvedOperation] | None:
        port = self._find_port(iref.context_port_ref)
        if port is None or iref.target_required_operation_ref is None:
            return None
        op_name = self._resolve_ref_name(iref.target_required_operation_ref)
        for op in port.operations:
            if op.name == op_name:
                return port.name, op.name, op
        return None

    def _populate_runnable_server_calls(
        self,
        runnable: ar_element.RunnableEntity,
        resolved: ResolvedRunnable,
        async_cp_map: dict[str, tuple[str, str, ResolvedOperation]],
    ) -> None:
        for scp in runnable.server_call_point:
            if scp.operation is None:
                continue
            target = self._resolve_server_op(scp.operation)
            if target is None:
                continue
            port_name, op_name, op = target
            is_async = isinstance(scp, ar_element.AsynchronousServerCallPoint)
            no_ret = scp.return_value_provision == ar_enum.RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED
            resolved.server_calls.append(
                ResolvedServerCall(
                    port_name=port_name,
                    operation_name=op_name,
                    operation=op,
                    is_async=is_async,
                    no_return_value=no_ret,
                )
            )
        for rp in runnable.async_server_call_result_point:
            if rp.async_server_call_point_ref is None:
                continue
            ref_str = str(rp.async_server_call_point_ref)
            target = async_cp_map.get(ref_str) or async_cp_map.get(ref_str.rsplit("/", 1)[-1])
            if target is None:
                continue
            port_name, op_name, op = target
            existing = next(
                (c for c in resolved.server_calls if c.port_name == port_name and c.operation_name == op_name),
                None,
            )
            if existing is not None:
                existing.has_result_point = True
            else:
                resolved.server_calls.append(
                    ResolvedServerCall(
                        port_name=port_name,
                        operation_name=op_name,
                        operation=op,
                        is_async=True,
                        has_result_point=True,
                    )
                )

    def _populate_runnable_modes_and_triggers(
        self,
        runnable: ar_element.RunnableEntity,
        resolved: ResolvedRunnable,
    ) -> None:
        for map_pt in runnable.mode_access_point:
            if map_pt.mode_group is None:
                continue
            port = self._find_port(map_pt.mode_group.context_port_ref)
            if port is not None and port.mode_group is not None and port.mode_group_prototype_name is not None:
                resolved.mode_accesses.append(
                    ResolvedModeAccess(
                        access_kind="MODE",
                        port_name=port.name,
                        mode_group_prototype_name=port.mode_group_prototype_name,
                        mode_group=port.mode_group,
                    )
                )
        for msp in runnable.mode_switch_point:
            if msp.mode_group is None:
                continue
            port = self._find_port(msp.mode_group.context_port_ref)
            if port is not None and port.mode_group is not None and port.mode_group_prototype_name is not None:
                no_ret = msp.return_value_provision == ar_enum.RteApiReturnValueProvision.NO_RETURN_VALUE_PROVIDED
                resolved.mode_accesses.append(
                    ResolvedModeAccess(
                        access_kind="SWITCH",
                        port_name=port.name,
                        mode_group_prototype_name=port.mode_group_prototype_name,
                        mode_group=port.mode_group,
                        has_ack=port.has_mode_switched_ack,
                        no_return_value=no_ret,
                    )
                )
        for etp in runnable.external_triggering_point:
            if etp.trigger is None:
                continue
            port = self._find_port(etp.trigger.context_port_ref)
            if port is None or etp.trigger.target_trigger_ref is None:
                continue
            trig_name = self._resolve_ref_name(etp.trigger.target_trigger_ref)
            resolved.triggers.append(ResolvedTriggerAccess(port.name, trig_name))

    def _populate_runnable_params_irvs_eas(
        self,
        runnable: ar_element.RunnableEntity,
        resolved: ResolvedRunnable,
        irv_by_name: dict[str, ResolvedIrv],
        cdata_by_name: dict[str, ResolvedCData],
    ) -> None:
        for pa in runnable.parameter_access:
            ap = pa.accessed_parameter
            if ap is None:
                continue
            if ap.autosar_parameter is not None:
                port = self._find_port(ap.autosar_parameter.port_prototype_ref)
                target_ref = (
                    ap.autosar_parameter.target_data_prototype_ref
                    or ap.autosar_parameter.root_parameter_data_prototype_ref
                )
                if port is not None and target_ref is not None:
                    param_name = self._resolve_ref_name(target_ref)
                    for de in port.data_elements:
                        if de.name == param_name:
                            resolved.param_accesses.append(
                                ResolvedParamAccess(port.name, de.name, de.impl_type, is_local=False)
                            )
                            break
            elif ap.local_parameter_ref is not None:
                param_name = self._resolve_ref_name(ap.local_parameter_ref)
                cdata = cdata_by_name.get(param_name)
                if cdata is not None:
                    resolved.param_accesses.append(
                        ResolvedParamAccess(None, cdata.name, cdata.impl_type, is_local=True)
                    )

        for direction, va_list in (
            ("READ", runnable.read_local_variable),
            ("WRITE", runnable.write_local_variable),
        ):
            for va in va_list:
                if va.accessed_variable is None or va.accessed_variable.local_variable_ref is None:
                    continue
                irv_name = self._resolve_ref_name(va.accessed_variable.local_variable_ref)
                irv = irv_by_name.get(irv_name)
                if irv is not None:
                    resolved.irv_accesses.append(
                        ResolvedIrvAccess(irv.name, irv.impl_type, irv.is_implicit, direction)
                    )

        for ea_cond in runnable.can_enter_leave:
            if ea_cond.exclusive_area_ref is None:
                continue
            ea_name = self._resolve_ref_name(ea_cond.exclusive_area_ref)
            if ea_name not in resolved.exclusive_areas:
                resolved.exclusive_areas.append(ea_name)

    def _extract_init_values_and_errors(self) -> None:
        """Extract [SWS_Rte_05078] init value macros and [SWS_Rte_02575] application error macros."""
        seen_inits: set[tuple[str, str]] = set()
        seen_errors: set[tuple[str, str]] = set()
        for port in self.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    if de.is_queued or de.init_value is None:
                        continue
                    resolved_t = de.impl_type.resolve()
                    if not isinstance(resolved_t, rte_element.ScalarType):
                        continue
                    compu = self.find_compu_method(de.impl_type, de.app_type)
                    val = extract_scalar_value(de.init_value, self.workspace, compu, de.impl_type)
                    if val is not None:
                        key = (port.name, de.name)
                        if key not in seen_inits:
                            seen_inits.add(key)
                            is_bool = (
                                resolved_t.base_type.encoding is not None
                                and resolved_t.base_type.encoding.upper() == ar_enum.BaseTypeEncoding.BOOLEAN
                            )
                            self.init_values.append(
                                ResolvedInitValue(
                                    port.name,
                                    de.name,
                                    val,
                                    get_literal_suffix(de.impl_type),
                                    is_boolean=is_bool,
                                )
                            )
            elif port.interface_kind == "CLIENT_SERVER":
                for op in port.operations:
                    for err_name, err_code in op.possible_errors:
                        key = (port.interface_name, err_name)
                        if key not in seen_errors:
                            seen_errors.add(key)
                            self.application_errors.append(
                                ResolvedApplicationError(port.interface_name, err_name, err_code)
                            )

    def _extract_implicit_data_handles(self) -> None:
        """Collect unique (ImplementationType, with_status) pairs for Rte_DataHandleType.h ([SWS_Rte_07920])."""
        seen: set[tuple[str, bool]] = set()
        for runnable in self.runnables:
            for acc in runnable.data_accesses:
                if acc.access_kind not in ("IREAD", "IWRITE"):
                    continue
                key = (acc.impl_type.symbol_name, acc.has_status)
                if key not in seen:
                    seen.add(key)
                    self.implicit_data_handles.append((acc.impl_type, acc.has_status))
