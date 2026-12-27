"""
Pure-C99 RTE Test Double Generator (Rte_<SWC>_Test.h and Rte_<SWC>_Test.c).

Generates a portable, test-framework-agnostic Fake/Spy/Stub implementation of every
contract-phase RTE API declared in Rte_<SWC>.h, initialized from evaluated ARXML
scalar and composite initValue specifications.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import re
from typing import TYPE_CHECKING
import cfile
import cfile.core
from autosar.generator._c_initializer import build_c_initializer

if TYPE_CHECKING:
    from autosar.generator._c_initializer import CInitValue
from autosar.generator.config import GeneratorConfig
from autosar.model.component import (
    ComponentModel,
    ResolvedDataElement,
    ResolvedModeGroup,
    ResolvedModeSwitchEvent,
    ResolvedOperation,
    ResolvedPim,
    ResolvedPort,
    ResolvedVariableAccess,
)
import autosar.model.element as rte_element
from autosar.model.value_evaluator import evaluate_value
import autosar.xml.enumeration as ar_enum

C = cfile.CFactory()

_DIR_SUFFIX = {
    "PROVIDE": "P",
    "REQUIRE": "R",
    "PROVIDE_REQUIRE": "PR",
}


def _to_upper_snake(name: str) -> str:
    """Convert a CamelCase / PascalCase C identifier into UPPER_SNAKE_CASE."""
    step1 = re.sub(r"([^_])([A-Z][a-z]+)", r"\1_\2", name)
    step2 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", step1)
    return re.sub(r"_+", "_", step2).upper()


def _array_base_c_type(arr: rte_element.ArrayType) -> str:
    leaf = arr.element_type
    if isinstance(leaf, rte_element.ScalarType):
        return leaf.base_type.native_declaration or leaf.base_type.name
    if isinstance(leaf, rte_element.RefType):
        return leaf.impl_type.symbol_name
    if isinstance(leaf, (rte_element.RecordType, rte_element.UnionType)):
        return arr.leaf_element.name or leaf.symbol_name
    return arr.symbol_name


def _is_scalar_or_ptr(impl_type: rte_element.ImplementationType) -> bool:
    return isinstance(impl_type.resolve(), (rte_element.ScalarType, rte_element.PointerType))


def _is_c_array(impl_type: rte_element.ImplementationType) -> bool:
    resolved = impl_type.resolve()
    return isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array


def _is_record_or_union(impl_type: rte_element.ImplementationType) -> bool:
    return isinstance(impl_type.resolve(), (rte_element.RecordType, rte_element.UnionType))


def _array_decay_expr(expr: str, impl_type: rte_element.ImplementationType) -> str:
    """Return a C expression of type ``elem_base_t*`` for an ArrayType lvalue."""
    resolved = impl_type.resolve()
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        ndim = len(resolved.sub_elements)
        if ndim > 1:
            return f"&{expr}" + ("[0]" * ndim)
        return expr
    return f"&{expr}"


def _make_in_param(name: str, impl_type: rte_element.ImplementationType) -> cfile.core.Variable:
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, (rte_element.RecordType, rte_element.UnionType)):
        return C.variable(name, C.type(dt_name, const=True), pointer=True)
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.variable(name, C.type(_array_base_c_type(resolved), const=True), pointer=True)
    return C.variable(name, dt_name)


def _make_out_param(name: str, impl_type: rte_element.ImplementationType) -> cfile.core.Variable:
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.variable(name, _array_base_c_type(resolved), pointer=True)
    return C.variable(name, dt_name, pointer=True)


def _make_read_return_type(impl_type: rte_element.ImplementationType) -> cfile.core.DataType:
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, (rte_element.RecordType, rte_element.UnionType)):
        return C.type(dt_name, const=True, pointer=True)
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.type(_array_base_c_type(resolved), const=True, pointer=True)
    return C.type(dt_name)


def _make_ref_return_type(impl_type: rte_element.ImplementationType, const: bool = False) -> cfile.core.DataType:
    resolved = impl_type.resolve()
    dt_name = impl_type.symbol_name
    if isinstance(resolved, rte_element.ArrayType) and not resolved.is_pointer_to_array:
        return C.type(_array_base_c_type(resolved), const=const, pointer=True)
    return C.type(dt_name, const=const, pointer=True)


def _mode_c_type(mode_group: ResolvedModeGroup) -> str:
    return mode_group.impl_type.symbol_name if mode_group.impl_type is not None else "uint8"


def _mode_literal_macro(mode_group: ResolvedModeGroup, mode_name: str | None) -> str:
    if mode_name is not None:
        for lit in mode_group.modes:
            if lit.mode_name == mode_name:
                return lit.macro_name
    if mode_group.modes:
        return mode_group.modes[0].macro_name
    return "0U"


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


def _copy_in_stmts(
    dst_expr: str,
    src_param: str,
    impl_type: rte_element.ImplementationType,
) -> list[cfile.core.Element]:
    """Emit C statements copying an IN parameter into a state field."""
    if _is_c_array(impl_type):
        return [
            C.if_statement(
                f"{src_param} != NULL",
                C.sequence([C.statement(f"(void)memcpy(&{dst_expr}, {src_param}, sizeof({dst_expr}))")]),
            )
        ]
    if _is_record_or_union(impl_type):
        return [
            C.if_statement(
                f"{src_param} != NULL",
                C.sequence([C.statement(f"{dst_expr} = *{src_param}")]),
            )
        ]
    return [C.statement(f"{dst_expr} = {src_param}")]


def _copy_out_stmts(
    dst_param: str,
    src_expr: str,
    impl_type: rte_element.ImplementationType,
) -> list[cfile.core.Element]:
    """Emit C statements copying a state field into an OUT/INOUT pointer parameter."""
    if _is_c_array(impl_type):
        return [
            C.if_statement(
                f"{dst_param} != NULL",
                C.sequence([C.statement(f"(void)memcpy({dst_param}, &{src_expr}, sizeof({src_expr}))")]),
            )
        ]
    return [
        C.if_statement(
            f"{dst_param} != NULL",
            C.sequence([C.statement(f"*{dst_param} = {src_expr}")]),
        )
    ]


def _return_read_expr(src_expr: str, impl_type: rte_element.ImplementationType) -> str:
    """Return C expression matching ``_make_read_return_type`` for a state field."""
    if _is_c_array(impl_type):
        return _array_decay_expr(src_expr, impl_type)
    if _is_record_or_union(impl_type):
        return f"&{src_expr}"
    return src_expr


def _return_ref_expr(src_expr: str, impl_type: rte_element.ImplementationType) -> str:
    """Return C expression matching ``_make_ref_return_type`` for a state field."""
    if _is_c_array(impl_type):
        return _array_decay_expr(src_expr, impl_type)
    return f"&{src_expr}"


@dataclass
class _ImplicitHandleInfo:
    field_name: str
    runnable_name: str
    port_name: str
    de_name: str
    impl_type: rte_element.ImplementationType
    has_status: bool
    is_write: bool

    @property
    def de_type_name(self) -> str:
        """C typedef name Rte_DE_<T> or Rte_DES_<T>."""
        prefix = "Rte_DES_" if self.has_status else "Rte_DE_"
        return f"{prefix}{self.impl_type.symbol_name}"


class TestDoubleGenerator:  # pylint: disable=too-many-instance-attributes
    """Generates pure-C99 RTE Test Double files (``Rte_<SWC>_Test.h`` and ``Rte_<SWC>_Test.c``)."""

    def __init__(
        self,
        component: ComponentModel,
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
        *,
        default_queue_length: int = 8,
    ) -> None:
        self.component = component
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.default_queue_length = max(1, int(default_queue_length))
        self.writer = cfile.Writer(self.style)
        self._port_by_name: dict[str, ResolvedPort] = {p.name: p for p in component.ports}
        self._implicit_handles: list[_ImplicitHandleInfo] = self._collect_implicit_handles()
        self._implicit_by_port_de: dict[tuple[str, str], list[_ImplicitHandleInfo]] = {}
        for handle in self._implicit_handles:
            self._implicit_by_port_de.setdefault((handle.port_name, handle.de_name), []).append(handle)
        self._mode_events_by_port: dict[tuple[str, str], list[ResolvedModeSwitchEvent]] = {}
        for evt in component.mode_switch_events:
            self._mode_events_by_port.setdefault((evt.port_name, evt.mode_group_prototype_name), []).append(evt)

    @property
    def sym(self) -> str:
        """Component C symbol name."""
        return self.component.symbol_name

    @property
    def multi(self) -> bool:
        """Return True if the SWC supports multiple instantiation."""
        return self.component.supports_multiple_instantiation

    @property
    def prefix(self) -> str:
        """C identifier prefix for test double APIs (``Rte_Test_<SWC>``)."""
        return f"Rte_Test_{self.sym}"

    @property
    def header_filename(self) -> str:
        """Generated test double header filename (``Rte_<SWC>_Test.h``)."""
        return f"Rte_{self.sym}_Test.h"

    @property
    def source_filename(self) -> str:
        """Generated test double source filename (``Rte_<SWC>_Test.c``)."""
        return f"Rte_{self.sym}_Test.c"

    def write_header_str(self) -> str:
        """Render ``Rte_<SWC>_Test.h`` contents as a string."""
        return self.writer.write_str(self.build_header_sequence())

    def write_source_str(self) -> str:
        """Render ``Rte_<SWC>_Test.c`` contents as a string."""
        return self.writer.write_str(self.build_source_sequence())

    def write_files(self, dest_dir: str = ".") -> list[str]:
        """Write ``Rte_<SWC>_Test.h`` and ``Rte_<SWC>_Test.c`` into ``dest_dir``."""
        os.makedirs(dest_dir, exist_ok=True)
        h_path = os.path.join(dest_dir, self.header_filename)
        c_path = os.path.join(dest_dir, self.source_filename)
        self.writer.write_file(self.build_header_sequence(), h_path)
        self.writer.write_file(self.build_source_sequence(), c_path)
        return [h_path, c_path]

    def _collect_implicit_handles(self) -> list[_ImplicitHandleInfo]:
        seen: set[str] = set()
        result: list[_ImplicitHandleInfo] = []
        for runnable in self.component.runnables:
            for acc in runnable.data_accesses:
                if acc.access_kind not in ("IREAD", "IWRITE"):
                    continue
                field_name = f"{runnable.name}_{acc.port_name}_{acc.data_element_name}"
                if field_name in seen:
                    continue
                seen.add(field_name)
                result.append(
                    _ImplicitHandleInfo(
                        field_name=field_name,
                        runnable_name=runnable.name,
                        port_name=acc.port_name,
                        de_name=acc.data_element_name,
                        impl_type=acc.impl_type,
                        has_status=acc.has_status,
                        is_write=(acc.access_kind == "IWRITE"),
                    )
                )
        return result

    def _queue_len(self, de: ResolvedDataElement) -> int:
        if de.queue_length is not None and de.queue_length > 0:
            return de.queue_length
        return self.default_queue_length

    def _ctx_param(self, const: bool = False) -> list[cfile.core.Variable]:
        if not self.multi:
            return []
        return [C.variable("ctx", C.type(f"{self.prefix}_Context", const=const), pointer=True)]

    def _state_member_prefix(self) -> str:
        return "ctx->state." if self.multi else f"{self.prefix}."

    def _active_state_prefix(self) -> str:
        return f"{self.prefix}_ActiveCtx->state." if self.multi else f"{self.prefix}."

    def _rte_func_name(self, api_root: str, api_ext: str, take_addr: bool) -> str:
        if take_addr:
            return f"Rte_{api_root}_{api_ext}"
        if self.multi:
            return f"{self.prefix}_Impl_{api_root}_{api_ext}"
        return f"Rte_{api_root}_{self.sym}_{api_ext}"

    def _rte_func_is_static(self, take_addr: bool) -> bool:
        return self.multi and not take_addr

    def _rte_self_params(self, take_addr: bool) -> list[cfile.core.Variable]:
        if self.multi and take_addr:
            return [C.variable("self", "Rte_Instance")]
        return []

    def _rte_self_state_stmt(self, take_addr: bool) -> list[cfile.core.Element]:
        if self.multi and take_addr:
            return [
                C.statement(
                    f"{self.prefix}_Context* ctx = (self != NULL) ? "
                    f"({self.prefix}_Context*)((void*)self) : {self.prefix}_ActiveCtx"
                )
            ]
        return []

    def _rte_state_prefix(self, take_addr: bool) -> str:
        if self.multi and take_addr:
            return "ctx->state."
        return self._active_state_prefix()

    def _port_opt(self, port_name: str) -> tuple[bool, bool]:
        port = self._port_by_name.get(port_name)
        if port is None:
            return False, False
        return port.enable_take_address, port.transformer_error_handling

    # ------------------------------------------------------------------
    # Header generation (Rte_<SWC>_Test.h)
    # ------------------------------------------------------------------

    def build_header_sequence(self) -> cfile.core.Sequence:
        """Build the ``cfile`` Sequence for ``Rte_<SWC>_Test.h``."""
        guard = f"RTE_{_to_upper_snake(self.sym)}_TEST_H"
        includes = [C.include_directive(f"Rte_{self.sym}.h")]
        body = C.sequence()

        self._append_callback_typedefs(body)
        self._append_state_struct_typedef(body)
        if self.multi:
            self._append_context_struct_typedef(body)
            self._append_multi_lifecycle_decls(body)
        else:
            body.append(C.blank())
            body.append(C.declaration_statement(C.variable(self.prefix, f"{self.prefix}_State", extern=True)))
            body.append(C.blank())
            body.append(C.declaration_statement(C.function(f"{self.prefix}_Reset", "void")))

        self._append_helper_decls(body)

        if len(body) > 0 and isinstance(body.elements[0], cfile.core.Blank):
            body = C.sequence(body.elements[1:])
        return C.header_guard(guard, body, extern_c=True, includes=includes)

    def _append_callback_typedefs(self, code: cfile.core.Sequence) -> None:
        defs: list[cfile.core.Statement] = []
        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA") and port.direction in (
                "PROVIDE",
                "PROVIDE_REQUIRE",
            ):
                for de in port.data_elements:
                    if de.is_queued:
                        continue
                    cb_name = f"{self.prefix}_{port.name}_{de.name}_WriteCb"
                    defs.append(
                        C.typedef_statement(
                            cb_name,
                            C.function_pointer("", "void", params=[_make_in_param("data", de.impl_type)]),
                        )
                    )
            elif port.interface_kind == "CLIENT_SERVER" and port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                _, tx_err = self._port_opt(port.name)
                for op in port.operations:
                    params = _make_op_params(op)
                    if tx_err:
                        params.append(_transformer_err_param())
                    cb_name = f"{self.prefix}_{port.name}_{op.name}_Cb"
                    defs.append(
                        C.typedef_statement(
                            cb_name,
                            C.function_pointer("", "Std_ReturnType", params=params),
                        )
                    )
            elif port.interface_kind == "TRIGGER" and port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                for trig in port.triggers:
                    cb_name = f"{self.prefix}_{port.name}_{trig}_Cb"
                    defs.append(
                        C.typedef_statement(
                            cb_name,
                            C.function_pointer("", "Std_ReturnType"),
                        )
                    )
        if defs:
            code.append(C.blank())
            code.extend(C.sequence(defs))

    def _append_state_struct_typedef(self, code: cfile.core.Sequence) -> None:  # pylint: disable=too-many-branches
        members: list[cfile.core.StructMember] = []
        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    members.append(self._build_sr_state_member(port, de))
            elif port.interface_kind == "PARAMETER":
                for prm in port.data_elements:
                    sub = C.struct(None, [C.struct_member("value", prm.impl_type.symbol_name)])
                    members.append(C.struct_member(f"{port.name}_{prm.name}", sub))
            elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
                members.append(self._build_mode_state_member(port, port.mode_group, port.mode_group_prototype_name))
            elif port.interface_kind == "CLIENT_SERVER" and port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                for op in port.operations:
                    members.append(self._build_cs_state_member(port, op))
            elif port.interface_kind == "TRIGGER" and port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                for trig in port.triggers:
                    sub = C.struct(
                        None,
                        [
                            C.struct_member("trigger_count", "uint32"),
                            C.struct_member("status", "Std_ReturnType"),
                            C.struct_member("callback", f"{self.prefix}_{port.name}_{trig}_Cb"),
                        ],
                    )
                    members.append(C.struct_member(f"{port.name}_{trig}", sub))

        for cdata in self.component.cdata_params:
            sub = C.struct(None, [C.struct_member("value", cdata.impl_type.symbol_name)])
            members.append(C.struct_member(f"CData_{cdata.name}", sub))

        for pim in self.component.pims:
            pim_t = self._pim_c_type(pim)
            if pim_t is not None:
                members.append(C.struct_member(f"Pim_{pim.name}", pim_t))

        for irv in self.component.irvs:
            sub = C.struct(None, [C.struct_member("value", irv.impl_type.symbol_name)])
            members.append(C.struct_member(f"Irv_{irv.name}", sub))

        for ea_name in self.component.exclusive_areas:
            sub = C.struct(
                None,
                [
                    C.struct_member("enter_count", "uint32"),
                    C.struct_member("exit_count", "uint32"),
                    C.struct_member("depth", "uint32"),
                    C.struct_member("underflow", "boolean"),
                ],
            )
            members.append(C.struct_member(f"Ea_{ea_name}", sub))

        if not members:
            members.append(C.struct_member("_dummy", "uint8"))

        code.append(C.blank())
        code.append(C.typedef_statement(f"{self.prefix}_State", C.struct(None, members)))

    def _pim_c_type(self, pim: ResolvedPim) -> str | None:
        if pim.is_ar_typed and pim.impl_type is not None:
            return pim.impl_type.symbol_name
        return pim.c_type_name

    def _build_sr_state_member(self, port: ResolvedPort, de: ResolvedDataElement) -> cfile.core.StructMember:
        field_name = f"{port.name}_{de.name}"
        if de.is_queued:
            qlen = self._queue_len(de)
            sub_members = [
                C.struct_member("items", de.impl_type.symbol_name, array=qlen),
                C.struct_member("head", "uint32"),
                C.struct_member("tail", "uint32"),
                C.struct_member("count", "uint32"),
                C.struct_member("overflowed", "boolean"),
                C.struct_member("send_count", "uint32"),
                C.struct_member("receive_count", "uint32"),
                C.struct_member("status", "Std_ReturnType"),
                C.struct_member("feedback_status", "Std_ReturnType"),
            ]
            return C.struct_member(field_name, C.struct(None, sub_members))

        sub_members = [
            C.struct_member("value", de.impl_type.symbol_name),
            C.struct_member("status", "Std_ReturnType"),
        ]
        if port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
            sub_members.extend([
                C.struct_member("read_count", "uint32"),
                C.struct_member("updated", "boolean"),
            ])
        if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
            sub_members.extend([
                C.struct_member("feedback_status", "Std_ReturnType"),
                C.struct_member("write_count", "uint32"),
                C.struct_member("invalidate_count", "uint32"),
                C.struct_member("invalidated", "boolean"),
                C.struct_member("on_write", f"{self.prefix}_{port.name}_{de.name}_WriteCb"),
            ])
        return C.struct_member(field_name, C.struct(None, sub_members))

    def _build_mode_state_member(
        self,
        port: ResolvedPort,
        mode_group: ResolvedModeGroup,
        mg_proto_name: str,
    ) -> cfile.core.StructMember:
        mode_t = _mode_c_type(mode_group)
        sub_members = [
            C.struct_member("current_mode", mode_t),
            C.struct_member("previous_mode", mode_t),
            C.struct_member("next_mode", mode_t),
            C.struct_member("mode_count", "uint32"),
            C.struct_member("switch_count", "uint32"),
            C.struct_member("status", "Std_ReturnType"),
            C.struct_member("ack_status", "Std_ReturnType"),
        ]
        return C.struct_member(f"{port.name}_{mg_proto_name}", C.struct(None, sub_members))

    def _build_cs_state_member(self, port: ResolvedPort, op: ResolvedOperation) -> cfile.core.StructMember:
        sub_members: list[cfile.core.StructMember] = [
            C.struct_member("call_count", "uint32"),
            C.struct_member("result_count", "uint32"),
            C.struct_member("pending", "boolean"),
            C.struct_member("status", "Std_ReturnType"),
            C.struct_member("result_status", "Std_ReturnType"),
            C.struct_member("callback", f"{self.prefix}_{port.name}_{op.name}_Cb"),
        ]
        for arg in op.arguments:
            if arg.direction in (ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT):
                sub_members.append(C.struct_member(f"in_{arg.name}", arg.impl_type.symbol_name))
            if arg.direction in (ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT):
                sub_members.append(C.struct_member(f"out_{arg.name}", arg.impl_type.symbol_name))
        return C.struct_member(f"{port.name}_{op.name}", C.struct(None, sub_members))

    def _append_context_struct_typedef(self, code: cfile.core.Sequence) -> None:
        ctx_members: list[cfile.core.StructMember] = [
            C.struct_member("cds", f"Rte_CDS_{self.sym}"),
            C.struct_member("state", f"{self.prefix}_State"),
        ]
        for handle in self._implicit_handles:
            ctx_members.append(C.struct_member(f"de_{handle.field_name}", handle.de_type_name))
        code.append(C.blank())
        code.append(C.typedef_statement(f"{self.prefix}_Context", C.struct(None, ctx_members)))

    def _append_multi_lifecycle_decls(self, code: cfile.core.Sequence) -> None:
        code.append(C.blank())
        code.append(
            C.declaration_statement(C.function(f"{self.prefix}_Init", "Rte_Instance", params=self._ctx_param()))
        )
        code.append(C.declaration_statement(C.function(f"{self.prefix}_Select", "void", params=self._ctx_param())))
        code.append(C.declaration_statement(C.function(f"{self.prefix}_Reset", "void", params=self._ctx_param())))

    def _append_helper_decls(self, code: cfile.core.Sequence) -> None:  # pylint: disable=too-many-branches
        decls: list[cfile.core.Statement] = []
        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    decls.extend(self._build_sr_helper_decls(port, de))
            elif port.interface_kind == "PARAMETER":
                for prm in port.data_elements:
                    ext = f"{port.name}_{prm.name}"
                    decls.append(
                        C.declaration_statement(
                            C.function(
                                f"{self.prefix}_SetPrm_{ext}",
                                "void",
                                params=self._ctx_param() + [_make_in_param("value", prm.impl_type)],
                            )
                        )
                    )
                    decls.append(
                        C.declaration_statement(
                            C.function(
                                f"{self.prefix}_GetPrm_{ext}",
                                _make_read_return_type(prm.impl_type),
                                params=self._ctx_param(const=True),
                            )
                        )
                    )
            elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
                decls.extend(self._build_mode_helper_decls(port, port.mode_group, port.mode_group_prototype_name))
            elif port.interface_kind == "CLIENT_SERVER" and port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                for op in port.operations:
                    decls.extend(self._build_cs_helper_decls(port, op))
            elif port.interface_kind == "TRIGGER" and port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                for trig in port.triggers:
                    ext = f"{port.name}_{trig}"
                    decls.extend([
                        C.declaration_statement(
                            C.function(
                                f"{self.prefix}_GetTriggerCount_{ext}", "uint32", params=self._ctx_param(const=True)
                            )
                        ),
                        C.declaration_statement(
                            C.function(
                                f"{self.prefix}_SetStatus_{ext}",
                                "void",
                                params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                            )
                        ),
                        C.declaration_statement(
                            C.function(
                                f"{self.prefix}_SetCallback_{ext}",
                                "void",
                                params=self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_Cb")],
                            )
                        ),
                    ])

        for cdata in self.component.cdata_params:
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_SetCData_{cdata.name}",
                        "void",
                        params=self._ctx_param() + [_make_in_param("value", cdata.impl_type)],
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_GetCData_{cdata.name}",
                        _make_read_return_type(cdata.impl_type),
                        params=self._ctx_param(const=True),
                    )
                )
            )

        for pim in self.component.pims:
            ret_t = self._pim_ref_return_type(pim)
            if ret_t is not None:
                decls.append(
                    C.declaration_statement(
                        C.function(f"{self.prefix}_GetPim_{pim.name}", ret_t, params=self._ctx_param())
                    )
                )

        for irv in self.component.irvs:
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_SetIrv_{irv.name}",
                        "void",
                        params=self._ctx_param() + [_make_in_param("value", irv.impl_type)],
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_GetIrv_{irv.name}",
                        _make_read_return_type(irv.impl_type),
                        params=self._ctx_param(const=True),
                    )
                )
            )

        if self.component.exclusive_areas:
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_AreExclusiveAreasBalanced",
                        "boolean",
                        params=self._ctx_param(const=True),
                    )
                )
            )

        if decls:
            code.append(C.blank())
            code.extend(C.sequence(decls))

    def _pim_ref_return_type(self, pim: ResolvedPim) -> cfile.core.DataType | None:
        if pim.is_ar_typed and pim.impl_type is not None:
            return _make_ref_return_type(pim.impl_type)
        if pim.c_type_name:
            return C.type(pim.c_type_name, pointer=True)
        return None

    def _build_sr_helper_decls(self, port: ResolvedPort, de: ResolvedDataElement) -> list[cfile.core.Statement]:
        ext = f"{port.name}_{de.name}"
        decls: list[cfile.core.Statement] = []
        if de.is_queued:
            if port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                decls.append(
                    C.declaration_statement(
                        C.function(
                            f"{self.prefix}_Push_{ext}",
                            "boolean",
                            params=self._ctx_param() + [_make_in_param("value", de.impl_type)],
                        )
                    )
                )
            if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                decls.append(
                    C.declaration_statement(
                        C.function(
                            f"{self.prefix}_Pop_{ext}",
                            "boolean",
                            params=self._ctx_param() + [_make_out_param("value", de.impl_type)],
                        )
                    )
                )
                decls.append(
                    C.declaration_statement(
                        C.function(
                            f"{self.prefix}_SetFeedbackStatus_{ext}",
                            "void",
                            params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                        )
                    )
                )
            decls.append(
                C.declaration_statement(
                    C.function(f"{self.prefix}_QueueCount_{ext}", "uint32", params=self._ctx_param(const=True))
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_SetStatus_{ext}",
                        "void",
                        params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                    )
                )
            )
            return decls

        if port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_Set_{ext}",
                        "void",
                        params=self._ctx_param() + [_make_in_param("value", de.impl_type)],
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(f"{self.prefix}_GetReadCount_{ext}", "uint32", params=self._ctx_param(const=True))
                )
            )
        if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_Get_{ext}",
                        _make_read_return_type(de.impl_type),
                        params=self._ctx_param(const=True),
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(f"{self.prefix}_GetWriteCount_{ext}", "uint32", params=self._ctx_param(const=True))
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(f"{self.prefix}_IsInvalidated_{ext}", "boolean", params=self._ctx_param(const=True))
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_GetInvalidateCount_{ext}", "uint32", params=self._ctx_param(const=True)
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_SetFeedbackStatus_{ext}",
                        "void",
                        params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                    )
                )
            )
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_SetOnWriteCallback_{ext}",
                        "void",
                        params=self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_WriteCb")],
                    )
                )
            )
        decls.append(
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetStatus_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                )
            )
        )
        return decls

    def _build_mode_helper_decls(
        self,
        port: ResolvedPort,
        mode_group: ResolvedModeGroup,
        mg_proto_name: str,
    ) -> list[cfile.core.Statement]:
        ext = f"{port.name}_{mg_proto_name}"
        mode_t = _mode_c_type(mode_group)
        decls: list[cfile.core.Statement] = [
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetMode_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("mode", mode_t)],
                )
            ),
            C.declaration_statement(
                C.function(f"{self.prefix}_GetMode_{ext}", mode_t, params=self._ctx_param(const=True))
            ),
            C.declaration_statement(
                C.function(f"{self.prefix}_GetPreviousMode_{ext}", mode_t, params=self._ctx_param(const=True))
            ),
            C.declaration_statement(
                C.function(f"{self.prefix}_GetModeCount_{ext}", "uint32", params=self._ctx_param(const=True))
            ),
            C.declaration_statement(
                C.function(f"{self.prefix}_GetSwitchCount_{ext}", "uint32", params=self._ctx_param(const=True))
            ),
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetStatus_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                )
            ),
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetAckStatus_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                )
            ),
        ]
        if (port.name, mg_proto_name) in self._mode_events_by_port:
            decls.append(
                C.declaration_statement(
                    C.function(
                        f"{self.prefix}_TransitionMode_{ext}",
                        "void",
                        params=self._ctx_param() + [C.variable("newMode", mode_t)],
                    )
                )
            )
        return decls

    def _build_cs_helper_decls(self, port: ResolvedPort, op: ResolvedOperation) -> list[cfile.core.Statement]:
        ext = f"{port.name}_{op.name}"
        decls: list[cfile.core.Statement] = [
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetStatus_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                )
            ),
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetResultStatus_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                )
            ),
            C.declaration_statement(
                C.function(
                    f"{self.prefix}_SetCallback_{ext}",
                    "void",
                    params=self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_Cb")],
                )
            ),
            C.declaration_statement(
                C.function(f"{self.prefix}_GetCallCount_{ext}", "uint32", params=self._ctx_param(const=True))
            ),
        ]
        for arg in op.arguments:
            if arg.direction in (ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT):
                decls.append(
                    C.declaration_statement(
                        C.function(
                            f"{self.prefix}_GetIn_{ext}_{arg.name}",
                            _make_read_return_type(arg.impl_type),
                            params=self._ctx_param(const=True),
                        )
                    )
                )
            if arg.direction in (ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT):
                decls.append(
                    C.declaration_statement(
                        C.function(
                            f"{self.prefix}_SetOut_{ext}_{arg.name}",
                            "void",
                            params=self._ctx_param() + [_make_in_param("value", arg.impl_type)],
                        )
                    )
                )
        return decls

    # ------------------------------------------------------------------
    # Source generation (Rte_<SWC>_Test.c)
    # ------------------------------------------------------------------

    def build_source_sequence(self) -> cfile.core.Sequence:
        """Build the ``cfile`` Sequence for ``Rte_<SWC>_Test.c``."""
        code = C.sequence([
            C.include_directive("stddef.h", sys=True),
            C.include_directive("string.h", sys=True),
            C.define_directive("RTE_CORE"),
            C.include_directive(f"Rte_{self.sym}.h"),
            C.include_directive(self.header_filename),
        ])

        # 1. Static composite ARXML init constants
        composite_inits = self._collect_composite_init_constants()
        if composite_inits:
            code.append(C.blank())
            for var_name, c_type, c_init in composite_inits:
                code.append(C.declaration_statement(C.variable(var_name, c_type, static=True, const=True), c_init))

        # 2. Global state / implicit handles / active multi-instance context
        code.append(C.blank())
        if self.multi:
            code.append(
                C.declaration_statement(
                    C.variable(f"{self.prefix}_ActiveCtx", f"{self.prefix}_Context", static=True, pointer=True),
                    "NULL",
                )
            )
        else:
            code.append(C.declaration_statement(C.variable(self.prefix, f"{self.prefix}_State")))
            for handle in self._implicit_handles:
                code.append(
                    C.declaration_statement(
                        C.variable(f"{self.prefix}_De_{handle.field_name}", handle.de_type_name, static=True)
                    )
                )

        # 3. Concrete RTE API implementations (must precede CDS wiring for multi/indirect ports)
        cds_bindings = self._append_rte_api_implementations(code)

        # 4. Single-instance CDS & Rte_Inst_<SWC> (or multi-instance Init/Select)
        if self.multi:
            self._append_multi_lifecycle_impls(code, cds_bindings)
        else:
            self._append_single_cds_and_reset_impl(code, cds_bindings)

        # 5. Stub / Spy helper implementations
        self._append_helper_impls(code)
        return code

    def _eval_and_build_init(
        self,
        init_value: object,
        impl_type: rte_element.ImplementationType,
        app_type: object = None,
    ) -> tuple[bool, CInitValue]:
        """Evaluate an ARXML init_value and return (is_composite, cfile_initializer)."""
        evaluated = evaluate_value(
            init_value,
            self.component.workspace,
            impl_type=impl_type,
            app_type=app_type,  # type: ignore[arg-type]
        )
        c_init = build_c_initializer(evaluated, impl_type)
        is_composite = _is_c_array(impl_type) or _is_record_or_union(impl_type)
        return is_composite, c_init

    def _collect_composite_init_constants(self) -> list[tuple[str, str, CInitValue]]:
        result: list[tuple[str, str, CInitValue]] = []
        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA", "PARAMETER"):
                for de in port.data_elements:
                    if de.is_queued or de.init_value is None:
                        continue
                    is_comp, c_init = self._eval_and_build_init(de.init_value, de.impl_type, de.app_type)
                    if is_comp:
                        result.append((f"{self.prefix}_Init_{port.name}_{de.name}", de.impl_type.symbol_name, c_init))
        for cdata in self.component.cdata_params:
            if cdata.init_value is None:
                continue
            is_comp, c_init = self._eval_and_build_init(cdata.init_value, cdata.impl_type, cdata.app_type)
            if is_comp:
                result.append((f"{self.prefix}_Init_CData_{cdata.name}", cdata.impl_type.symbol_name, c_init))
        for irv in self.component.irvs:
            if irv.init_value is None:
                continue
            is_comp, c_init = self._eval_and_build_init(irv.init_value, irv.impl_type, irv.app_type)
            if is_comp:
                result.append((f"{self.prefix}_Init_Irv_{irv.name}", irv.impl_type.symbol_name, c_init))
        return result

    def _append_rte_api_implementations(self, code: cfile.core.Sequence) -> dict[str, str]:
        """Emit every RTE API function declared in Rte_<SWC>.h and return CDS fp bindings."""
        emitted: set[str] = set()
        cds_bindings: dict[str, str] = {}

        def _emit_fn(
            api_root: str,
            api_ext: str,
            ret_t: str | cfile.core.DataType,
            params: list[cfile.core.Variable],
            body_stmts: list[cfile.core.Element],
            take_addr: bool,
            bind_in_cds: bool = True,
        ) -> str:
            key = f"{api_root}_{api_ext}"
            fn_name = self._rte_func_name(api_root, api_ext, take_addr)
            if key in emitted:
                return fn_name
            emitted.add(key)
            if self.multi and not take_addr and bind_in_cds:
                cds_bindings[key] = fn_name
            full_params = self._rte_self_params(take_addr) + params
            fn = C.function(fn_name, ret_t, static=self._rte_func_is_static(take_addr), params=full_params)
            code.append(C.blank())
            code.append(C.declaration(fn, C.sequence(body_stmts)))
            return fn_name

        # Component-wide PIMs (single-instance function; multi uses CDS pointer directly)
        if not self.multi:
            for pim in self.component.pims:
                ret_t = self._pim_ref_return_type(pim)
                if ret_t is None:
                    continue
                if pim.is_ar_typed and pim.impl_type is not None:
                    expr = _return_ref_expr(f"{self.prefix}.Pim_{pim.name}", pim.impl_type)
                else:
                    expr = f"&{self.prefix}.Pim_{pim.name}"
                _emit_fn("Pim", pim.name, ret_t, [], [C.return_statement(expr)], take_addr=False)

        # Component-wide CData
        for cdata in self.component.cdata_params:
            st = self._rte_state_prefix(False)
            ret_expr = _return_read_expr(f"{st}CData_{cdata.name}.value", cdata.impl_type)
            _emit_fn(
                "CData",
                cdata.name,
                _make_read_return_type(cdata.impl_type),
                [],
                [C.return_statement(ret_expr)],
                take_addr=False,
            )

        # Runnable-scoped APIs
        for runnable in self.component.runnables:
            for acc in runnable.data_accesses:
                self._emit_data_access_rte_fns(runnable.name, acc, _emit_fn)
            for call in runnable.server_calls:
                self._emit_cs_rte_fns(call.port_name, call.operation, call.is_async, call.has_result_point,
                                      call.no_return_value, _emit_fn)
            for m_acc in runnable.mode_accesses:
                self._emit_mode_rte_fns(m_acc.access_kind, m_acc.port_name, m_acc.mode_group_prototype_name,
                                        m_acc.mode_group, m_acc.has_ack, m_acc.no_return_value, _emit_fn)
            for trig in runnable.triggers:
                self._emit_trigger_rte_fn(trig.port_name, trig.trigger_name, _emit_fn)
            for p_acc in runnable.param_accesses:
                if not p_acc.is_local and p_acc.port_name is not None:
                    self._emit_prm_rte_fn(p_acc.port_name, p_acc.param_name, p_acc.impl_type, _emit_fn)
            for irv_acc in runnable.irv_accesses:
                self._emit_irv_rte_fns(runnable.name, irv_acc.irv_name, irv_acc.impl_type, irv_acc.is_implicit,
                                       irv_acc.direction, _emit_fn)
            for ea_name in runnable.exclusive_areas:
                self._emit_ea_rte_fns(ea_name, _emit_fn)

        # Ensure functions exist for any indirect ports even if no runnable explicitly accessed them
        def _emit_indirect_fn(
            api_root: str,
            api_ext: str,
            ret_t: str | cfile.core.DataType,
            params: list[cfile.core.Variable],
            body_stmts: list[cfile.core.Element],
            take_addr: bool,
        ) -> str:
            return _emit_fn(api_root, api_ext, ret_t, params, body_stmts, take_addr, bind_in_cds=False)

        self._emit_indirect_port_fallback_fns(_emit_indirect_fn, cds_bindings)

        return cds_bindings

    def _emit_data_access_rte_fns(  # pylint: disable=too-many-branches,too-many-locals
        self,
        rn: str,
        acc: ResolvedVariableAccess,
        emit_fn: object,
    ) -> None:
        ext = f"{acc.port_name}_{acc.data_element_name}"
        imp_ext = f"{rn}_{ext}"
        take_addr, tx_err = self._port_opt(acc.port_name)
        ret_std = "void" if acc.no_return_value else "Std_ReturnType"
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)
        port = self._port_by_name.get(acc.port_name)
        de = next((d for d in port.data_elements if d.name == acc.data_element_name), None) if port else None
        qlen = self._queue_len(de) if de is not None else self.default_queue_length

        if acc.access_kind == "READ":
            params = [_make_out_param("data", acc.impl_type)]
            stmts: list[cfile.core.Element] = list(preamble)
            if tx_err:
                params.append(_transformer_err_param())
                stmts.append(C.statement("(void)transformerError"))
            stmts.extend([
                C.statement(f"{st}{ext}.read_count++"),
                C.statement(f"{st}{ext}.updated = FALSE"),
                *_copy_out_stmts("data", f"{st}{ext}.value", acc.impl_type),
                C.return_statement(f"{st}{ext}.status"),
            ])
            emit_fn("Read", ext, "Std_ReturnType", params, stmts, take_addr)  # type: ignore[operator]
            if acc.enable_update:
                u_stmts = list(preamble) + [C.return_statement(f"{st}{ext}.updated")]
                emit_fn("IsUpdated", ext, "boolean", [], u_stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind == "DREAD":
            stmts = list(preamble) + [
                C.statement(f"{st}{ext}.read_count++"),
                C.statement(f"{st}{ext}.updated = FALSE"),
                C.return_statement(_return_read_expr(f"{st}{ext}.value", acc.impl_type)),
            ]
            emit_fn("DRead", ext, _make_read_return_type(acc.impl_type), [], stmts, take_addr)  # type: ignore[operator]
            if acc.enable_update:
                u_stmts = list(preamble) + [C.return_statement(f"{st}{ext}.updated")]
                emit_fn("IsUpdated", ext, "boolean", [], u_stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind == "RECEIVE":
            params = [_make_out_param("data", acc.impl_type)]
            stmts = list(preamble)
            if tx_err:
                params.append(_transformer_err_param())
                stmts.append(C.statement("(void)transformerError"))
            stmts.extend([
                C.statement(f"{st}{ext}.receive_count++"),
                C.if_statement(
                    f"{st}{ext}.status != RTE_E_OK",
                    C.sequence([C.return_statement(f"{st}{ext}.status")]),
                ),
                C.if_statement(
                    f"{st}{ext}.count == 0U",
                    C.sequence([C.return_statement("RTE_E_NO_DATA")]),
                ),
                *_copy_out_stmts("data", f"{st}{ext}.items[{st}{ext}.head]", acc.impl_type),
                C.statement(f"{st}{ext}.head = ({st}{ext}.head + 1U) % {qlen}U"),
                C.statement(f"{st}{ext}.count--"),
                C.if_statement(
                    f"{st}{ext}.overflowed != FALSE",
                    C.sequence([
                        C.statement(f"{st}{ext}.overflowed = FALSE"),
                        C.return_statement("RTE_E_LOST_DATA"),
                    ]),
                ),
                C.return_statement("RTE_E_OK"),
            ])
            emit_fn("Receive", ext, "Std_ReturnType", params, stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind == "WRITE":
            params = [_make_in_param("data", acc.impl_type)]
            stmts = list(preamble)
            if tx_err:
                params.append(_transformer_err_param())
                stmts.append(C.statement("(void)transformerError"))
            stmts.extend([
                C.statement(f"{st}{ext}.write_count++"),
                C.statement(f"{st}{ext}.invalidated = FALSE"),
                *_copy_in_stmts(f"{st}{ext}.value", "data", acc.impl_type),
                C.if_statement(
                    f"{st}{ext}.on_write != NULL",
                    C.sequence([C.statement(f"{st}{ext}.on_write(data)")]),
                ),
            ])
            if not acc.no_return_value:
                stmts.append(C.return_statement(f"{st}{ext}.status"))
            emit_fn("Write", ext, ret_std, params, stmts, take_addr)  # type: ignore[operator]
            if acc.has_invalidation:
                inv_stmts: list[cfile.core.Element] = list(preamble) + [
                    C.statement(f"{st}{ext}.invalidate_count++"),
                    C.statement(f"{st}{ext}.invalidated = TRUE"),
                ]
                if not acc.no_return_value:
                    inv_stmts.append(C.return_statement(f"{st}{ext}.status"))
                emit_fn("Invalidate", ext, ret_std, [], inv_stmts, take_addr)  # type: ignore[operator]
            if acc.has_feedback:
                fb_stmts = list(preamble) + [C.return_statement(f"{st}{ext}.feedback_status")]
                emit_fn("Feedback", ext, "Std_ReturnType", [], fb_stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind == "SEND":
            params = [_make_in_param("data", acc.impl_type)]
            stmts = list(preamble)
            if tx_err:
                params.append(_transformer_err_param())
                stmts.append(C.statement("(void)transformerError"))
            stmts.extend([
                C.statement(f"{st}{ext}.send_count++"),
                C.if_statement(
                    f"{st}{ext}.status != RTE_E_OK",
                    C.sequence([
                        C.return_statement(f"{st}{ext}.status") if not acc.no_return_value else C.return_statement()
                    ]),
                ),
                C.if_statement(
                    f"{st}{ext}.count >= {qlen}U",
                    C.sequence([
                        C.statement(f"{st}{ext}.overflowed = TRUE"),
                        C.return_statement("RTE_E_LIMIT") if not acc.no_return_value else C.return_statement(),
                    ]),
                ),
                *_copy_in_stmts(f"{st}{ext}.items[{st}{ext}.tail]", "data", acc.impl_type),
                C.statement(f"{st}{ext}.tail = ({st}{ext}.tail + 1U) % {qlen}U"),
                C.statement(f"{st}{ext}.count++"),
            ])
            if not acc.no_return_value:
                stmts.append(C.return_statement("RTE_E_OK"))
            emit_fn("Send", ext, ret_std, params, stmts, take_addr)  # type: ignore[operator]
            if acc.has_feedback:
                fb_stmts = list(preamble) + [C.return_statement(f"{st}{ext}.feedback_status")]
                emit_fn("Feedback", ext, "Std_ReturnType", [], fb_stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind in ("IREAD", "IWRITE"):
            self._emit_implicit_sr_rte_fns(imp_ext, ext, acc, take_addr, emit_fn)

    def _emit_implicit_sr_rte_fns(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        imp_ext: str,
        ext: str,
        acc: ResolvedVariableAccess,
        take_addr: bool,
        emit_fn: object,
    ) -> None:
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)
        de_expr = (
            f"ctx->de_{imp_ext}" if (self.multi and take_addr)
            else f"{self.prefix}_ActiveCtx->de_{imp_ext}" if self.multi
            else f"{self.prefix}_De_{imp_ext}"
        )

        if acc.access_kind == "IREAD":
            if not self.multi or take_addr:
                r_stmts = list(preamble) + [
                    C.statement(f"{st}{ext}.read_count++"),
                    C.return_statement(_return_read_expr(f"{de_expr}.value", acc.impl_type)),
                ]
                emit_fn(  # type: ignore[operator]
                    "IRead", imp_ext, _make_read_return_type(acc.impl_type), [], r_stmts, take_addr
                )
                ref_stmts = list(preamble) + [
                    C.statement(f"{st}{ext}.read_count++"),
                    C.return_statement(_return_ref_expr(f"{de_expr}.value", acc.impl_type)),
                ]
                emit_fn(  # type: ignore[operator]
                    "IReadRef", imp_ext, _make_ref_return_type(acc.impl_type, const=True), [], ref_stmts, take_addr
                )
                if acc.has_status:
                    s_stmts = list(preamble) + [C.return_statement(f"{de_expr}.status")]
                    emit_fn("IStatus", imp_ext, "Std_ReturnType", [], s_stmts, take_addr)  # type: ignore[operator]
        elif acc.access_kind == "IWRITE":
            needs_iwrite_fn = (not self.multi) or take_addr or (not _is_scalar_or_ptr(acc.impl_type))
            if needs_iwrite_fn:
                w_stmts = list(preamble) + [
                    C.statement(f"{st}{ext}.write_count++"),
                    C.statement(f"{st}{ext}.invalidated = FALSE"),
                    *_copy_in_stmts(f"{de_expr}.value", "data", acc.impl_type),
                    *_copy_in_stmts(f"{st}{ext}.value", "data", acc.impl_type),
                ]
                emit_fn(  # type: ignore[operator]
                    "IWrite", imp_ext, "void", [_make_in_param("data", acc.impl_type)], w_stmts, take_addr
                )
            if not self.multi or take_addr:
                ref_stmts = list(preamble) + [
                    C.statement(f"{st}{ext}.write_count++"),
                    C.return_statement(_return_ref_expr(f"{de_expr}.value", acc.impl_type)),
                ]
                emit_fn(  # type: ignore[operator]
                    "IWriteRef", imp_ext, _make_ref_return_type(acc.impl_type), [], ref_stmts, take_addr
                )
                if acc.has_status:
                    s_stmts = list(preamble) + [C.return_statement(f"{de_expr}.status")]
                    emit_fn("IStatus", imp_ext, "Std_ReturnType", [], s_stmts, take_addr)  # type: ignore[operator]
            if acc.has_invalidation:
                inv_stmts = list(preamble) + [
                    C.statement(f"{st}{ext}.invalidate_count++"),
                    C.statement(f"{st}{ext}.invalidated = TRUE"),
                ]
                emit_fn("IInvalidate", imp_ext, "void", [], inv_stmts, take_addr)  # type: ignore[operator]

    def _emit_cs_rte_fns(  # pylint: disable=too-many-arguments,too-many-positional-arguments,too-many-locals
        self,
        port_name: str,
        op: ResolvedOperation,
        is_async: bool,
        has_result_point: bool,
        no_return_value: bool,
        emit_fn: object,
    ) -> None:
        ext = f"{port_name}_{op.name}"
        take_addr, tx_err = self._port_opt(port_name)
        ret_std = "void" if no_return_value else "Std_ReturnType"
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)

        if is_async:
            in_params = _make_op_params(op, {ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT})
            stmts: list[cfile.core.Element] = list(preamble)
            if tx_err:
                in_params.append(_transformer_err_param())
                stmts.append(C.statement("(void)transformerError"))
            stmts.append(C.statement(f"{st}{ext}.call_count++"))
            stmts.append(C.statement(f"{st}{ext}.pending = TRUE"))
            for arg in op.arguments:
                if arg.direction == ar_enum.ArgumentDirection.IN:
                    stmts.extend(_copy_in_stmts(f"{st}{ext}.in_{arg.name}", arg.name, arg.impl_type))
                elif arg.direction == ar_enum.ArgumentDirection.INOUT:
                    if _is_c_array(arg.impl_type):
                        stmts.extend(_copy_in_stmts(f"{st}{ext}.in_{arg.name}", arg.name, arg.impl_type))
                    else:
                        stmts.append(
                            C.if_statement(
                                f"{arg.name} != NULL",
                                C.sequence([C.statement(f"{st}{ext}.in_{arg.name} = *{arg.name}")]),
                            )
                        )
            if not no_return_value:
                stmts.append(C.return_statement(f"{st}{ext}.status"))
            emit_fn("Call", ext, ret_std, in_params, stmts, take_addr)  # type: ignore[operator]

            if has_result_point:
                out_params = _make_op_params(op, {ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT})
                r_stmts: list[cfile.core.Element] = list(preamble)
                if tx_err:
                    out_params.append(_transformer_err_param())
                    r_stmts.append(C.statement("(void)transformerError"))
                r_stmts.append(C.statement(f"{st}{ext}.result_count++"))
                r_stmts.append(C.statement(f"{st}{ext}.pending = FALSE"))
                for arg in op.arguments:
                    if arg.direction in (ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT):
                        r_stmts.extend(_copy_out_stmts(arg.name, f"{st}{ext}.out_{arg.name}", arg.impl_type))
                if not no_return_value:
                    r_stmts.append(C.return_statement(f"{st}{ext}.result_status"))
                emit_fn("Result", ext, ret_std, out_params, r_stmts, take_addr)  # type: ignore[operator]
        else:
            params = _make_op_params(op)
            if tx_err:
                params.append(_transformer_err_param())
            call_args = ", ".join(p.name for p in params)
            stmts = list(preamble) + [C.statement(f"{st}{ext}.call_count++")]
            for arg in op.arguments:
                if arg.direction == ar_enum.ArgumentDirection.IN:
                    stmts.extend(_copy_in_stmts(f"{st}{ext}.in_{arg.name}", arg.name, arg.impl_type))
                elif arg.direction == ar_enum.ArgumentDirection.INOUT:
                    if _is_c_array(arg.impl_type):
                        stmts.extend(_copy_in_stmts(f"{st}{ext}.in_{arg.name}", arg.name, arg.impl_type))
                    else:
                        stmts.append(
                            C.if_statement(
                                f"{arg.name} != NULL",
                                C.sequence([C.statement(f"{st}{ext}.in_{arg.name} = *{arg.name}")]),
                            )
                        )
            cb_body: list[cfile.core.Element] = (
                [C.statement(f"(void){st}{ext}.callback({call_args})"), C.return_statement()]
                if no_return_value
                else [C.return_statement(f"{st}{ext}.callback({call_args})")]
            )
            stmts.append(C.if_statement(f"{st}{ext}.callback != NULL", C.sequence(cb_body)))
            if tx_err:
                stmts.append(C.statement("(void)transformerError"))
            for arg in op.arguments:
                if arg.direction in (ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT):
                    stmts.extend(_copy_out_stmts(arg.name, f"{st}{ext}.out_{arg.name}", arg.impl_type))
            if not no_return_value:
                stmts.append(C.return_statement(f"{st}{ext}.status"))
            emit_fn("Call", ext, ret_std, params, stmts, take_addr)  # type: ignore[operator]

    def _emit_mode_rte_fns(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        access_kind: str,
        port_name: str,
        mg_proto_name: str,
        mode_group: ResolvedModeGroup,
        has_ack: bool,
        no_return_value: bool,
        emit_fn: object,
    ) -> None:
        ext = f"{port_name}_{mg_proto_name}"
        take_addr, _ = self._port_opt(port_name)
        mode_t = _mode_c_type(mode_group)
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)

        if access_kind == "MODE":
            stmts = list(preamble) + [
                C.statement(f"{st}{ext}.mode_count++"),
                C.return_statement(f"{st}{ext}.current_mode"),
            ]
            emit_fn("Mode", ext, mode_t, [], stmts, take_addr)  # type: ignore[operator]
        elif access_kind == "SWITCH":
            ret_std = "void" if no_return_value else "Std_ReturnType"
            stmts = list(preamble) + [
                C.statement(f"{st}{ext}.switch_count++"),
                C.statement(f"{st}{ext}.previous_mode = {st}{ext}.current_mode"),
                C.statement(f"{st}{ext}.next_mode = nextMode"),
                C.statement(f"{st}{ext}.current_mode = nextMode"),
            ]
            if not no_return_value:
                stmts.append(C.return_statement(f"{st}{ext}.status"))
            emit_fn(  # type: ignore[operator]
                "Switch", ext, ret_std, [C.variable("nextMode", mode_t)], stmts, take_addr
            )
            if has_ack:
                ack_stmts = list(preamble) + [C.return_statement(f"{st}{ext}.ack_status")]
                emit_fn("SwitchAck", ext, "Std_ReturnType", [], ack_stmts, take_addr)  # type: ignore[operator]

    def _emit_trigger_rte_fn(self, port_name: str, trig_name: str, emit_fn: object) -> None:
        ext = f"{port_name}_{trig_name}"
        take_addr, _ = self._port_opt(port_name)
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)
        stmts = list(preamble) + [
            C.statement(f"{st}{ext}.trigger_count++"),
            C.if_statement(
                f"{st}{ext}.callback != NULL",
                C.sequence([C.return_statement(f"{st}{ext}.callback()")]),
            ),
            C.return_statement(f"{st}{ext}.status"),
        ]
        emit_fn("Trigger", ext, "Std_ReturnType", [], stmts, take_addr)  # type: ignore[operator]

    def _emit_prm_rte_fn(
        self,
        port_name: str,
        param_name: str,
        impl_type: rte_element.ImplementationType,
        emit_fn: object,
    ) -> None:
        ext = f"{port_name}_{param_name}"
        take_addr, _ = self._port_opt(port_name)
        st = self._rte_state_prefix(take_addr)
        preamble = self._rte_self_state_stmt(take_addr)
        stmts = list(preamble) + [C.return_statement(_return_read_expr(f"{st}{ext}.value", impl_type))]
        emit_fn("Prm", ext, _make_read_return_type(impl_type), [], stmts, take_addr)  # type: ignore[operator]

    def _emit_irv_rte_fns(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        rn: str,
        irv_name: str,
        impl_type: rte_element.ImplementationType,
        is_implicit: bool,
        direction: str,
        emit_fn: object,
    ) -> None:
        ext = f"{rn}_{irv_name}"
        st = self._rte_state_prefix(False)
        if is_implicit:
            if direction == "READ":
                emit_fn(  # type: ignore[operator]
                    "IrvIRead",
                    ext,
                    _make_read_return_type(impl_type),
                    [],
                    [C.return_statement(_return_read_expr(f"{st}Irv_{irv_name}.value", impl_type))],
                    False,
                )
            else:
                emit_fn(  # type: ignore[operator]
                    "IrvIWrite",
                    ext,
                    "void",
                    [_make_in_param("data", impl_type)],
                    _copy_in_stmts(f"{st}Irv_{irv_name}.value", "data", impl_type),
                    False,
                )
                emit_fn(  # type: ignore[operator]
                    "IrvIWriteRef",
                    ext,
                    _make_ref_return_type(impl_type),
                    [],
                    [C.return_statement(_return_ref_expr(f"{st}Irv_{irv_name}.value", impl_type))],
                    False,
                )
        else:
            if direction == "READ":
                if _is_scalar_or_ptr(impl_type):
                    emit_fn(  # type: ignore[operator]
                        "IrvRead",
                        ext,
                        _make_read_return_type(impl_type),
                        [],
                        [C.return_statement(f"{st}Irv_{irv_name}.value")],
                        False,
                    )
                else:
                    emit_fn(  # type: ignore[operator]
                        "IrvRead",
                        ext,
                        "void",
                        [_make_out_param("data", impl_type)],
                        _copy_out_stmts("data", f"{st}Irv_{irv_name}.value", impl_type),
                        False,
                    )
            else:
                emit_fn(  # type: ignore[operator]
                    "IrvWrite",
                    ext,
                    "void",
                    [_make_in_param("data", impl_type)],
                    _copy_in_stmts(f"{st}Irv_{irv_name}.value", "data", impl_type),
                    False,
                )

    def _emit_ea_rte_fns(self, ea_name: str, emit_fn: object) -> None:
        st = self._rte_state_prefix(False)
        enter_stmts = [
            C.statement(f"{st}Ea_{ea_name}.enter_count++"),
            C.statement(f"{st}Ea_{ea_name}.depth++"),
        ]
        exit_stmts = [
            C.statement(f"{st}Ea_{ea_name}.exit_count++"),
            C.if_statement(
                f"{st}Ea_{ea_name}.depth > 0U",
                C.sequence([C.statement(f"{st}Ea_{ea_name}.depth--")]),
            ).else_branch(C.sequence([C.statement(f"{st}Ea_{ea_name}.underflow = TRUE")])),
        ]
        emit_fn("Enter", ea_name, "void", [], enter_stmts, False)  # type: ignore[operator]
        emit_fn("Exit", ea_name, "void", [], exit_stmts, False)  # type: ignore[operator]

    def _emit_indirect_port_fallback_fns(  # pylint: disable=too-many-branches
        self,
        emit_fn: object,
        cds_bindings: dict[str, str],
    ) -> None:
        """Ensure every indirect port PDS member has a concrete implementation function."""
        for port in self.component.ports:
            if not port.indirect_api:
                continue
            dir_suf = _DIR_SUFFIX.get(port.direction, "P")
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    if dir_suf in ("P", "PR"):
                        acc = ResolvedVariableAccess(
                            "SEND" if de.is_queued else "WRITE",
                            port.name,
                            de.name,
                            de.impl_type,
                            is_queued=de.is_queued,
                        )
                        self._emit_data_access_rte_fns("", acc, emit_fn)
                        api = "Send" if de.is_queued else "Write"
                        cds_bindings[f"PDS_{port.name}_{api}_{de.name}"] = self._rte_func_name(
                            api, f"{port.name}_{de.name}", port.enable_take_address
                        )
                    if dir_suf in ("R", "PR"):
                        acc = ResolvedVariableAccess(
                            "RECEIVE" if de.is_queued else "READ",
                            port.name,
                            de.name,
                            de.impl_type,
                            is_queued=de.is_queued,
                        )
                        self._emit_data_access_rte_fns("", acc, emit_fn)
                        api = "Receive" if de.is_queued else "Read"
                        cds_bindings[f"PDS_{port.name}_{api}_{de.name}"] = self._rte_func_name(
                            api, f"{port.name}_{de.name}", port.enable_take_address
                        )
            elif port.interface_kind == "CLIENT_SERVER" and dir_suf in ("R", "PR"):
                for op in port.operations:
                    self._emit_cs_rte_fns(port.name, op, False, False, False, emit_fn)
                    cds_bindings[f"PDS_{port.name}_Call_{op.name}"] = self._rte_func_name(
                        "Call", f"{port.name}_{op.name}", port.enable_take_address
                    )
            elif port.interface_kind == "PARAMETER":
                for prm in port.data_elements:
                    self._emit_prm_rte_fn(port.name, prm.name, prm.impl_type, emit_fn)
                    cds_bindings[f"PDS_{port.name}_Prm_{prm.name}"] = self._rte_func_name(
                        "Prm", f"{port.name}_{prm.name}", port.enable_take_address
                    )
            elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
                mg_name = port.mode_group_prototype_name
                if dir_suf in ("P", "PR"):
                    self._emit_mode_rte_fns("SWITCH", port.name, mg_name, port.mode_group, False, False, emit_fn)
                    cds_bindings[f"PDS_{port.name}_Switch_{mg_name}"] = self._rte_func_name(
                        "Switch", f"{port.name}_{mg_name}", port.enable_take_address
                    )
                if dir_suf in ("R", "PR"):
                    self._emit_mode_rte_fns("MODE", port.name, mg_name, port.mode_group, False, False, emit_fn)
                    cds_bindings[f"PDS_{port.name}_Mode_{mg_name}"] = self._rte_func_name(
                        "Mode", f"{port.name}_{mg_name}", port.enable_take_address
                    )
            elif port.interface_kind == "TRIGGER" and dir_suf in ("P", "PR"):
                for trig in port.triggers:
                    self._emit_trigger_rte_fn(port.name, trig, emit_fn)
                    cds_bindings[f"PDS_{port.name}_Trigger_{trig}"] = self._rte_func_name(
                        "Trigger", f"{port.name}_{trig}", port.enable_take_address
                    )

    def _pds_init_entries_for_port(self, port: ResolvedPort, cds_bindings: dict[str, str]) -> list[tuple[str, str]]:
        dir_suf = _DIR_SUFFIX.get(port.direction, "P")
        entries: list[tuple[str, str]] = []
        if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
            for de in port.data_elements:
                if dir_suf in ("P", "PR"):
                    api = "Send" if de.is_queued else "Write"
                    entries.append((f"{api}_{de.name}", cds_bindings[f"PDS_{port.name}_{api}_{de.name}"]))
                if dir_suf in ("R", "PR"):
                    api = "Receive" if de.is_queued else "Read"
                    entries.append((f"{api}_{de.name}", cds_bindings[f"PDS_{port.name}_{api}_{de.name}"]))
        elif port.interface_kind == "CLIENT_SERVER" and dir_suf in ("R", "PR"):
            for op in port.operations:
                entries.append((f"Call_{op.name}", cds_bindings[f"PDS_{port.name}_Call_{op.name}"]))
        elif port.interface_kind == "PARAMETER":
            for prm in port.data_elements:
                entries.append((f"Prm_{prm.name}", cds_bindings[f"PDS_{port.name}_Prm_{prm.name}"]))
        elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
            mg_name = port.mode_group_prototype_name
            if dir_suf in ("P", "PR"):
                entries.append((f"Switch_{mg_name}", cds_bindings[f"PDS_{port.name}_Switch_{mg_name}"]))
            if dir_suf in ("R", "PR"):
                entries.append((f"Mode_{mg_name}", cds_bindings[f"PDS_{port.name}_Mode_{mg_name}"]))
        elif port.interface_kind == "TRIGGER" and dir_suf in ("P", "PR"):
            for trig in port.triggers:
                entries.append((f"Trigger_{trig}", cds_bindings[f"PDS_{port.name}_Trigger_{trig}"]))
        return entries

    def _build_reset_stmts(self, state_obj: str, de_prefix: str) -> list[cfile.core.Element]:
        """Build Reset() statements: zero-clear state, apply RTE_E_OK defaults, mode initials, and ARXML initValues."""
        st = f"{state_obj}."
        stmts: list[cfile.core.Element] = [C.statement(f"(void)memset(&{state_obj}, 0, sizeof({state_obj}))")]
        for handle in self._implicit_handles:
            de_field = f"{de_prefix}{handle.field_name}"
            stmts.append(C.statement(f"(void)memset(&{de_field}, 0, sizeof({de_field}))"))
            if handle.has_status:
                stmts.append(C.statement(f"{de_field}.status = RTE_E_OK"))

        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    ext = f"{port.name}_{de.name}"
                    stmts.append(C.statement(f"{st}{ext}.status = RTE_E_OK"))
                    if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                        stmts.append(C.statement(f"{st}{ext}.feedback_status = RTE_E_TRANSMIT_ACK"))
                    if not de.is_queued and de.init_value is not None:
                        self._append_init_assignment(
                            stmts, f"{st}{ext}.value", f"{self.prefix}_Init_{ext}", de.init_value, de.impl_type,
                            de.app_type,
                        )
                        for handle in self._implicit_by_port_de.get((port.name, de.name), ()):
                            self._append_init_assignment(
                                stmts,
                                f"{de_prefix}{handle.field_name}.value",
                                f"{self.prefix}_Init_{ext}",
                                de.init_value,
                                de.impl_type,
                                de.app_type,
                            )
            elif port.interface_kind == "PARAMETER":
                for prm in port.data_elements:
                    ext = f"{port.name}_{prm.name}"
                    if prm.init_value is not None:
                        self._append_init_assignment(
                            stmts, f"{st}{ext}.value", f"{self.prefix}_Init_{ext}", prm.init_value,
                            prm.impl_type, prm.app_type,
                        )
            elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
                ext = f"{port.name}_{port.mode_group_prototype_name}"
                init_macro = _mode_literal_macro(port.mode_group, port.mode_group.initial_mode)
                stmts.extend([
                    C.statement(f"{st}{ext}.current_mode = {init_macro}"),
                    C.statement(f"{st}{ext}.previous_mode = {init_macro}"),
                    C.statement(f"{st}{ext}.next_mode = {init_macro}"),
                    C.statement(f"{st}{ext}.status = RTE_E_OK"),
                    C.statement(f"{st}{ext}.ack_status = RTE_E_OK"),
                ])
            elif port.interface_kind == "CLIENT_SERVER" and port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                for op in port.operations:
                    ext = f"{port.name}_{op.name}"
                    stmts.append(C.statement(f"{st}{ext}.status = RTE_E_OK"))
                    stmts.append(C.statement(f"{st}{ext}.result_status = RTE_E_OK"))
            elif port.interface_kind == "TRIGGER" and port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                for trig in port.triggers:
                    ext = f"{port.name}_{trig}"
                    stmts.append(C.statement(f"{st}{ext}.status = RTE_E_OK"))

        for cdata in self.component.cdata_params:
            if cdata.init_value is not None:
                self._append_init_assignment(
                    stmts, f"{st}CData_{cdata.name}.value", f"{self.prefix}_Init_CData_{cdata.name}",
                    cdata.init_value, cdata.impl_type, cdata.app_type,
                )

        for irv in self.component.irvs:
            if irv.init_value is not None:
                self._append_init_assignment(
                    stmts, f"{st}Irv_{irv.name}.value", f"{self.prefix}_Init_Irv_{irv.name}",
                    irv.init_value, irv.impl_type, irv.app_type,
                )

        return stmts

    def _append_init_assignment(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        stmts: list[cfile.core.Element],
        dst_expr: str,
        init_const_name: str,
        init_value: object,
        impl_type: rte_element.ImplementationType,
        app_type: object = None,
    ) -> None:
        is_comp, c_init = self._eval_and_build_init(init_value, impl_type, app_type)
        if is_comp:
            stmts.append(C.statement(f"(void)memcpy(&{dst_expr}, &{init_const_name}, sizeof({dst_expr}))"))
        else:
            stmts.append(C.statement(f"{dst_expr} = {c_init}"))

    def _append_single_cds_and_reset_impl(
        self,
        code: cfile.core.Sequence,
        cds_bindings: dict[str, str],
    ) -> None:
        indirect_ports = [p for p in self.component.ports if p.indirect_api]
        if indirect_ports:
            pds_inits: list[cfile.core.Initializer] = []
            for port in indirect_ports:
                pds_entries = self._pds_init_entries_for_port(port, cds_bindings)
                if pds_entries:
                    pds_inits.append(C.struct_initializer([fn for _, fn in pds_entries], multiline=False))
                else:
                    pds_inits.append(C.struct_initializer(["0U"], multiline=False))
            cds_init = C.struct_initializer(pds_inits, multiline=False)
        else:
            cds_init = C.struct_initializer(["0U"], multiline=False)

        code.append(C.blank())
        code.append(
            C.declaration_statement(
                C.variable(f"{self.prefix}_Cds", f"Rte_CDS_{self.sym}", static=True, const=True),
                cds_init,
            )
        )
        inst_def = C.declaration_statement(
            C.variable(f"Rte_Inst_{self.sym}", "Rte_Instance", const=True),
            f"&{self.prefix}_Cds",
        )
        if self.config.use_memmap:
            code.extend(C.sequence([
                C.define_directive("RTE_START_SEC_CONST_UNSPECIFIED"),
                C.include_directive("Rte_MemMap.h"),
                inst_def,
                C.define_directive("RTE_STOP_SEC_CONST_UNSPECIFIED"),
                C.include_directive("Rte_MemMap.h"),
            ]))
        else:
            code.append(inst_def)

        code.append(C.blank())
        reset_stmts = self._build_reset_stmts(self.prefix, f"{self.prefix}_De_")
        code.append(C.declaration(C.function(f"{self.prefix}_Reset", "void"), C.sequence(reset_stmts)))

    def _append_multi_lifecycle_impls(
        self,
        code: cfile.core.Sequence,
        cds_bindings: dict[str, str],
    ) -> None:
        init_stmts: list[cfile.core.Element] = [
            C.statement("(void)memset(ctx, 0, sizeof(*ctx))"),
        ]
        # Wire indirect port PDS function pointers
        for port in self.component.ports:
            if not port.indirect_api:
                continue
            for member_name, fn_name in self._pds_init_entries_for_port(port, cds_bindings):
                init_stmts.append(C.statement(f"ctx->cds.{port.name}.{member_name} = {fn_name}"))

        # Wire implicit DE handles
        for handle in self._implicit_handles:
            init_stmts.append(C.statement(f"ctx->cds.{handle.field_name} = &ctx->de_{handle.field_name}"))

        # Wire PIM pointers
        for pim in self.component.pims:
            if pim.is_ar_typed and pim.impl_type is not None:
                expr = _return_ref_expr(f"ctx->state.Pim_{pim.name}", pim.impl_type)
            elif pim.c_type_name:
                expr = f"&ctx->state.Pim_{pim.name}"
            else:
                continue
            init_stmts.append(C.statement(f"ctx->cds.Pim_{pim.name} = {expr}"))

        # Wire CDS function pointers
        for key, fn_name in cds_bindings.items():
            if key.startswith("PDS_"):
                continue
            init_stmts.append(C.statement(f"ctx->cds.{key} = {fn_name}"))

        init_stmts.extend([
            C.statement(f"{self.prefix}_ActiveCtx = ctx"),
            C.statement(f"{self.prefix}_Reset(ctx)"),
            C.return_statement("&ctx->cds"),
        ])

        code.append(C.blank())
        code.append(
            C.declaration(
                C.function(f"{self.prefix}_Init", "Rte_Instance", params=self._ctx_param()),
                C.sequence(init_stmts),
            )
        )
        code.append(C.blank())
        code.append(
            C.declaration(
                C.function(f"{self.prefix}_Select", "void", params=self._ctx_param()),
                C.sequence([C.statement(f"{self.prefix}_ActiveCtx = ctx")]),
            )
        )
        code.append(C.blank())
        reset_stmts = self._build_reset_stmts("ctx->state", "ctx->de_")
        code.append(
            C.declaration(
                C.function(f"{self.prefix}_Reset", "void", params=self._ctx_param()),
                C.sequence(reset_stmts),
            )
        )

    def _append_helper_impls(self, code: cfile.core.Sequence) -> None:  # pylint: disable=too-many-branches
        st = self._state_member_prefix()
        de_prefix = "ctx->de_" if self.multi else f"{self.prefix}_De_"

        for port in self.component.ports:
            if port.interface_kind in ("SENDER_RECEIVER", "NV_DATA"):
                for de in port.data_elements:
                    self._append_sr_helper_impls(code, port, de, st, de_prefix)
            elif port.interface_kind == "PARAMETER":
                for prm in port.data_elements:
                    ext = f"{port.name}_{prm.name}"
                    self._emit_helper(
                        code, f"SetPrm_{ext}", "void", self._ctx_param() + [_make_in_param("value", prm.impl_type)],
                        _copy_in_stmts(f"{st}{ext}.value", "value", prm.impl_type),
                    )
                    self._emit_helper(
                        code, f"GetPrm_{ext}", _make_read_return_type(prm.impl_type), self._ctx_param(const=True),
                        [C.return_statement(_return_read_expr(f"{st}{ext}.value", prm.impl_type))],
                    )
            elif port.interface_kind == "MODE_SWITCH" and port.mode_group and port.mode_group_prototype_name:
                self._append_mode_helper_impls(code, port, port.mode_group, port.mode_group_prototype_name, st)
            elif port.interface_kind == "CLIENT_SERVER" and port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                for op in port.operations:
                    self._append_cs_helper_impls(code, port, op, st)
            elif port.interface_kind == "TRIGGER" and port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                for trig in port.triggers:
                    ext = f"{port.name}_{trig}"
                    self._emit_helper(
                        code, f"GetTriggerCount_{ext}", "uint32", self._ctx_param(const=True),
                        [C.return_statement(f"{st}{ext}.trigger_count")],
                    )
                    self._emit_helper(
                        code, f"SetStatus_{ext}", "void",
                        self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                        [C.statement(f"{st}{ext}.status = status")],
                    )
                    self._emit_helper(
                        code, f"SetCallback_{ext}", "void",
                        self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_Cb")],
                        [C.statement(f"{st}{ext}.callback = cb")],
                    )

        for cdata in self.component.cdata_params:
            self._emit_helper(
                code, f"SetCData_{cdata.name}", "void",
                self._ctx_param() + [_make_in_param("value", cdata.impl_type)],
                _copy_in_stmts(f"{st}CData_{cdata.name}.value", "value", cdata.impl_type),
            )
            self._emit_helper(
                code, f"GetCData_{cdata.name}", _make_read_return_type(cdata.impl_type), self._ctx_param(const=True),
                [C.return_statement(_return_read_expr(f"{st}CData_{cdata.name}.value", cdata.impl_type))],
            )

        for pim in self.component.pims:
            ret_t = self._pim_ref_return_type(pim)
            if ret_t is None:
                continue
            if pim.is_ar_typed and pim.impl_type is not None:
                expr = _return_ref_expr(f"{st}Pim_{pim.name}", pim.impl_type)
            else:
                expr = f"&{st}Pim_{pim.name}"
            self._emit_helper(code, f"GetPim_{pim.name}", ret_t, self._ctx_param(), [C.return_statement(expr)])

        for irv in self.component.irvs:
            self._emit_helper(
                code, f"SetIrv_{irv.name}", "void",
                self._ctx_param() + [_make_in_param("value", irv.impl_type)],
                _copy_in_stmts(f"{st}Irv_{irv.name}.value", "value", irv.impl_type),
            )
            self._emit_helper(
                code, f"GetIrv_{irv.name}", _make_read_return_type(irv.impl_type), self._ctx_param(const=True),
                [C.return_statement(_return_read_expr(f"{st}Irv_{irv.name}.value", irv.impl_type))],
            )

        if self.component.exclusive_areas:
            bal_stmts: list[cfile.core.Element] = []
            for ea_name in self.component.exclusive_areas:
                bal_stmts.append(
                    C.if_statement(
                        f"({st}Ea_{ea_name}.depth != 0U) || ({st}Ea_{ea_name}.underflow != FALSE)",
                        C.sequence([C.return_statement("FALSE")]),
                    )
                )
            bal_stmts.append(C.return_statement("TRUE"))
            self._emit_helper(
                code, "AreExclusiveAreasBalanced", "boolean", self._ctx_param(const=True), bal_stmts
            )

    def _emit_helper(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        code: cfile.core.Sequence,
        suffix: str,
        ret_t: str | cfile.core.DataType,
        params: list[cfile.core.Variable],
        stmts: list[cfile.core.Element],
    ) -> None:
        code.append(C.blank())
        code.append(C.declaration(C.function(f"{self.prefix}_{suffix}", ret_t, params=params), C.sequence(stmts)))

    def _append_sr_helper_impls(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        code: cfile.core.Sequence,
        port: ResolvedPort,
        de: ResolvedDataElement,
        st: str,
        de_prefix: str,
    ) -> None:
        ext = f"{port.name}_{de.name}"
        if de.is_queued:
            qlen = self._queue_len(de)
            if port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
                push_stmts: list[cfile.core.Element] = [
                    C.if_statement(
                        f"{st}{ext}.count >= {qlen}U",
                        C.sequence([
                            C.statement(f"{st}{ext}.overflowed = TRUE"),
                            C.return_statement("FALSE"),
                        ]),
                    ),
                    *_copy_in_stmts(f"{st}{ext}.items[{st}{ext}.tail]", "value", de.impl_type),
                    C.statement(f"{st}{ext}.tail = ({st}{ext}.tail + 1U) % {qlen}U"),
                    C.statement(f"{st}{ext}.count++"),
                    C.return_statement("TRUE"),
                ]
                self._emit_helper(
                    code, f"Push_{ext}", "boolean",
                    self._ctx_param() + [_make_in_param("value", de.impl_type)], push_stmts,
                )
            if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
                pop_stmts: list[cfile.core.Element] = [
                    C.if_statement(f"{st}{ext}.count == 0U", C.sequence([C.return_statement("FALSE")])),
                    *_copy_out_stmts("value", f"{st}{ext}.items[{st}{ext}.head]", de.impl_type),
                    C.statement(f"{st}{ext}.head = ({st}{ext}.head + 1U) % {qlen}U"),
                    C.statement(f"{st}{ext}.count--"),
                    C.return_statement("TRUE"),
                ]
                self._emit_helper(
                    code, f"Pop_{ext}", "boolean",
                    self._ctx_param() + [_make_out_param("value", de.impl_type)], pop_stmts,
                )
                self._emit_helper(
                    code, f"SetFeedbackStatus_{ext}", "void",
                    self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                    [C.statement(f"{st}{ext}.feedback_status = status")],
                )
            self._emit_helper(
                code, f"QueueCount_{ext}", "uint32", self._ctx_param(const=True),
                [C.return_statement(f"{st}{ext}.count")],
            )
            self._emit_helper(
                code, f"SetStatus_{ext}", "void",
                self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                [C.statement(f"{st}{ext}.status = status")],
            )
            return

        if port.direction in ("REQUIRE", "PROVIDE_REQUIRE"):
            set_stmts: list[cfile.core.Element] = [
                *_copy_in_stmts(f"{st}{ext}.value", "value", de.impl_type),
                C.statement(f"{st}{ext}.updated = TRUE"),
            ]
            for handle in self._implicit_by_port_de.get((port.name, de.name), ()):
                if not handle.is_write:
                    set_stmts.extend(_copy_in_stmts(f"{de_prefix}{handle.field_name}.value", "value", de.impl_type))
            self._emit_helper(
                code, f"Set_{ext}", "void", self._ctx_param() + [_make_in_param("value", de.impl_type)], set_stmts
            )
            self._emit_helper(
                code, f"GetReadCount_{ext}", "uint32", self._ctx_param(const=True),
                [C.return_statement(f"{st}{ext}.read_count")],
            )
        if port.direction in ("PROVIDE", "PROVIDE_REQUIRE"):
            self._emit_helper(
                code, f"Get_{ext}", _make_read_return_type(de.impl_type), self._ctx_param(const=True),
                [C.return_statement(_return_read_expr(f"{st}{ext}.value", de.impl_type))],
            )
            self._emit_helper(
                code, f"GetWriteCount_{ext}", "uint32", self._ctx_param(const=True),
                [C.return_statement(f"{st}{ext}.write_count")],
            )
            self._emit_helper(
                code, f"IsInvalidated_{ext}", "boolean", self._ctx_param(const=True),
                [C.return_statement(f"{st}{ext}.invalidated")],
            )
            self._emit_helper(
                code, f"GetInvalidateCount_{ext}", "uint32", self._ctx_param(const=True),
                [C.return_statement(f"{st}{ext}.invalidate_count")],
            )
            self._emit_helper(
                code, f"SetFeedbackStatus_{ext}", "void",
                self._ctx_param() + [C.variable("status", "Std_ReturnType")],
                [C.statement(f"{st}{ext}.feedback_status = status")],
            )
            self._emit_helper(
                code, f"SetOnWriteCallback_{ext}", "void",
                self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_WriteCb")],
                [C.statement(f"{st}{ext}.on_write = cb")],
            )
        status_stmts: list[cfile.core.Element] = [C.statement(f"{st}{ext}.status = status")]
        for handle in self._implicit_by_port_de.get((port.name, de.name), ()):
            if handle.has_status:
                status_stmts.append(C.statement(f"{de_prefix}{handle.field_name}.status = status"))
        self._emit_helper(
            code, f"SetStatus_{ext}", "void",
            self._ctx_param() + [C.variable("status", "Std_ReturnType")], status_stmts,
        )

    def _append_mode_helper_impls(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        code: cfile.core.Sequence,
        port: ResolvedPort,
        mode_group: ResolvedModeGroup,
        mg_proto_name: str,
        st: str,
    ) -> None:
        ext = f"{port.name}_{mg_proto_name}"
        mode_t = _mode_c_type(mode_group)
        self._emit_helper(
            code, f"SetMode_{ext}", "void", self._ctx_param() + [C.variable("mode", mode_t)],
            [
                C.statement(f"{st}{ext}.previous_mode = {st}{ext}.current_mode"),
                C.statement(f"{st}{ext}.next_mode = mode"),
                C.statement(f"{st}{ext}.current_mode = mode"),
            ],
        )
        self._emit_helper(
            code, f"GetMode_{ext}", mode_t, self._ctx_param(const=True),
            [C.return_statement(f"{st}{ext}.current_mode")],
        )
        self._emit_helper(
            code, f"GetPreviousMode_{ext}", mode_t, self._ctx_param(const=True),
            [C.return_statement(f"{st}{ext}.previous_mode")],
        )
        self._emit_helper(
            code, f"GetModeCount_{ext}", "uint32", self._ctx_param(const=True),
            [C.return_statement(f"{st}{ext}.mode_count")],
        )
        self._emit_helper(
            code, f"GetSwitchCount_{ext}", "uint32", self._ctx_param(const=True),
            [C.return_statement(f"{st}{ext}.switch_count")],
        )
        self._emit_helper(
            code, f"SetStatus_{ext}", "void",
            self._ctx_param() + [C.variable("status", "Std_ReturnType")],
            [C.statement(f"{st}{ext}.status = status")],
        )
        self._emit_helper(
            code, f"SetAckStatus_{ext}", "void",
            self._ctx_param() + [C.variable("status", "Std_ReturnType")],
            [C.statement(f"{st}{ext}.ack_status = status")],
        )

        ms_events = self._mode_events_by_port.get((port.name, mg_proto_name))
        if ms_events:
            self._append_mode_transition_impl(code, ext, mode_group, ms_events, st)

    def _append_mode_transition_impl(  # pylint: disable=too-many-arguments,too-many-positional-arguments
        self,
        code: cfile.core.Sequence,
        ext: str,
        mode_group: ResolvedModeGroup,
        ms_events: list[ResolvedModeSwitchEvent],
        st: str,
    ) -> None:
        mode_t = _mode_c_type(mode_group)
        run_call_arg = "&ctx->cds" if self.multi else ""
        stmts: list[cfile.core.Element] = [
            C.declaration_statement(C.variable("oldMode", mode_t), f"{st}{ext}.current_mode"),
            C.if_statement("oldMode == newMode", C.sequence([C.return_statement()])),
        ]

        def _invoke_event(evt: ResolvedModeSwitchEvent, cond: str) -> cfile.core.Element:
            conditions = [cond]
            for dm in evt.disabled_modes:
                if dm.mode_group is not None:
                    dm_ext = f"{dm.port_name}_{dm.mode_group_prototype_name}"
                    dm_macro = _mode_literal_macro(dm.mode_group, dm.mode_name)
                    conditions.append(f"{st}{dm_ext}.current_mode != {dm_macro}")
            full_cond = conditions[0] if len(conditions) == 1 else " && ".join(f"({c})" for c in conditions)
            return C.if_statement(full_cond, C.sequence([C.statement(f"{evt.runnable_symbol}({run_call_arg})")]))

        # 1. ON_EXIT runnables for oldMode
        for evt in ms_events:
            if evt.activation == ar_enum.ModeActivationKind.ON_EXIT:
                m_macro = _mode_literal_macro(mode_group, evt.mode_name)
                stmts.append(_invoke_event(evt, f"oldMode == {m_macro}"))

        # 2. Transition state
        on_transition_events = [
            evt for evt in ms_events
            if evt.activation == ar_enum.ModeActivationKind.ON_TRANSITION and evt.target_mode_name is not None
        ]
        stmts.extend([
            C.statement(f"{st}{ext}.previous_mode = oldMode"),
            C.statement(f"{st}{ext}.next_mode = newMode"),
        ])
        if on_transition_events:
            stmts.append(C.statement(f"{st}{ext}.current_mode = {mode_group.transition_macro_name}"))

        # 3. ON_TRANSITION runnables matching (oldMode -> newMode)
        for evt in on_transition_events:
            from_macro = _mode_literal_macro(mode_group, evt.mode_name)
            to_macro = _mode_literal_macro(mode_group, evt.target_mode_name)
            stmts.append(_invoke_event(evt, f"(oldMode == {from_macro}) && (newMode == {to_macro})"))

        # 4. Commit newMode
        stmts.append(C.statement(f"{st}{ext}.current_mode = newMode"))

        # 5. ON_ENTRY runnables for newMode
        for evt in ms_events:
            if evt.activation == ar_enum.ModeActivationKind.ON_ENTRY:
                m_macro = _mode_literal_macro(mode_group, evt.mode_name)
                stmts.append(_invoke_event(evt, f"newMode == {m_macro}"))

        self._emit_helper(
            code, f"TransitionMode_{ext}", "void", self._ctx_param() + [C.variable("newMode", mode_t)], stmts
        )

    def _append_cs_helper_impls(
        self,
        code: cfile.core.Sequence,
        port: ResolvedPort,
        op: ResolvedOperation,
        st: str,
    ) -> None:
        ext = f"{port.name}_{op.name}"
        self._emit_helper(
            code, f"SetStatus_{ext}", "void",
            self._ctx_param() + [C.variable("status", "Std_ReturnType")],
            [C.statement(f"{st}{ext}.status = status")],
        )
        self._emit_helper(
            code, f"SetResultStatus_{ext}", "void",
            self._ctx_param() + [C.variable("status", "Std_ReturnType")],
            [C.statement(f"{st}{ext}.result_status = status")],
        )
        self._emit_helper(
            code, f"SetCallback_{ext}", "void",
            self._ctx_param() + [C.variable("cb", f"{self.prefix}_{ext}_Cb")],
            [C.statement(f"{st}{ext}.callback = cb")],
        )
        self._emit_helper(
            code, f"GetCallCount_{ext}", "uint32", self._ctx_param(const=True),
            [C.return_statement(f"{st}{ext}.call_count")],
        )
        for arg in op.arguments:
            if arg.direction in (ar_enum.ArgumentDirection.IN, ar_enum.ArgumentDirection.INOUT):
                self._emit_helper(
                    code, f"GetIn_{ext}_{arg.name}", _make_read_return_type(arg.impl_type),
                    self._ctx_param(const=True),
                    [C.return_statement(_return_read_expr(f"{st}{ext}.in_{arg.name}", arg.impl_type))],
                )
            if arg.direction in (ar_enum.ArgumentDirection.OUT, ar_enum.ArgumentDirection.INOUT):
                self._emit_helper(
                    code, f"SetOut_{ext}_{arg.name}", "void",
                    self._ctx_param() + [_make_in_param("value", arg.impl_type)],
                    _copy_in_stmts(f"{st}{ext}.out_{arg.name}", "value", arg.impl_type),
                )
