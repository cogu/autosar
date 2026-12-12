"""
AUTOSAR Software Component resolved model (ComponentModel).

Resolves an AtomicSoftwareComponentType and its SwcInternalBehavior into a validated,
cfile-free intermediate representation suitable for both RTE contract-phase header
generation (autosar.generator) and downstream tools such as py-apx.
"""

from dataclasses import dataclass, field
from typing import Any
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
import autosar.model.element as rte_element
from autosar.model.exception import ModelValidationError
from autosar.model.implementation import ImplementationModel
from autosar.model.value_evaluator import (
    extract_bitfield_metrics,
    extract_closed_limits,
    extract_scalar_value,
    get_literal_suffix,
    is_valid_c_identifier,
)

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
class ResolvedDataElement:
    """Resolved VariableDataPrototype or ParameterDataPrototype on a port."""

    name: str
    impl_type: rte_element.ImplementationType
    app_type: ar_element.ApplicationDataType | None = None
    init_value: Any = None
    is_queued: bool = False
    queue_length: int | None = None
    sw_impl_policy: ar_enum.SwImplPolicy | None = None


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
class ResolvedPort:
    """Resolved port on an AtomicSoftwareComponentType."""

    name: str
    direction: str  # "PROVIDE", "REQUIRE", or "PROVIDE_REQUIRE"
    interface_name: str
    interface_kind: str  # "SENDER_RECEIVER", "CLIENT_SERVER", "MODE_SWITCH", "PARAMETER", "NV_DATA", "TRIGGER"
    data_elements: list[ResolvedDataElement] = field(default_factory=list)
    operations: list[ResolvedOperation] = field(default_factory=list)
    mode_group: ResolvedModeGroup | None = None
    mode_group_prototype_name: str | None = None
    triggers: list[str] = field(default_factory=list)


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
        self.invalid_value_constants: list[InvalidValueConstant] = []
        self.mode_groups: list[ResolvedModeGroup] = []
        self.optional_member_macros: list[OptionalMemberMacro] = []

        self._resolve()

    @classmethod
    def from_xml(
        cls,
        workspace: Workspace,
        swc: ar_element.AtomicSoftwareComponentType,
        impl_model: ImplementationModel | None = None,
    ) -> "ComponentModel":
        """Build and validate a ComponentModel from an XML AtomicSoftwareComponentType."""
        return cls(workspace, swc, impl_model)

    def _resolve(self) -> None:
        self._load_data_type_mappings()
        self._resolve_ports()
        self._resolve_internal_behavior_data()
        self._extract_symbol_remaps()
        self._extract_compu_and_range_constants()
        self._extract_optional_member_macros()

    def _load_data_type_mappings(self) -> None:
        if self.internal_behavior is None:
            return
        for mapping_ref in self.internal_behavior.data_type_mapping:
            mapping_set = self.workspace.find(str(mapping_ref))
            if not isinstance(mapping_set, ar_element.DataTypeMappingSet):
                raise ModelValidationError(f"Invalid DataTypeMappingSet reference: '{mapping_ref}'")
            for dt_map in mapping_set.data_type_maps:
                if dt_map.appl_data_type_ref is not None and dt_map.impl_data_type_ref is not None:
                    self.app_to_impl_map[str(dt_map.appl_data_type_ref)] = str(dt_map.impl_data_type_ref)
            for mode_map in mapping_set.mode_request_type_maps:
                if mode_map.mode_group_ref is not None and mode_map.implementation_data_type_ref is not None:
                    self.mode_to_impl_map[str(mode_map.mode_group_ref)] = str(mode_map.implementation_data_type_ref)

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
            app_ref = self._app_type_ref_str(xml_type, str(type_ref))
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

    @staticmethod
    def _app_type_ref_str(app_type: ar_element.ApplicationDataType, fallback: str) -> str:
        if isinstance(
            app_type,
            (
                ar_element.ApplicationPrimitiveDataType,
                ar_element.ApplicationRecordDataType,
                ar_element.ApplicationArrayDataType,
            ),
        ):
            ref = app_type.ref()
            if ref is not None:
                return str(ref)
        return fallback

    def _register_used_app_sub_type(self, type_ref: ar_element.BaseRef) -> None:
        xml_type = self.workspace.find(str(type_ref))
        if not isinstance(xml_type, ar_element.ApplicationDataType):
            return
        app_ref = self._app_type_ref_str(xml_type, str(type_ref))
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
                resolved_elems = self._resolve_data_elements(port.name, iface.data_elements, com_specs)
                self.ports.append(ResolvedPort(port.name, direction, iface.name, kind, data_elements=resolved_elems))
            elif isinstance(iface, ar_element.ParameterInterface):
                resolved_params = self._resolve_data_elements(port.name, iface.parameters, com_specs)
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
                self.ports.append(
                    ResolvedPort(
                        port.name,
                        direction,
                        iface.name,
                        "MODE_SWITCH",
                        mode_group=resolved_mg,
                        mode_group_prototype_name=mg_proto_name,
                    )
                )
            elif isinstance(iface, ar_element.TriggerInterface):
                trigger_names = [t.name for t in iface.triggers]
                self.ports.append(
                    ResolvedPort(port.name, direction, iface.name, "TRIGGER", triggers=trigger_names)
                )

    def _resolve_data_elements(
        self,
        port_name: str,
        prototypes: list[ar_element.VariableDataPrototype] | list[ar_element.ParameterDataPrototype],
        com_specs: list[Any],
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
            result.append(
                ResolvedDataElement(
                    name=proto.name,
                    impl_type=impl_type,
                    app_type=app_type,
                    init_value=init_value,
                    is_queued=is_queued,
                    queue_length=queue_length,
                    sw_impl_policy=sw_policy,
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

        data_protos: list[ar_element.AutosarDataPrototype] = [
            *ib.ar_typed_per_instance_memory,
            *ib.explicit_inter_runnable_variable,
            *ib.implicit_inter_runnable_variable,
            *ib.per_instance_parameter,
            *ib.shared_parameter,
            *ib.constant_memory,
            *ib.static_memory,
        ]
        for proto in data_protos:
            _check_not_c_enum_qualifier(proto.sw_data_def_props, f"{self.name}.{proto.name}")
            self._resolve_autosar_data_type(proto.type_ref, f"{self.name}.{proto.name}")

        # Register C-typed PerInstanceMemory entries ([SWS_Rte_07133])
        for pim in ib.per_instance_memory:
            if pim.type and pim.type_definition:
                pim_ref = str(pim.ref()) if pim.ref() is not None else ""
                self.impl_model.add_pim_type(self.symbol_name, pim.type, pim.type_definition, xml_ref=pim_ref)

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
        seen_invalids: set[tuple[str, str]] = set()

        # 1. From used ImplementationTypes (and their inline sub-elements)
        for impl_ref, impl_type in self.used_impl_types.items():
            prefixes = self.type_prefixes.get(impl_ref, [""])
            for prefix in prefixes:
                self._extract_compu_from_impl_type(impl_type, prefix, seen_enum_values, seen_bitfields)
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
        if impl_type.compu_method_ref is not None:
            compu = self._lookup_compu_method(impl_type.compu_method_ref)
            if compu is not None:
                self._collect_compu_constants(compu, impl_type, prefix, seen_enum_values, seen_bitfields)

        if isinstance(impl_type, (rte_element.RecordType, rte_element.UnionType)):
            for member in impl_type.sub_elements:
                if member.data_type is not None:
                    self._extract_compu_from_impl_type(member.data_type, "", seen_enum_values, seen_bitfields)
        elif isinstance(impl_type, rte_element.ArrayType) and impl_type.element_type is not None:
            self._extract_compu_from_impl_type(impl_type.element_type, "", seen_enum_values, seen_bitfields)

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
