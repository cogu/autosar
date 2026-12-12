"""
Application Header File generator (Rte_<SWC>.h) for single-instantiation SWCs.
Conforms to AUTOSAR R22-11 SWS_RTE Section 5.3.3 and Section 5.6.
Requires cfile v0.5.2
"""

from dataclasses import dataclass, field
import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig
from autosar.model.component import (
    ComponentModel,
    ResolvedModeGroup,
    ResolvedOperation,
    ResolvedRunnable,
    ResolvedVariableAccess,
)
import autosar.model.element as rte_element
from autosar.model.value_evaluator import format_c_literal
import autosar.xml.enumeration as ar_enum

C = cfile.CFactory()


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


@dataclass
class _ApiEntry:
    """Internal descriptor for a single contract-phase RTE API prototype + macro mapping."""

    short_macro: str
    impl_func_name: str
    return_type: str | cfile.core.DataType
    params: list[cfile.core.Variable] = field(default_factory=list)
    allowed_runnables: list[str] | None = None  # None = available to all runnables


class AppHeaderGenerator:
    """Generates the per-SWC Application Header File (Rte_<SWC>.h) for single-instantiation SWCs."""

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

        # [SWS_Rte_01006], [SWS_Rte_07131], [SWS_Rte_07924]
        includes = [
            C.ifndef_directive("RTE_CORE"),
            C.ifdef_directive("RTE_APPLICATION_HEADER_FILE"),
            C.error_directive("Multiple application header files included."),
            C.endif_directive(),
            C.define_directive("RTE_APPLICATION_HEADER_FILE"),
            C.endif_directive(),
            C.blank(),
            C.include_directive(f"Rte_{sym}_Type.h"),
            C.include_directive("Rte_DataHandleType.h"),
        ]

        body = C.sequence()
        self._append_init_values(body)
        self._append_application_errors(body)
        self._append_c_pim_typedefs(body)
        self._append_cds_and_instance(body)

        api_entries = self._collect_api_entries()
        self._append_api_prototypes(body, api_entries)
        self._append_api_mappings(body, api_entries)
        self._append_runnable_prototypes(body)

        if len(body) > 0 and isinstance(body.elements[0], cfile.core.Blank):
            body = C.sequence(body.elements[1:])
        return C.header_guard(guard, body, extern_c=True, includes=includes)

    def _append_init_values(self, code: cfile.core.Sequence) -> None:
        if not self.component.init_values:
            return
        code.append(C.blank())
        for init in self.component.init_values:
            val_str = format_c_literal(init.value, init.suffix, parenthesize_negative=True)
            code.append(C.define_directive(init.macro_name, val_str))

    def _append_application_errors(self, code: cfile.core.Sequence) -> None:
        if not self.component.application_errors:
            return
        code.append(C.blank())
        for err in self.component.application_errors:
            code.extend(C.sequence([
                C.ifndef_directive(err.macro_name),
                C.define_directive(err.macro_name, f"{err.error_code}U"),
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

    def _append_cds_and_instance(self, code: cfile.core.Sequence) -> None:
        sym = self.component.symbol_name
        cds_name = f"Rte_CDS_{sym}"
        cds_struct = C.struct(None, [C.struct_member("_dummy", "uint8")])
        code.append(C.blank())
        code.append(C.typedef_statement(cds_name, cds_struct))
        code.append(C.typedef_statement("Rte_Instance", C.type(cds_name, const=True), pointer=True))
        code.append(C.declaration_statement(C.variable(f"Rte_Inst_{sym}", "Rte_Instance", const=True, extern=True)))

    def _register_api(
        self,
        entries: dict[str, _ApiEntry],
        api_root: str,
        api_ext: str,
        return_type: str | cfile.core.DataType,
        params: list[cfile.core.Variable],
        runnable_name: str | None = None,
    ) -> None:
        short_macro = f"Rte_{api_root}_{api_ext}"
        impl_name = f"Rte_{api_root}_{self.component.symbol_name}_{api_ext}"
        existing = entries.get(short_macro)
        if existing is not None:
            if runnable_name is None:
                existing.allowed_runnables = None
            elif existing.allowed_runnables is not None and runnable_name not in existing.allowed_runnables:
                existing.allowed_runnables.append(runnable_name)
            return
        allowed = None if runnable_name is None else [runnable_name]
        entries[short_macro] = _ApiEntry(short_macro, impl_name, return_type, params, allowed)

    def _collect_api_entries(self) -> list[_ApiEntry]:
        entries: dict[str, _ApiEntry] = {}

        # Component-wide PIMs ([SWS_Rte_01299]) and CData calibration parameters
        for pim in self.component.pims:
            if pim.is_ar_typed and pim.impl_type is not None:
                ret_t: str | cfile.core.DataType = _make_ref_return_type(pim.impl_type)
            elif pim.c_type_name:
                ret_t = C.type(pim.c_type_name, pointer=True)
            else:
                continue
            self._register_api(entries, "Pim", pim.name, ret_t, [])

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

    def _collect_single_data_access_apis(
        self,
        entries: dict[str, _ApiEntry],
        rn: str,
        acc: ResolvedVariableAccess,
    ) -> None:
        ext = f"{acc.port_name}_{acc.data_element_name}"
        imp_ext = f"{rn}_{ext}"
        if acc.access_kind == "READ":
            self._register_api(entries, "Read", ext, "Std_ReturnType", [_make_out_param("data", acc.impl_type)], rn)
            if acc.enable_update:
                self._register_api(entries, "IsUpdated", ext, "boolean", [], rn)
        elif acc.access_kind == "DREAD":
            self._register_api(entries, "DRead", ext, _make_read_return_type(acc.impl_type), [], rn)
            if acc.enable_update:
                self._register_api(entries, "IsUpdated", ext, "boolean", [], rn)
        elif acc.access_kind == "RECEIVE":
            self._register_api(entries, "Receive", ext, "Std_ReturnType", [_make_out_param("data", acc.impl_type)], rn)
        elif acc.access_kind == "WRITE":
            self._register_api(entries, "Write", ext, "Std_ReturnType", [_make_in_param("data", acc.impl_type)], rn)
            if acc.has_invalidation:
                self._register_api(entries, "Invalidate", ext, "Std_ReturnType", [], rn)
            if acc.has_feedback:
                self._register_api(entries, "Feedback", ext, "Std_ReturnType", [], rn)
        elif acc.access_kind == "SEND":
            self._register_api(entries, "Send", ext, "Std_ReturnType", [_make_in_param("data", acc.impl_type)], rn)
            if acc.has_feedback:
                self._register_api(entries, "Feedback", ext, "Std_ReturnType", [], rn)
        elif acc.access_kind == "IREAD":
            self._register_api(entries, "IRead", imp_ext, _make_read_return_type(acc.impl_type), [], rn)
            self._register_api(entries, "IReadRef", imp_ext, _make_ref_return_type(acc.impl_type, const=True), [], rn)
            if acc.has_status:
                self._register_api(entries, "IStatus", imp_ext, "Std_ReturnType", [], rn)
        elif acc.access_kind == "IWRITE":
            self._register_api(entries, "IWrite", imp_ext, "void", [_make_in_param("data", acc.impl_type)], rn)
            self._register_api(entries, "IWriteRef", imp_ext, _make_ref_return_type(acc.impl_type), [], rn)
            if acc.has_invalidation:
                self._register_api(entries, "IInvalidate", imp_ext, "void", [], rn)
            if acc.has_status:
                self._register_api(entries, "IStatus", imp_ext, "Std_ReturnType", [], rn)

    def _collect_runnable_cs_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for call in runnable.server_calls:
            ext = f"{call.port_name}_{call.operation_name}"
            if call.is_async:
                in_params = _make_op_params(
                    call.operation,
                    directions={ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT},
                )
                self._register_api(entries, "Call", ext, "Std_ReturnType", in_params, rn)
                if call.has_result_point:
                    out_params = _make_op_params(
                        call.operation,
                        directions={ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT},
                    )
                    self._register_api(entries, "Result", ext, "Std_ReturnType", out_params, rn)
            else:
                self._register_api(entries, "Call", ext, "Std_ReturnType", _make_op_params(call.operation), rn)

    def _collect_runnable_mode_trigger_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for m_acc in runnable.mode_accesses:
            ext = f"{m_acc.port_name}_{m_acc.mode_group_prototype_name}"
            mode_t = _mode_c_type(m_acc.mode_group)
            if m_acc.access_kind == "MODE":
                self._register_api(entries, "Mode", ext, mode_t, [], rn)
            elif m_acc.access_kind == "SWITCH":
                self._register_api(entries, "Switch", ext, "Std_ReturnType", [C.variable("nextMode", mode_t)], rn)
                if m_acc.has_ack:
                    self._register_api(entries, "SwitchAck", ext, "Std_ReturnType", [], rn)

        for trig in runnable.triggers:
            ext = f"{trig.port_name}_{trig.trigger_name}"
            self._register_api(entries, "Trigger", ext, "Std_ReturnType", [], rn)

    def _collect_runnable_param_irv_ea_apis(self, entries: dict[str, _ApiEntry], runnable: ResolvedRunnable) -> None:
        rn = runnable.name
        for p_acc in runnable.param_accesses:
            if p_acc.is_local:
                self._register_api(entries, "CData", p_acc.param_name, _make_read_return_type(p_acc.impl_type), [])
            elif p_acc.port_name is not None:
                ext = f"{p_acc.port_name}_{p_acc.param_name}"
                self._register_api(entries, "Prm", ext, _make_read_return_type(p_acc.impl_type), [], rn)

        for irv_acc in runnable.irv_accesses:
            ext = f"{rn}_{irv_acc.irv_name}"
            resolved_t = irv_acc.impl_type.resolve()
            is_primitive = isinstance(resolved_t, (rte_element.ScalarType, rte_element.PointerType))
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
        if not entries:
            return
        code.append(C.blank())
        for entry in entries:
            fn = C.function(entry.impl_func_name, entry.return_type, params=entry.params)
            code.append(C.declaration_statement(fn))

    def _append_api_mappings(self, code: cfile.core.Sequence, entries: list[_ApiEntry]) -> None:
        if not entries:
            return
        code.append(C.blank())
        code.append(C.ifndef_directive("RTE_CORE"))
        if self.component.runnables:
            cond = " || ".join(f"defined(RTE_RUNNABLEAPI_{r.name})" for r in self.component.runnables)
            code.append(C.if_directive(cond))
            code.append(C.define_directive("RTE_RUNNABLEAPI"))
            code.append(C.endif_directive())
            code.append(C.blank())

        for entry in entries:
            param_names = [p.name for p in entry.params]
            call_args = ", ".join(param_names)
            rhs = f"{entry.impl_func_name}({call_args})"
            macro_def = C.define_directive(entry.short_macro, rhs, params=param_names)
            if entry.allowed_runnables is not None and self.component.runnables:
                guard_parts = ["!defined(RTE_RUNNABLEAPI)"] + [
                    f"defined(RTE_RUNNABLEAPI_{rn})" for rn in entry.allowed_runnables
                ]
                code.append(C.if_directive(" || ".join(guard_parts)))
                code.append(macro_def)
                code.append(C.endif_directive())
            else:
                code.append(macro_def)

        code.append(C.endif_directive())

    def _append_runnable_prototypes(self, code: cfile.core.Sequence) -> None:
        if not self.component.runnables:
            return
        code.append(C.blank())
        for runnable in self.component.runnables:
            code.append(C.define_directive(f"RTE_RUNNABLE_{runnable.name}", runnable.symbol))
            if runnable.server_operation is not None:
                op = runnable.server_operation
                ret_t = "Std_ReturnType" if op.possible_errors else "void"
                params = _make_op_params(op)
                fn = C.function(runnable.symbol, ret_t, params=params)
            else:
                fn = C.function(runnable.symbol, "void")
            code.append(C.declaration_statement(fn))
