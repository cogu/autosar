"""
RTE type generator (Rte_Type.h)
Conforms to AUTOSAR R22-11 SWS_RTE Section 5.3.4.
Requires cfile v0.5.0
"""
import os
from typing import Iterable
import cfile
import cfile.core
import autosar.model.element as rte_element
from autosar.model.exception import ModelValidationError
from autosar.generator.config import GeneratorConfig
from autosar.model.implementation import ImplementationModel, Node

C = cfile.CFactory()


def _normalize_emitter(type_emitter: str | None) -> str:
    if type_emitter is None or type_emitter.upper() == "RTE":
        return "RTE"
    return type_emitter


def _is_header_emitter(type_emitter: str | None) -> bool:
    return type_emitter is not None and type_emitter.endswith(".h")


def _should_skip_symbol(symbol_name: str) -> bool:
    return symbol_name.startswith(("Rte_", "SchM_"))


def _format_dims_name(name: str, dims: list[int]) -> tuple[str, int | None]:
    if len(dims) == 1:
        return name, dims[0]
    suffix = "".join(f"[{size}]" for size in dims)
    return f"{name}{suffix}", None


def _require_native_declaration(base_type: rte_element.BaseType, context_name: str) -> str:
    if not base_type.native_declaration:
        raise ModelValidationError(
            f"ImplementationDataType '{context_name}' references SwBaseType '{base_type.name}' "
            f"without nativeDeclaration ([SWS_Rte_06711])"
        )
    return base_type.native_declaration


def _build_c_type_with_qualifier(
    base_name: str,
    const: bool = False,
    additional_qualifier: str | None = None,
) -> cfile.core.Type:
    if additional_qualifier:
        if additional_qualifier == "volatile":
            return C.type(base_name, const=const, volatile=True)
        return C.type(f"{additional_qualifier} {base_name}", const=const)
    return C.type(base_name, const=const)


class TypeGenerator:
    """
    RTE Types Header File (Rte_Type.h) generator class.
    """

    def __init__(
        self,
        implementation: ImplementationModel,
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
        include_cs_transaction_handle: bool = False,
    ) -> None:
        self.implementation = implementation
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.writer = cfile.Writer(self.style)
        self.include_cs_transaction_handle = include_cs_transaction_handle

    def write_type_header_str(self) -> str:
        """
        Returns content of Rte_Type.h as a string.
        """
        code = self._create_code_sequence()
        return self.writer.write_str(code)

    def write_type_header(self, dest_dir: str = '.') -> None:
        """
        Generates Rte_Type.h in destination directory.
        """
        file_path = os.path.join(dest_dir, "Rte_Type.h")
        code = self._create_code_sequence()
        self.writer.write_file(code, file_path)

    def _collect_header_includes(self) -> list[str]:
        """Collect deduplicated header includes from typeEmitter attributes ending in '.h' ([SWS_Rte_04632])."""
        headers: list[str] = []
        seen: set[str] = {"Rte.h"}
        for data_type in self.implementation.data_types.values():
            if isinstance(data_type, rte_element.ImplementationType):
                if _is_header_emitter(data_type.type_emitter):
                    assert data_type.type_emitter is not None
                    if data_type.type_emitter not in seen:
                        seen.add(data_type.type_emitter)
                        headers.append(data_type.type_emitter)
        return headers

    def _create_code_sequence(self) -> cfile.core.Sequence:
        include_guard = "RTE_TYPE_H_"
        type_defs = self._gen_type_defs(self.gen_data_type_creation_order())
        extra_includes = [C.include_directive(header) for header in self._collect_header_includes()]

        code = C.sequence([
            C.ifndef_directive(include_guard),
            C.define_directive(include_guard),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line(C.extern("C")),
            C.line("{"),
            C.endif_directive(),
            C.blank(),
            C.block_comment("*             INCLUDES             *", width=35),
            C.include_directive("Rte.h"),
            *extra_includes,
            C.blank(),
            C.block_comment("*     CONSTANTS AND DATA TYPES     *", width=35),
            C.blank(),
        ])
        code.extend(type_defs)
        code.extend(C.sequence([
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line("}"),
            [C.endif_directive(), C.line_comment("__cplusplus")],
            [C.endif_directive(), C.line_comment(include_guard)],
        ]))
        return code

    def _validate_and_resolve_emitters(self) -> set[str]:
        """
        Validate typeEmitter consistency across types sharing the same symbol ([SWS_Rte_CONSTR_09097],
        [SWS_Rte_03893]) and return symbols suppressed by header inclusion ([SWS_Rte_03894]).
        """
        by_symbol: dict[str, set[str]] = {}
        for data_type in self.implementation.data_types.values():
            if isinstance(data_type, rte_element.ImplementationType):
                by_symbol.setdefault(data_type.symbol_name, set()).add(_normalize_emitter(data_type.type_emitter))

        header_suppressed: set[str] = set()
        for symbol, emitters in by_symbol.items():
            if len(emitters) <= 1:
                continue
            header_emitters = {e for e in emitters if e.endswith(".h")}
            non_header_emitters = emitters - header_emitters
            # [SWS_Rte_03894]: a single .h emitter takes precedence over RTE/undefined.
            if len(header_emitters) == 1 and non_header_emitters == {"RTE"}:
                header_suppressed.add(symbol)
                continue
            raise ModelValidationError(
                f"Conflicting typeEmitter values {sorted(emitters)} for symbol '{symbol}' ([SWS_Rte_CONSTR_09097])"
            )
        return header_suppressed

    def gen_data_type_creation_order(self) -> list[rte_element.ImplementationType]:
        """
        Resolves type definition order for eligible ImplementationTypes.
        """
        header_suppressed = self._validate_and_resolve_emitters()
        instance_refs: set[str] = set()
        result: list[rte_element.ImplementationType] = []
        for root_node in self.implementation.gen_type_dependency_trees():
            node: Node
            for node in self.implementation.get_type_creation_order(root_node):
                data_type = node.data
                if data_type.ref in instance_refs:
                    continue
                instance_refs.add(data_type.ref)
                # SwBaseType never emits its own typedef ([SWS_Rte_07104]).
                if isinstance(data_type, rte_element.BaseType):
                    continue
                if isinstance(data_type, rte_element.ImplementationType):
                    # [SWS_Rte_06712]: skip non-RTE typeEmitter, .h emitters, and Rte_/SchM_ symbols.
                    if _normalize_emitter(data_type.type_emitter) != "RTE":
                        continue
                    if _should_skip_symbol(data_type.symbol_name):
                        continue
                    if data_type.symbol_name in header_suppressed:
                        continue
                    # Figure 5.3: predefined platform VALUE type (e.g. uint8 -> SwBaseType uint8)
                    # without nativeDeclaration emits no typedef.
                    if (
                        isinstance(data_type, rte_element.ScalarType)
                        and not data_type.base_type.native_declaration
                        and data_type.symbol_name == data_type.base_type.name
                    ):
                        continue
                    result.append(data_type)
                else:
                    raise NotImplementedError(str(type(data_type)))
        return result

    def write_type_defs_str(self) -> str:
        """
        Returns typedefs section as a string.
        Used primarily for unit test validation.
        """
        code = self._gen_type_defs(self.gen_data_type_creation_order())
        return self.writer.write_str(code)

    def _gen_type_defs(self, data_types: Iterable[rte_element.ImplementationType]) -> cfile.core.Sequence:
        """
        Generates typedefs section with forward declarations and symbol deduplication.
        """
        ordered = list(data_types)
        forward_refs = self.implementation.forward_declared_refs
        code = C.sequence()

        # Emit forward typedefs first for self- or mutually-referential structs/unions (Appendix F.4).
        emitted_forward_symbols: set[str] = set()
        for data_type in ordered:
            if data_type.ref in forward_refs and isinstance(
                data_type, (rte_element.RecordType, rte_element.UnionType)
            ):
                if data_type.symbol_name not in emitted_forward_symbols:
                    emitted_forward_symbols.add(data_type.symbol_name)
                    code.append(self._gen_tag_typedef(data_type))

        emitted_by_symbol: dict[str, str] = {}
        for data_type in ordered:
            is_forward_declared = data_type.ref in forward_refs
            type_seq = self._gen_single_type_def(data_type, emit_trailing_typedef=not is_forward_declared)
            rendered = self.writer.write_str(type_seq)
            symbol = data_type.symbol_name
            if symbol in emitted_by_symbol:
                if emitted_by_symbol[symbol] == rendered:
                    continue
                raise ModelValidationError(
                    f"Conflicting type definitions for symbol '{symbol}' ([SWS_Rte_06719])"
                )
            emitted_by_symbol[symbol] = rendered
            code.extend(type_seq)

        for pim in self.implementation.pim_types:
            code.append(C.declaration_statement(C.typedef(pim.rte_type_name, pim.type_definition)))

        if self.include_cs_transaction_handle:
            cs_handle_struct = C.struct(None, [
                C.struct_member("clientId", "uint16"),
                C.struct_member("sequenceCounter", "uint16"),
            ])
            code.append(
                C.declaration_statement(
                    C.typedef("Rte_Cs_TransactionHandleType", C.declaration(cs_handle_struct))
                )
            )

        return code

    def _gen_tag_typedef(self, data_type: rte_element.RecordType | rte_element.UnionType) -> cfile.core.Statement:
        if isinstance(data_type, rte_element.RecordType):
            tag = C.struct("Rte_struct_" + data_type.symbol_name)
        else:
            tag = C.union("Rte_union_" + data_type.symbol_name)
        return C.declaration_statement(C.typedef(data_type.symbol_name, tag))

    def _gen_single_type_def(
        self,
        data_type: rte_element.ImplementationType,
        emit_trailing_typedef: bool = True,
    ) -> cfile.core.Sequence:
        if isinstance(data_type, rte_element.ScalarType):
            native_decl = _require_native_declaration(data_type.base_type, data_type.name)
            return C.sequence([C.declaration_statement(C.typedef(data_type.symbol_name, native_decl))])
        if isinstance(data_type, rte_element.RefType):
            return C.sequence([
                C.declaration_statement(C.typedef(data_type.symbol_name, data_type.impl_type.symbol_name))
            ])
        if isinstance(data_type, rte_element.ArrayType):
            return self._gen_array_type_def(data_type)
        if isinstance(data_type, rte_element.RecordType):
            return self._gen_record_type_def(data_type, emit_trailing_typedef=emit_trailing_typedef)
        if isinstance(data_type, rte_element.UnionType):
            return self._gen_union_type_def(data_type, emit_trailing_typedef=emit_trailing_typedef)
        if isinstance(data_type, rte_element.PointerType):
            return C.sequence([self._gen_pointer_type_def(data_type)])
        raise NotImplementedError(str(type(data_type)))

    def _gen_pointer_typedef_stmt(
        self,
        ptr_type: rte_element.PointerType,
        typedef_name: str,
        dims: list[int] | None = None,
    ) -> cfile.core.Statement:
        if isinstance(ptr_type.target_type, rte_element.BaseType):
            target_name = _require_native_declaration(ptr_type.target_type, typedef_name)
        elif isinstance(ptr_type.target_type, rte_element.ImplementationType):
            target_name = ptr_type.target_type.symbol_name
        else:
            raise NotImplementedError(str(type(ptr_type.target_type)))

        target_c_type = _build_c_type_with_qualifier(
            target_name,
            const=ptr_type.target_const,
            additional_qualifier=ptr_type.target_additional_native_type_qualifier,
        )
        array_size: int | None = None
        decl_name = typedef_name
        if dims:
            decl_name, array_size = _format_dims_name(typedef_name, dims)
        if ptr_type.additional_native_type_qualifier:
            decl_name = f"{ptr_type.additional_native_type_qualifier} {decl_name}"

        return C.declaration_statement(
            C.typedef(
                decl_name,
                target_c_type,
                const=ptr_type.const,
                pointer=True,
                array=array_size,
            )
        )

    def _gen_pointer_type_def(self, data_type: rte_element.PointerType) -> cfile.core.Statement:
        return self._gen_pointer_typedef_stmt(data_type, data_type.symbol_name)

    def _gen_array_type_def(self, data_type: rte_element.ArrayType) -> cfile.core.Sequence:
        leaf_elem = data_type.leaf_element
        leaf_type = leaf_elem.data_type
        dims = data_type.dimensions

        if isinstance(leaf_type, (rte_element.ScalarType, rte_element.RefType)):
            target_name = (
                _require_native_declaration(leaf_type.base_type, data_type.name)
                if isinstance(leaf_type, rte_element.ScalarType)
                else leaf_type.impl_type.symbol_name
            )
            target_type = C.type(target_name)
            if data_type.is_pointer_to_array:
                stmt = C.declaration_statement(C.typedef(data_type.symbol_name, target_type, pointer=True))
            else:
                decl_name, array_size = _format_dims_name(data_type.symbol_name, dims)
                stmt = C.declaration_statement(C.typedef(decl_name, target_type, array=array_size))
            return C.sequence([stmt])

        if isinstance(leaf_type, (rte_element.RecordType, rte_element.UnionType)):
            assert leaf_elem.name is not None
            members = self._build_composite_members(leaf_type.sub_elements)
            anon_composite = (
                C.struct(None, members) if isinstance(leaf_type, rte_element.RecordType) else C.union(None, members)
            )
            decl_name, array_size = _format_dims_name(data_type.symbol_name, dims)
            return C.sequence([
                C.declaration_statement(C.typedef(leaf_elem.name, C.declaration(anon_composite))),
                C.declaration_statement(C.typedef(decl_name, C.type(leaf_elem.name), array=array_size)),
            ])

        if isinstance(leaf_type, rte_element.PointerType):
            return C.sequence([self._gen_pointer_typedef_stmt(leaf_type, data_type.symbol_name, dims=dims)])

        raise NotImplementedError(str(type(leaf_type)))

    def _build_composite_members(
        self,
        sub_elements: list[rte_element.RecordTypeElement],
    ) -> list[cfile.core.StructMember]:
        members: list[cfile.core.StructMember] = []
        for element in sub_elements:
            assert element.name is not None
            member_type = element.data_type
            if isinstance(member_type, rte_element.ScalarType):
                native_decl = _require_native_declaration(member_type.base_type, element.name)
                members.append(C.struct_member(element.name, C.type(native_decl)))
            elif isinstance(member_type, rte_element.RefType):
                members.append(C.struct_member(element.name, C.type(member_type.impl_type.symbol_name)))
            elif isinstance(member_type, rte_element.ArrayType):
                members.append(self._build_array_member(element.name, member_type))
            elif isinstance(member_type, rte_element.RecordType):
                nested_struct = C.struct(None, self._build_composite_members(member_type.sub_elements))
                members.append(C.struct_member(element.name, C.declaration(nested_struct)))
            elif isinstance(member_type, rte_element.UnionType):
                nested_union = C.union(None, self._build_composite_members(member_type.sub_elements))
                members.append(C.struct_member(element.name, C.declaration(nested_union)))
            elif isinstance(member_type, rte_element.PointerType):
                members.append(self._build_pointer_member(element.name, member_type))
            else:
                raise NotImplementedError(str(type(member_type)))
        return members

    def _build_array_member(
        self,
        member_name: str,
        array_type: rte_element.ArrayType,
    ) -> cfile.core.StructMember:
        leaf_type = array_type.element_type
        dims = array_type.dimensions
        if isinstance(leaf_type, rte_element.ScalarType):
            target_type = C.type(_require_native_declaration(leaf_type.base_type, member_name))
        elif isinstance(leaf_type, rte_element.RefType):
            target_type = C.type(leaf_type.impl_type.symbol_name)
        else:
            raise NotImplementedError(str(type(leaf_type)))

        if array_type.is_pointer_to_array:
            return C.struct_member(member_name, target_type, pointer=True)
        decl_name, array_size = _format_dims_name(member_name, dims)
        return C.struct_member(decl_name, target_type, array=array_size)

    def _build_pointer_member(
        self,
        member_name: str,
        ptr_type: rte_element.PointerType,
    ) -> cfile.core.StructMember:
        if isinstance(ptr_type.target_type, rte_element.BaseType):
            target_name = _require_native_declaration(ptr_type.target_type, member_name)
        elif isinstance(ptr_type.target_type, rte_element.ImplementationType):
            target_name = ptr_type.target_type.symbol_name
        else:
            raise NotImplementedError(str(type(ptr_type.target_type)))

        target_c_type = _build_c_type_with_qualifier(
            target_name,
            const=ptr_type.target_const,
            additional_qualifier=ptr_type.target_additional_native_type_qualifier,
        )
        decl_name = member_name
        if ptr_type.additional_native_type_qualifier:
            decl_name = f"{ptr_type.additional_native_type_qualifier} {member_name}"
        return C.struct_member(decl_name, target_c_type, const=ptr_type.const, pointer=True)

    def _gen_record_type_def(
        self,
        data_type: rte_element.RecordType,
        emit_trailing_typedef: bool = True,
    ) -> cfile.core.Sequence:
        members = self._build_composite_members(data_type.sub_elements)
        struct = C.struct("Rte_struct_" + data_type.symbol_name, members)
        stmts: list[cfile.core.Statement] = [C.declaration_statement(struct)]
        if emit_trailing_typedef:
            stmts.append(C.declaration_statement(C.typedef(data_type.symbol_name, struct)))
        return C.sequence(stmts)

    def _gen_union_type_def(
        self,
        data_type: rte_element.UnionType,
        emit_trailing_typedef: bool = True,
    ) -> cfile.core.Sequence:
        members = self._build_composite_members(data_type.sub_elements)
        union = C.union("Rte_union_" + data_type.symbol_name, members)
        stmts: list[cfile.core.Statement] = [C.declaration_statement(union)]
        if emit_trailing_typedef:
            stmts.append(C.declaration_statement(C.typedef(data_type.symbol_name, union)))
        return C.sequence(stmts)
