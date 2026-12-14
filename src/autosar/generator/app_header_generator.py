"""
Application Header File generator (Rte_<SWC>.h) for single- and multi-instantiation SWCs.
Conforms to AUTOSAR R22-11 SWS_RTE Section 5.3.3, Section 5.4.2, and Section 5.6.
Requires cfile v0.5.2
"""
from __future__ import annotations

from dataclasses import dataclass, field
import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig
from autosar.model.component import (
    ComponentModel,
    ResolvedModeGroup,
    ResolvedOperation,
    ResolvedPort,
    ResolvedRunnable,
    ResolvedVariableAccess,
)
import autosar.model.element as rte_element
from autosar.model.value_evaluator import format_c_literal
import autosar.xml.enumeration as ar_enum

C = cfile.CFactory()

_DIR_SUFFIX = {
    "PROVIDE": "P",
    "REQUIRE": "R",
    "PROVIDE_REQUIRE": "PR",
}


def _array_base_c_type(arr: rte_element.ArrayType) -> str:
    """Return the C element base type name for an ArrayType ([SWS_Rte_05107])."""
    leaf = arr.element_type
    if isinstance(leaf, rte_element.ScalarType):
        return leaf.base_type.native_declaration or leaf.base_type.name
    if isinstance(leaf, rte_element.RefType):
        return leaf.impl_type.symbol_name
    if isinstance(leaf, (rte_element.RecordType, rte_element.UnionType)):
        return arr.leaf_element.name or leaf.symbol_name
    return arr.symbol_name


def _make_in_param(name: str, impl_type: rte_element.ImplementationType) -> cfile.core.Variable:
    """Build C IN parameter per [SWS_Rte_01017], [SWS_Rte_01018], [SWS_Rte_05107], [SWS_Rte_07661]."""
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, (rte_element.RecordType, rte_element.UnionType)):
        return C.variable(name, C.type(dt_name, const=True), pointer=True)
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.variable(name, C.type(_array_base_c_type(resolved), const=True), pointer=True)
    return C.variable(name, dt_name)


def _make_out_param(name: str, impl_type: rte_element.ImplementationType) -> cfile.core.Variable:
    """Build C OUT/INOUT parameter per [SWS_Rte_01019], [SWS_Rte_01020], [SWS_Rte_05108], [SWS_Rte_07082]."""
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.variable(name, _array_base_c_type(resolved), pointer=True)
    return C.variable(name, dt_name, pointer=True)


def _make_read_return_type(impl_type: rte_element.ImplementationType) -> cfile.core.DataType:
    """Build C read-only <return> type for Rte_DRead, Rte_IRead, Rte_Prm, Rte_CData, Rte_IrvIRead."""
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, (rte_element.RecordType, rte_element.UnionType)):
        return C.type(dt_name, const=True, pointer=True)
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.type(_array_base_c_type(resolved), const=True, pointer=True)
    return C.type(dt_name)


def _make_ref_return_type(impl_type: rte_element.ImplementationType, const: bool = False) -> cfile.core.DataType:
    """Build C <return reference> type for Rte_IWriteRef, Rte_IReadRef, Rte_Pim, Rte_IrvIWriteRef."""
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.type(_array_base_c_type(resolved), const=const, pointer=True)
    return C.type(dt_name, const=const, pointer=True)


def _is_scalar_or_ptr(impl_type: rte_element.ImplementationType) -> bool:
    return isinstance(impl_type.resolve(), (rte_element.ScalarType, rte_element.PointerType))


def _is_c_array(impl_type: rte_element.ImplementationType) -> bool:
    resolved = impl_type.resolve()
    return isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array


def _mode_c_type(mode_group: ResolvedModeGroup) -> str:
    return mode_group.impl_type.symbol_name if mode_group.impl_type is not None else "uint8"


def _make_op_params(
    op: ResolvedOperation,
    directions: set[ar_enum.ArgumentDirection] | None = None,
) -> list[cfile.core.Variable]:
    params: list[cfile.core.Variable] = []
    for arg in op.arguments:
        if directions is not None and arg.direction not in directions:
            continue
        if arg.direction == ar_enum.ArgumentDirection.IN:
            params.append(_make_in_param(arg.name, arg.impl_type))
        else:
            params.append(_make_out_param(arg.name, arg.impl_type))
    return params


def _transformer_err_param() -> cfile.core.Variable:
    return C.variable("transformerError", "Std_TransformerError", pointer=True)


@dataclass
class _ApiEntry:  # pylint: disable=too-many-instance-attributes
    """Internal descriptor for a single contract-phase RTE API prototype + macro mapping."""

    api_root: str
    api_ext: str
    short_macro: str
    impl_func_name: str
    return_type: str | cfile.core.DataType
    params: list[cfile.core.Variable] = field(default_factory=list)
    allowed_runnables: list[str] | None = None  # None = available to all runnables
    enable_take_address: bool = False
    cds_expr_rhs: str | None = None  # Optional direct CDS macro body for multi-instantiation (PIM/DE handles)


@dataclass
class _IndirectPortGroup:
    """Group of indirect ports sharing (interface_name, direction_suffix)."""

    interface_name: str
    dir_suffix: str
    pds_struct_name: str
    handle_type_name: str
    ports: list[ResolvedPort]
    members: list[cfile.core.StructMember | cfile.core.FunctionPointer]


class AppHeaderGenerator:
    """Generates the per-SWC Application Header File (Rte_<SWC>.h) for single- and multi-instantiation SWCs."""

    def __init__(
        self,
        component: ComponentModel,
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
    ) -> None:
        self.component = component
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.writer = cfile.Writer(self.style)
        self._port_by_name: dict[str, ResolvedPort] = {p.name: p for p in component.ports}

    @property
    def filename(self) -> str:
        """Header filename per [SWS_Rte_01001]: Rte_<component_symbol>.h."""
        return f"Rte_{self.component.symbol_name}.h"

    def write_str(self) -> str:
        """Render Rte_<SWC>.h contents as a string."""
        return self.writer.write_str(self.build_sequence())

    def write_file(self, dest_dir: str = ".") -> str:
        """Write Rte_<SWC>.h to dest_dir and return the written path."""
        os.makedirs(dest_dir, exist_ok=True)
        file_path = os.path.join(dest_dir, self.filename)
        self.writer.write_file(self.build_sequence(), file_path)
        return file_path

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the cfile Sequence for Rte_<SWC>.h."""
        sym = self.component.symbol_name
        # [SWS_Rte_07677]: no additional capitalization applied to <SWC>.
        guard = f"RTE_{sym}_H"

        # [SWS_Rte_01006], [SWS_Rte_05107], [SWS_Rte_07131], [SWS_Rte_07924]
        includes = [
            C.ifndef_directive("RTE_CORE"),
            C.ifdef_directive("RTE_APPLICATION_HEADER_FILE"),
            C.error_directive("Multiple application header files included."),
            C.endif_directive(),
            C.define_directive("RTE_APPLICATION_HEADER_FILE"),
            C.ifndef_directive("RTE_PTR2ARRAYBASETYPE_PASSING"),
            C.define_directive("RTE_PTR2ARRAYBASETYPE_PASSING"),
            C.endif_directive(),
            C.endif_directive(),
            C.blank(),
            C.include_directive(f"Rte_{sym}_Type.h"),
            C.include_directive("Rte_DataHandleType.h"),
        ]

        body = C.sequence()
        self._append_init_values(body)
        self._append_application_errors(body)
        self._append_c_pim_typedefs(body)

        api_entries = self._collect_api_entries()
        indirect_groups = self._collect_indirect_port_groups()

        self._append_pds_types(body, indirect_groups)
        self._append_cds_and_instance(body, api_entries, indirect_groups)
        self._append_api_prototypes(body, api_entries)
        self._append_api_mappings(body, api_entries, indirect_groups)
        self._append_runnable_prototypes(body)

        if len(body) > 0 and isinstance(body.elements[0], cfile.core.Blank):
            body = C.sequence(body.elements[1:])
        return C.header_guard(guard, body, extern_c=True, includes=includes)

    def _append_init_values(self, code: cfile.core.Sequence) -> None:
        if not self.component.init_values:
            return
        code.append(C.blank())
        for init in self.component.init_values:
            if init.is_boolean:
                val_str = "(TRUE)" if init.value else "(FALSE)"
            else:
                val_str = format_c_literal(init.value, init.suffix, parenthesize=True)
            code.append(C.define_directive(init.macro_name, val_str))

    def _append_application_errors(self, code: cfile.core.Sequence) -> None:
        if not self.component.application_errors:
            return
        code.append(C.blank())
        for err in self.component.application_errors:
            code.extend(C.sequence([
                C.ifndef_directive(err.macro_name),
                C.define_directive(err.macro_name, f"({err.error_code}U)"),
                C.endif_directive(),
            ]))

    def _append_c_pim_typedefs(self, code: cfile.core.Sequence) -> None:
        seen: set[str] = set()
        stmts: list[cfile.core.Statement] = []
        for pim in self.component.pims:
            if not pim.is_ar_typed and pim.c_type_name and pim.c_rte_type_name:
                if pim.c_type_name not in seen:
                    seen.add(pim.c_type_name)
                    stmts.append(C.typedef_statement(pim.c_type_name, pim.c_rte_type_name))
        if stmts:
            code.append(C.blank())
            code.extend(C.sequence(stmts))

    def _collect_indirect_port_groups(self) -> list[_IndirectPortGroup]:
        """Group ports with PortApiOption.indirect_api == True by (interface_name, direction)."""
        sym = self.component.symbol_name
        grouped: dict[tuple[str, str], list[ResolvedPort]] = {}
        for port in self.component.ports:
            if not port.indirect_api:
                continue
            dir_suf = _DIR_SUFFIX.get(port.direction, "P")
            grouped.setdefault((port.interface_name, dir_suf), []).append(port)

        result: list[_IndirectPortGroup] = []
        for (iface_name, dir_suf), ports in grouped.items():
            members = self._build_pds_members(ports[0], dir_suf)
            result.append(
                _IndirectPortGroup(
                    interface_name=iface_name,
                    dir_suffix=dir_suf,
                    pds_struct_name=f"Rte_PDS_{sym}_{iface_name}_{dir_suf}",
                    handle_type_name=f"Rte_PortHandle_{iface_name}_{dir_suf}",
                    ports=ports,
                    members=members,
                )
            )
        return result

    def _build_pds_members(
        self,
        port: ResolvedPort,
        dir_suf: str,
    ) -> list[cfile.core.StructMember | cfile.core.FunctionPointer]:
        """Build Port Data Structure function pointer members for an indirect port interface."""
        members: list[cfile.core.StructMember | cfile.core.FunctionPointer] = []
        tx_err = port.transformer_error_handling
        if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
            for de in port.data_elements:
                if dir_suf in ("P", "PR"):
                    api = "Send" if de.is_queued else "Write"
                    params = [_make_in_param("data", de.impl_type)]
                    if tx_err:
                        params.append(_transformer_err_param())
                    members.append(C.function_pointer(f"{api}_{de.name}", "Std_ReturnType", params=params))
                if dir_suf in ("R", "PR"):
                    api = "Receive" if de.is_queued else "Read"
                    params = [_make_out_param("data", de.impl_type)]
                    if tx_err:
                        params.append(_transformer_err_param())
                    members.append(C.function_pointer(f"{api}_{de.name}", "Std_ReturnType", params=params))
        elif port.interface_kind == "CLIENT_SERVER" and dir_suf in ("R", "PR"):
            for op in port.operations:
                params = _make_op_params(op)
                if tx_err:
                    params.append(_transformer_err_param())
                members.append(C.function_pointer(f"Call_{op.name}", "Std_ReturnType", params=params))
        elif port.interface_kind == "PARAMETER":
            for prm in port.data_elements:
                members.append(C.function_pointer(f"Prm_{prm.name}", _make_read_return_type(prm.impl_type)))
        elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
            mg_name = port.mode_group_prototype_name
            mode_t = _mode_c_type(port.mode_group)
            if dir_suf in ("P", "PR"):
                members.append(
                    C.function_pointer(f"Switch_{mg_name}", "Std_ReturnType", params=[C.variable("nextMode", mode_t)])
                )
            if dir_suf in ("R", "PR"):
                members.append(C.function_pointer(f"Mode_{mg_name}", mode_t))
        elif port.interface_kind == "TRIGGER" and dir_suf in ("P", "PR"):
            for trig in port.triggers:
                members.append(C.function_pointer(f"Trigger_{trig}", "Std_ReturnType"))
        if not members:
            members.append(C.struct_member("_dummy", "uint8"))
        return members

    def _append_pds_types(
        self,
        code: cfile.core.Sequence,
        indirect_groups: list[_IndirectPortGroup],
    ) -> None:
        """Emit Port Data Structure structs & Rte_PortHandle_<if>_<dir> typedefs ([SWS_Rte_01342], [SWS_Rte_01343])."""
        if not indirect_groups:
            return
        code.append(C.blank())
        for grp in indirect_groups:
            pds_struct = C.struct(grp.pds_struct_name, grp.members)
            code.append(C.declaration_statement(pds_struct))
            code.append(
                C.typedef_statement(
                    grp.handle_type_name,
                    C.type(f"struct {grp.pds_struct_name}", const=True),
                    pointer=True,
                )
            )

    def _append_cds_and_instance(
        self,
        code: cfile.core.Sequence,
        api_entries: list[_ApiEntry],
        indirect_groups: list[_IndirectPortGroup],
    ) -> None:
        sym = self.component.symbol_name
        cds_name = f"Rte_CDS_{sym}"
        multi = self.component.supports_multiple_instantiation

        members: list[cfile.core.StructMember | cfile.core.FunctionPointer] = []

        # Indirect port data structures (grouped contiguously by interface/direction)
        for grp in indirect_groups:
            for port in grp.ports:
                members.append(C.struct_member(port.name, f"struct {grp.pds_struct_name}"))

        if multi:
            # Implicit data handles for multi-instantiation
            seen_handles: set[str] = set()
            for runnable in self.component.runnables:
                for acc in runnable.data_accesses:
                    if acc.access_kind not in ("IREAD", "IWRITE"):
                        continue
                    field_name = f"{runnable.name}_{acc.port_name}_{acc.data_element_name}"
                    if field_name in seen_handles:
                        continue
                    seen_handles.add(field_name)
                    prefix = "Rte_DES_" if acc.has_status else "Rte_DE_"
                    members.append(C.struct_member(field_name, f"{prefix}{acc.impl_type.symbol_name}", pointer=True))

            # PIM pointers
            for pim in self.component.pims:
                if pim.is_ar_typed and pim.impl_type is not None:
                    ret_t = _make_ref_return_type(pim.impl_type)
                    members.append(C.struct_member(f"Pim_{pim.name}", ret_t))
                elif pim.c_type_name:
                    members.append(C.struct_member(f"Pim_{pim.name}", pim.c_type_name, pointer=True))

            # Contract-phase function pointer table ([SWS_Rte_03706])
            for entry in api_entries:
                if entry.enable_take_address or entry.cds_expr_rhs is not None:
                    continue
                fp_name = f"{entry.api_root}_{entry.api_ext}"
                members.append(C.function_pointer(fp_name, entry.return_type, params=entry.params))

        if not members:
            members.append(C.struct_member("_dummy", "uint8"))

        cds_struct = C.struct(None, members)
        code.append(C.blank())
        code.append(C.typedef_statement(cds_name, cds_struct))
        code.append(C.typedef_statement("Rte_Instance", C.type(cds_name, const=True), pointer=True))

        # [SWS_Rte_03793]: single-instantiation exposes Rte_Inst_<cts>.
        if not multi:
            inst_decl = C.declaration_statement(C.variable(f"Rte_Inst_{sym}", "Rte_Instance", const=True, extern=True))
            if self.config.use_memmap:
                code.extend(C.sequence([
                    C.define_directive("RTE_START_SEC_CONST_UNSPECIFIED"),
                    C.include_directive("Rte_MemMap.h"),
                    inst_decl,
                    C.define_directive("RTE_STOP_SEC_CONST_UNSPECIFIED"),
                    C.include_directive("Rte_MemMap.h"),
                ]))
            else:
                code.append(inst_decl)

    def _port_opt(self, port_name: str) -> tuple[bool, bool]:
        """Return (enable_take_address, transformer_error_handling) for port_name."""
        port = self._port_by_name.get(port_name)
        if port is None:
            return False, False
        return port.enable_take_address, port.transformer_error_handling

    def _register_api(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        entries: dict[str, _ApiEntry],
        api_root: str,
        api_ext: str,
        return_type: str | cfile.core.DataType,
        params: list[cfile.core.Variable],
        runnable_name: str | None = None,
        enable_take_address: bool = False,
        cds_expr_rhs: str | None = None,
    ) -> None:
        short_macro = f"Rte_{api_root}_{api_ext}"
        impl_name = f"Rte_{api_root}_{self.component.symbol_name}_{api_ext}"
        existing = entries.get(short_macro)
        if existing is not None:
            if runnable_name is None:
                existing.allowed_runnables = None
            elif existing.allowed_runnables is not None and runnable_name not in existing.allowed_runnables:
                existing.allowed_runnables.append(runnable_name)
            if enable_take_address:
                existing.enable_take_address = True
            return
        allowed = None if runnable_name is None else [runnable_name]
        entries[short_macro] = _ApiEntry(
            api_root=api_root,
            api_ext=api_ext,
            short_macro=short_macro,
            impl_func_name=impl_name,
            return_type=return_type,
            params=params,
            allowed_runnables=allowed,
            enable_take_address=enable_take_address,
            cds_expr_rhs=cds_expr_rhs,
        )

    def _collect_api_entries(self) -> list[_ApiEntry]:
        entries: dict[str, _ApiEntry] = {}
        multi = self.component.supports_multiple_instantiation

        # Component-wide PIMs ([SWS_Rte_01299]) and CData calibration parameters
        for pim in self.component.pims:
            if pim.is_ar_typed and pim.impl_type is not None:
                ret_t: str | cfile.core.DataType = _make_ref_return_type(pim.impl_type)
            elif pim.c_type_name:
                ret_t = C.type(pim.c_type_name, pointer=True)
            else:
                continue
            cds_rhs = f"((self)->Pim_{pim.name})" if multi else None
            self._register_api(entries, "Pim", pim.name, ret_t, [], cds_expr_rhs=cds_rhs)

        for cdata in self.component.cdata_params:
            self._register_api(entries, "CData", cdata.name, _make_read_return_type(cdata.impl_type), [])

        # Runnable-scoped APIs
        for runnable in self.component.runnables:
            self._collect_runnable_data_apis(entries, runnable)
            self._collect_runnable_cs_apis(entries, runnable)
            self._collect_runnable_mode_trigger_apis(entries, runnable)
            self._collect_runnable_param_irv_ea_apis(entries, runnable)

        return list(entries.values())

    def _collect_runnable_data_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        for acc in runnable.data_accesses:
            self._collect_single_data_access_apis(entries, runnable.name, acc)

    def _collect_single_data_access_apis(  # pylint: disable=too-many-branches,too-many-locals
        self,
        entries: dict[str, _ApiEntry],
        rn: str,
        acc: ResolvedVariableAccess,
    ) -> None:
        ext = f"{acc.port_name}_{acc.data_element_name}"
        imp_ext = f"{rn}_{ext}"
        take_addr, tx_err = self._port_opt(acc.port_name)
        multi = self.component.supports_multiple_instantiation
        ret_std = "void" if acc.no_return_value else "Std_ReturnType"

        if acc.access_kind == "READ":
            params = [_make_out_param("data", acc.impl_type)]
            if tx_err:
                params.append(_transformer_err_param())
            self._register_api(entries, "Read", ext, "Std_ReturnType", params, rn, take_addr)
            if acc.enable_update:
                self._register_api(entries, "IsUpdated", ext, "boolean", [], rn, take_addr)
        elif acc.access_kind == "DREAD":
            self._register_api(entries, "DRead", ext, _make_read_return_type(acc.impl_type), [], rn, take_addr)
            if acc.enable_update:
                self._register_api(entries, "IsUpdated", ext, "boolean", [], rn, take_addr)
        elif acc.access_kind == "RECEIVE":
            params = [_make_out_param("data", acc.impl_type)]
            if tx_err:
                params.append(_transformer_err_param())
            self._register_api(entries, "Receive", ext, "Std_ReturnType", params, rn, take_addr)
        elif acc.access_kind == "WRITE":
            params = [_make_in_param("data", acc.impl_type)]
            if tx_err:
                params.append(_transformer_err_param())
            self._register_api(entries, "Write", ext, ret_std, params, rn, take_addr)
            if acc.has_invalidation:
                self._register_api(entries, "Invalidate", ext, ret_std, [], rn, take_addr)
            if acc.has_feedback:
                self._register_api(entries, "Feedback", ext, "Std_ReturnType", [], rn, take_addr)
        elif acc.access_kind == "SEND":
            params = [_make_in_param("data", acc.impl_type)]
            if tx_err:
                params.append(_transformer_err_param())
            self._register_api(entries, "Send", ext, ret_std, params, rn, take_addr)
            if acc.has_feedback:
                self._register_api(entries, "Feedback", ext, "Std_ReturnType", [], rn, take_addr)
        elif acc.access_kind == "IREAD":
            iread_rhs: str | None = None
            iread_ref_rhs: str | None = None
            istatus_rhs: str | None = None
            if multi and not take_addr:
                if _is_scalar_or_ptr(acc.impl_type) or _is_c_array(acc.impl_type):
                    iread_rhs = f"((self)->{imp_ext}->value)"
                else:
                    iread_rhs = f"(&((self)->{imp_ext}->value))"
                iread_ref_rhs = (
                    f"((self)->{imp_ext}->value)" if _is_c_array(acc.impl_type) else f"(&((self)->{imp_ext}->value))"
                )
                istatus_rhs = f"((self)->{imp_ext}->status)"
            self._register_api(
                entries, "IRead", imp_ext, _make_read_return_type(acc.impl_type), [], rn, take_addr, iread_rhs
            )
            self._register_api(
                entries,
                "IReadRef",
                imp_ext,
                _make_ref_return_type(acc.impl_type, const=True),
                [],
                rn,
                take_addr,
                iread_ref_rhs,
            )
            if acc.has_status:
                self._register_api(entries, "IStatus", imp_ext, "Std_ReturnType", [], rn, take_addr, istatus_rhs)
        elif acc.access_kind == "IWRITE":
            iwrite_rhs: str | None = None
            iwrite_ref_rhs: str | None = None
            istatus_rhs = None
            if multi and not take_addr:
                if _is_scalar_or_ptr(acc.impl_type):
                    iwrite_rhs = f"((self)->{imp_ext}->value = (data))"
                iwrite_ref_rhs = (
                    f"((self)->{imp_ext}->value)" if _is_c_array(acc.impl_type) else f"(&((self)->{imp_ext}->value))"
                )
                istatus_rhs = f"((self)->{imp_ext}->status)"
            self._register_api(
                entries,
                "IWrite",
                imp_ext,
                "void",
                [_make_in_param("data", acc.impl_type)],
                rn,
                take_addr,
                iwrite_rhs,
            )
            self._register_api(
                entries,
                "IWriteRef",
                imp_ext,
                _make_ref_return_type(acc.impl_type),
                [],
                rn,
                take_addr,
                iwrite_ref_rhs,
            )
            if acc.has_invalidation:
                self._register_api(entries, "IInvalidate", imp_ext, "void", [], rn, take_addr)
            if acc.has_status:
                self._register_api(entries, "IStatus", imp_ext, "Std_ReturnType", [], rn, take_addr, istatus_rhs)

    def _collect_runnable_cs_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for call in runnable.server_calls:
            ext = f"{call.port_name}_{call.operation_name}"
            take_addr, tx_err = self._port_opt(call.port_name)
            ret_std = "void" if call.no_return_value else "Std_ReturnType"
            if call.is_async:
                in_params = _make_op_params(
                    call.operation,
                    directions={ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT},
                )
                if tx_err:
                    in_params.append(_transformer_err_param())
                self._register_api(entries, "Call", ext, ret_std, in_params, rn, take_addr)
                if call.has_result_point:
                    out_params = _make_op_params(
                        call.operation,
                        directions={ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT},
                    )
                    if tx_err:
                        out_params.append(_transformer_err_param())
                    self._register_api(entries, "Result", ext, ret_std, out_params, rn, take_addr)
            else:
                params = _make_op_params(call.operation)
                if tx_err:
                    params.append(_transformer_err_param())
                self._register_api(entries, "Call", ext, ret_std, params, rn, take_addr)

    def _collect_runnable_mode_trigger_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for m_acc in runnable.mode_accesses:
            ext = f"{m_acc.port_name}_{m_acc.mode_group_prototype_name}"
            take_addr, _ = self._port_opt(m_acc.port_name)
            mode_t = _mode_c_type(m_acc.mode_group)
            if m_acc.access_kind == "MODE":
                self._register_api(entries, "Mode", ext, mode_t, [], rn, take_addr)
            elif m_acc.access_kind == "SWITCH":
                ret_std = "void" if m_acc.no_return_value else "Std_ReturnType"
                self._register_api(entries, "Switch", ext, ret_std, [C.variable("nextMode", mode_t)], rn, take_addr)
                if m_acc.has_ack:
                    self._register_api(entries, "SwitchAck", ext, "Std_ReturnType", [], rn, take_addr)

        for trig in runnable.triggers:
            ext = f"{trig.port_name}_{trig.trigger_name}"
            take_addr, _ = self._port_opt(trig.port_name)
            self._register_api(entries, "Trigger", ext, "Std_ReturnType", [], rn, take_addr)

    def _collect_runnable_param_irv_ea_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for p_acc in runnable.param_accesses:
            if p_acc.is_local:
                self._register_api(entries, "CData", p_acc.param_name, _make_read_return_type(p_acc.impl_type), [])
            elif p_acc.port_name is not None:
                ext = f"{p_acc.port_name}_{p_acc.param_name}"
                take_addr, _ = self._port_opt(p_acc.port_name)
                self._register_api(entries, "Prm", ext, _make_read_return_type(p_acc.impl_type), [], rn, take_addr)

        for irv_acc in runnable.irv_accesses:
            ext = f"{rn}_{irv_acc.irv_name}"
            is_primitive = _is_scalar_or_ptr(irv_acc.impl_type)
            if irv_acc.is_implicit:
                if irv_acc.direction == "READ":
                    self._register_api(entries, "IrvIRead", ext, _make_read_return_type(irv_acc.impl_type), [], rn)
                else:
                    self._register_api(
                        entries, "IrvIWrite", ext, "void", [_make_in_param("data", irv_acc.impl_type)], rn
                    )
                    self._register_api(entries, "IrvIWriteRef", ext, _make_ref_return_type(irv_acc.impl_type), [], rn)
            else:
                if irv_acc.direction == "READ":
                    if is_primitive:
                        self._register_api(entries, "IrvRead", ext, _make_read_return_type(irv_acc.impl_type), [], rn)
                    else:
                        self._register_api(
                            entries, "IrvRead", ext, "void", [_make_out_param("data", irv_acc.impl_type)], rn
                        )
                else:
                    self._register_api(
                        entries, "IrvWrite", ext, "void", [_make_in_param("data", irv_acc.impl_type)], rn
                    )

        for ea_name in runnable.exclusive_areas:
            self._register_api(entries, "Enter", ea_name, "void", [], rn)
            self._register_api(entries, "Exit", ea_name, "void", [], rn)

    def _append_api_prototypes(self, code: cfile.core.Sequence, entries: list[_ApiEntry]) -> None:
        multi = self.component.supports_multiple_instantiation
        protos: list[cfile.core.Statement] = []
        for entry in entries:
            if entry.enable_take_address:
                # [SWS_Rte_06831]: emit real C function prototype under short API name so &Rte_* is valid.
                params = ([C.variable("self", "Rte_Instance")] if multi else []) + list(entry.params)
                protos.append(C.declaration_statement(C.function(entry.short_macro, entry.return_type, params=params)))
            elif not multi:
                # [SWS_Rte_03707], [SWS_Rte_03837]: direct generated RTE function for single-instantiation.
                protos.append(
                    C.declaration_statement(C.function(entry.impl_func_name, entry.return_type, params=entry.params))
                )
        if not protos:
            return
        code.append(C.blank())
        code.extend(C.sequence(protos))

    def _append_api_mappings(
        self,
        code: cfile.core.Sequence,
        entries: list[_ApiEntry],
        indirect_groups: list[_IndirectPortGroup],
    ) -> None:
        multi = self.component.supports_multiple_instantiation
        macro_entries = [e for e in entries if not e.enable_take_address]
        if not macro_entries and not indirect_groups:
            return
        code.append(C.blank())
        code.append(C.ifndef_directive("RTE_CORE"))
        if self.component.runnables and macro_entries:
            cond = " || ".join(f"defined(RTE_RUNNABLEAPI_{r.name})" for r in self.component.runnables)
            code.append(C.if_directive(cond))
            code.append(C.define_directive("RTE_RUNNABLEAPI"))
            code.append(C.endif_directive())
            code.append(C.blank())

        for entry in macro_entries:
            param_names = [p.name for p in entry.params]
            call_args = ", ".join(param_names)
            if multi:
                macro_params = ["self"] + param_names
                if entry.cds_expr_rhs is not None:
                    rhs = entry.cds_expr_rhs
                else:
                    rhs = f"((self)->{entry.api_root}_{entry.api_ext}({call_args}))"
            else:
                macro_params = param_names
                rhs = f"{entry.impl_func_name}({call_args})"
            macro_def = C.define_directive(entry.short_macro, rhs, params=macro_params)
            if entry.allowed_runnables is not None and self.component.runnables:
                guard_parts = ["!defined(RTE_RUNNABLEAPI)"] + [
                    f"defined(RTE_RUNNABLEAPI_{rn})" for rn in entry.allowed_runnables
                ]
                code.append(C.if_directive(" || ".join(guard_parts)))
                code.append(macro_def)
                code.append(C.endif_directive())
            else:
                code.append(macro_def)

        # Indirect port-handle APIs (Rte_Port_<p>, Rte_Ports_<if>_<dir>, Rte_NPorts_<if>_<dir>)
        if indirect_groups:
            if macro_entries:
                code.append(C.blank())
            inst_expr = "(self)" if multi else f"Rte_Inst_{self.component.symbol_name}"
            ind_params: list[str] = ["self"] if multi else []
            for grp in indirect_groups:
                for port in grp.ports:
                    code.append(
                        C.define_directive(f"Rte_Port_{port.name}", f"(&({inst_expr}->{port.name}))", params=ind_params)
                    )
                first_port = grp.ports[0].name
                code.append(
                    C.define_directive(
                        f"Rte_Ports_{grp.interface_name}_{grp.dir_suffix}",
                        f"(&({inst_expr}->{first_port}))",
                        params=ind_params,
                    )
                )
                code.append(
                    C.define_directive(
                        f"Rte_NPorts_{grp.interface_name}_{grp.dir_suffix}",
                        f"{len(grp.ports)}U",
                        params=ind_params,
                    )
                )

        code.append(C.endif_directive())

    def _append_runnable_prototypes(self, code: cfile.core.Sequence) -> None:
        if not self.component.runnables:
            return
        sym = self.component.symbol_name
        multi = self.component.supports_multiple_instantiation
        code.append(C.blank())

        for runnable in self.component.runnables:
            params: list[cfile.core.Variable] = []
            if multi:
                params.append(C.variable("self", "Rte_Instance"))
            if runnable.server_operation is not None:
                op = runnable.server_operation
                ret_t = "Std_ReturnType" if op.possible_errors else "void"
                # [SWS_Rte_01362]: insert PortDefinedArgumentValues before operation arguments
                srv_port = (
                    self._port_by_name.get(runnable.server_port_name)
                    if runnable.server_port_name is not None
                    else None
                )
                if srv_port is not None:
                    for idx, pdav in enumerate(srv_port.port_arg_values):
                        params.append(_make_in_param(f"portArg{idx}", pdav.impl_type))
                params.extend(_make_op_params(op))
            else:
                ret_t = "void"

            fn_decl = C.declaration_statement(C.function(runnable.symbol, ret_t, params=params))
            macro_def = C.define_directive(f"RTE_RUNNABLE_{runnable.name}", runnable.symbol)

            if self.config.use_memmap:
                sadm = runnable.sw_addr_method or "CODE"
                code.extend(C.sequence([
                    C.define_directive(f"{sym}_START_SEC_{sadm}"),
                    C.include_directive(f"{sym}_MemMap.h"),
                    macro_def,
                    fn_decl,
                    C.define_directive(f"{sym}_STOP_SEC_{sadm}"),
                    C.include_directive(f"{sym}_MemMap.h"),
                ]))
            else:
                code.append(macro_def)
                code.append(fn_decl)
